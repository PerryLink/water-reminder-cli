# Water Reminder CLI - 项目设计文档

> 生成日期：2026-03-08
> 项目代号：Project-081
> 产品名称：water-reminder-cli

---

## 1. 项目概述

### 1.1 核心目标

为长期久坐的程序员提供一个**霸道的喝水提醒工具**，通过定时系统通知和终端 ASCII Art 输出，帮助用户养成定时喝水的习惯。

### 1.2 核心功能列表

**Must-Have（MVP 功能）：**
- ✅ 定时系统通知（跨平台弹窗）
- ✅ 终端 ASCII Art 水杯图案 + 幽默文案
- ✅ 多种提醒模式（work/intense/relax）
- ✅ 前台/后台运行支持
- ✅ 完整的服务管理（start/stop/restart/status）
- ✅ 用户交互（确认喝水/稍后提醒）
- ✅ 数据统计（每日提醒次数、确认次数）

**Nice-to-Have（后续迭代）：**
- 图形界面
- 多语言支持
- Web Dashboard
- 健康报告导出

### 1.3 目标受众

- Python 开发者
- CLI 工具用户
- 技术极客
- 长期久坐的办公人群

---

## 2. 技术栈选择

### 2.1 核心依赖

| 库名 | 版本要求 | 用途 |
|------|---------|------|
| `plyer` | >= 2.1.0 | 跨平台系统通知 |
| `click` | >= 8.1.0 | CLI 框架（命令解析） |
| `python-daemon` | >= 3.0.0 | 守护进程支持（Linux/Mac） |
| `filelock` | >= 3.12.0 | 进程锁，防止多实例 |
| `pyyaml` | >= 6.0 | YAML 配置文件 |
| `rich` | >= 13.0.0 | 终端美化输出 |
| `pyfiglet` | >= 0.8.0 | ASCII Art 文字生成 |
| `psutil` | >= 5.9.0 | 进程管理辅助 |

### 2.2 内置库

- `sqlite3` - 统计数据存储
- `datetime` - 时间处理
- `pathlib` - 路径操作
- `subprocess` - Windows 后台进程

### 2.3 开发工具

- **包管理：** Poetry
- **测试框架：** pytest
- **代码格式化：** black
- **类型检查：** mypy（可选）
- **CI/CD：** GitHub Actions

---

## 3. 架构设计

### 3.1 整体架构

```
┌─────────────────────────────────────────┐
│         CLI Entry Point (click)         │
│  commands: start/stop/restart/status    │
└──────────────┬──────────────────────────┘
               │
       ┌───────┴────────┐
       │                │
   ┌───▼────┐      ┌────▼────┐
   │ Daemon │      │ Manager │
   │ Runner │      │ Control │
   └───┬────┘      └────┬────┘
       │                │
   ┌───▼────────────────▼────┐
   │   Core Reminder Engine  │
   │  - Timer Loop           │
   │  - Notification Sender  │
   │  - Message Randomizer   │
   └───┬─────────────────────┘
       │
   ┌───▼─────────────────────┐
   │   Data Layer            │
   │  - Config (YAML)        │
   │  - Stats (SQLite)       │
   │  - PID File             │
   └─────────────────────────┘
```

### 3.2 架构方案选择

**选定方案：单进程 + 文件锁**

**理由：**
1. 符合 MVP 原则，24 小时内可完成
2. 跨平台兼容性好（plyer + python-daemon）
3. 支持所有要求的功能（前后台、交互、统计）
4. 实现复杂度适中，易于维护和扩展

**替代方案：**
- 客户端-服务器架构：过度设计，复杂度高
- 系统任务调度：用户体验差，难以实现交互功能

---

## 4. 目录结构设计

```
water-reminder-cli/
├── src/
│   └── water_reminder_cli/
│       ├── __init__.py          # 版本信息、包初始化
│       ├── __main__.py          # 入口点：python -m water_reminder_cli
│       ├── cli.py               # Click 命令定义（start/stop/restart/status）
│       ├── core.py              # 核心提醒引擎（定时循环、通知发送）
│       ├── daemon.py            # 守护进程管理（启动/停止/状态检查）
│       ├── config.py            # 配置管理（加载/保存 YAML）
│       ├── database.py          # SQLite 数据库操作（统计数据）
│       ├── messages.py          # 幽默文案库（随机选择）
│       ├── notifier.py          # 通知封装（plyer + rich 终端输出）
│       └── utils.py             # 工具函数（PID 管理、文件锁）
├── tests/
│   ├── __init__.py
│   ├── test_core.py             # 核心引擎测试
│   ├── test_config.py           # 配置管理测试
│   └── test_database.py         # 数据库操作测试
├── docs/
│   └── plans/                   # 设计文档目录
├── .github/
│   └── workflows/
│       ├── test.yml             # CI 测试流程
│       └── publish.yml          # PyPI 发布流程
├── .gitignore
├── LICENSE
├── README.md
├── pyproject.toml
└── Creative.txt
```

### 4.1 模块职责说明

| 模块 | 职责 |
|------|------|
| `cli.py` | 用户命令入口，参数解析，调用对应的功能模块 |
| `core.py` | 主循环逻辑，计时器和提醒触发，处理用户交互 |
| `daemon.py` | 后台进程的创建、停止、状态查询，跨平台兼容处理 |
| `config.py` | 读取/写入 `~/.water-reminder/config.yaml`，提供默认配置 |
| `database.py` | 操作 `~/.water-reminder/stats.db`，记录和查询统计数据 |
| `messages.py` | 存储和随机返回幽默文案，支持用户自定义 |
| `notifier.py` | 调用 plyer 弹窗 + rich 终端显示，处理通知失败降级 |
| `utils.py` | PID 文件管理、文件锁、时间格式化等通用工具 |

---

## 5. 核心模块设计

### 5.1 数据流设计

```
用户执行命令
    ↓
cli.py 解析参数
    ↓
┌─────────────────────────────────┐
│ start 命令                       │
├─────────────────────────────────┤
│ 1. 检查是否已运行（PID文件）      │
│ 2. 加载配置（config.py）         │
│ 3. 初始化数据库（database.py）   │
│ 4. 启动守护进程（daemon.py）     │
│    或前台运行（core.py）         │
└─────────────────────────────────┘
    ↓
core.py 主循环
    ↓
每隔 N 分钟
    ↓
┌─────────────────────────────────┐
│ 1. messages.py 随机选择文案      │
│ 2. notifier.py 发送通知          │
│    - plyer 系统弹窗              │
│    - rich 终端 ASCII Art         │
│ 3. database.py 记录提醒          │
│ 4. 等待用户交互（可选）          │
└─────────────────────────────────┘
```

### 5.2 配置文件结构

**文件路径：** `~/.water-reminder/config.yaml`

```yaml
# 提醒模式配置
mode: work  # work(60min) / intense(30min) / relax(90min)

# 自定义间隔（分钟），如果设置则覆盖 mode
custom_interval: null

# 提醒消息配置
messages:
  enabled: true
  custom: []  # 用户自定义文案列表

# 交互配置
interaction:
  snooze_minutes: 5  # 稍后提醒的间隔

# 显示配置
display:
  show_ascii_art: true
  show_terminal_output: true
```

### 5.3 数据库结构

**文件路径：** `~/.water-reminder/stats.db`

```sql
-- 提醒记录表
CREATE TABLE reminders (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
    action TEXT,  -- 'notified' / 'confirmed' / 'snoozed' / 'ignored'
    mode TEXT     -- 当时的提醒模式
);

-- 会话记录表
CREATE TABLE sessions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    start_time DATETIME,
    end_time DATETIME,
    reminder_count INTEGER DEFAULT 0
);
```

### 5.4 核心接口设计

**core.py - ReminderEngine**

```python
class ReminderEngine:
    """核心提醒引擎"""

    def __init__(self, config: dict):
        """初始化引擎，加载配置"""
        pass

    def start(self, foreground: bool = True) -> None:
        """启动提醒循环

        Args:
            foreground: True=前台运行，False=后台运行
        """
        pass

    def stop(self) -> None:
        """停止提醒循环"""
        pass

    def get_next_reminder_time(self) -> datetime:
        """获取下次提醒时间"""
        pass

    def handle_user_action(self, action: str) -> None:
        """处理用户交互

        Args:
            action: 'confirmed' / 'snoozed'
        """
        pass
```

**daemon.py - DaemonManager**

```python
class DaemonManager:
    """守护进程管理器"""

    def start_daemon(self) -> bool:
        """启动守护进程

        Returns:
            是否启动成功
        """
        pass

    def stop_daemon(self) -> bool:
        """停止守护进程

        Returns:
            是否停止成功
        """
        pass

    def is_running(self) -> bool:
        """检查进程是否运行中"""
        pass

    def get_status(self) -> dict:
        """获取进程状态信息

        Returns:
            {
                'running': bool,
                'pid': int,
                'uptime': str,
                'next_reminder': str
            }
        """
        pass
```

**database.py - StatsDB**

```python
class StatsDB:
    """统计数据库操作"""

    def __init__(self, db_path: str):
        """初始化数据库连接"""
        pass

    def log_reminder(self, action: str, mode: str) -> None:
        """记录提醒事件

        Args:
            action: 'notified' / 'confirmed' / 'snoozed' / 'ignored'
            mode: 提醒模式
        """
        pass

    def get_today_stats(self) -> dict:
        """获取今日统计

        Returns:
            {
                'total_reminders': int,
                'confirmed': int,
                'snoozed': int,
                'ignored': int
            }
        """
        pass

    def get_session_info(self) -> dict:
        """获取当前会话信息

        Returns:
            {
                'start_time': str,
                'duration': str,
                'reminder_count': int
            }
        """
        pass

    def start_session(self) -> int:
        """开始新会话，返回会话ID"""
        pass

    def end_session(self, session_id: int) -> None:
        """结束会话"""
        pass
```

---

## 6. 错误处理与边界情况

### 6.1 异常处理策略

**1. 通知失败处理**
- plyer 在某些系统上可能失败（权限、桌面环境）
- 降级策略：系统通知失败时，仅在终端显示（rich 输出）
- 记录错误日志到 `~/.water-reminder/error.log`

**2. 进程管理异常**
- 多实例检测：使用 filelock 防止重复启动
- 僵尸进程清理：启动前检查 PID 文件对应进程是否存活
- 异常退出恢复：记录会话结束时间，下次启动时提示上次异常

**3. 数据库异常**
- 数据库损坏：自动备份并重建
- 磁盘空间不足：限制数据库大小，自动清理 30 天前的记录

**4. 配置文件异常**
- 配置文件损坏：使用默认配置并提示用户
- 配置项缺失：自动补全默认值

### 6.2 Windows 平台特殊处理

由于 `python-daemon` 不支持 Windows，需要特殊处理：

```python
if platform.system() == 'Windows':
    # 使用 subprocess.Popen 创建后台进程
    # 设置 CREATE_NO_WINDOW 标志隐藏窗口
else:
    # 使用 python-daemon 标准守护进程
```

### 6.3 用户交互超时

- 通知弹出后，等待用户响应（确认/稍后提醒）
- 超时时间：30 秒
- 超时后自动记录为 'ignored'，继续下一个循环

---

## 7. 开发里程碑规划

将整个开发过程拆分为 **4 个 Milestone**，每个阶段可独立测试和验证。

### Milestone 1：基础框架搭建（核心可运行）

**目标：** 实现最简单的前台运行 + 定时提醒

**需要完成的文件：**
- `pyproject.toml` - 项目配置，依赖声明
- `src/water_reminder_cli/__init__.py` - 版本信息
- `src/water_reminder_cli/__main__.py` - 入口点
- `src/water_reminder_cli/cli.py` - 基础 Click 命令（仅 start）
- `src/water_reminder_cli/core.py` - 简单的定时循环（固定 60 分钟）
- `src/water_reminder_cli/messages.py` - 硬编码 5-10 条幽默文案
- `src/water_reminder_cli/notifier.py` - plyer 通知 + rich 终端输出
- `README.md` - 基础使用说明

**核心功能：**
- 前台运行，每 60 分钟弹出一次提醒
- 系统通知 + 终端 ASCII Art 水杯图案
- 显示倒计时（距离下次提醒还有多久）
- Ctrl+C 正常退出

**验收标准：**
```bash
# 安装依赖
poetry install

# 运行程序
python -m water_reminder_cli start

# 预期输出：
# - 终端显示倒计时和水杯 ASCII Art
# - 每 60 分钟弹出系统通知
# - Ctrl+C 可以正常退出
```

---

### Milestone 2：配置与模式支持

**目标：** 支持多种提醒模式和配置文件

**需要完成的文件：**
- `src/water_reminder_cli/config.py` - YAML 配置管理
- 更新 `cli.py` - 添加 `--mode` 参数
- 更新 `core.py` - 根据配置调整间隔时间
- `.gitignore` - 忽略配置文件和数据库

**核心功能：**
- 支持三种预设模式：work(60min) / intense(30min) / relax(90min)
- 首次运行自动创建 `~/.water-reminder/config.yaml`
- 配置文件支持自定义间隔和文案
- 默认模式为 work（60 分钟）

**验收标准：**
```bash
# 默认模式（60 分钟）
python -m water_reminder_cli start

# 高强度模式（30 分钟）
python -m water_reminder_cli start --mode intense

# 放松模式（90 分钟）
python -m water_reminder_cli start --mode relax

# 检查配置文件是否生成
cat ~/.water-reminder/config.yaml
```

---

### Milestone 3：后台运行与进程管理

**目标：** 支持守护进程和完整的服务管理

**需要完成的文件：**
- `src/water_reminder_cli/daemon.py` - 守护进程管理
- `src/water_reminder_cli/utils.py` - PID 文件、文件锁
- 更新 `cli.py` - 添加 stop/restart/status 命令
- 更新 `core.py` - 支持前台/后台两种模式

**核心功能：**
- 后台运行（守护进程）
- 进程管理：start/stop/restart/status
- 防止多实例同时运行（文件锁）
- 跨平台支持（Windows 特殊处理）

**验收标准：**
```bash
# 后台启动
water-reminder-cli start --daemon

# 查看状态
water-reminder-cli status
# 预期输出：
# Running: Yes
# PID: 12345
# Uptime: 2 hours 15 minutes
# Next reminder: in 23 minutes

# 停止服务
water-reminder-cli stop

# 重启服务
water-reminder-cli restart --daemon
```

---

### Milestone 4：数据统计与交互功能

**目标：** 完整的统计功能和用户交互

**需要完成的文件：**
- `src/water_reminder_cli/database.py` - SQLite 数据库操作
- 更新 `notifier.py` - 支持用户交互（确认/稍后提醒）
- 更新 `cli.py` - status 命令显示统计信息
- 更新 `core.py` - 处理用户交互响应
- `tests/test_*.py` - 单元测试
- `.github/workflows/test.yml` - CI 配置

**核心功能：**
- 通知支持交互按钮（已喝水 / 稍后提醒）
- 记录所有提醒事件到数据库
- 统计今日数据（提醒次数、确认次数、忽略次数）
- 会话管理（记录启动/停止时间）
- 单元测试覆盖核心模块

**验收标准：**
```bash
# 启动服务
water-reminder-cli start --daemon

# 查看详细统计
water-reminder-cli status
# 预期输出：
# Running: Yes
# PID: 12345
# Uptime: 3 hours 45 minutes
# Next reminder: in 15 minutes
#
# Today's Stats:
# - Total reminders: 8
# - Confirmed: 5
# - Snoozed: 2
# - Ignored: 1

# 运行测试
poetry run pytest tests/ -v --cov=water_reminder_cli

# 预期：测试覆盖率 > 60%
```

---

## 8. 后续优化方向

### 8.1 功能增强
- 自定义提醒声音
- 多语言支持（i18n）
- Web Dashboard（查看历史统计）
- 健康报告导出（PDF/CSV）

### 8.2 性能优化
- 减少内存占用（优化数据库查询）
- 降低 CPU 使用率（优化定时器实现）

### 8.3 用户体验
- 更丰富的 ASCII Art 图案
- 更多幽默文案（社区贡献）
- 主题配置（颜色、样式）

---

## 9. 总结

本设计文档完整定义了 water-reminder-cli 项目的：
- 核心目标与功能范围
- 技术栈与架构选择
- 模块划分与接口设计
- 错误处理策略
- 4 个可执行的开发里程碑

每个 Milestone 都有明确的目标、文件清单和验收标准，可以按顺序独立开发和测试。

**下一步：** 根据 Milestone 1 的规划，开始搭建基础框架。
