# REST API

Base URL: `http://127.0.0.1:8002/api/v1`. Interactive OpenAPI docs are available at `http://127.0.0.1:8002/docs`.

Protected routes use `Authorization: Bearer <JWT>`. Tokens expire after the configured `RYAN_JWT_EXPIRE_MINUTES` (30 by default). JSON request bodies use camelCase field names where they match the existing frontend.

| Method | Path | Access | Purpose |
|---|---|---|---|
| `GET` | `/health` | Public | Check API and MySQL availability |
| `POST` | `/auth/register` | Public | Register a Staff account |
| `POST` | `/auth/login` | Public | Authenticate and issue a JWT |
| `GET` | `/auth/me` | Bearer | Read the authenticated user |
| `PUT` | `/auth/me` | Bearer | Update own name and optionally password |
| `POST` | `/auth/password-reset-requests` | Public | Create administrator-mediated reset request |
| `GET` | `/bootstrap` | Bearer | Existing UI's initial data bundle, scoped by role |
| `GET` | `/products` | Bearer | Read active product catalog |
| `GET` | `/products/{id}` | Bearer | Read one product |
| `PATCH` | `/products/{id}` | Admin | Change only the fields sent (`name`, `category`, `price`) |
| `POST` | `/products` | Admin | Create a product and optional opening batch |
| `PUT` | `/products/{id}` | Admin | Update product details |
| `DELETE` | `/products/{id}` | Admin | Deactivate product (historical records remain) |
| `GET` | `/inventory/batches` | Bearer | Read stock batches; optional `product_id` filter |
| `POST` | `/inventory/batches` | Admin | Receive a unique stock batch |
| `GET` | `/customers` | Admin/Cashier | Read active customers |
| `GET` | `/customers/{id}` | Admin/Cashier | Read one customer |
| `PATCH` | `/customers/{id}` | Admin/Cashier | Change only the fields sent |
| `POST` | `/customers` | Admin/Cashier | Create customer |
| `PUT` | `/customers/{id}` | Admin/Cashier | Update customer |
| `DELETE` | `/customers/{id}` | Admin | Deactivate customer |
| `GET` | `/sales` | Admin/Cashier | Read recent sales; Cashier sees own sales only |
| `GET` | `/sales/{sale_code}` | Admin/Cashier | Read sale; another cashier's sale returns `404` |
| `POST` | `/sales` | Admin/Cashier | Persist sale, detail, batch deductions, stock movement, and customer totals |
| `POST` | `/sales/{sale_code}/void` | Admin | Void completed sale and restore stock |
| `GET` | `/reports?range=daily\|weekly\|monthly\|yearly` | Admin/Cashier | Read aggregated completed-sales totals |
| `GET` | `/admin/users` | Admin | List users |
| `POST` | `/admin/users` | Admin | Create user |
| `PUT` | `/admin/users/{id}` | Admin | Update user and optionally change password |
| `DELETE` | `/admin/users/{id}` | Admin | Deactivate user |
| `GET` | `/admin/password-reset-requests` | Admin | List pending reset requests |
| `POST` | `/admin/password-reset-requests/{id}/resolve` | Admin | Set a password and resolve request |
| `GET` | `/admin/audit-logs` | Admin | Read recent audit events |
| `GET` | `/admin/backup` | Admin | Download a JSON data backup |
| `POST` | `/admin/backup/restore` | Admin | Restore a validated JSON backup (multipart field `backup`) |

`GET /products` and `GET /customers` also accept `search`, `skip` and `limit` (1-100).

## Error responses

Errors use `{"error": "human-readable message"}`:

- `401` — missing, invalid, expired token or invalid credentials.
- `403` — authenticated user lacks the required role or cashier discount exceeds the configured limit.
- `404` — record not found, inactive, or outside the caller's ownership scope.
- `409` — duplicate username/batch, conflicting idempotency key, unavailable stock, invalid state transition.
- `422` — invalid request field, amount, date, password, or cart.
- `429` — rate-limited login/reset request.
- `503` — MySQL is unavailable or not initialized.

FastAPI's OpenAPI schema at `/openapi.json` is the authoritative machine-readable contract.

