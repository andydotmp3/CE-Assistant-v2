"""Discord doesn't render `[label](url)` as a link when the label contains an
emoji, so every masked link built from a game/user name must strip them."""

import datetime
from unittest.mock import MagicMock

import pytest

from Classes.CE_User import CEAPIUser
from Classes.OtherClasses import CEIndividualValueInput
from tests.conftest import (
    make_game,
    make_roll,
    make_user,
    make_user_objective,
)
from update_delivery import _format_not_ready_list
from utils.general_utils import link_label


class TestLinkLabel:
    @pytest.mark.parametrize(
        ("name", "expected"),
        [
            ("Glyph☀️", "Glyph"),  # real CE game
            ("Tormentor❌Punisher", "Tormentor Punisher"),  # real CE game
            ("🎮 Game", "Game"),
            ("Family 👨‍👩‍👧 Game", "Family Game"),
            ("Wave 👋🏽", "Wave"),
            ("Flag 🇨🇦 Game", "Flag Game"),
            ("Room 1️⃣", "Room 1"),
            ("__ Glyph☀️ __ updated on the site:", "__ Glyph __ updated on the site:"),
        ],
    )
    def test_strips_emojis(self, name, expected):
        assert link_label(name) == expected

    @pytest.mark.parametrize(
        "name",
        [
            "Hollow Knight",
            "DARK SOULS™ III",
            "Puyo Puyo™Tetris®",
            "Pastel☆Parade",
            "EchoesⅡ",
            "∀kashicverse -Malicious Wake-",
            "東方紅魔郷",
            "Sakura ♡",
            "Game #1 *2*",
        ],
    )
    def test_leaves_non_emoji_names_untouched(self, name):
        assert link_label(name) == name

    def test_emoji_only_name_still_has_a_clickable_label(self):
        assert link_label("🎮🔥") == "View on CEDB"


class TestLinksUseCleanLabels:
    def test_game_name_with_link(self):
        game = make_game(ce_id="g1", game_name="Glyph☀️")
        assert game.name_with_link == "[Glyph](<https://cedb.me/game/g1>)"
        assert game.game_name == "Glyph☀️"

    def test_user_display_name_with_link(self):
        user = make_user(ce_id="u1", display_name="andy 🎮")
        assert user.display_name_with_link == "[andy](<https://cedb.me/user/u1>)"

    def test_roll_display_string(self):
        game = make_game(ce_id="g1", game_name="Tormentor❌Punisher")
        text = make_roll(games=["g1"]).display_str([game])
        assert "[Tormentor Punisher](https://cedb.me/game/g1/)" in text

    def test_most_recent_objectives(self):
        completed_at = datetime.datetime(2026, 1, 1, tzinfo=datetime.UTC)
        objective = make_user_objective(game_ce_id="g1")
        user = MagicMock(spec=CEAPIUser)
        user.most_recent_objectives.return_value = [(objective, completed_at, "Glyph☀️")]
        text = CEAPIUser.most_recent_objectives_str(user)
        assert "[Glyph](https://cedb.me/game/g1)" in text

    def test_individual_value_input(self):
        user = make_user(ce_id="u1", display_name="andy 🎮")
        text = CEIndividualValueInput("u1", 50).to_string([user])
        assert text.startswith("  - [andy](")

    def test_pending_update_list(self):
        text = _format_not_ready_list(
            [{"title": "__ Glyph☀️ __ updated", "url": "https://cedb.me/game/g1"}]
        )
        assert text == "\n- [__ Glyph __ updated](<https://cedb.me/game/g1>)"
