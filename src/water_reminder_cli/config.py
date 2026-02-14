"""
配置管理模块。

负责读取、写入和补全项目配置文件。
Milestone 2 支持：
- 自动创建默认配置文件
- 读取 YAML 配置
- 支持 work/intense/relax 三种预设模式
- 支持 custom_interval 覆盖模式间隔
"""

from pathlib import Path
from typing import Any, Dict

import yaml

MODE_INTERVALS = {
    "work": 60,
    "intense": 30,
    "relax": 90,
}

DEFAULT_CONFIG: Dict[str, Any] = {
    "mode": "work",
    "custom_interval": None,
    "messages": {
        "enabled": True,
        "custom": [],
    },
    "interaction": {
        "snooze_minutes": 5,
    },
    "display": {
        "show_ascii_art": True,
        "show_terminal_output": True,
    },
}


class ConfigManager:
    """项目配置管理器。"""

    def __init__(self, config_path: Path | None = None) -> None:
        """
        初始化配置管理器。

        Args:
            config_path: 自定义配置路径；默认使用用户目录下的配置文件。
        """
        if config_path is None:
            config_path = Path.home() / ".water-reminder" / "config.yaml"

        self.config_path = config_path
        self.config_dir = self.config_path.parent

    def ensure_config_exists(self) -> Path:
        """
        确保配置文件存在，不存在时自动创建默认配置。

        Returns:
            配置文件路径。
        """
        self.config_dir.mkdir(parents=True, exist_ok=True)
        if not self.config_path.exists():
            self.save_config(DEFAULT_CONFIG)
        return self.config_path

    def load_config(self) -> Dict[str, Any]:
        """
        加载配置文件，并自动补全缺失字段。

        Returns:
            合并默认值后的配置字典。
        """
        self.ensure_config_exists()

        try:
            with self.config_path.open("r", encoding="utf-8") as file:
                data = yaml.safe_load(file) or {}
        except yaml.YAMLError:
            data = {}

        if not isinstance(data, dict):
            data = {}

        merged = self._deep_merge(DEFAULT_CONFIG, data)
        return merged

    def save_config(self, config: Dict[str, Any]) -> None:
        """
        保存配置到 YAML 文件。

        Args:
            config: 要写入的配置字典。
        """
        self.config_dir.mkdir(parents=True, exist_ok=True)
        with self.config_path.open("w", encoding="utf-8") as file:
            yaml.safe_dump(config, file, allow_unicode=True, sort_keys=False)

    def resolve_mode(self, config: Dict[str, Any], mode: str | None = None) -> str:
        """
        计算最终采用的提醒模式。

        Args:
            config: 已加载的配置字典。
            mode: 命令行指定模式。

        Returns:
            最终模式名称。
        """
        selected_mode = (mode or config.get("mode", "work") or "work").lower()
        if selected_mode not in MODE_INTERVALS:
            return "work"
        return selected_mode

    def resolve_interval(self, config: Dict[str, Any], mode: str | None = None) -> int:
        """
        根据配置与命令行模式计算最终提醒间隔。

        Args:
            config: 已加载的配置字典。
            mode: 命令行指定模式。

        Returns:
            最终采用的提醒间隔（分钟）。
        """
        selected_mode = self.resolve_mode(config, mode)
        custom_interval = config.get("custom_interval")
        if isinstance(custom_interval, int) and custom_interval > 0:
            return custom_interval
        return MODE_INTERVALS[selected_mode]

    def _deep_merge(self, base: Dict[str, Any], custom: Dict[str, Any]) -> Dict[str, Any]:
        """递归合并默认配置与用户配置。"""
        result: Dict[str, Any] = {}
        for key, value in base.items():
            if key in custom:
                custom_value = custom[key]
                if isinstance(value, dict) and isinstance(custom_value, dict):
                    result[key] = self._deep_merge(value, custom_value)
                else:
                    result[key] = custom_value
            else:
                result[key] = value
        return result
