"""文案模块测试。"""

from water_reminder_cli.messages import MessageProvider, get_random_message


def test_message_provider_uses_custom_messages():
    provider = MessageProvider(["a", "b"])
    assert provider.get_all_messages() == ["a", "b"]


def test_add_custom_message_avoids_duplicates():
    provider = MessageProvider(["hello"])
    provider.add_custom_message("hello")
    provider.add_custom_message("world")
    assert provider.get_all_messages() == ["hello", "world"]


def test_get_random_message_returns_string():
    message = get_random_message(["drink water"])
    assert message == "drink water"
