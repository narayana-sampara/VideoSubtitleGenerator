from urllib.parse import parse_qs

from asgiref.sync import sync_to_async
from channels.generic.websocket import AsyncJsonWebsocketConsumer
from rest_framework_simplejwt.exceptions import TokenError
from rest_framework_simplejwt.tokens import UntypedToken

from api.v1.serializers import VideoSerializer
from video_processor.models import Video


class VideoProgressConsumer(AsyncJsonWebsocketConsumer):
    async def connect(self):
        self.video_id = str(self.scope['url_route']['kwargs']['video_id'])
        self.group_name = f'video_{self.video_id}'

        if not self._token_allows_video():
            await self.close(code=4401)
            return

        await self.channel_layer.group_add(self.group_name, self.channel_name)
        await self.accept()
        await self.send_json(await self._current_video_payload())

    async def disconnect(self, close_code):
        if hasattr(self, 'group_name'):
            await self.channel_layer.group_discard(self.group_name, self.channel_name)

    async def video_progress(self, event):
        await self.send_json(event['payload'])

    def _token_allows_video(self):
        query = parse_qs(self.scope.get('query_string', b'').decode())
        token_value = (query.get('token') or [None])[0]
        if not token_value:
            return False
        try:
            token = UntypedToken(token_value)
        except TokenError:
            return False
        return str(token.get('video_id')) == self.video_id

    @sync_to_async
    def _current_video_payload(self):
        try:
            video = Video.objects.prefetch_related('subtitles').get(id=self.video_id)
        except Video.DoesNotExist:
            return {'id': self.video_id, 'status': 'not_found', 'progress': 0}
        return VideoSerializer(video).data
