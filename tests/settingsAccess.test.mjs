// settings/access.js — the Settings access resolver (N3b).
//
// settings/access.js is an ES module imported by settings.js; the repo root has
// no "type": "module", so it is loaded through a data: URL (same pattern as
// tests/authStatus.test.mjs). Its one relative import (`../authStatus.js`,
// loadSettingsAccess) is replaced by an injected stub, so no network, browser,
// or DOM package is required.

import { test } from 'node:test';
import assert from 'node:assert/strict';
import { readFile } from 'node:fs/promises';

const accessSource = await readFile(
  new URL('../static/js/settings/access.js', import.meta.url),
  'utf8',
);

const combinedSource = accessSource.replace(
  "import { loadSettingsAccess } from '../authStatus.js';",
  'const loadSettingsAccess = globalThis.__settingsAccessStub;',
);
const moduleUrl =
  'data:text/javascript;base64,' + Buffer.from(combinedSource, 'utf8').toString('base64');

// A fresh module instance per test: the resolver's request state would leak
// between tests, and Node caches data: URL modules per URL — a unique fragment
// forces a fresh instance on every import.
let freshCount = 0;
const freshModule = () => import(moduleUrl + '#fresh' + (++freshCount));

const makeWindow = (props = {}) => {
  globalThis.window = { ...props };
};

const makeAnswer = (canManage, { authEnabled = true } = {}) => ({
  canManage,
  authEnabled,
  personalModelDefaults: authEnabled && !canManage,
});

const pendingLoader = () => {
  let resolveLoader;
  const loaderPromise = new Promise(r => { resolveLoader = r; });
  // A pending promise alone does not keep Node's event loop alive; the
  // interval holds the process open until the loader is resolved, so the
  // test can assert on the in-flight state first and settle it afterwards.
  const keepAlive = setInterval(() => {}, 5000);
  loaderPromise.finally(() => clearInterval(keepAlive));
  return { resolveLoader: (answer) => resolveLoader(answer), loaderPromise };
};

test('concurrent resolve() calls share one loader and onResolved fires once', async () => {
  const { resolveLoader, loaderPromise } = pendingLoader();
  let loaderCalls = 0;
  globalThis.__settingsAccessStub = function() {
    loaderCalls += 1;
    return loaderPromise;
  };
  makeWindow();

  const { createSettingsAccess } = await freshModule();
  const resolved = [];
  const access = createSettingsAccess({ onResolved(answer) { resolved.push(answer); } });

  const a = access.resolve();
  const b = access.resolve();
  assert.equal(loaderCalls, 1, 'exactly one loader call is issued');
  assert.equal(b, a, 'both callers receive the same settled promise');
  assert.equal(resolved.length, 0, 'onResolved waits for the answer');

  resolveLoader(makeAnswer(true));
  await a;
  assert.equal(loaderCalls, 1, 'the shared request is not re-issued');
  assert.equal(resolved.length, 1, 'onResolved fires exactly once');
  assert.equal(access.isResolved(), true);
});

test('restricted() waits for an unresolved status answer, then reflects it', async () => {
  const { resolveLoader, loaderPromise } = pendingLoader();
  globalThis.__settingsAccessStub = () => loaderPromise;
  makeWindow();

  const { createSettingsAccess } = await freshModule();
  const access = createSettingsAccess({ onResolved() {} });

  const pending = access.restricted();
  const settledEarly = await Promise.race([
    pending.then(() => true),
    new Promise(r => setTimeout(() => r(false), 50)),
  ]);
  assert.equal(settledEarly, false, 'restricted() waits while the answer is in flight');

  resolveLoader(makeAnswer(false));
  assert.equal(await pending, true, 'a non-admin answer is restricted');

  // A settled answer is served immediately from then on, without re-asking.
  assert.equal(await access.restricted(), true);
  assert.equal(access.known(), true);
  assert.equal(access.canManage(), false);
});

test('a failed lookup restricts, and a later call retries successfully', async () => {
  let loaderCalls = 0;
  globalThis.__settingsAccessStub = function() {
    loaderCalls += 1;
    if (loaderCalls === 1) return Promise.reject(new Error('HTTP 503'));
    return Promise.resolve(makeAnswer(true));
  };
  makeWindow();

  const { createSettingsAccess } = await freshModule();
  const access = createSettingsAccess({ onResolved() {} });

  assert.equal(await access.restricted(), true, 'a failed lookup restricts the caller');
  assert.equal(access.isResolved(), false, 'the failure is not cached');
  assert.equal(access.known(), false);

  assert.equal(await access.restricted(), false, 'the next call retries the lookup');
  assert.equal(loaderCalls, 2, 'the retry issued a second loader call');
  assert.equal(access.isResolved(), true);
  assert.equal(access.canManage(), true);
});

test('a resolved non-admin cannot manage; the global fallback works before resolution', async () => {
  const { resolveLoader, loaderPromise } = pendingLoader();
  globalThis.__settingsAccessStub = () => loaderPromise;

  const { createSettingsAccess } = await freshModule();
  const access = createSettingsAccess({ onResolved() {} });

  makeWindow({ _isAdmin: true });
  assert.equal(access.known(), false, 'unknown before the answer arrives');
  assert.equal(access.canManage(), true, 'the established global fallback applies while unknown');

  resolveLoader(makeAnswer(false));
  await access.resolve();
  assert.equal(access.known(), true);
  assert.equal(access.canManage(), false, 'the resolved non-admin cannot manage');
});
