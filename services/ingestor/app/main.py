from fastapi import FastAPI, Header, HTTPException, status
from fastapi.responses import JSONResponse
from pydantic import BaseModel, condecimal, constr
from typing import Optional, Dict, Any, List
from decimal import Decimal
from datetime import datetime, timezone
import asyncio
import os
import json

from .settings import Settings
from .producer import KafkaProducerManager


class TransactionModel(BaseModel):
    project_id: constr(strip_whitespace=True, min_length=3)
    transaction_id: constr(strip_whitespace=True, min_length=1)
    user_id_in_project: constr(strip_whitespace=True, min_length=1)
    amount: condecimal(gt=Decimal("0"))
    currency: constr(min_length=3, max_length=3)
    merchant: Optional[str] = None
    location_data: Optional[Dict[str, Any]] = None
    raw_json_payload: Optional[Dict[str, Any]] = None
    event_timestamp: Optional[datetime] = None

    def with_defaults(self) -> Dict[str, Any]:
        data = self.dict()
        if data.get("event_timestamp") is None:
            data["event_timestamp"] = datetime.now(timezone.utc).isoformat()
        return data


settings = Settings()
app = FastAPI(title="Snowie Ingest API", version="0.1.0")
producer_manager = KafkaProducerManager(settings=settings)


@app.on_event("startup")
async def on_startup() -> None:
    await producer_manager.start()


@app.on_event("shutdown")
async def on_shutdown() -> None:
    await producer_manager.stop()


def _is_authorized(x_api_key: Optional[str]) -> bool:
    if not x_api_key:
        return False
    allowed: List[str] = settings.api_keys
    return x_api_key in allowed


@app.post("/v1/ingest", status_code=status.HTTP_202_ACCEPTED)
async def ingest(transaction: TransactionModel, x_api_key: Optional[str] = Header(None, convert_underscores=False)):
    if not _is_authorized(x_api_key):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid API key")

    payload = transaction.with_defaults()
    key = f"{payload['project_id']}:{payload['user_id_in_project']}".encode("utf-8")
    value = json.dumps(payload, separators=(",", ":")).encode("utf-8")

    try:
        await producer_manager.send(key=key, value=value)
    except Exception as exc:
        # Backpressure: if Kafka unavailable, surface 503 so clients can retry
        raise HTTPException(status_code=status.HTTP_503_SERVICE_UNAVAILABLE, detail="Pipeline temporarily unavailable") from exc

    return JSONResponse(status_code=status.HTTP_202_ACCEPTED, content={"received": True, "transaction_id": payload["transaction_id"]})


