from django.urls import resolve
from chats.views import ChatListView


def test_chat_list_url():
    """Проверка маршрута chats/."""

    resolver = resolve("/api/chats/")

    assert resolver.func.view_class == ChatListView