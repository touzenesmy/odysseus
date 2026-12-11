"""Backlog #17 — a fenced command block the model writes *for the user to run*
must not be swallowed from the final visible bubble on local-model agent turns.

Root cause (see specs/ROADMAP.md backlog item 17): on the local/Qwen display
path the round text was passed through ``_visible_response_text``, which
called ``strip_tool_blocks`` with the default ``skip_fenced=False`` — an
unconditional second strip that can never mirror the request's fence policy.

The display gate (now at both call sites in ``stream_agent_loop``) keeps a
fence exactly when it did NOT dispatch as a tool call this round:

    skip_fenced = guide_only
                  or (not _is_api_model and not tool_blocks)
                  or (_is_api_model and not used_native)

i.e. an illustrative fence (one the parser would have executed, or one an
API/native model writes for the user to copy) stays visible, while a fence
that actually dispatched is stripped (the #3222 invariant: "a fence that
doesn't execute is never stripped, and one that does is").

Unit tests pin the display helper; the end-to-end tests below drive the real
``stream_agent_loop`` with a mocked LLM stream and assert on the user-visible
deltas plus the exact ``skip_fenced`` argument each display call site passes.
"""
import asyncio
import json

import src.agent_loop as al
from src.tool_capabilities import ToolGateDecision
from src.tool_parsing import parse_tool_blocks, strip_tool_blocks


# A final round that PROMISES a command the user will paste, but the fence
# never dispatched as a tool call (the round simply ended the turn). This is
# the exact shape from the #17 repro row.
_CMD_ROUND = (
    "Sure, here's the one paste-block for you:\n\n"
    "```bash\n"
    "sudo cp /etc/sudoers /etc/sudoers.bak\n"
    "sudo tee /etc/sudoers.d/samy <<'EOF'\n"
    "samy ALL=(ALL) NOPASSWD: /usr/bin/apt\n"
    "EOF\n"
    "sudo visudo -c\n"
    "```\n\n"
    "Run that and you're done."
)


def _collect(gen):
    async def _run():
        return [c async for c in gen]
    return asyncio.run(_run())


def _visible_text(chunks):
    """The user-visible bubble text: delta/final_response JSON events plus
    raw text chunks (the local textual path streams plain text lines)."""
    parts = []
    for c in chunks:
        if c.startswith("data: [DONE]"):
            continue
        if c.startswith("data: "):
            try:
                e = json.loads(c[6:])
            except Exception:
                continue
            if e.get("delta"):
                parts.append(e["delta"])
            elif e.get("type") == "final_response" and e.get("content"):
                parts.append(e["content"])
        else:
            # raw text chunk (local textual stream passthrough)
            if c.strip():
                parts.append(c)
    return "\n".join(parts)


def _patch_common(monkeypatch, exec_calls, strip_calls):
    """Shared harness: mock RAG/MCP/settings/owner gates/execution, record
    every strip_tool_blocks call (text, skip_fenced, result) so the tests can
    assert the display call sites pass the policy-correct flag."""
    monkeypatch.setattr(al, "get_setting", lambda key, default=None: default, raising=False)
    monkeypatch.setattr(al, "get_mcp_manager", lambda: None, raising=False)
    monkeypatch.setattr(al, "estimate_tokens", lambda *a, **k: 10, raising=False)
    monkeypatch.setattr(al, "blocked_tools_for_owner", lambda owner: set(), raising=False)
    monkeypatch.setattr(
        al.ToolRunSecurityContext, "decision_for",
        lambda self, *a, **k: ToolGateDecision(True), raising=False,
    )

    async def _fake_exec(block, *a, **k):
        exec_calls.append(block)
        return ("bash", {"output": "ok", "exit_code": 0})
    monkeypatch.setattr(al, "execute_tool_block", _fake_exec, raising=False)

    _real_strip = al.strip_tool_blocks

    def _record_strip(text, skip_fenced=False, additional_tool_names=None):
        result = _real_strip(text, skip_fenced=skip_fenced,
                             additional_tool_names=additional_tool_names)
        strip_calls.append((str(text), bool(skip_fenced), str(result)))
        return result
    monkeypatch.setattr(al, "strip_tool_blocks", _record_strip, raising=False)


def _run_local(monkeypatch, exec_calls, strip_calls, deltas, **loop_kwargs):
    async def _fake_stream(_candidates, messages, **kwargs):
        for d in deltas:
            yield f'data: {json.dumps({"delta": d})}\n\n'
        yield "data: [DONE]\n\n"
    monkeypatch.setattr(al, "stream_llm_with_fallback", _fake_stream, raising=False)

    gen = al.stream_agent_loop(
        "http://192.168.1.50:8000/v1",
        loop_kwargs.pop("model", "llama-2-7b-chat"),
        [{"role": "user", "content": "Show me the exact paste-block, don't run it."}],
        max_rounds=2,
        relevant_tools=loop_kwargs.pop("relevant_tools", {"bash"}),
        owner="admin",
        **loop_kwargs,
    )
    return _collect(gen)


# ---------------------------------------------------------------------------
# Unit tests: the display helper keeps its think/orphan-closer job and
# preserves fenced command blocks when the call site says so.
# ---------------------------------------------------------------------------
def test_display_helper_preserves_fenced_command_when_told():
    visible = al._visible_response_text(_CMD_ROUND, skip_fenced=True)
    assert "```bash" in visible, (
        f"user-facing command fence was swallowed from the visible text: {visible!r}"
    )
    assert "sudo visudo -c" in visible
    assert "Run that and you're done." in visible


def test_display_helper_still_strips_think_and_orphan_closer():
    raw = (
        "The user asks a geography question. I should answer directly.\n"
        "</think>\n\n"
        "Sweden is in Northern Europe.\n\n"
        "```bash\n"
        "echo hi\n"
        "```"
    )
    visible = al._visible_response_text(raw, skip_fenced=True)
    assert "Sweden is in Northern Europe." in visible
    assert "The user asks" not in visible
    assert "```bash" in visible


def test_fence_classification_is_shared_by_parse_and_strip():
    """The fence is classified as an executable candidate by the parser (which
    is why a local model can dispatch it) — and the same classifier drives the
    display strip, so execute and display can never disagree."""
    assert [b.tool_type for b in parse_tool_blocks(_CMD_ROUND, skip_fenced=False)] == ["bash"]
    assert "```bash" in strip_tool_blocks(_CMD_ROUND, skip_fenced=True)
    assert "```bash" not in strip_tool_blocks(_CMD_ROUND, skip_fenced=False)


# ---------------------------------------------------------------------------
# E2E 1 — local (non-API, textual) model, final round with a ```bash fence that
# never dispatched (the model ends the turn; no tool call resolved for it).
# The fence must survive in the persisted/cleaned round text: the display strip
# call for that round must be made with skip_fenced=True and keep the fence.
# ---------------------------------------------------------------------------
def test_local_model_undispatched_fence_survives_display(monkeypatch):
    exec_calls, strip_calls = [], []
    _patch_common(monkeypatch, exec_calls, strip_calls)
    # The fence is present in the round text but the resolver never turned it
    # into a dispatched tool block (the round ended the turn with prose).
    monkeypatch.setattr(
        al, "_resolve_tool_blocks",
        lambda *a, **k: ([], False, []),
        raising=False,
    )
    events = _run_local(monkeypatch, exec_calls, strip_calls, [_CMD_ROUND])

    assert exec_calls == [], f"fence should not have dispatched: {exec_calls}"
    visible = _visible_text(events)
    assert "```bash" in visible, f"fence missing from user-visible text: {visible!r}"

    # The per-round display strip is the call whose result becomes the
    # persisted/cleaned round text. It must pass skip_fenced=True so the
    # unexecuted fence survives; boolean visibility guards may legitimately
    # call the same text with the default flag.
    display_strips = [
        (sf, res) for text, sf, res in strip_calls if text == _CMD_ROUND
    ]
    assert display_strips, "no display strip call was recorded for the round text"
    assert any(
        sf and "```bash" in res for sf, res in display_strips
    ), (
        "no strip call on the round text preserved the fence — the per-round "
        "display strip must pass skip_fenced=True for a non-dispatched fence "
        "(the #17 regression: an unconditional second strip swallows the "
        "user's command block)"
    )


# ---------------------------------------------------------------------------
# E2E 2 — the exact #17 double-strip surface: an Odysseus Qwen tool-router
# model (API/native transport) whose final round contains an illustrative
# ```bash fence with no native tool call. The fence streams live, then the
# Qwen buffered path re-derives the visible text via the second strip — that
# second strip must mirror the first (skip_fenced=True), or the block streams
# once and disappears on reload.
# ---------------------------------------------------------------------------
def test_qwen_tool_router_illustrative_fence_survives_display(monkeypatch):
    exec_calls, strip_calls = [], []
    _patch_common(monkeypatch, exec_calls, strip_calls)
    # Force the buffered-replay surface (the Qwen path holds back live deltas
    # while the prefix is ambiguous); the replayed delta is exactly the text
    # that gets persisted and re-rendered on reload.
    monkeypatch.setattr(
        al, "_incremental_qwen_visible_text", lambda text: "", raising=False
    )
    events = _run_local(
        monkeypatch, exec_calls, strip_calls, [_CMD_ROUND],
        model="odysseus-qwen3.5-9b",
    )

    assert exec_calls == [], f"illustrative fence should not have dispatched: {exec_calls}"
    visible = _visible_text(events)
    assert "```bash" in visible, (
        f"Qwen display path swallowed the fence: {visible!r}"
    )

    display_strips = [
        (sf, res) for text, sf, res in strip_calls if text == _CMD_ROUND
    ]
    assert display_strips, "no display strip call was recorded for the round text"
    assert any(
        sf and "```bash" in res for sf, res in display_strips
    ), (
        "no strip call on the round text preserved the fence — the Qwen display "
        "re-strip must mirror the request gate (skip_fenced=True for an "
        "unexecuted illustrative fence), otherwise the block streams once and "
        "disappears on reload"
    )
