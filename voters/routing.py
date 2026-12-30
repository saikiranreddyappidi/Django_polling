
from django.urls import path
from .consumers import ResultsConsumer

websocket_urlpatterns = [
    path("ws/questions/<int:question_id>/results/", ResultsConsumer.as_asgi()),
]