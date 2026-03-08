from .models import Message, MessageStatus
from chats.models import ChatParticipant


def send_message(chat_id, sender_id, receiver_id, text):

    message = Message.objects.create(
        chat_id=chat_id,
        sender_id=sender_id,
        text=text
    )

    # статус для отправителя
    MessageStatus.objects.create(
        message=message,
        user_id=sender_id,
        status=MessageStatus.SENT
    )

    # статус для получателя
    MessageStatus.objects.create(
        message=message,
        user_id=receiver_id,
        status=MessageStatus.DELIVERED
    )

    return message
