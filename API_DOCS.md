# API Documentation

## Authentication

All API endpoints (except registration and login) require JWT authentication.

### Headers

```
Authorization: Bearer <your_jwt_token>
Content-Type: application/json
```

## User Authentication

### Register User

**POST** `/api/users/register/`

```json
{
  "email": "user@example.com",
  "username": "username",
  "first_name": "John",
  "last_name": "Doe",
  "phone": "+1234567890",
  "password": "securepassword123",
  "password_confirm": "securepassword123"
}
```

**Response:**

```json
{
  "user": {
    "id": 1,
    "email": "user@example.com",
    "username": "username",
    "first_name": "John",
    "last_name": "Doe"
  },
  "refresh": "refresh_token_here",
  "access": "access_token_here",
  "message": "User registered successfully"
}
```

### Login User

**POST** `/api/users/login/`

```json
{
  "email": "user@example.com",
  "password": "securepassword123"
}
```

## Stock Management

### List Stocks

**GET** `/api/stocks/`

Query Parameters:

- `search`: Filter by symbol or name

**Response:**

```json
{
  "count": 10,
  "next": null,
  "previous": null,
  "results": [
    {
      "id": 1,
      "symbol": "AAPL",
      "name": "Apple Inc.",
      "exchange": "NASDAQ",
      "sector": "Technology",
      "is_active": true,
      "latest_price": {
        "price": "150.25",
        "timestamp": "2025-08-01T10:30:00Z",
        "open_price": "149.80",
        "high_price": "151.00",
        "low_price": "149.50",
        "volume": 25000000
      },
      "created_at": "2025-08-01T08:00:00Z"
    }
  ]
}
```

### Get Stock Details

**GET** `/api/stocks/{symbol}/`

**Response:**

```json
{
  "id": 1,
  "symbol": "AAPL",
  "name": "Apple Inc.",
  "exchange": "NASDAQ",
  "sector": "Technology",
  "is_active": true,
  "latest_price": {
    "price": "150.25",
    "timestamp": "2025-08-01T10:30:00Z"
  },
  "price_history": [
    {
      "price": "150.25",
      "timestamp": "2025-08-01T10:30:00Z"
    }
  ]
}
```

## Alert Management

### Create Alert

**POST** `/api/alerts/`

```json
{
  "stock": 1,
  "alert_type": "threshold",
  "condition_type": "above",
  "target_price": "200.00",
  "email_notification": true
}
```

For duration alerts:

```json
{
  "stock": 1,
  "alert_type": "duration",
  "condition_type": "below",
  "target_price": "600.00",
  "duration_minutes": 120,
  "email_notification": true
}
```

### List User Alerts

**GET** `/api/alerts/`

Query Parameters:

- `status`: Filter by status (active, triggered, expired, paused)
- `type`: Filter by alert type (threshold, duration)
- `stock`: Filter by stock symbol

### Update Alert

**PUT** `/api/alerts/{id}/`

### Delete Alert

**DELETE** `/api/alerts/{id}/`

### Pause/Activate Alert

**POST** `/api/alerts/{id}/pause/`

```json
{
  "action": "pause" // or "activate"
}
```

### Test Alert Notification

**POST** `/api/alerts/{id}/test/`

Sends a test email notification.

### Get Alert Summary

**GET** `/api/alerts/summary/`

**Response:**

```json
{
  "total_alerts": 5,
  "active_alerts": 3,
  "triggered_alerts": 1,
  "paused_alerts": 1,
  "alerts_by_type": {
    "threshold": 3,
    "duration": 2
  },
  "recent_triggers": [
    {
      "id": 1,
      "triggered_price": "205.50",
      "triggered_at": "2025-08-01T10:30:00Z"
    }
  ]
}
```

## Error Responses

### Validation Error (400)

```json
{
  "field_name": ["Error message"]
}
```

### Authentication Error (401)

```json
{
  "detail": "Authentication credentials were not provided."
}
```

### Not Found (404)

```json
{
  "detail": "Not found."
}
```

### Server Error (500)

```json
{
  "error": "Internal server error message"
}
```

## Rate Limiting

API endpoints may be rate-limited in production. Check response headers:

- `X-RateLimit-Limit`: Requests per time window
- `X-RateLimit-Remaining`: Remaining requests
- `X-RateLimit-Reset`: Time when limit resets
