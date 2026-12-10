"""Shared test setup.

Tests never call Moodle or the Claude API: Moodle web-service replies are stubbed
in `fake_moodle`, and Claude is replaced by `FakeClaude`, which returns scripted
responses. That keeps the suite free, fast and runnable from a clean clone with
no credentials.
"""

import os
import sys
from pathlib import Path
from types import SimpleNamespace

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

# Force the offline mock LMS and a dummy key before any project module loads .env.
os.environ["MOODLE_TOKEN"] = ""
os.environ["ANTHROPIC_API_KEY"] = "test-key-not-real"


class FakeResponse:
    def __init__(self, data):
        self.data = data

    def raise_for_status(self):
        pass

    def json(self):
        return self.data


@pytest.fixture
def fake_moodle(monkeypatch):
    """Route MoodleLMS's HTTP calls to a dict of {wsfunction: reply or callable}."""
    import lms

    replies = {}
    calls = []

    def post(url, data, timeout):
        calls.append(data)
        reply = replies.get(data["wsfunction"])
        if reply is None:
            return FakeResponse({"exception": "webservice_access_exception",
                                 "message": "Access control exception"})
        return FakeResponse(reply(data) if callable(reply) else reply)

    monkeypatch.setattr(lms.requests, "post", post)
    return SimpleNamespace(replies=replies, calls=calls, client=lms.MoodleLMS("http://moodle.test", "t0ken"))


def text_block(text):
    return SimpleNamespace(type="text", text=text)


def tool_block(name, args, id_="tu_1"):
    return SimpleNamespace(type="tool_use", name=name, input=args, id=id_)


class FakeClaude:
    """Stands in for anthropic.Anthropic(): returns the scripted responses in order."""

    def __init__(self, responses):
        self.responses = list(responses)
        self.requests = []
        self.beta = SimpleNamespace(messages=SimpleNamespace(create=self._create))

    def _create(self, **kwargs):
        # Copy the message list: the agent appends to it after this call returns.
        self.requests.append({**kwargs, "messages": list(kwargs["messages"])})
        content, stop = self.responses.pop(0)
        return SimpleNamespace(content=content, stop_reason=stop)
