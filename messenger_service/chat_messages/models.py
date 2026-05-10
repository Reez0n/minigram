from django.db import models
from chats.models import Chat


class Message(models.Model):

    TEXT = "text"
    IMAGE = "image"
    FILE = "file"
    STICKER = "sticker"

    MESSAGE_TYPES = [
        (TEXT, "Text"),
        (IMAGE, "Image"),
        (FILE, "File"),
        (STICKER, "Sticker"),
    ]

    chat = models.ForeignKey(Chat, on_delete=models.CASCADE, related_name="messages")
    sender_id = models.IntegerField()
    text = models.TextField(blank=True)
    message_type = models.CharField(max_length=20, choices=MESSAGE_TYPES, default=TEXT)
    created_at = models.DateTimeField(auto_now_add=True)


class MessageStatus(models.Model):

    SENT = "sent"
    DELIVERED = "delivered"
    READ = "read"

    STATUS_CHOICES = [
        (SENT, "Sent"),
        (DELIVERED, "Delivered"),
        (READ, "Read"),
    ]

    message = models.ForeignKey(Message, on_delete=models.CASCADE, related_name="statuses")
    user_id = models.IntegerField()
    status = models.CharField(max_length=10, choices=STATUS_CHOICES)
    timestamp = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ("message", "user_id")


class MessageAttachment(models.Model):

    IMAGE = "image"
    VIDEO = "video"
    FILE = "file"
    AUDIO = "audio"
    STICKER = "sticker"

    FILE_TYPES = [
        (IMAGE, "Image"),
        (VIDEO, "Video"),
        (FILE, "File"),
        (AUDIO, "Audio"),
        (STICKER, "Sticker"),
    ]

    message = models.ForeignKey(Message, on_delete=models.CASCADE, related_name="attachments")
    file = models.FileField(upload_to="chat_files/")
    file_type = models.CharField(max_length=250, choices=FILE_TYPES)
    mime_type = models.CharField(max_length=100, blank=True)
    size = models.PositiveBigIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)


class Reaction(models.Model):

    LIKE = "like"
    LOVE = "love"
    LAUGH = "laugh"
    FIRE = "fire"

    REACTION_TYPES = [
        (LIKE, "Like"),
        (LOVE, "Love"),
        (LAUGH, "Laugh"),
        (FIRE, "Fire"),
    ]

    message = models.ForeignKey(Message, on_delete=models.CASCADE, related_name="reactions")
    user_id = models.IntegerField()
    reaction_type = models.CharField(max_length=20, choices=REACTION_TYPES)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ("message", "user_id")