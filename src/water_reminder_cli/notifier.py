"""
通知模块。

负责发送系统通知、终端 ASCII Art 展示以及前台交互。
当前实现覆盖 Milestone 1 与 Milestone 4：
- 系统桌面通知
- 终端水杯图案与提醒文案
- 倒计时展示
- 前台确认/稍后提醒交互
"""

import sys
from typing import Optional

from .utils import ACTION_CONFIRMED, ACTION_IGNORED, ACTION_SNOOZED

try:
    from plyer import notification
    PLYER_AVAILABLE = True
except ImportError:
    PLYER_AVAILABLE = False

try:
    import pyfiglet
    from rich.console import Console
    from rich.panel import Panel
    RICH_AVAILABLE = True
except ImportError:
    RICH_AVAILABLE = False


class Notifier:
    """提醒通知器。"""

    def __init__(self) -> None:
        """初始化通知器。"""
        self.console: Optional[Console] = Console() if RICH_AVAILABLE else None
        self._cached_water_art = self._generate_water_art()

    def send_notification(self, message: str, title: str = "💧 喝水提醒") -> bool:
        """
        发送提醒通知。

        Args:
            message: 提醒文案。
            title: 通知标题。

        Returns:
            只要系统通知或终端输出任一成功，就返回 True。
        """
        success = False

        if self._send_system_notification(message, title):
            success = True

        if self._show_terminal_notification(message, title):
            success = True

        return success

    def _send_system_notification(self, message: str, title: str) -> bool:
        """发送系统桌面通知。"""
        if not PLYER_AVAILABLE:
            return False

        try:
            notification.notify(
                title=title,
                message=message,
                app_name="Water Reminder CLI",
                timeout=10,
            )
            return True
        except Exception as error:
            print(f"系统通知发送失败：{error}", file=sys.stderr)
            return False

    def _show_terminal_notification(self, message: str, title: str) -> bool:
        """在终端中展示 ASCII Art 与提醒文本。"""
        try:
            content = f"{self._cached_water_art}\n\n{message}"

            if self.console is not None:
                panel = Panel(content, title=title, border_style="cyan", padding=(1, 2))
                self.console.print()
                self.console.print(panel)
                self.console.print()
            else:
                print("\n" + "=" * 60)
                print(title)
                print("-" * 60)
                print(content)
                print("=" * 60 + "\n")

            return True
        except Exception as error:
            print(f"终端提醒显示失败：{error}", file=sys.stderr)
            return False

    def _generate_water_art(self) -> str:
        """生成水杯 ASCII Art。"""
        header = "WATER"
        if RICH_AVAILABLE:
            try:
                header = pyfiglet.figlet_format("WATER", font="small")
            except Exception:
                header = "WATER"

        glass = (
            "    ╔═══════════╗\n"
            "    ║  ~~~~~~~  ║\n"
            "    ║  ~~~~~~~  ║\n"
            "    ║  ~~~~~~~  ║\n"
            "    ║           ║\n"
            "    ╚═══════════╝"
        )
        return f"{header}\n{glass}"

    def show_countdown(self, remaining_seconds: int) -> None:
        """
        显示距离下次提醒的倒计时。

        Args:
            remaining_seconds: 距离下次提醒的剩余秒数。
        """
        minutes = remaining_seconds // 60
        seconds = remaining_seconds % 60
        message = f"⏰ 距离下次提醒还有 {minutes:02d}:{seconds:02d}"

        if self.console is not None:
            self.console.print(message, style="yellow")
        else:
            print(message)

    def prompt_user_action(self) -> str:
        """
        在前台模式下询问用户如何处理本次提醒。

        Returns:
            `confirmed`、`snoozed` 或 `ignored`。
        """
        prompt = "请输入操作：[c] 已喝水 / [s] 稍后提醒 / [Enter] 忽略："
        try:
            answer = input(prompt).strip().lower()
        except EOFError:
            return ACTION_IGNORED

        if answer == "c":
            return ACTION_CONFIRMED
        if answer == "s":
            return ACTION_SNOOZED
        return ACTION_IGNORED
