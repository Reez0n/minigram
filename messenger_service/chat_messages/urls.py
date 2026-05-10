from django.urls import path
from .views import SendMessageView, MessageHistoryView, AddReactionView

urlpatterns = [
    path("messages/", SendMessageView.as_view()),
    path("messages/history/", MessageHistoryView.as_view()),
    path("reactions/", AddReactionView.as_view()),
]
