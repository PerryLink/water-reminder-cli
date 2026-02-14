"""
数据库模块。

负责 SQLite 数据库初始化、提醒记录和会话统计。
"""

import sqlite3
from datetime import datetime, timedelta
from pathlib import Path
from typing import Any, Dict, Optional

from .utils import (
    ACTION_CONFIRMED,
    ACTION_IGNORED,
    ACTION_NOTIFIED,
    ACTION_SNOOZED,
    VALID_ACTIONS,
    ensure_app_dir,
    utc_now_iso,
)


class StatsDB:
    """提醒统计数据库。"""

    def __init__(self, db_path: Path | None = None) -> None:
        """
        初始化数据库连接。

        Args:
            db_path: 自定义数据库路径；默认保存在用户目录。
        """
        app_dir = ensure_app_dir()
        self.db_path = db_path or (app_dir / "stats.db")
        self._init_db()

    def _connect(self) -> sqlite3.Connection:
        """创建数据库连接。"""
        return sqlite3.connect(self.db_path)

    def _init_db(self) -> None:
        """初始化数据库表结构。"""
        with self._connect() as conn:
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS reminders (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    timestamp TEXT NOT NULL,
                    action TEXT NOT NULL,
                    mode TEXT NOT NULL
                )
                """
            )
            conn.execute(
                "CREATE INDEX IF NOT EXISTS idx_reminders_timestamp ON reminders(timestamp)"
            )
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS sessions (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    start_time TEXT NOT NULL,
                    end_time TEXT,
                    reminder_count INTEGER DEFAULT 0
                )
                """
            )
            conn.commit()

    def log_reminder(self, action: str, mode: str) -> None:
        """
        记录提醒事件。

        Args:
            action: 提醒动作类型。
            mode: 当前提醒模式。
        """
        if action not in VALID_ACTIONS:
            action = ACTION_IGNORED

        with self._connect() as conn:
            conn.execute(
                "INSERT INTO reminders (timestamp, action, mode) VALUES (?, ?, ?)",
                (utc_now_iso(), action, mode),
            )
            conn.commit()

    def record_reminder_cycle(self, mode: str, session_id: Optional[int], action: Optional[str] = None) -> None:
        """
        记录一次完整提醒周期。

        包括：发送提醒、用户动作、会话提醒次数递增。
        """
        with self._connect() as conn:
            conn.execute(
                "INSERT INTO reminders (timestamp, action, mode) VALUES (?, ?, ?)",
                (utc_now_iso(), ACTION_NOTIFIED, mode),
            )
            if action in VALID_ACTIONS and action != ACTION_NOTIFIED:
                conn.execute(
                    "INSERT INTO reminders (timestamp, action, mode) VALUES (?, ?, ?)",
                    (utc_now_iso(), action, mode),
                )
            if session_id is not None:
                conn.execute(
                    "UPDATE sessions SET reminder_count = reminder_count + 1 WHERE id = ?",
                    (session_id,),
                )
            conn.commit()

    def start_session(self) -> int:
        """开始一条新会话并返回会话 ID。"""
        with self._connect() as conn:
            cursor = conn.execute(
                "INSERT INTO sessions (start_time, reminder_count) VALUES (?, 0)",
                (utc_now_iso(),),
            )
            conn.commit()
            return int(cursor.lastrowid)

    def end_session(self, session_id: int) -> None:
        """结束会话。"""
        with self._connect() as conn:
            conn.execute(
                "UPDATE sessions SET end_time = ? WHERE id = ?",
                (utc_now_iso(), session_id),
            )
            conn.commit()

    def get_today_stats(self) -> Dict[str, int]:
        """
        获取今日统计数据。

        Returns:
            今日提醒统计字典。
        """
        start_of_day = datetime.now().replace(hour=0, minute=0, second=0, microsecond=0)
        end_of_day = start_of_day + timedelta(days=1)
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT action, COUNT(*) FROM reminders WHERE timestamp >= ? AND timestamp < ? GROUP BY action",
                (
                    start_of_day.isoformat(timespec="seconds"),
                    end_of_day.isoformat(timespec="seconds"),
                ),
            ).fetchall()

        result = {
            "total_reminders": 0,
            ACTION_CONFIRMED: 0,
            ACTION_SNOOZED: 0,
            ACTION_IGNORED: 0,
            ACTION_NOTIFIED: 0,
        }
        for action, count in rows:
            if action in result:
                result[action] = count
                result["total_reminders"] += count
        return result

    def get_latest_session_info(self) -> Dict[str, Any]:
        """
        获取最近一条会话信息。

        Returns:
            最近会话信息，不存在时返回空统计。
        """
        with self._connect() as conn:
            row = conn.execute(
                "SELECT id, start_time, end_time, reminder_count FROM sessions ORDER BY id DESC LIMIT 1"
            ).fetchone()

        if row is None:
            return {
                "session_id": None,
                "start_time": None,
                "end_time": None,
                "reminder_count": 0,
            }

        return {
            "session_id": row[0],
            "start_time": row[1],
            "end_time": row[2],
            "reminder_count": row[3],
        }
