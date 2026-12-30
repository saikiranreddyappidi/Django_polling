# voters/consumers.py
import json
from channels.db import database_sync_to_async
from channels.generic.websocket import AsyncWebsocketConsumer
from .signals import question_results

class ResultsConsumer(AsyncWebsocketConsumer):
    async def connect(self):
        self.question_id = self.scope["url_route"]["kwargs"]["question_id"]
        self.group_name = f"question_{self.question_id}"
        if self.scope["user"].is_anonymous:
            await self.close()
            return

        await self.channel_layer.group_add(self.group_name, self.channel_name)
        await self.accept()
        results = await database_sync_to_async(question_results)(self.question_id)
        await self.send(text_data=json.dumps(results))

    async def disconnect(self, close_code):
        await self.channel_layer.group_discard(self.group_name, self.channel_name)

    # Called for group_send(..., {"type": "results_update", ...})
    async def results_update(self, event):
        await self.send(text_data=json.dumps(event["results"]))
