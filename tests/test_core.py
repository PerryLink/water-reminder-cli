"""核心引擎基础测试。"""

from datetime import datetime, timedelta

from water_reminder_cli.core import ReminderEngine
from water_reminder_cli.utils import ACTION_CONFIRMED, ACTION_SNOOZED


class FakeDB:
    def __init__(self):
        self.calls = []

    def start_session(self):
        return 1

    def end_session(self, session_id):
        self.calls.append(("end_session", session_id))

    def record_reminder_cycle(self, mode, session_id, action=None):
        self.calls.append(("record", mode, session_id, action))


class FakeNotifier:
    def __init__(self, action):
        self.action = action

    def send_notification(self, message):
        return True

    def prompt_user_action(self):
        return self.action

    def show_countdown(self, remaining_seconds):
        return None


def test_engine_initialization():
    engine = ReminderEngine(interval_minutes=60, mode="work", snooze_minutes=5)

    assert engine.interval_minutes == 60
    assert engine.mode == "work"
    assert engine.snooze_minutes == 5


def test_send_reminder_sets_snooze_time(monkeypatch):
    engine = ReminderEngine(interval_minutes=60, mode="work", snooze_minutes=5)
    engine.db = FakeDB()
    engine.notifier = FakeNotifier(ACTION_SNOOZED)
    engine.foreground = True
    engine.session_id = 1

    engine._send_reminder()

    assert engine.db.calls[-1] == ("record", "work", 1, ACTION_SNOOZED)
    assert engine.next_reminder_time is not None


def test_send_reminder_sets_normal_interval(monkeypatch):
    engine = ReminderEngine(interval_minutes=60, mode="work", snooze_minutes=5)
    engine.db = FakeDB()
    engine.notifier = FakeNotifier(ACTION_CONFIRMED)
    engine.foreground = True
    engine.session_id = 1

    before = datetime.now()
    engine._send_reminder()
    after = datetime.now()

    assert engine.db.calls[-1] == ("record", "work", 1, ACTION_CONFIRMED)
    assert before + timedelta(minutes=59) <= engine.next_reminder_time <= after + timedelta(minutes=61)
