import { test } from 'node:test';
import assert from 'node:assert/strict';
import { readFile } from 'node:fs/promises';

// authStatus.js is an ES module imported by app.js; the repo root has no
// "type": "module", so it is loaded through a data: URL (same pattern as
// tests/turnRendering.test.mjs). `fetch` is injected per test.

const source = await readFile(new URL('../static/js/authStatus.js', import.meta.url), 'utf8');
const moduleUrl = 'data:text/javascript;base64,' + btoa(source);

let fetchCalls = [];
function makeFetch({ ok = true, status = 200, body = {} } = {}) {
  return function mockFetch(url, options) {
    fetchCalls.push({ url, options });
    return Promise.resolve({
      ok,
      status,
      json: () => Promise.resolve(body),
    });
  };
}

// A fresh module instance per test: loadAuthStatus() caches one in-flight
// promise at module level, and that state would leak between tests. Node
// caches data: URL modules per URL, so a unique fragment forces a fresh
// instance on every import.
let freshCount = 0;
const freshModule = () => import(moduleUrl + '#fresh' + (++freshCount));
// settingsAccessFromStatus is a pure function; one stable instance is fine.
const { settingsAccessFromStatus } = await import(moduleUrl);

test('concurrent loadAuthStatus() calls share one in-flight fetch', async () => {
  const { loadAuthStatus } = await freshModule();
  globalThis.fetch = makeFetch({ body: { is_admin: true } });
  fetchCalls = [];
  const [a, b] = await Promise.all([loadAuthStatus(), loadAuthStatus()]);
  assert.equal(fetchCalls.length, 1, 'exactly one network request is issued');
  assert.equal(fetchCalls[0].url, '/api/auth/status');
  assert.equal(fetchCalls[0].options.credentials, 'same-origin');
  assert.deepEqual(a, { is_admin: true });
  assert.equal(b, a, 'both callers receive the same settled promise');
});

test('a failed lookup is not cached and the next call retries', async () => {
  const { loadAuthStatus } = await freshModule();
  globalThis.fetch = makeFetch({ ok: false, status: 503 });
  fetchCalls = [];
  await assert.rejects(loadAuthStatus(), /HTTP 503/);
  assert.equal(fetchCalls.length, 1);

  // The failure must clear the cached promise, so the next call re-issues.
  globalThis.fetch = makeFetch({ ok: true, status: 200, body: { is_admin: false } });
  const status = await loadAuthStatus();
  assert.equal(fetchCalls.length, 2, 'the retry issued a second fetch');
  assert.deepEqual(status, { is_admin: false });
});

test('settingsAccessFromStatus maps auth_enabled / can_manage_settings', () => {
  // Auth-enabled admin.
  assert.deepEqual(
    settingsAccessFromStatus({ auth_enabled: true, can_manage_settings: true }),
    { authEnabled: true, canManage: true, personalModelDefaults: false },
  );

  // Auth-enabled signed-in non-admin (the legacy is_admin path still counts).
  assert.deepEqual(
    settingsAccessFromStatus({ auth_enabled: true, is_admin: true }),
    { authEnabled: true, canManage: true, personalModelDefaults: false },
  );

  // Auth-enabled regular user: may not manage server-wide settings.
  assert.deepEqual(
    settingsAccessFromStatus({ auth_enabled: true, is_admin: false }),
    { authEnabled: true, canManage: false, personalModelDefaults: true },
  );

  // AUTH_ENABLED=false: the local operator manages; no personal defaults.
  assert.deepEqual(
    settingsAccessFromStatus({ auth_enabled: false, can_manage_settings: true, is_admin: false }),
    { authEnabled: false, canManage: true, personalModelDefaults: false },
  );

  // Defensive: non-object input degrades to a safe default rather than throwing.
  assert.deepEqual(
    settingsAccessFromStatus(undefined),
    { authEnabled: true, canManage: false, personalModelDefaults: true },
  );
});
