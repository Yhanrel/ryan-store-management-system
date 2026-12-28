# Deployment and database operations

The existing PHP UI is served by Apache, while FastAPI runs as a separate application service and connects to the new `ryan_store_api` database. 

## Database installation

1. Back up any existing databases.
2. Import `database/schema.sql` into MySQL as a database administrator. This creates `ryan_store_api`, its relations/indexes, and category rows.
3. Create a dedicated MySQL service account and grant it access only to `ryan_store_api`. Do not use root for production.
4. Optionally import `database/sample_data.sql` for example products and one sample customer. No user or sales records are seeded.
5. Copy `backend-fastapi/.env.example` to `backend-fastapi/.env`; set the database connection, CORS origin list, cashier discount limit, and a high-entropy JWT secret (32+ characters).
6. Install `backend-fastapi/requirements.txt`, run `uvicorn app.main:app --host 127.0.0.1 --port 8000` from `backend-fastapi/`, then create an administrator with `python scripts/create_admin.py`.
7. Serve the `frontend` folder through Apache and verify `/api/v1/health`, `/docs`, frontend sign-in, CRUD workflows, and an actual sale/void using the new database.

Never expose the API's `.env`, source folder, or schema files via Apache. Root `.htaccess` denies direct requests to `backend-fastapi/`, `.env*`, and SQL files. Configure equivalent restrictions if using another web server.

## Production settings

- Set `RYAN_ENV=production`; the API rejects root or passwordless MySQL credentials in production.
- Use HTTPS for the frontend and API; configure `RYAN_CORS_ORIGINS` with the exact deployed frontend origin(s), without wildcards.
- Use a dedicated API process manager/service, restrict the API listener to trusted networks, and rotate secrets using an operational key-rotation procedure.
- Back up MySQL routinely, encrypt backups, restrict access, and test restore in a non-production database. JSON restore accepts only the versioned app backup format and table/column allow-lists.
- JWTs expire after 30 minutes by default. Client logout clears the tab's token; a token copied elsewhere remains valid until expiry.
- Login attempts and password reset requests are rate limited. Reset operations are administrator-mediated; verify identity out of band.
- All sale checkout writes, batch deductions, inventory updates, and sale void restores run in database transactions. A unique idempotency key prevents duplicate checkout writes.

## Testing

Set `RYAN_TEST_DB_NAME=ryan_store_api_test` and configure MySQL credentials in the environment. The integration suite installs the schema only in that dedicated database. Never set the test database name to `ryan_store_api`.

See [README.md](../README.md) for local Windows/XAMPP commands and [API.md](./API.md) for endpoint details.
