"""Agent server: input checks, failure messages and the identity boundary."""

import anthropic
import httpx
import pytest
from fastapi.testclient import TestClient

import server


@pytest.fixture
def client(monkeypatch):
    server.sessions.clear()
    server.locks.clear()
    monkeypatch.setattr(server.agent, "ask", lambda client, lms, messages, **kw: "fine")
    return TestClient(server.app)


@pytest.mark.parametrize("length, status", [(4000, 200), (4001, 400)])
def test_T19_message_length_boundary(client, length, status):
    """T19 · server design limit of 4,000 characters per message (server.py, POST /api/chat).
    Boundary values 4,000 (accepted) and 4,001 (rejected)."""
    r = client.post("/api/chat", json={"message": "a" * length})

    assert r.status_code == status


def test_T20_empty_message_is_rejected(client):
    """T20 · FR-01 (a question must be submitted): an empty or blank message is refused with 400."""
    r = client.post("/api/chat", json={"message": "   "})

    assert r.status_code == 400


def test_T21_claude_outage_gives_a_clear_error_and_no_history(client, monkeypatch):
    """T21 · FR-07 and QAS-03: when the model service fails, the student gets an error message and the failed
    turn is not kept in the conversation."""
    def boom(*a, **kw):
        raise anthropic.APIConnectionError(request=httpx.Request("POST", "https://api.anthropic.com"))

    monkeypatch.setattr(server.agent, "ask", boom)

    r = client.post("/api/chat", json={"message": "hello"})

    assert r.status_code == 502
    assert "problem reaching Claude" in r.json()["detail"]
    assert all(len(m) == 0 for m in server.sessions.values())


def test_T22_session_history_is_kept_between_turns(client):
    """T22 · UC-01 steps 3-6 (follow-up questions in one conversation): the same session id keeps the history."""
    first = client.post("/api/chat", json={"message": "hi"}).json()
    client.post("/api/chat", json={"session_id": first["session_id"], "message": "again"})

    assert [m["content"] for m in server.sessions[first["session_id"]]] == ["hi", "again"]


@pytest.mark.xfail(strict=True, reason="Defect D3: no sign-in on the chat API (CH-10)")
def test_T23_chat_api_does_not_check_who_is_calling(client):
    """T23 · QR-03 / QAS-02: an unauthenticated caller must be denied. Known gap (CH-10): the prototype has no
    sign-in, so this test documents the defect and is expected to fail until LTI 1.3 is built."""
    r = client.post("/api/chat", json={"message": "What is my grade?"})  # no credentials at all

    assert r.status_code in (401, 403)
