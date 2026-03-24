"""配置模块测试。"""

from pathlib import Path

from water_reminder_cli.config import ConfigManager


def test_resolve_interval_by_mode(tmp_path: Path):
    manager = ConfigManager(tmp_path / "config.yaml")
    config = manager.load_config()

    assert manager.resolve_interval(config, "work") == 60
    assert manager.resolve_interval(config, "intense") == 30
    assert manager.resolve_interval(config, "relax") == 90


def test_custom_interval_overrides_mode(tmp_path: Path):
    manager = ConfigManager(tmp_path / "config.yaml")
    config = manager.load_config()
    config["custom_interval"] = 45

    assert manager.resolve_interval(config, "work") == 45


def test_invalid_mode_falls_back_to_work(tmp_path: Path):
    manager = ConfigManager(tmp_path / "config.yaml")
    config = manager.load_config()

    assert manager.resolve_mode(config, "unknown") == "work"
