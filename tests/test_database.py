"""数据库模块测试。"""

from pathlib import Path

from water_reminder_cli.database import StatsDB
from water_reminder_cli.utils import ACTION_CONFIRMED, ACTION_NOTIFIED


def test_log_reminder_and_stats(tmp_path: Path):
    db = StatsDB(tmp_path / "stats.db")
    db.log_reminder(ACTION_NOTIFIED, "work")
    db.log_reminder(ACTION_CONFIRMED, "work")

    stats = db.get_today_stats()

    assert stats["notified"] == 1
    assert stats["confirmed"] == 1
    assert stats["total_reminders"] == 2


def test_record_reminder_cycle_increments_session_count(tmp_path: Path):
    db = StatsDB(tmp_path / "stats.db")
    session_id = db.start_session()

    db.record_reminder_cycle("work", session_id, ACTION_CONFIRMED)

    stats = db.get_today_stats()
    session = db.get_latest_session_info()

    assert stats["notified"] == 1
    assert stats["confirmed"] == 1
    assert session["reminder_count"] == 1
