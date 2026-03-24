"""CLI 模块测试。"""

from click.testing import CliRunner

from water_reminder_cli.cli import main


def test_status_command_outputs_sections(monkeypatch):
    class FakeManager:
        def get_status(self):
            return {
                "running": False,
                "pid": None,
                "mode": None,
                "interval_minutes": None,
                "uptime": None,
                "next_reminder": None,
            }

    class FakeDB:
        def get_today_stats(self):
            return {
                "total_reminders": 0,
                "notified": 0,
                "confirmed": 0,
                "snoozed": 0,
                "ignored": 0,
            }

        def get_latest_session_info(self):
            return {
                "session_id": None,
                "start_time": None,
                "end_time": None,
                "reminder_count": 0,
            }

    monkeypatch.setattr("water_reminder_cli.cli.DaemonManager", FakeManager)
    monkeypatch.setattr("water_reminder_cli.cli.StatsDB", FakeDB)

    result = CliRunner().invoke(main, ["status"])

    assert result.exit_code == 0
    assert "Today's Stats:" in result.output
    assert "Latest Session:" in result.output
