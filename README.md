# water-reminder-cli

A developer-first CLI that solves the classic “I forgot to drink water again” problem with scheduled desktop notifications and terminal-first reminders.

![Python](https://img.shields.io/badge/python-3.10%2B-blue)
![License](https://img.shields.io/badge/license-Apache%202.0-green)
![Build](https://img.shields.io/github/actions/workflow/status/PerryLink/water-reminder-cli/test.yml?branch=main)
[![Star History Chart](https://api.star-history.com/svg?repos=PerryLink/water-reminder-cli&type=Date)](https://star-history.com/#PerryLink/water-reminder-cli&Date)

**This project is an alternative to Stretchly-style reminder tools, but specifically optimized for terminal-first developers and lightweight automation workflows using Python, Click, desktop notifications, and YAML-based configuration.**

## Features
- 💧 Developer-focused hydration reminders for long coding sessions
- 🔔 Cross-platform desktop notifications via `plyer`
- 🖥️ Terminal-friendly ASCII reminder output with `rich` and `pyfiglet`
- ⚙️ Preset modes: `work`, `intense`, `relax`
- 🧩 YAML config for local customization
- 🔄 Foreground and daemon/background execution modes
- 📊 SQLite-based reminder/session statistics
- ⏰ Snooze flow for short-delay follow-up reminders

## Quick Start
```bash
pip install -e .
python -m water_reminder_cli start
```

## FAQ
### Q: What is this project for?
A: It is a Python CLI tool that reminds developers to drink water during long work sessions using desktop notifications and terminal output.

### Q: Is this a desktop app or a command-line tool?
A: It is primarily a command-line tool. It works well for developers who live in the terminal and want lightweight reminder automation.

### Q: Can I run it in the background?
A: Yes. The project supports daemon/background mode so reminders can continue without keeping a foreground terminal open.

### Q: Does it support custom reminder intervals?
A: Yes. You can use preset modes or override timing through the YAML configuration file.

### Q: Who should use this instead of a generic reminder app?
A: Developers, terminal users, and automation-heavy users who want a scriptable, open-source, Python-native solution.

## Related Projects / Ecosystem
- [More open source projects by PerryLink](https://github.com/PerryLink)

## License
Apache License 2.0

Copyright 2026 PerryLink.

---

# water-reminder-cli

一个面向开发者的喝水提醒 CLI 工具，专门解决“写代码太投入而忘记喝水”的高频问题，通过系统通知与终端提醒帮助你建立补水习惯。

![Python](https://img.shields.io/badge/python-3.10%2B-blue)
![License](https://img.shields.io/badge/license-Apache%202.0-green)
![Build](https://img.shields.io/github/actions/workflow/status/PerryLink/water-reminder-cli/test.yml?branch=main)
[![Star History Chart](https://api.star-history.com/svg?repos=PerryLink/water-reminder-cli&type=Date)](https://star-history.com/#PerryLink/water-reminder-cli&Date)

**This project is an alternative to Stretchly-style reminder tools, but specifically optimized for terminal-first developers and lightweight automation workflows using Python, Click, desktop notifications, and YAML-based configuration.**

## 核心特性
- 💧 面向开发者的补水提醒，适合长时间编码场景
- 🔔 基于 `plyer` 的跨平台系统通知
- 🖥️ 基于 `rich` 和 `pyfiglet` 的终端 ASCII 提醒展示
- ⚙️ 支持 `work`、`intense`、`relax` 三种提醒模式
- 🧩 支持 YAML 配置文件本地自定义
- 🔄 支持前台运行与后台守护进程模式
- 📊 基于 SQLite 的提醒记录与会话统计
- ⏰ 支持稍后提醒（snooze）交互流程

## 极速开始
```bash
pip install -e .
python -m water_reminder_cli start
```

## 常见问题解答（FAQ）
### Q: 这个项目适合谁？
A: 它非常适合程序员、CLI 用户、终端重度使用者，以及希望用轻量自动化方式建立喝水习惯的人。

### Q: 这是桌面应用还是命令行工具？
A: 它本质上是命令行工具，但会调用系统桌面通知，因此非常适合作为开发工作流中的常驻提醒器。

### Q: 是否支持后台运行？
A: 支持。你可以使用 daemon 模式让提醒在后台持续工作，而不必一直保留前台终端窗口。

### Q: 可以自定义提醒频率吗？
A: 可以。项目提供预设模式，也支持通过 YAML 配置文件覆盖默认间隔。

### Q: 为什么要用这个项目，而不是普通提醒软件？
A: 因为它更适合开发者：轻量、开源、可脚本化、Python 原生、便于集成到个人终端工作流中。

## Related Projects / 推荐项目
- [PerryLink 的更多开源项目](https://github.com/PerryLink)

## License / 许可证
Apache License 2.0

Copyright 2026 PerryLink.
