"""Tests for CEAPIReader.get_api_hidden_game_ids.

Regression: achoo 3.2.0 renamed the /v1/games/full filter from `ishidden`
to `isHidden`. The API ignores unknown params and falls back to returning
*finished* games, so the bot treated every finished game as hidden and
froze all user progress (no userlog messages, rolls never resolving).
"""

import asyncio
from unittest.mock import AsyncMock, patch

from Modules import CEAPIReader

FINISHED = [
    {"id": "finished-1", "isFinished": True},
    {"id": "finished-2", "isFinished": True},
]
HIDDEN = [
    {"id": "hidden-1", "isFinished": False},
    {"id": "hidden-2", "isFinished": False},
]


class _FakeResponse:
    def __init__(self, payload):
        self._payload = payload

    async def json(self):
        return self._payload

    async def __aenter__(self):
        return self

    async def __aexit__(self, *exc):
        return False


class _FakeSession:
    """Mimics the achoo >= 3.2.0 /v1/games/full filtering semantics."""

    def __init__(self, finished=FINISHED, hidden=HIDDEN):
        self.finished = finished
        self.hidden = hidden
        self.calls: list[dict] = []

    def get(self, url, params=None):
        params = params or {}
        self.calls.append(params)
        pool = self.hidden if params.get("isHidden") == "true" else self.finished
        offset = int(params.get("offset", 0))
        limit = int(params.get("limit", 50))
        return _FakeResponse(pool[offset : offset + limit])


def _run(session):
    with patch.object(
        CEAPIReader.http_session, "get_session", new=AsyncMock(return_value=session)
    ):
        return asyncio.run(CEAPIReader.get_api_hidden_game_ids())


def test_returns_only_hidden_games_with_current_api_param():
    session = _FakeSession()
    assert _run(session) == ["hidden-1", "hidden-2"]
    assert all(call.get("isHidden") == "true" for call in session.calls)


def test_ignores_finished_games_if_api_stops_filtering():
    # If the API ever ignores the filter again, finished games must not
    # leak into the hidden set.
    mixed = FINISHED + HIDDEN
    session = _FakeSession(finished=mixed, hidden=mixed)
    assert _run(session) == ["hidden-1", "hidden-2"]
