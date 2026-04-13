## Архитектура проекта

```
minigram
├── messenger_service/        # Основной сервис обмена сообщениями
│   ├── auth_stub/            # Интеграция с внешним сервисом авторизации
│   ├── chats/                # Управление чатами и участниками
│   ├── chat_messages/        # Работа с сообщениями
│   ├── config/               # Django конфигурация (ASGI/WSGI)
│   ├── tests/                # Тесты (pytest)
│   └── websocket/            # WebSocket (real-time логика)
├── docker-compose.yml        # Docker Compose конфигурация
├── .coveragerc               # Настройки pytest
├── manage.py                 # Django CLI
├── pytest.ini                # Настройки pytest
├── requirements.txt          # Python зависимости
├── requirements_tests.txt    # Pytest зависимости
├── .env                      # Переменные окружения
└── .env.local                # Локальные настройки
```

---

## Запуск проекта

### 1. Создание `.env`

Создайте файл `.env` в корне проекта:

```env
POSTGRES_DB=messenger
POSTGRES_USER=postgres
POSTGRES_PASSWORD=postgres
POSTGRES_HOST=db
POSTGRES_PORT=5432
```

### 2. Запуск через Docker

```bash
# Запуск в фоне
docker-compose up -d

# Запуск с логами
docker-compose up

# Пересборка контейнеров
docker-compose up --build
```

---

## API Endpoints

### 1. Получить сообщения чата

**GET** `/api/chats/{chat_id}/messages/`

**Response:**
```json
[
  {
    "id": 1,
    "text": "Привет",
    "sender_id": 2,
    "created_at": "2026-03-06T12:00:00"
  }
]
```

---

### 2. Отправить сообщение

**POST** `/api/messages/`

**Request Body:**
```json
{
  "chat_id": 1,
  "text": "Привет"
}
```

---

### 3. Отметить сообщение как прочитанное

**POST** `/api/messages/read/`

**Request Body:**
```json
{
  "message_id": 1
}
```

---

## WebSocket API

Работает только для авторизованных пользователей.

### Подключение

```
ws://localhost:8000/ws/chat/<chat_id>/
```

---

### 1. Отправка сообщения

```json
{ "type": "message", "text": "Привет" }
```

---

### 2. Получение сообщения

```json
{
  "type": "message",
  "messageId": 1,
  "text": "Привет",
  "userId": 2,
  "createdAt": "2026-03-22 10:00:00"
}
```

---

### 3. Индикатор "печатает"

**Отправка:**
```json
{ "type": "typing" }
```

**Получение:**
```json
{ "type": "typing", "userId": 2 }
```

---

### 4. Прочтение сообщения

**Отправка:**
```json
{ "type": "read", "message_id": 1 }
```

**Получение:**
```json
{ "type": "read", "message_id": 1 }
```

---

## Запуск тестов
```bash
python -m pytest --tb=long -v
```