const { test, expect } = require('@playwright/test');
const { openBlankEditor } = require('./helpers.js');

async function selectTool(page, tool) {
  await page.locator(`.ge-tool-btn[data-tool="${tool}"]`).click();
}

// Counts live listeners on window and document so a test can tell whether
// closing the editor really removed what opening it registered. Listeners
// registered with an AbortSignal drop out of the count when it aborts.
async function trackGlobalListeners(page) {
  await page.addInitScript(() => {
    const live = new Map();
    const targetName = target => (target === window ? 'window' : target === document ? 'document' : null);
    const keyOf = (name, type, options) => {
      const capture = typeof options === 'boolean' ? options : !!(options && options.capture);
      return `${name}|${type}|${capture}`;
    };
    const add = EventTarget.prototype.addEventListener;
    const remove = EventTarget.prototype.removeEventListener;
    EventTarget.prototype.addEventListener = function (type, listener, options) {
      const name = targetName(this);
      const signal = options && typeof options === 'object' ? options.signal : null;
      if (name && listener && !signal?.aborted) {
        const key = keyOf(name, type, options);
        if (!live.has(key)) live.set(key, new Set());
        const set = live.get(key);
        if (!set.has(listener)) {
          set.add(listener);
          signal?.addEventListener('abort', () => set.delete(listener), { once: true });
        }
      }
      return add.call(this, type, listener, options);
    };
    EventTarget.prototype.removeEventListener = function (type, listener, options) {
      const name = targetName(this);
      if (name && listener) live.get(keyOf(name, type, options))?.delete(listener);
      return remove.call(this, type, listener, options);
    };
    window.__globalListenerCount = () => {
      let total = 0;
      for (const set of live.values()) total += set.size;
      return total;
    };
    window.__globalListenerDetails = () => Array.from(live, ([key, listeners]) => ({
      key,
      count: listeners.size,
    }));
  });
}

async function closeEditor(page) {
  await page.evaluate(async () => {
    const editor = await window.__photoEditorImport('/static/js/galleryEditor.js');
    editor.closeEditor({ force: true });
  });
  await expect.poll(async () => page.evaluate(async () => {
    const editor = await window.__photoEditorImport('/static/js/galleryEditor.js');
    return editor.isEditorOpen();
  })).toBe(false);
}

async function reopenEditor(page, name) {
  await page.evaluate(async nextName => {
    const editor = await window.__photoEditorImport('/static/js/galleryEditor.js');
    editor.openEditor(null, null, { w: 320, h: 240 }, nextName);
  }, name);
  await page.locator('.ge-main-canvas').waitFor({ state: 'visible', timeout: 20_000 });
  await expect.poll(async () => page.evaluate(async () => {
    const { state } = await import('/static/js/editor/state.js');
    return state.layers.length;
  })).toBe(2);
}

test('closing the editor removes its global listeners across reopens', async ({ page }) => {
  await trackGlobalListeners(page);
  await openBlankEditor(page, { width: 320, height: 240 }, 'Session teardown');

  const afterClose = [];
  const listenerDetails = [];
  for (let cycle = 1; cycle <= 4; cycle += 1) {
    await closeEditor(page);
    afterClose.push(await page.evaluate(() => window.__globalListenerCount()));
    listenerDetails.push(await page.evaluate(() => window.__globalListenerDetails()));
    await reopenEditor(page, `Session teardown ${cycle + 1}`);
  }
  // Every listener a session adds must be gone once it closes, so the count
  // after the fourth close matches the count after the first.
  expect(afterClose[3], JSON.stringify(listenerDetails, null, 2)).toBe(afterClose[0]);
});

test('Escape still cancels crop, transform and lasso after reopening the editor', async ({ page }) => {
  await openBlankEditor(page, { width: 320, height: 240 }, 'Reopen Escape');
  for (let cycle = 1; cycle <= 2; cycle += 1) {
    await closeEditor(page);
    await reopenEditor(page, `Reopen Escape ${cycle + 1}`);
  }
  const canvas = page.locator('.ge-main-canvas');
  const box = await canvas.boundingBox();
  const editorState = () => page.evaluate(async () => {
    const { state } = await import('/static/js/editor/state.js');
    return {
      cropping: state.cropping,
      cropRect: state.cropRect,
      transformActive: state.transformActive,
      lassoActive: state.lassoActive,
      lassoPoints: state.lassoPoints.length,
    };
  });

  await selectTool(page, 'crop');
  await page.mouse.move(box.x + 40, box.y + 35);
  await page.mouse.down();
  await page.mouse.move(box.x + 190, box.y + 150, { steps: 4 });
  await page.keyboard.press('Escape');
  await page.mouse.up();
  await expect.poll(async () => {
    const current = await editorState();
    return { cropping: current.cropping, cropRect: current.cropRect };
  }).toEqual({ cropping: false, cropRect: null });

  await selectTool(page, 'transform');
  await expect(page.locator('.ge-transform-popup')).toBeVisible();
  await page.keyboard.press('Escape');
  await expect.poll(async () => (await editorState()).transformActive).toBe(false);

  await selectTool(page, 'lasso');
  await page.mouse.move(box.x + 40, box.y + 40);
  await page.mouse.down();
  await page.mouse.move(box.x + 150, box.y + 60, { steps: 4 });
  await page.mouse.move(box.x + 120, box.y + 160, { steps: 4 });
  await page.keyboard.press('Escape');
  await page.mouse.up();
  await expect.poll(async () => {
    const current = await editorState();
    return { lassoActive: current.lassoActive, lassoPoints: current.lassoPoints };
  }).toEqual({ lassoActive: false, lassoPoints: 0 });
});

test('a refused close leaves the open editor untouched', async ({ page }) => {
  await trackGlobalListeners(page);
  await openBlankEditor(page, { width: 320, height: 240 }, 'Refused close');

  // Leave a pen path in progress so the test can tell whether closeEditor
  // cancelled it before deciding it was not allowed to close.
  await selectTool(page, 'pen');
  const box = await page.locator('.ge-main-canvas').boundingBox();
  for (const [x, y] of [[40, 40], [200, 50], [150, 180]]) {
    await page.mouse.click(box.x + x, box.y + y);
  }

  const snapshot = () => page.evaluate(async () => {
    const { state } = await import('/static/js/editor/state.js');
    return {
      open: state.editorOpen,
      listeners: window.__globalListenerCount(),
    };
  });
  const before = await snapshot();
  expect(before.open).toBe(true);

  const result = await page.evaluate(async () => {
    window.__galleryAllowCloseEditor = false;
    const editor = await window.__photoEditorImport('/static/js/galleryEditor.js');
    return editor.closeEditor();
  });
  expect(result).toBe(false);
  expect(await snapshot()).toEqual(before);

  // The pen path survived: Enter still closes it into a selection. This also
  // proves the current session's keyboard listener remains attached.
  const hasSelection = () => page.evaluate(async () => {
    const { state } = await import('/static/js/editor/state.js');
    return !!state.wandMask;
  });
  expect(await hasSelection()).toBe(false);
  await page.keyboard.press('Enter');
  await expect.poll(hasSelection).toBe(true);

  // A forced close still tears down the editor and its session listeners.
  await closeEditor(page);
  const after = await snapshot();
  expect(after.open).toBe(false);
  expect(after.listeners).toBeLessThan(before.listeners);
});
