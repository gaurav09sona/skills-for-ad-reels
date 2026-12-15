# Account, Credits & Usage

All account endpoints use Bearer token auth:

```text
Authorization: Bearer <DANCEHORSE_API_KEY>
```

## Balance

```bash
curl https://api.dancehorse.ai/api/v1/balance \
  -H "Authorization: Bearer $DANCEHORSE_API_KEY"
```

Example response:

```json
{"customer_id": 1, "name": "Demo Team", "balance": 123.45}
```

## Billing History

```bash
curl "https://api.dancehorse.ai/api/v1/bills?page=1&page_size=20" \
  -H "Authorization: Bearer $DANCEHORSE_API_KEY"
```

Useful filters:

```bash
curl "https://api.dancehorse.ai/api/v1/bills?modality=video&page=1&page_size=20" \
  -H "Authorization: Bearer $DANCEHORSE_API_KEY"

curl "https://api.dancehorse.ai/api/v1/bills?start=2026-05-01&end=2026-05-31" \
  -H "Authorization: Bearer $DANCEHORSE_API_KEY"
```

Bill records may include public usage fields such as:

- `order_id`
- `amount`
- `balance_before`
- `balance_after`
- `model_id`
- `modality`
- `status`
- `latency_ms`
- `created_at`

Do not rely on private provider, route, or internal channel fields in public
integrations.

## Recharge History

```bash
curl "https://api.dancehorse.ai/api/v1/recharge-logs?page=1&page_size=20" \
  -H "Authorization: Bearer $DANCEHORSE_API_KEY"
```

## Video Task History

```bash
curl "https://api.dancehorse.ai/api/v1/video/tasks?page=1&page_size=20" \
  -H "Authorization: Bearer $DANCEHORSE_API_KEY"

curl "https://api.dancehorse.ai/api/v1/video/tasks/{task_id}" \
  -H "Authorization: Bearer $DANCEHORSE_API_KEY"
```

## List Available Models

```bash
curl "https://api.dancehorse.ai/api/v1/models" \
  -H "Authorization: Bearer $DANCEHORSE_API_KEY"

curl "https://api.dancehorse.ai/api/v1/models?modality=video" \
  -H "Authorization: Bearer $DANCEHORSE_API_KEY"

curl "https://api.dancehorse.ai/api/v1/models/{model_id}" \
  -H "Authorization: Bearer $DANCEHORSE_API_KEY"
```

The model list is the source of truth for currently available public SKUs.

## Recharge

```bash
curl "https://api.dancehorse.ai/api/v1/stripe/packages" \
  -H "Authorization: Bearer $DANCEHORSE_API_KEY"

curl -X POST "https://api.dancehorse.ai/api/v1/stripe/create-checkout-session" \
  -H "Authorization: Bearer $DANCEHORSE_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"package_id": "pkg_xxx"}'
```

## API Key Management

API keys are managed through the web console at
https://console.dancehorse.ai/.

## Python Example: Check Balance and Recent Video Spend

```python
import os
import httpx

API_BASE = "https://api.dancehorse.ai/api/v1"
HEADERS = {"Authorization": f"Bearer {os.environ['DANCEHORSE_API_KEY']}"}

balance = httpx.get(f"{API_BASE}/balance", headers=HEADERS).json()
print(f"Balance: {balance['balance']}")

bills = httpx.get(
    f"{API_BASE}/bills",
    headers=HEADERS,
    params={"modality": "video", "page_size": 10},
).json()

for bill in bills.get("data", []):
    print(f"{bill['created_at']}: {bill['model_id']} {bill['amount']}")
```
