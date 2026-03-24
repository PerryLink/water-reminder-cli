"""
通用工具模块。

负责管理运行目录、PID 文件、状态文件以及基础进程检查逻辑。
"""

import json
import os
import signal
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, Optional

APP_DIR = Path.home() / ".water-reminder"
PID_FILE = APP_DIR / "water-reminder.pid"
STATUS_FILE = APP_DIR / "status.json"

ACTION_NOTIFIED = "notified"
ACTION_CONFIRMED = "confirmed"
ACTION_SNOOZED = "snoozed"
ACTION_IGNORED = "ignored"
VALID_ACTIONS = {
    ACTION_NOTIFIED,
    ACTION_CONFIRMED,
    ACTION_SNOOZED,
    ACTION_IGNORED,
}


def ensure_app_dir() -> Path:
    """
    确保应用运行目录存在。

    Returns:
        应用目录路径。
    """
    APP_DIR.mkdir(parents=True, exist_ok=True)
    return APP_DIR


def write_pid(pid: int) -> None:
    """写入 PID 文件。"""
    ensure_app_dir()
    PID_FILE.write_text(str(pid), encoding="utf-8")


def read_pid() -> Optional[int]:
    """
    读取 PID 文件。

    Returns:
        当前记录的 PID，不存在或无效时返回 None。
    """
    if not PID_FILE.exists():
        return None

    try:
        return int(PID_FILE.read_text(encoding="utf-8").strip())
    except ValueError:
        return None


def remove_pid() -> None:
    """删除 PID 文件。"""
    if PID_FILE.exists():
        PID_FILE.unlink()


def is_process_running(pid: int) -> bool:
    """
    检查指定 PID 是否仍在运行。

    Args:
        pid: 进程号。

    Returns:
        进程是否存在。
    """
    if pid <= 0:
        return False

    try:
        os.kill(pid, 0)
        return True
    except OSError:
        return False


def cleanup_stale_pid() -> None:
    """清理失效的 PID 文件。"""
    pid = read_pid()
    if pid is None:
        return
    if not is_process_running(pid):
        remove_pid()


def write_status(data: Dict[str, Any]) -> None:
    """写入状态文件。"""
    ensure_app_dir()
    STATUS_FILE.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")


def read_status() -> Dict[str, Any]:
    """
    读取状态文件。

    Returns:
        状态字典，不存在时返回空字典。
    """
    if not STATUS_FILE.exists():
        return {}

    try:
        return json.loads(STATUS_FILE.read_text(encoding="utf-8"))
    except json.JSONDecodeError:
        return {}


def remove_status() -> None:
    """删除状态文件。"""
    if STATUS_FILE.exists():
        STATUS_FILE.unlink()


def update_runtime_status(**kwargs: Any) -> None:
    """
    更新运行状态文件。

    Args:
        **kwargs: 要更新的状态字段。
    """
    current = read_status()
    current.update(kwargs)
    write_status(current)


def utc_now_iso() -> str:
    """返回当前时间的 ISO 字符串。"""
    return datetime.now().isoformat(timespec="seconds")


def terminate_process(pid: int) -> bool:
    """
    终止指定进程。

    Args:
        pid: 进程号。

    Returns:
        是否成功发送终止信号。
    """
    try:
        os.kill(pid, signal.SIGTERM)
        return True
    except OSError:
        return False
