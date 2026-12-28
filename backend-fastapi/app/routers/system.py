from fastapi import APIRouter
from sqlalchemy import select, text

from app import models
from app.crud import common, customers, products, sales, users
from app.security import CurrentUser, DbSession

router = APIRouter(prefix="/api/v1", tags=["System"])


@router.get("/health")
def health(db: DbSession):
    db.execute(text("SELECT 1"))
    return {"status": "ok", "database": "connected"}


@router.get("/bootstrap")
def bootstrap(user: CurrentUser, db: DbSession):
    """Everything the web pages need on load, limited by the user's role."""
    seller = user.role in ("Admin", "Cashier")
    admin = user.role == "Admin"
    return {
        "user": common.public_user(user),
        "products": [common.public_product(p) for p in products.list_products(db)],
        "stockBatches": [common.public_batch(b) for b in products.list_batches(db)],
        "topSeller": sales.top_seller(db),
        "customers": [common.public_customer(c) for c in customers.list_customers(db)] if seller else [],
        "sales": [common.public_sale(s) for s in sales.list_sales(db, user)] if seller else [],
        "categories": db.scalars(select(models.Category.name).order_by(models.Category.name)).all(),
        "users": [common.public_user(u) for u in users.list_users(db)] if admin else [],
        "resetRequests": users.pending_resets(db) if admin else [],
        "auditLogs": users.audit_logs(db) if admin else [],
    }
