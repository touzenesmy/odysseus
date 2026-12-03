"""Static wiring for the N3b Settings privileged-init gate (settings.js).

String-level checks against static/js/settings.js — no browser, no DOM: the
gate only needs to prove the coordinator calls the right initializers in the
right places.
"""

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SETTINGS_JS = ROOT / "static" / "js" / "settings.js"
ACCESS_JS = ROOT / "static" / "js" / "settings" / "access.js"

PRIVILEGED = [
    "initDefaultChat",
    "initTeacherModel",
    "initUtilityModel",
    "initImageSettings",
    "initVisionSettings",
    "initTtsSettings",
    "initSttSettings",
    "initResearchSettings",
    "initIntegrations",
    "initEmailSettings",
    "initReminderSettings",
    "initUnifiedIntegrations",
]

BASE = [
    "initSearchSettings",
    "initResearchSearchSettings",
    "initAgentSettings",
    "initAppearance",
    "initShortcuts",
    "initAccount",
    "initEmailAccountsSettings",
    "initDocumentWritingStyle",
]


def _source() -> str:
    return SETTINGS_JS.read_text(encoding="utf8")


def _function_body(source: str, name: str) -> str:
    """Return the brace-matched body of `function name(...)`."""
    match = re.search(rf"function {re.escape(name)}\s*\(", source)
    assert match, f"{name}() not found in settings.js"
    start = source.index("{", match.end())
    depth = 0
    for i in range(start, len(source)):
        if source[i] == "{":
            depth += 1
        elif source[i] == "}":
            depth -= 1
            if depth == 0:
                return source[start + 1 : i]
    raise AssertionError(f"unbalanced braces in {name}()")


def _call_count(body: str, name: str) -> int:
    """Count direct `name(` invocations in a function body."""
    return len(re.findall(rf"(?<![.\w]){name}\s*\(", body))


def test_initAll_does_not_directly_invoke_privileged_initializers():
    body = _function_body(_source(), "initAll")
    for name in PRIVILEGED:
        assert _call_count(body, name) == 0, (
            f"initAll() must not call {name}() directly; the deferred "
            "privileged coordinator owns that call"
        )
    assert _call_count(body, "_initPrivilegedSettings") == 1, (
        "initAll() defers the privileged initializers to exactly one "
        "_initPrivilegedSettings() call after the base initialization"
    )


def test_privileged_coordinator_contains_each_initializer_exactly_once():
    body = _function_body(_source(), "_initPrivilegedSettings")
    for name in PRIVILEGED:
        assert _call_count(body, name) == 1, (
            f"the privileged coordinator must invoke {name}() exactly once"
        )
    assert "await _access.restricted()" in body, (
        "the coordinator must wait for the access resolver before any "
        "privileged initializer runs"
    )
    assert re.search(r"_privilegedInitPromise\s*=", body), (
        "concurrent coordinator calls must share one in-flight promise"
    )
    assert re.search(r"_privilegedInitialized\s*=", body), (
        "the coordinator must mark initialization complete after success"
    )


def test_base_initializers_stay_outside_the_coordinator():
    source = _source()
    init_all = _function_body(source, "initAll")
    coordinator = _function_body(source, "_initPrivilegedSettings")

    for name in BASE:
        assert _call_count(init_all, name) >= 1, (
            f"initAll() must still call {name}() directly"
        )
        assert _call_count(coordinator, name) == 0, (
            f"{name}() is a base initializer and must not run through the "
            "privileged coordinator"
        )

    # The base initializer order in initAll() is preserved.
    positions = [init_all.index(f"{name}(") for name in BASE]
    assert positions == sorted(positions), "base initializer order changed"


def test_refresh_ai_model_endpoints_guards_on_restricted_access():
    body = _function_body(_source(), "refreshAiModelEndpoints")
    guard = re.search(r"if\s*\(\s*await\s+_access\.restricted\(\)\s*\)\s*return", body)
    assert guard, "refreshAiModelEndpoints() must check _access.restricted() first"
    guard_pos = guard.start()
    assert guard_pos < body.index("_fetchModelEndpoints()"), (
        "the guard must run before _fetchModelEndpoints()"
    )
    assert guard_pos < body.index("_fetchForegroundFallbackEndpoints()"), (
        "the guard must run before _fetchForegroundFallbackEndpoints()"
    )


def test_settings_js_uses_the_access_resolver_for_shell_and_search():
    source = _source()

    assert (
        "import { createSettingsAccess } from './settings/access.js';" in source
    ), "settings.js must import createSettingsAccess from ./settings/access.js"

    access_js = ACCESS_JS.read_text(encoding="utf8")
    assert "export function createSettingsAccess" in access_js
    assert "if (!request)" in access_js, "concurrent resolve() calls share one request"
    assert "onResolved(answer)" in access_js, "onResolved fires once on the first answer"

    access_pos = source.index("const _access = createSettingsAccess(")
    shell_pos = source.index("const _shell = createSettingsShell(")
    assert access_pos < shell_pos, "_access is created before _shell"

    # The onResolved callback does exactly one thing: sync the already-built
    # modal's admin-only visibility.
    on_resolved = source[access_pos : access_pos + 400]
    assert "_shell.syncAdminVisibility()" in on_resolved
    assert "initAll" not in on_resolved and "initPrivileged" not in on_resolved

    assert source.count("isAdmin: () => _access.canManage()") == 2, (
        "both createSettingsShell() and bindSettingsSearch() must gate on "
        "_access.canManage()"
    )
    assert "accountsEnabled" not in source[source.index("const _shell") : source.index("})")], (
        "the shell has no accountsEnabled option; do not invent one"
    )
