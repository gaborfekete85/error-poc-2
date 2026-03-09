# POC: Microservice Error Handling + Propagation (Python)

## Architecture

- **API Gateway** (`:8000`) -> frontend entrypoint
- **Ordering Service** (`:8001`) -> product/order domain
- **Factory Service** (`:8002`) -> stock domain

Flow: `Gateway -> Ordering -> Factory`

## Core Strategy

### 1) Enumerated error codes
- Unique, namespaced codes in `common/error_codes.py`
- Examples:
  - `FAC_002` = insufficient stock (most specific error)
  - `ORD_001` = product not found in ordering catalog
  - `GW_001` = downstream service unavailable

### 2) Three-message model
Every error has:
1. **Code** (`FAC_002`)
2. **Human-readable API message** (with placeholders)
3. **Log message** via `log.error` in structured JSON

### 3) Propagation rule
- Downstream service emits specific error payload (`code`, `message`, `service`, `trace_id`)
- Upstream service **does not rewrite specific domain code**
- Upstream logs propagation context and forwards status + payload
- Gateway returns propagated payload to frontend

This ensures frontend gets the most relevant business error.

## Error Response Contract

```json
{
  "error": {
    "code": "FAC_002",
    "message": "Insufficient stock for product p2. requested=5, available=3",
    "service": "factory-service",
    "trace_id": "..."
  }
}
```

## OpenAPI Contract-First
OpenAPI specs live in `openapi/`:
- `gateway.yaml`
- `ordering.yaml`
- `factory.yaml`

### Server-side stub generation
Uses OpenAPI Generator (`python-fastapi`) via Docker:

```bash
bash scripts/generate_stubs.sh
```

Generated output goes to `generated/`.

## Run

### Option A: Local Python

From project root:

```bash
pip install -r requirements.txt
PYTHONPATH=. uvicorn services.factory.app:app --port 8002
PYTHONPATH=. uvicorn services.ordering.app:app --port 8001
PYTHONPATH=. uvicorn services.gateway.app:app --port 8000
```

(Use 3 terminals.)

### Option B: Docker Compose (recommended when local pip/venv missing)

```bash
docker compose up --build
```

This starts all three services with correct inter-service URLs.

## Quick Test

### Happy path
```bash
curl -s -X POST localhost:8000/checkout \
  -H 'Content-Type: application/json' \
  -d '{"product_id":"p1","quantity":2}' | jq
```

### Propagated specific error from Service2
```bash
curl -s -X POST localhost:8000/checkout \
  -H 'Content-Type: application/json' \
  -d '{"product_id":"p2","quantity":5}' | jq
```

Expected code: `FAC_002` (insufficient stock), propagated through Ordering + Gateway.

## Monitoring/Alerting Recommendations

- Count errors by `error_code`, `service`, `route`
- Alert on:
  - burst of `GW_001` (downstream outage)
  - sustained `FAC_002` increase (stock planning issue)
  - high `ORD_001` (catalog mismatch)
- Track top error codes and P95 latency by route + code

## What this POC demonstrates
- Consistent, unique, enumerated error codes
- Specific error propagation across service chain
- Clear user-facing errors and machine-usable logs
- Contract-first API documentation + stub generation workflow
