Snowie
=====

Monorepo for the Snowie AI fraud detection platform.

Docs
----

- `docs/BLUEPRINT.md`: System design and technical blueprint
- `docs/PROJECT_PLAN.md`: Execution plan, phases, deliverables

Phase 1: Ingest Service
-----------------------

FastAPI service that accepts transactions and publishes to Kafka.

Quickstart (Local)
------------------

1) Python env

```bash
python -m venv .venv && . .venv/Scripts/activate  # Windows PowerShell adapt as needed
pip install -r services/ingestor/requirements.txt
```

2) Env vars

Create `.env` in `services/ingestor/`:

```
KAFKA_BOOTSTRAP_SERVERS=localhost:9092
KAFKA_TOPIC=transactions_raw
API_KEYS=dev_key_123,dev_key_456
SERVICE_HOST=0.0.0.0
SERVICE_PORT=8080
```

3) Run API

```bash
uvicorn services.ingestor.app.main:app --host 0.0.0.0 --port 8080 --reload
```

POST sample
-----------

```bash
curl -X POST http://localhost:8080/v1/ingest \
  -H "Content-Type: application/json" \
  -H "X-API-Key: dev_key_123" \
  -d '{
    "project_id": "proj_abc",
    "transaction_id": "txn_123",
    "user_id_in_project": "user_456",
    "amount": 129.99,
    "currency": "USD",
    "merchant": "store_789",
    "location_data": {"ip": "1.2.3.4", "country": "US"}
  }'
```

Docker
------

```bash
docker build -t snowie/ingestor:dev -f services/ingestor/Dockerfile .
docker run --rm -p 8080:8080 --env-file services/ingestor/.env snowie/ingestor:dev
```

Kubernetes (manifests)
----------------------

See `services/ingestor/k8s/` for `Deployment` and `Service`. Configure env via `ConfigMap`/`Secret` in production.


