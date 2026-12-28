# Architecture and data flow

```mermaid
flowchart LR
  Browser["Browser"] -->|"pages :8080"| Web["web container: PHP + Apache"]
  Browser -->|"REST + JSON + Bearer JWT :8000"| API["api container: FastAPI"]
  API -->|"SQLAlchemy :3306"| DB[("db container: MySQL 8.4")]
```

The browser never connects to MySQL.

## Inside the API (`backend-fastapi/app`)

| File or folder | Responsibility |
|---|---|
| `main.py` | Creates the app, CORS, error handlers, includes routers |
| `config.py` | Settings from environment variables |
| `database.py` | Engine, session, `get_db` |
| `models.py` | SQLAlchemy models (tables) |
| `schemas.py` | Pydantic request validation |
| `security.py` | bcrypt, JWT, current user, role checks |
| `routers/` | HTTP endpoints |
| `crud/` | Database work and business rules |
| `../migrations/` | Alembic migrations |

## One request: completing a sale

`script.js` → `POST /api/v1/sales` → `routers/sales.py` checks the token and role → `schemas.SaleInput` validates the body → `crud/sales.py` locks stock, deducts the oldest batches, saves the sale and commits → JSON receipt → the page updates.
