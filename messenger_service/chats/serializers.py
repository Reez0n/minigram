from rest_framework import serializers

class CreateGroupChatSerializer(serializers.Serializer):
    userIds = serializers.ListField(
        child=serializers.IntegerField(),
        min_length=1,
        help_text="Список ID пользователей для добавления в чат"
    )
    title = serializers.CharField(max_length=255, required=True)
    avatar = serializers.ImageField(required=False, allow_null=True)
