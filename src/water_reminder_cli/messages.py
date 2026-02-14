"""
幽默文案库模块

提供随机的喝水提醒文案，支持用户自定义。
"""

import random
from typing import List


# 默认幽默文案库
DEFAULT_MESSAGES: List[str] = [
    "💧 该喝水了！你的代码已经运行了一个小时，你的身体也需要补充能量！",
    "🚰 喝水时间到！别让 Bug 成为你不喝水的借口！",
    "💦 程序员三大谎言：这个 Bug 很简单、我一会儿就喝水、这次一定能上线。",
    "🌊 你的身体发来警告：水分不足，即将进入省电模式！",
    "💧 喝水吧！不然你的大脑会像没有缓存的数据库一样慢。",
    "🚿 该补水了！你的 CPU 温度已经过高，需要液冷散热！",
    "💦 喝水提醒：你已经盯着屏幕 60 分钟了，眼睛和身体都需要休息！",
    "🌊 别忘了喝水！健康的身体才能写出优雅的代码。",
    "💧 喝水时间！记住：水是生命之源，代码是 Bug 之源。",
    "🚰 该喝水了！你的身体不是服务器，不能 24 小时不间断运行！",
]


class MessageProvider:
    """文案提供器"""

    def __init__(self, custom_messages: List[str] = None):
        """
        初始化文案提供器

        Args:
            custom_messages: 用户自定义文案列表，如果为空则使用默认文案
        """
        self.messages = custom_messages if custom_messages else DEFAULT_MESSAGES.copy()

    def get_random_message(self) -> str:
        """
        随机获取一条提醒文案

        Returns:
            随机选择的文案字符串
        """
        return random.choice(self.messages)

    def add_custom_message(self, message: str) -> None:
        """
        添加自定义文案

        Args:
            message: 要添加的文案
        """
        if message and message not in self.messages:
            self.messages.append(message)

    def get_all_messages(self) -> List[str]:
        """
        获取所有文案

        Returns:
            所有文案的列表
        """
        return self.messages.copy()


# 便捷函数
def get_random_message(custom_messages: List[str] = None) -> str:
    """
    快速获取一条随机文案

    Args:
        custom_messages: 可选的自定义文案列表

    Returns:
        随机文案字符串
    """
    provider = MessageProvider(custom_messages)
    return provider.get_random_message()
