"""
CLI 命令行接口模块

使用 Click 框架提供命令行交互。
"""

import click
from . import __version__
from .config import ConfigManager, MODE_INTERVALS
from .core import ReminderEngine
from .daemon import DaemonManager
from .database import StatsDB


@click.group()
@click.version_option(version=__version__, prog_name="water-reminder-cli")
def main():
    """
    💧 Water Reminder CLI - 喝水提醒工具

    一个霸道的喝水提醒 CLI 工具，帮助程序员养成定时喝水的习惯。
    """
    pass


@main.command()
@click.option(
    "--mode",
    type=click.Choice(list(MODE_INTERVALS.keys()), case_sensitive=False),
    default=None,
    help="提醒模式：work(60min) / intense(30min) / relax(90min)",
)
@click.option("--daemon", is_flag=True, help="以后台模式启动")
@click.option("--daemon-child", is_flag=True, hidden=True)
def start(mode: str | None, daemon: bool, daemon_child: bool):
    """
    启动喝水提醒服务。

    支持前台运行和后台运行。命令行传入的 mode 会优先于配置文件中的 mode。
    """
    try:
        config_manager = ConfigManager()
        config = config_manager.load_config()
        final_mode = config_manager.resolve_mode(config, mode)
        interval = config_manager.resolve_interval(config, mode)

        if daemon and not daemon_child:
            manager = DaemonManager()
            success = manager.start_daemon(mode=final_mode)
            if success:
                click.echo("✅ 后台提醒服务已启动")
            else:
                click.echo("⚠️ 后台提醒服务已在运行中")
            return

        click.echo(f"📁 配置文件：{config_manager.config_path}")
        click.echo(f"🎯 当前模式：{final_mode}")
        click.echo(f"⏰ 当前间隔：{interval} 分钟")

        engine = ReminderEngine(
            interval_minutes=interval,
            mode=final_mode,
            custom_messages=config.get("messages", {}).get("custom", []),
            snooze_minutes=config.get("interaction", {}).get("snooze_minutes", 5),
        )
        engine.start(foreground=not daemon_child)
    except KeyboardInterrupt:
        click.echo("\n\n👋 再见！记得多喝水哦~")
    except Exception as error:
        click.echo(f"❌ 启动失败: {error}", err=True)
        raise


@main.command()
def stop():
    """停止后台提醒服务。"""
    manager = DaemonManager()
    if manager.stop_daemon():
        click.echo("🛑 后台提醒服务已停止")
    else:
        click.echo("⚠️ 未检测到正在运行的后台提醒服务")


@main.command()
@click.option(
    "--mode",
    type=click.Choice(list(MODE_INTERVALS.keys()), case_sensitive=False),
    default=None,
    help="重启后使用的提醒模式",
)
def restart(mode: str | None):
    """重启后台提醒服务。"""
    manager = DaemonManager()
    if manager.restart_daemon(mode=mode):
        click.echo("🔄 后台提醒服务已重启")
    else:
        click.echo("❌ 后台提醒服务重启失败", err=True)


@main.command()
def status():
    """查看后台提醒服务状态与统计信息。"""
    manager = DaemonManager()
    info = manager.get_status()
    stats_db = StatsDB()
    today_stats = stats_db.get_today_stats()
    session_info = stats_db.get_latest_session_info()

    click.echo(f"Running: {'Yes' if info['running'] else 'No'}")
    click.echo(f"PID: {info['pid'] or '-'}")
    click.echo(f"Mode: {info['mode'] or '-'}")
    click.echo(f"Interval: {info['interval_minutes'] or '-'}")
    click.echo(f"Uptime: {info['uptime'] or '-'}")
    click.echo(f"Next reminder: {info['next_reminder'] or '-'}")
    click.echo("")
    click.echo("Today's Stats:")
    click.echo(f"- Total reminders: {today_stats['total_reminders']}")
    click.echo(f"- Notified: {today_stats['notified']}")
    click.echo(f"- Confirmed: {today_stats['confirmed']}")
    click.echo(f"- Snoozed: {today_stats['snoozed']}")
    click.echo(f"- Ignored: {today_stats['ignored']}")
    click.echo("")
    click.echo("Latest Session:")
    click.echo(f"- Session ID: {session_info['session_id'] or '-'}")
    click.echo(f"- Start time: {session_info['start_time'] or '-'}")
    click.echo(f"- End time: {session_info['end_time'] or '-'}")
    click.echo(f"- Reminder count: {session_info['reminder_count']}")


if __name__ == "__main__":
    main()
