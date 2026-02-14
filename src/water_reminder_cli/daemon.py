"""
守护进程管理模块。

Milestone 3 提供：
- 后台启动
- 停止后台进程
- 查询运行状态
- 重启后台进程
"""

import subprocess
import sys
from datetime import datetime
from typing import Any, Dict

from .utils import (
    cleanup_stale_pid,
    is_process_running,
    read_pid,
    read_status,
    remove_pid,
    remove_status,
    terminate_process,
    write_pid,
)


class DaemonManager:
    """后台进程管理器。"""

    def start_daemon(self, mode: str | None = None) -> bool:
        """
        启动后台进程。

        Args:
            mode: 可选提醒模式。

        Returns:
            是否启动成功。
        """
        cleanup_stale_pid()
        existing_pid = read_pid()
        if existing_pid and is_process_running(existing_pid):
            return False

        command = [sys.executable, "-m", "water_reminder_cli", "start", "--daemon-child"]
        if mode:
            command.extend(["--mode", mode])

        if sys.platform.startswith("win"):
            creationflags = subprocess.CREATE_NO_WINDOW
            process = subprocess.Popen(command, creationflags=creationflags)
        else:
            process = subprocess.Popen(
                command,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
                stdin=subprocess.DEVNULL,
                start_new_session=True,
            )

        write_pid(process.pid)
        return True

    def stop_daemon(self) -> bool:
        """停止后台进程。"""
        cleanup_stale_pid()
        pid = read_pid()
        if pid is None:
            return False

        stopped = terminate_process(pid)
        remove_pid()
        remove_status()
        return stopped

    def is_running(self) -> bool:
        """检查后台进程是否运行中。"""
        cleanup_stale_pid()
        pid = read_pid()
        return bool(pid and is_process_running(pid))

    def restart_daemon(self, mode: str | None = None) -> bool:
        """重启后台进程。"""
        self.stop_daemon()
        return self.start_daemon(mode=mode)

    def get_status(self) -> Dict[str, Any]:
        """
        获取后台运行状态。

        Returns:
            包含 running、pid、uptime、next_reminder 的字典。
        """
        cleanup_stale_pid()
        pid = read_pid()
        status = read_status()
        running = bool(pid and is_process_running(pid))

        started_at = status.get("started_at")
        uptime = None
        if started_at:
            try:
                started = datetime.fromisoformat(started_at)
                delta = datetime.now() - started
                total_minutes = int(delta.total_seconds() // 60)
                hours = total_minutes // 60
                minutes = total_minutes % 60
                uptime = f"{hours} hours {minutes} minutes"
            except ValueError:
                uptime = None

        return {
            "running": running,
            "pid": pid,
            "mode": status.get("mode"),
            "interval_minutes": status.get("interval_minutes"),
            "uptime": uptime,
            "next_reminder": status.get("next_reminder"),
        }
