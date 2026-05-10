import jwt
from django.conf import settings
from rest_framework import authentication, exceptions
from django.contrib.auth.models import User


class GoJWTAuthentication(authentication.BaseAuthentication):
    def authenticate(self, request):
        auth_header = request.META.get('HTTP_AUTHORIZATION')
        if not auth_header or not auth_header.startswith('Bearer '):
            return None

        token = auth_header.split(' ')[1]

        try:
            # Важно: используем тот же секрет и алгоритм HS256
            payload = jwt.decode(
                token,
                settings.JWT_SECRET_KEY,
                algorithms=["HS256"]
            )
        except jwt.ExpiredSignatureError:
            raise exceptions.AuthenticationFailed('Токен просрочен')
        except Exception as e:
            # Это поможет увидеть реальную ошибку в логах сервера
            print(f"JWT Error: {e}")
            raise exceptions.AuthenticationFailed('Неверный токен')

        # В Go Claims поле называется user_id
        user_id = payload.get('user_id')
        if not user_id:
            raise exceptions.AuthenticationFailed('ID пользователя не найден в токене')

        # Автоматически создаем пользователя в БД Django, если его нет
        # В микросервисах это нормально: Django просто хранит ID и имя для связи
        user, created = User.objects.get_or_create(
            id=user_id,
            defaults={'username': f"user_{user_id}"}
        )

        return (user, token)