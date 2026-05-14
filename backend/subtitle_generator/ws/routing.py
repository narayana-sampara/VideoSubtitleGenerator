from django.urls import path

from ws.consumers import VideoProgressConsumer

websocket_urlpatterns = [
    path('ws/videos/<uuid:video_id>/progress/', VideoProgressConsumer.as_asgi()),
]
