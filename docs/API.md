# Backend API

The backend exposes JSON endpoints under `/api/v1` and readiness at `/health`.
All request/response field names use `snake_case`. Authenticated requests use
`Authorization: Bearer <access_token>`. Errors use `detail` and `code`; input
validation errors additionally include an `errors` array.

| Method | Path | Access |
|---|---|---|
| POST | `/api/v1/auth/login` | Public |
| GET | `/api/v1/auth/me` | Authenticated |
| POST | `/api/v1/auth/logout` | Authenticated; client clears its token |
| GET | `/api/v1/users` | PEMILIK |
| POST | `/api/v1/users` | PEMILIK |
| PATCH | `/api/v1/users/{id}` | PEMILIK |
| GET | `/api/v1/menus` | Authenticated |
| GET | `/api/v1/menus/{id}` | Authenticated |
| POST | `/api/v1/menus` | PEMILIK |
| PATCH | `/api/v1/menus/{id}` | PEMILIK |
| PATCH | `/api/v1/menus/{id}/stock` | PEMILIK |
| GET | `/api/v1/menus/{id}/stock-movements` | PEMILIK |
| POST | `/api/v1/orders` | Authenticated |
| GET | `/api/v1/orders/{id}` | Owner, or the cashier who created it |
| GET | `/api/v1/reports/daily?tanggal=YYYY-MM-DD` | PEMILIK |
| GET | `/health` | Public |

Creating an order requires the `Idempotency-Key` header. The server combines
duplicate `menu_id` rows, obtains prices from PostgreSQL, locks menu rows in
ascending ID order, and writes the order, details, stock updates, and audit
movements in one transaction. Reusing the key and same payload returns the
original order; a different payload returns `409`.

QRIS is a manual cashier confirmation only; there is no payment-provider
verification. Logout clears the client-side token. Stateless access tokens
remain valid until expiry, and server-side revocation is not claimed.
