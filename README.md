# Notiflow Python SDK

Official Python SDK for [Notiflow](https://notiflow.io) - Event-driven notification platform.

## Installation

```bash
pip install notiflow
```

## Quick Start

```python
from notiflow import Notiflow

notiflow = Notiflow("sk_live_...")

# Trigger an event
result = notiflow.trigger("order.completed", {
    "user_id": "user_123",
    "email": "john@example.com",
    "order_id": "ORD-456",
    "total": 99.99,
    "currency": "USD",
})

if result.is_success():
    print(f"Event sent! ID: {result.event_id}")
else:
    print(f"Failed: {result.error}")
```

## Features

- **Error-safe**: Never raises exceptions - all errors are captured in the Result object
- **Zero dependencies**: Uses only Python standard library
- **Python 3.9+**: Modern Python with type hints
- **Fully typed**: Includes py.typed marker for type checkers

## Usage

### Basic Event

```python
notiflow.trigger("user.signup", {"plan": "pro"})
```

### Event with User ID

```python
notiflow.trigger("subscription.renewed", {
    "plan": "enterprise",
    "amount": 199.00,
}, user_id="user_789")
```

### Fire-and-Forget (Async)

When you don't need the response:

```python
notiflow.trigger_async("page.viewed", {"url": "/pricing"})
```

### Alternative Method Names

```python
# These are equivalent:
notiflow.trigger("order.paid", data)
notiflow.event("order.paid", data)
notiflow.track("order.paid", data)
```

### Error Handling

The SDK never raises exceptions. Check the result:

```python
result = notiflow.trigger("order.paid", data)

if result.is_failure():
    # Log the error, but your app continues running
    logging.error(f"Notiflow error: {result.error}")
```

## Configuration

### Custom Base URL

For self-hosted or staging environments:

```python
notiflow = Notiflow(
    api_key="sk_live_...",
    base_url="https://your-instance.notiflow.io",
)
```

### Custom Timeout

```python
notiflow = Notiflow(
    api_key="sk_live_...",
    timeout=10,  # seconds
)
```

## Django Example

```python
# settings.py
NOTIFLOW_API_KEY = os.environ.get("NOTIFLOW_API_KEY")

# services/notiflow.py
from django.conf import settings
from notiflow import Notiflow

client = Notiflow(settings.NOTIFLOW_API_KEY)

# views.py
from services.notiflow import client as notiflow

def create_order(request):
    order = Order.objects.create(**request.POST)

    # Fire and forget - don't wait for Notiflow
    notiflow.trigger_async("order.created", {
        "order_id": str(order.id),
        "total": float(order.total),
    }, user_id=str(request.user.id))

    return JsonResponse({"id": order.id})
```

## FastAPI Example

```python
from fastapi import FastAPI
from notiflow import Notiflow
import os

app = FastAPI()
notiflow = Notiflow(os.environ["NOTIFLOW_API_KEY"])

@app.post("/orders")
async def create_order(order: OrderCreate):
    order = await save_order(order)

    # Fire and forget
    notiflow.trigger_async("order.created", {
        "order_id": order.id,
        "total": order.total,
    })

    return order
```

## License

MIT
