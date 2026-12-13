"""Regression coverage for structured-thinking model detection."""

import os

os.environ.setdefault("DATABASE_URL", "sqlite:///:memory:")

import pytest

from src.llm_core import (
    _apply_local_qwen_thinking_mode,
    _normalize_thinking_mode,
    _supports_thinking,
)


@pytest.mark.parametrize(
    "model",
    [
        "deepseek-v4",
        "deepseek-v4-flash",
        "DeepSeek-V4-Flash",
        "deepseek/deepseek-v4-flash",
    ],
)
def test_deepseek_v4_models_support_thinking(model):
    assert _supports_thinking(model) is True


@pytest.mark.parametrize("model", ["deepseek-v3", "deepseek-chat"])
def test_other_deepseek_models_are_not_promoted_to_thinking(model):
    assert _supports_thinking(model) is False


def test_medium_thinking_mode_is_recognized():
    assert _normalize_thinking_mode("medium") == "medium"
    assert _normalize_thinking_mode("Medium") == "medium"
    assert _normalize_thinking_mode("maybe") == ""


def _payload(model, mode):
    payload = {}
    _apply_local_qwen_thinking_mode(payload, "http://localhost:8050/v1", model, mode)
    return payload.get("chat_template_kwargs", {})


def test_qwen4_medium_maps_to_low_reasoning_effort():
    """Qwen4's template has no "medium": off < low < high (default) < xhigh.
    Medium therefore travels as enable_thinking + reasoning_effort=low."""
    assert _payload("qwen4-35b-a3b-iq2m", "medium") == {
        "enable_thinking": True, "reasoning_effort": "low"}


def test_qwen4_on_and_off_keep_the_default_ladder():
    assert _payload("qwen4-35b-a3b-iq2m", "on") == {"enable_thinking": True}
    assert _payload("qwen4-35b-a3b-iq2m", "off") == {"enable_thinking": False}


def test_qwen3_medium_sends_no_reasoning_effort():
    """Older Qwen templates only know on/off; do not send them an unknown key."""
    assert _payload("qwen3.8-27b-uncensored-q3km", "medium") == {"enable_thinking": True}
