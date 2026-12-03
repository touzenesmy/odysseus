"""C8 regression coverage: 18 advanced color controls (Markdown + AI model name).

Upstream ``22f937c5`` adds 18 theme controls: 17 Markdown-rendering colors and
one AI model-name color. These tests pin, inside the same C8 commit:

* the 18 ``key -> CSS variable`` mappings in ``theme.js`` ``ADV_KEYS``,
* the fact that every ``--md-*`` variable is actually consumed in the chat CSS
  cascade with a real fallback (so a dropped mapping cannot go red silently),
* the AI model-name variable being consumed by the renderer and exposed as a
  picker in the settings panel,
* the 18 picker rows rendered in ``index.html`` (id + per-picker reset button),
* the ``theme.js`` application/override/reset/persistence source contract,
* a browser behavioral check of the real ``applyColors``/``save``/``getSaved``
  path: default fallback removes the model-name variable, an override sets it,
  and a saved theme round-trips its advanced override through localStorage.

The tests are additive and never alter upstream production behavior.
"""
import json
import os
import re
import subprocess
import textwrap
from pathlib import Path

import pytest
from tests.helpers.stylesheets import app_css

ROOT = Path(__file__).resolve().parents[1]
THEME_JS = (ROOT / "static/js/theme.js").read_text(encoding="utf-8")
INDEX_HTML = (ROOT / "static/index.html").read_text(encoding="utf-8")
CHAT_RENDERER = (ROOT / "static/js/chatRenderer.js").read_text(encoding="utf-8")

# The 18 advanced controls and their CSS variables, exactly as upstream.
EXPECTED_CONTROLS = {
    "modelNameColor": "--model-name-color",
    "markdownHeading1": "--md-heading-1",
    "markdownHeading2": "--md-heading-2",
    "markdownHeading3": "--md-heading-3",
    "markdownHeading4": "--md-heading-4",
    "markdownHeading5": "--md-heading-5",
    "markdownHeading6": "--md-heading-6",
    "markdownBold": "--md-bold",
    "markdownItalic": "--md-italic",
    "markdownBoldItalic": "--md-bold-italic",
    "markdownStrikethrough": "--md-strikethrough",
    "markdownInlineCode": "--md-inline-code",
    "markdownQuoteText": "--md-quote-text",
    "markdownQuoteBorder": "--md-quote-border",
    "markdownRule": "--md-rule",
    "markdownListMarker": "--md-list-marker",
    "markdownLink": "--md-link",
    "markdownLinkUnderline": "--md-link-underline",
    "markdownTableHeader": "--md-table-header",
}
MD_VARS = [v for k, v in EXPECTED_CONTROLS.items() if k != "modelNameColor"]


def _adv_keys_map(text: str) -> dict:
    """Extract the ``{ key, css }`` pairs of the ``ADV_KEYS`` array."""
    return {m.group(1): m.group(2) for m in re.finditer(r"key:\s*'([^']+)',\s*css:\s*'([^']+)'", text)}


def test_all_c8_advanced_controls_are_mapped() -> None:
    # The C8 patch adds 19 advanced controls: 18 Markdown colors + the AI
    # model-name color (the upstream subject says "18 color controls" but the
    # verbatim patch adds 19 ADV_KEYS entries). ADV_KEYS also holds the
    # pre-existing basic bubble/side-bar controls, so the full map is a
    # superset of these. Pin each C8 control to its exact CSS variable.
    mapping = _adv_keys_map(THEME_JS)
    for key, css in EXPECTED_CONTROLS.items():
        assert mapping.get(key) == css, f"{key} should map to {css}, got {mapping.get(key)}"
    assert len(EXPECTED_CONTROLS) == 19


def test_every_markdown_variable_is_consumed_in_the_cascade() -> None:
    css = app_css()
    for var in MD_VARS:
        # Each rule must reference the variable with a real fallback so an
        # unset token still renders, and the var name must appear verbatim.
        assert f"var({var}," in css, f"{var} not consumed in the chat CSS cascade"


def test_model_name_color_is_consumed_by_renderer_and_panel() -> None:
    # The renderer applies the token to the AI role label, with a fallback.
    assert "var(--model-name-color, " in CHAT_RENDERER
    # The settings panel exposes it as an advanced control in the advMap.
    assert "modelNameColor:'--model-name-color'" in INDEX_HTML
    # The tokens file documents the new Markdown token family.
    assert "--md-heading-1" in (ROOT / "static/css/00-tokens.css").read_text(encoding="utf-8")


def test_index_html_renders_all_18_advanced_picker_rows() -> None:
    for key in EXPECTED_CONTROLS:
        assert f'id="adv-{key}"' in INDEX_HTML, f"missing picker input for {key}"
        assert f'data-reset-adv="{key}"' in INDEX_HTML, f"missing reset button for {key}"


def test_theme_js_applies_overrides_and_handles_model_name_fallback() -> None:
    # Non-model controls: every key gets a computed value (override or default).
    assert re.search(r"for \(const \{ key, css \} of ADV_KEYS\)\s*\{\s*if \(key === 'modelNameColor'\) continue;\s*s\.setProperty\(css, adv\[key\] \|\| defaults\[key\]\);", THEME_JS)
    # Model-name control: set on override, removed on fallback.
    assert "s.setProperty('--model-name-color', adv.modelNameColor);" in THEME_JS
    assert "s.removeProperty('--model-name-color');" in THEME_JS
    # Override/reset state is tracked on the picker's dataset.
    assert "modelNameElement.dataset.hasOverride = adv.modelNameColor ? 'true' : 'false';" in THEME_JS


def test_theme_js_stores_model_name_override_only_when_set() -> None:
    # readAdvanced records the model name only when it was explicitly overridden.
    assert "if (el.dataset.hasOverride === 'true')" in THEME_JS
    assert "adv[key] = el.value;" in THEME_JS


def test_theme_js_save_persists_to_local_storage() -> None:
    assert "const obj = { name, colors };" in THEME_JS
    assert "Storage.setJSON(LS_KEY, obj);" in THEME_JS
    # Advanced overrides ride along in the saved colors payload.
    assert "base.advanced = readAdvanced();" in THEME_JS


_BROWSER_BODY = textwrap.dedent(
    """
    import { chromium } from 'playwright';
    import { execSync } from 'node:child_process';

    let bin = process.env.C8_BROWSER_BIN;
    if (!bin) {
      const out = execSync(
        "find /home/samy/odysseus/data/.cache/ms-playwright /workspace/odysseus/data/.cache/ms-playwright -name chrome-headless-shell -type f 2>/dev/null | head -1",
        { encoding: 'utf8' }
      ).trim();
      if (!out) throw new Error('no playwright headless-shell binary found');
      bin = out;
    }
    const origin = process.env.ODYSSEUS_TEST_STATIC_ORIGIN;
    if (!origin) throw new Error('ODYSSEUS_TEST_STATIC_ORIGIN not set (conftest static server)');

    const browser = await chromium.launch({ headless: true, executablePath: bin });
    const page = await (await browser.newContext()).newPage();
    await page.goto(origin + '/static/', { waitUntil: 'load' });
    const result = await page.evaluate(async (origin) => {
      const mkColor = (id) => {
        const el = document.createElement('input');
        el.id = id; el.type = 'color'; el.value = '#000000';
        document.body.appendChild(el);
        return el;
      };
      ['clr-bg', 'clr-fg', 'clr-panel', 'clr-border', 'clr-red'].forEach(mkColor);
      mkColor('adv-modelNameColor');
      if (!document.querySelector('meta[name="theme-color"]')) {
        const m = document.createElement('meta');
        m.name = 'theme-color';
        document.head.appendChild(m);
      }
      const t = await import(origin + '/static/js/theme.js');
      const cs = () => getComputedStyle(document.documentElement);
      const pal = { bg: '#181818', fg: '#c0c0c0', panel: '#222222', border: '#333333', red: '#e06c75' };

      t.applyColors(pal);
      const mnDefaultRemoved = cs().getPropertyValue('--model-name-color').trim() === '';
      const mdHeading1Default = cs().getPropertyValue('--md-heading-1').trim();
      const mdLinkDefault = cs().getPropertyValue('--md-link').trim();

      t.applyColors({ ...pal, advanced: { modelNameColor: '#ff0000' } });
      const mnOverride = cs().getPropertyValue('--model-name-color').trim();

      t.save('c8-repro-theme', { ...pal, advanced: { modelNameColor: '#123456', markdownHeading1: '#223344' } }, {});
      const raw = window.localStorage.getItem('odysseus-theme');
      const stored = raw ? JSON.parse(raw) : null;
      const storedMn = stored && stored.colors && stored.colors.advanced ? stored.colors.advanced.modelNameColor : null;
      const savedApi = t.getSaved();
      const getSavedMn = savedApi && savedApi.colors && savedApi.colors.advanced ? savedApi.colors.advanced.modelNameColor : null;

      return {
        mnDefaultRemoved,
        mdHeading1Default,
        mdLinkDefault,
        mnOverride,
        storedName: stored && stored.name,
        storedMn,
        getSavedMn,
      };
    }, origin);
    await browser.close();
    console.log(JSON.stringify(result));
    """
)

_has_browser = False
try:
    import subprocess as _sp
    _has_browser = (
        _sp.run(["node", "-e", "require.resolve('playwright')"], cwd=str(ROOT), capture_output=True).returncode == 0
    )
except Exception:
    _has_browser = False


def _is_hex6(value: str) -> bool:
    return bool(value) and bool(re.fullmatch(r"#[0-9a-fA-F]{6}", value))


@pytest.mark.skipif(not _has_browser, reason="node with the playwright package is required (npm ci)")
def test_apply_colors_override_fallback_and_persistence() -> None:
    origin = os.environ.get("ODYSSEUS_TEST_STATIC_ORIGIN")
    if not origin:
        pytest.skip("conftest static server not available")
    result = subprocess.run(
        ["node", "--input-type=module", "-e", _BROWSER_BODY],
        cwd=str(ROOT),
        text=True,
        capture_output=True,
        check=True,
    )
    data = json.loads(result.stdout)

    # Default fallback: no override means the token is removed (CSS var() chain
    # falls through to the syntax-highlight color), while Markdown tokens are
    # still set to computed defaults.
    assert data["mnDefaultRemoved"] is True
    assert _is_hex6(data["mdHeading1Default"])
    assert _is_hex6(data["mdLinkDefault"])

    # Override: an explicit model-name color sets the token.
    assert data["mnOverride"].lower() == "#ff0000"

    # Persistence: a saved theme round-trips its advanced override through
    # localStorage and the getSaved() API.
    assert data["storedName"] == "c8-repro-theme"
    assert data["storedMn"].lower() == "#123456"
    assert data["getSavedMn"].lower() == "#123456"
