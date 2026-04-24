"""工具模块测试。"""

from water_reminder_cli import utils


def test_read_pid_returns_none_when_missing(tmp_path, monkeypatch):
    monkeypatch.setattr(utils, "PID_FILE", tmp_path / "water-reminder.pid")
    assert utils.read_pid() is None


def test_write_and_read_pid(tmp_path, monkeypatch):
    monkeypatch.setattr(utils, "APP_DIR", tmp_path)
    monkeypatch.setattr(utils, "PID_FILE", tmp_path / "water-reminder.pid")
    utils.write_pid(1234)
    assert utils.read_pid() == 1234


def test_update_runtime_status(tmp_path, monkeypatch):
    monkeypatch.setattr(utils, "APP_DIR", tmp_path)
    monkeypatch.setattr(utils, "STATUS_FILE", tmp_path / "status.json")
    utils.update_runtime_status(mode="work", interval_minutes=60)
    data = utils.read_status()
    assert data["mode"] == "work"
    assert data["interval_minutes"] == 60
