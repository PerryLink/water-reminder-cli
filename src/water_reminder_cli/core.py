"""
核心提醒引擎模块。

负责前台/后台运行时的定时循环、倒计时展示与提醒触发。
当前实现覆盖 Milestone 1、2、3、4：
- 前台运行
- 后台运行状态写入
- 按模式决定提醒间隔
- 支持系统通知与终端 ASCII Art 输出
- 支持用户自定义文案配置
- 记录提醒统计与会话信息
- 前台支持确认/稍后提醒交互
"""

import os
import signal
import sys
import time
from datetime import datetime, timedelta
from typing import Optional

from .database import StatsDB
from .messages import MessageProvider
from .notifier import Notifier
from .utils import (
    ACTION_SNOOZED,
    remove_pid,
    remove_status,
    update_runtime_status,
    utc_now_iso,
    write_pid,
)


class ReminderEngine:
    """喝水提醒核心引擎。"""

    def __init__(
        self,
        interval_minutes: int = 60,
        mode: str = "work",
        custom_messages: Optional[list[str]] = None,
        snooze_minutes: int = 5,
    ) -> None:
        """
        初始化提醒引擎。

        Args:
            interval_minutes: 提醒间隔（分钟）。
            mode: 当前使用的提醒模式。
            custom_messages: 用户自定义文案列表。
            snooze_minutes: 稍后提醒的分钟数。
        """
        self.interval_minutes = interval_minutes
        self.mode = mode
        self.snooze_minutes = snooze_minutes
        self.running = False
        self.next_reminder_time: Optional[datetime] = None
        self.message_provider = MessageProvider(custom_messages)
        self.notifier = Notifier()
        self.foreground = True
        self.db = StatsDB()
        self.session_id: Optional[int] = None
        self._last_countdown_minute: Optional[int] = None

        signal.signal(signal.SIGINT, self._signal_handler)
        if hasattr(signal, "SIGTERM"):
            signal.signal(signal.SIGTERM, self._signal_handler)

    def _signal_handler(self, signum: int, frame) -> None:
        """
        处理退出信号，确保程序可以优雅结束。

        Args:
            signum: 收到的信号编号。
            frame: 当前调用帧。
        """
        print("\n\n收到退出信号，正在停止提醒服务……")
        self.stop()
        raise SystemExit(0)

    def start(self, foreground: bool = True) -> None:
        """
        启动提醒服务。

        Args:
            foreground: 是否以前台模式运行。
        """
        self.foreground = foreground
        self.running = True
        self.session_id = self.db.start_session()
        self.next_reminder_time = datetime.now() + timedelta(minutes=self.interval_minutes)

        write_pid(os.getpid())
        update_runtime_status(
            started_at=utc_now_iso(),
            mode=self.mode,
            interval_minutes=self.interval_minutes,
            next_reminder=self.next_reminder_time.isoformat(timespec="seconds"),
        )

        if foreground:
            print("💧 喝水提醒服务已启动！")
            print(f"🎯 提醒模式：{self.mode}")
            print(f"⏰ 提醒间隔：{self.interval_minutes} 分钟")
            print(f"🕒 稍后提醒：{self.snooze_minutes} 分钟")
            print(f"📍 运行模式：{'前台' if foreground else '后台'}")
            print("按 Ctrl+C 可随时退出。")
            print("=" * 60)

        self._run_loop()

    def _run_loop(self) -> None:
        """运行主循环，并在循环中定期显示倒计时。"""
        while self.running:
            now = datetime.now()
            if self.next_reminder_time is None:
                self.next_reminder_time = now + timedelta(minutes=self.interval_minutes)

            remaining_seconds = int((self.next_reminder_time - now).total_seconds())

            if remaining_seconds <= 0:
                self._send_reminder()
                continue

            if self.foreground:
                remaining_minute = remaining_seconds // 60
                if remaining_minute != self._last_countdown_minute:
                    self.notifier.show_countdown(remaining_seconds)
                    self._last_countdown_minute = remaining_minute
            time.sleep(min(30, remaining_seconds))

    def _send_reminder(self) -> None:
        """触发一次喝水提醒，并记录统计与交互结果。"""
        message = self.message_provider.get_random_message()
        success = self.notifier.send_notification(message)
        current_time = datetime.now().strftime("%H:%M:%S")

        if self.foreground:
            if success:
                print(f"\n✅ 已发送提醒 [{current_time}]")
            else:
                print(f"\n❌ 提醒发送失败 [{current_time}]", file=sys.stderr)

            action = self.notifier.prompt_user_action()
            self.db.record_reminder_cycle(self.mode, self.session_id, action)

            if action == ACTION_SNOOZED:
                self.next_reminder_time = datetime.now() + timedelta(minutes=self.snooze_minutes)
            else:
                self.next_reminder_time = datetime.now() + timedelta(minutes=self.interval_minutes)
        else:
            self.db.record_reminder_cycle(self.mode, self.session_id)
            self.next_reminder_time = datetime.now() + timedelta(minutes=self.interval_minutes)

        self._last_countdown_minute = None
        update_runtime_status(next_reminder=self.next_reminder_time.isoformat(timespec="seconds"))

    def stop(self) -> None:
        """停止提醒循环。"""
        self.running = False
        if self.session_id is not None:
            self.db.end_session(self.session_id)
        remove_pid()
        remove_status()
        if self.foreground:
            print("\n💤 喝水提醒服务已停止")

    def get_next_reminder_time(self) -> Optional[datetime]:
        """
        获取下次提醒时间。

        Returns:
            下次提醒时间；如果尚未启动则返回 None。
        """
        return self.next_reminder_time
