import pytest
import json
from channels.testing import WebsocketCommunicator
from channels.db import database_sync_to_async
from django.contrib.auth import get_user_model
from django.contrib.auth.models import AnonymousUser

from chats.models import Chat, ChatParticipant
from chat_messages.models import Message, MessageStatus
from websocket.consumers import ChatConsumer
from config.asgi import application


User = get_user_model()

class TestConsumers():

    @pytest.fixture
    def f_user(self):
        return User.objects.create_user(username="test1", password="test")

    @pytest.fixture
    def f_another_user(self):
        return User.objects.create_user(username="test2", password="test")

    @pytest.fixture
    def f_chat(self):
        return Chat.objects.create(type=Chat.GROUP)

    @pytest.fixture
    def f_participant(self, f_chat, f_user):
        return ChatParticipant.objects.create(chat=f_chat, user_id=f_user.id)

    @pytest.fixture
    def f_another_participant(self, f_chat, f_another_user):
        return ChatParticipant.objects.create(chat=f_chat, user_id=f_another_user.id)

    async def make_communicator(self, f_user, chat_id):
        comm = WebsocketCommunicator(
            ChatConsumer.as_asgi(),
            path=f"/ws/chat/{chat_id}/"
        )
        comm.scope['user'] = f_user
        comm.scope['url_route'] = {'kwargs': {'chat_id': chat_id}}
        await comm.connect()
        return comm

    @pytest.mark.asyncio
    @pytest.mark.django_db(transaction=True)
    async def test_connect_authenticated_user(self, f_user, f_chat, f_participant):
        communicator = WebsocketCommunicator(
            application,
            f"/ws/chat/{f_chat.id}/"
        )
        communicator.scope["user"] = f_user
        connected, _ = await communicator.connect()
        assert connected
        await communicator.disconnect()

    @pytest.mark.asyncio
    @pytest.mark.django_db
    async def test_connect_anonymous_user(self, f_chat):
        communicator = WebsocketCommunicator(
            application,
            f"/ws/chat/{f_chat.id}/"
        )
        communicator.scope["user"] = AnonymousUser()
        connected, _ = await communicator.connect()
        assert not connected

    @pytest.mark.asyncio
    @pytest.mark.django_db(transaction=True)
    async def test_send_message(self):
        pass
