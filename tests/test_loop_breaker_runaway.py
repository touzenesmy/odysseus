"""Regression test for the agent loop-breaker's runaway backstop.

A legitimate batch of DISTINCT tool calls (e.g. creating 18 calendar events at
once) must not be flagged as a runaway loop. Only the SAME exact call repeated
an absurd number of times is a real runaway. Previously the backstop counted
per-tool-type totals, so any batch of >=15 distinct calls to one tool was
aborted and the calls were silently discarded.
"""
import sys
import collections
import json
from unittest.mock import MagicMock

# Mock heavy deps so importing src.agent_loop doesn't load the full app stack.
_MOCKED = [
    'sqlalchemy', 'sqlalchemy.orm', 'sqlalchemy.ext', 'sqlalchemy.ext.declarative',
    'sqlalchemy.ext.hybrid', 'sqlalchemy.sql', 'sqlalchemy.sql.expression',
    'src.database', 'src.agent_tools', 'core.models', 'core.database',
]
for _m in _MOCKED:
    sys.modules.setdefault(_m, MagicMock())

from src.agent_loop import (
    _detect_runaway_call,
    _successful_mutation_result_batch,
    _tool_result_signature,
)
from src.tool_types import ToolBlock


def _freq(sigs):
    c = collections.Counter()
    for s in sigs:
        c[s] += 1
    return c


def test_distinct_batch_is_not_runaway():
    # 18 distinct manage_calendar create_event calls (the "add 18 birthdays" case)
    sigs = [f'manage_calendar:{{"action":"create_event","summary":"Birthday {n}"}}'
            for n in range(18)]
    assert _detect_runaway_call(_freq(sigs)) is None


def test_many_distinct_same_tool_is_not_runaway():
    sigs = [f'bash:echo {i}' for i in range(30)]
    assert _detect_runaway_call(_freq(sigs)) is None


def test_identical_call_repeated_is_runaway():
    sigs = ['manage_calendar:{"action":"list_events"}'] * 15
    assert _detect_runaway_call(_freq(sigs)) == 'manage_calendar'


def test_below_threshold_is_not_runaway():
    sigs = ['bash:ls'] * 14
    assert _detect_runaway_call(_freq(sigs)) is None


def test_threshold_is_configurable():
    sigs = ['web_search:python'] * 5
    assert _detect_runaway_call(_freq(sigs), threshold=5) == 'web_search'
    assert _detect_runaway_call(_freq(sigs), threshold=6) is None


def test_empty_is_not_runaway():
    assert _detect_runaway_call(collections.Counter()) is None


def test_tool_result_signature_ignores_different_commands():
    first = _tool_result_signature([
        {"tool_name": "host_shell", "content": '{"command":"pwd"}', "result": {"output": "/work", "exit_code": 0}},
    ])
    second = _tool_result_signature([
        {"tool_name": "host_shell", "content": '{"command":"printf /work"}', "result": {"output": "/work", "exit_code": 0}},
    ])
    assert first == second


def test_tool_result_signature_changes_when_evidence_changes():
    first = _tool_result_signature([
        {"tool_name": "host_shell", "result": {"output": "one", "exit_code": 0}},
    ])
    second = _tool_result_signature([
        {"tool_name": "host_shell", "result": {"output": "two", "exit_code": 0}},
    ])
    assert first != second


def test_tool_result_signature_ignores_batch_shape():
    one = _tool_result_signature([
        {"tool_name": "host_shell", "result": {"output": "/home/pewds", "exit_code": 0}},
    ])
    two = _tool_result_signature([
        {"tool_name": "host_shell", "result": {"output": "/home/pewds", "exit_code": 0}},
        {"tool_name": "host_shell", "result": {"output": "/home/pewds", "exit_code": 0}},
    ])
    assert one == two


def test_successful_mutation_result_batch_detects_distinct_successful_edits():
    blocks = [
        ToolBlock("edit_file", json.dumps({
            "path": "/workspace/specs/ROADMAP.md",
            "old_string": f"old {number}",
            "new_string": f"new {number}",
        }))
        for number in range(3)
    ]
    records = [{
        "tool_name": "edit_file",
        "result": {"output": "Edited /workspace/specs/ROADMAP.md (1 replacement)", "exit_code": 0},
    }] * 3

    assert _successful_mutation_result_batch(blocks, records, None)


def test_successful_mutation_result_batch_ignores_read_only_results():
    blocks = [ToolBlock("read_file", "/workspace/specs/ROADMAP.md")]
    records = [{
        "tool_name": "read_file",
        "result": {"output": "unchanged evidence", "exit_code": 0},
    }]

    assert not _successful_mutation_result_batch(blocks, records, None)


def test_successful_mutation_result_batch_ignores_failed_edits():
    blocks = [ToolBlock("edit_file", json.dumps({
        "path": "/workspace/specs/ROADMAP.md",
        "old_string": "old",
        "new_string": "new",
    }))]
    records = [{
        "tool_name": "edit_file",
        "result": {"output": "No replacement made", "exit_code": 1},
    }]

    assert not _successful_mutation_result_batch(blocks, records, None)


def test_successful_mutation_result_batch_detects_contract_mutation():
    blocks = [ToolBlock("manage_calendar", json.dumps({
        "action": "create_event",
        "summary": "Birthday",
    }))]
    records = [{
        "tool_name": "manage_calendar",
        "result": {"output": "Event created", "exit_code": 0},
    }]

    assert _successful_mutation_result_batch(blocks, records, None)
