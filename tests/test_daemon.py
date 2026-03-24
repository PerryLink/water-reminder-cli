"""守护进程管理测试。"""

from water_reminder_cli.daemon import DaemonManager


class DummyProcess:
    def __init__(self, pid):
        self.pid = pid


def test_get_status_returns_expected_keys(monkeypatch):
    manager = DaemonManager()

    monkeypatch.setattr("water_reminder_cli.daemon.cleanup_stale_pid", lambda: None)
    monkeypatch.setattr("water_reminder_cli.daemon.read_pid", lambda: None)
    monkeypatch.setattr("water_reminder_cli.daemon.read_status", lambda: {})

    info = manager.get_status()

    assert set(info.keys()) == {
        "running",
        "pid",
        "mode",
        "interval_minutes",
        "uptime",
        "next_reminder",
    }
    assert info["running"] is False
    assert info["pid"] is None


def test_start_daemon_returns_false_when_already_running(monkeypatch):
    manager = DaemonManager()
    monkeypatch.setattr("water_reminder_cli.daemon.cleanup_stale_pid", lambda: None)
    monkeypatch.setattr("water_reminder_cli.daemon.read_pid", lambda: 123)
    monkeypatch.setattr("water_reminder_cli.daemon.is_process_running", lambda pid: True)

    assert manager.start_daemon() is False


def test_start_daemon_spawns_process(monkeypatch):
    manager = DaemonManager()
    recorded = {}

    monkeypatch.setattr("water_reminder_cli.daemon.cleanup_stale_pid", lambda: None)
    monkeypatch.setattr("water_reminder_cli.daemon.read_pid", lambda: None)

    def fake_popen(command, **kwargs):
        recorded["command"] = command
        return DummyProcess(456)

    monkeypatch.setattr("water_reminder_cli.daemon.subprocess.Popen", fake_popen)
    monkeypatch.setattr("water_reminder_cli.daemon.write_pid", lambda pid: recorded.setdefault("pid", pid))

    assert manager.start_daemon(mode="work") is True
    assert "water_reminder_cli" in recorded["command"]
    assert recorded["pid"] == 456
