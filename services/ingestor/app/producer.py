import asyncio
from typing import Optional

from aiokafka import AIOKafkaProducer

from .settings import Settings


class KafkaProducerManager:
    def __init__(self, settings: Settings) -> None:
        self._settings = settings
        self._producer: Optional[AIOKafkaProducer] = None

    async def start(self) -> None:
        if self._producer is not None:
            return
        self._producer = AIOKafkaProducer(
            bootstrap_servers=self._settings.kafka_bootstrap_servers,
            linger_ms=5,
            compression_type="lz4",
            acks="all",
        )
        await self._producer.start()

    async def stop(self) -> None:
        if self._producer is not None:
            await self._producer.stop()
            self._producer = None

    async def send(self, key: bytes, value: bytes) -> None:
        if self._producer is None:
            raise RuntimeError("Producer not started")
        await self._producer.send_and_wait(self._settings.kafka_topic, value=value, key=key)


