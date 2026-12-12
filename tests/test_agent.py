"""Agent core: tool execution, the read-only boundary and the Claude loop.

Claude is replaced by FakeClaude (conftest), so these tests check our loop, not the model.
"""

import json

import agent
from conftest import FakeClaude, text_block, tool_block
from lms import MockLMS


def test_T12_every_tool_is_read_only():
    """T12 · 1.2 scope ("the agent only reads") and ADR-05: no tool can submit, edit or delete anything."""
    write_words = ("submit", "post", "send", "update", "delete", "create", "edit", "grade")

    names = [t["name"] for t in agent.TOOLS]

    assert len(names) == 7
    assert not [n for n in names if any(w in n for w in write_words)]


def test_T13_unknown_tool_is_refused():
    """T13 · QR-03 and ADR-05: a tool name outside the declared set never reaches the LMS."""
    class Spy(MockLMS):
        def delete_everything(self):
            raise AssertionError("must not be called")

    text, is_error = agent.run_tool(Spy(), "delete_everything", {})

    assert is_error and text == "Unknown tool delete_everything"


def test_T14_tool_needing_approval_is_blocked_when_declined(monkeypatch):
    """T14 · 1.2 scope (no change without the student's consent): a write tool runs only after approval."""
    monkeypatch.setattr(agent, "NEEDS_APPROVAL", {"list_my_courses"})

    text, is_error = agent.run_tool(MockLMS(), "list_my_courses", {}, approve=lambda n, a: False)

    assert is_error and "declined" in text


def test_T15_lms_failure_is_reported_to_the_model_as_an_error():
    """T15 · FR-07: a retrieval failure is passed on as an error result, never as data."""
    text, is_error = agent.run_tool(MockLMS(), "list_modules", {"course_id": 999})

    assert is_error and text.startswith("Error:") and "999" in text


def test_T16_question_reaches_the_model_untruncated():
    """T16 · FR-01: "the full text of each [question] is received ... without truncation" (P1 acceptance test)."""
    question = "Explain loops. " * 300  # about 4,500 characters
    claude = FakeClaude([([text_block("ok")], "end_turn")])

    agent.ask(claude, MockLMS(), [{"role": "user", "content": question}])

    assert claude.requests[0]["messages"][0]["content"] == question


def test_T17_tool_loop_runs_tools_then_answers():
    """T17 · UC-02 steps 1-2 via ADR-03 (fetch on demand): the tool Claude asks for runs, its result goes back,
    and the final answer is returned."""
    claude = FakeClaude([
        ([tool_block("list_my_assignments", {"course_id": 101})], "tool_use"),
        ([text_block("Reading Reflection 1 is missing.")], "end_turn"),
    ])
    messages = [{"role": "user", "content": "Am I missing anything?"}]

    reply = agent.ask(claude, MockLMS(), messages)

    tool_result = claude.requests[1]["messages"][-1]["content"][0]
    returned = json.loads(tool_result["content"])
    assert reply == "Reading Reflection 1 is missing."
    assert tool_result["is_error"] is False
    assert [a["name"] for a in returned if a["missing"]] == ["Reading Reflection 1"]


def test_T18_refusal_ends_the_turn_with_a_message():
    """T18 · FR-07 (the student is told when a request cannot be completed): a model refusal gives a visible message."""
    claude = FakeClaude([([], "refusal")])

    reply = agent.ask(claude, MockLMS(), [{"role": "user", "content": "x"}])

    assert "can't help" in reply
