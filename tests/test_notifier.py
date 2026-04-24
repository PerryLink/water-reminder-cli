"""通知模块测试。"""

from water_reminder_cli.notifier import Notifier
from water_reminder_cli.utils import ACTION_CONFIRMED, ACTION_IGNORED, ACTION_SNOOZED


def test_generate_water_art_contains_water_keyword(monkeypatch):
    monkeypatch.setattr(
        "water_reminder_cli.notifier.pyfiglet.figlet_format",
        lambda *args, **kwargs: "WATER",
    )
    notifier = Notifier()
    assert "WATER" in notifier._cached_water_art


def test_prompt_user_action_confirmed(monkeypatch):
    notifier = Notifier()
    monkeypatch.setattr("builtins.input", lambda _: "c")
    assert notifier.prompt_user_action() == ACTION_CONFIRMED


def test_prompt_user_action_snoozed(monkeypatch):
    notifier = Notifier()
    monkeypatch.setattr("builtins.input", lambda _: "s")
    assert notifier.prompt_user_action() == ACTION_SNOOZED


def test_prompt_user_action_ignored(monkeypatch):
    notifier = Notifier()
    monkeypatch.setattr("builtins.input", lambda _: "")
    assert notifier.prompt_user_action() == ACTION_IGNORED
