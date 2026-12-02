"""Ordinary agent rounds opt into bounded repetition recovery."""
import json

import pytest


@pytest.mark.asyncio
async def test_ordinary_agent_round_retries_degenerate_stream_once(monkeypatch, tmp_path):
    import src.agent_loop as al
    from tests.test_agent_runtime_context import _patch_fake_skills

    _patch_fake_skills(monkeypatch)
    monkeypatch.setattr("src.tool_index.get_tool_index", lambda: None)
    seen_options = []

    async def provider(_candidates, _messages, **kwargs):
        seen_options.append(kwargs)
        yield 'data: ' + json.dumps({"delta": "ok"}) + '\n\n'
        yield 'data: [DONE]\n\n'

    monkeypatch.setattr(al, "stream_llm_with_fallback", provider)

    async for _ in al.stream_agent_loop(
        "http://127.0.0.1:9/v1",
        "model",
        [{"role": "user", "content": "Answer briefly."}],
        max_rounds=1,
        workspace=str(tmp_path),
    ):
        pass

    assert len(seen_options) == 1
    assert seen_options[0]["retry_degenerate_stream_once"] is True
