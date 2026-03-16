import pytest
from rest_framework.test import APIClient

from chats.models import Chat
from chat_messages.models import Message, MessageStatus


@pytest.fixture
def f_api_client():
    return APIClient()


@pytest.fixture
def f_chat():
    return Chat.objects.create(type=Chat.GROUP)


@pytest.fixture
def f_messages(f_chat):
    msgs = []

    for i in range(5):
        msg = Message.objects.create(
            chat=f_chat,
            sender_id=1,
            text=f"Message {i}"
        )
        msgs.append(msg)

    return msgs

class TestSendMessageView():

    @pytest.mark.django_db
    def test_send_message_view_success(self, f_api_client, f_chat):

        url = '/api/messages/'
        chat = f_chat
        data = {
            'chatId': chat.id,
            'receiverId': 2,
            'text': 'Test message.'
        }
        response = f_api_client.post(url, data, format='json')

        assert response.status_code == 200
        resp_data = response.json()
        assert resp_data['chatId'] == chat.id
        assert resp_data['senderId'] == 1
        assert resp_data['text'] == 'Test message.'
        assert Message.objects.count() == 1
        message = Message.objects.first()
        assert MessageStatus.objects.filter(message=message, user_id=1, status='sent').exists()
        assert MessageStatus.objects.filter(message=message, user_id=2, status='delivered').exists()

    @pytest.mark.django_db
    def test_send_message_view_exception(self, f_api_client, f_chat):

        url = '/api/messages/'
        data = {'chatId': f_chat.id, 'receiverId': 2, 'text': None}
        response = f_api_client.post(url, data, format='json')

        assert response.status_code == 400
        assert 'text' in response.json()

class TestMessageHistoryView():

    @pytest.mark.django_db
    def test_get_history_no_params(self, f_api_client):

        url = '/api/messages/history/'
        response = f_api_client.get(url)

        assert response.status_code == 200
        assert response.json() == []

    @pytest.mark.django_db
    def test_get_history_with_chat_id(self, f_api_client, f_chat, f_messages):

        url = '/api/messages/history/'
        response = f_api_client.get(url, {'chatId': f_chat.id})

        assert response.status_code == 200
        data = response.json()
        assert len(data) == 5

        msg_ids = [msg['id'] for msg in data]
        expected_ids = sorted([m.id for m in f_messages], reverse=True)
        assert msg_ids == expected_ids
