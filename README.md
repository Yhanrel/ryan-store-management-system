# RYAN Store Management System

ITE 315 final project: a PHP/JavaScript web frontend connected to a Python **FastAPI** REST API with a **MySQL** database, all run with Docker Compose.

- [Architecture](documentation/ARCHITECTURE.md) · [ERD](documentation/ERD.md) · [API endpoints](documentation/API.md)
- Video walkthrough: see the [`video/`](video/) folder

## Requirements

Docker Desktop. An internet connection (the pages load Bootstrap and jQuery from a CDN). Ports 8000 and 8080 must be free.

## Run

```powershell
Copy-Item .env.example .env      # edit the three values (letters and numbers only)
docker compose up -d --build     # creates the tables automatically (alembic upgrade head)
docker compose exec api python scripts/create_admin.py
```

Optional sample products:

```powershell
docker compose exec db sh -c 'mysql -uroot -p$MYSQL_ROOT_PASSWORD < /sample_data.sql'
```

| What | Address |
|---|---|
| Web app | http://localhost:8080 |
| Swagger UI | http://127.0.0.1:8000/docs |
| Health check | http://127.0.0.1:8000/api/v1/health |

Stop with `docker compose down`. Adding `-v` also **deletes the database**.

## Test accounts (fictitious)

- Admin: create it with `create_admin.py` (password of 12+ characters).
- Staff: register on the login page. An admin can change the role to Cashier.

## Postman

Import `postman/RYAN-Store.postman_collection.json`. Create the admin account with username `demo_admin`, set the collection variables `admin_password`, `staff_password` and `cashier_password` (12+ characters each), then run the collection in order. "Register staff" succeeds only the first time on a database.

## Database changes

Models are in `backend-fastapi/app/models.py`. After changing one:

```powershell
docker compose exec api alembic revision --autogenerate -m "describe the change"
docker compose exec api alembic upgrade head
```

The first command writes the file inside the container; copy it into `backend-fastapi/migrations/versions/` with `docker compose cp api:/app/migrations/versions/. backend-fastapi/migrations/versions/`.

`database/schema.sql` is the equivalent plain SQL setup script.

## Tests

The tests need a MySQL user that can create `ryan_store_api_test`. From `backend-fastapi/`, with the `RYAN_DB_*` variables and a 32+ character `RYAN_JWT_SECRET` set:

```powershell
$env:RYAN_TEST_DB_NAME="ryan_store_api_test"
python -m pip install -r requirements.txt
python -m pytest -q
```

## Troubleshooting

- "Cannot connect to the store API": run `docker compose ps`, then `docker compose logs api`.
- 503 on the health check: check the values in `.env`. If you changed the database passwords after the first run, the old database keeps the old ones.
- Port already in use: stop XAMPP or the other program using 8000 or 8080.
