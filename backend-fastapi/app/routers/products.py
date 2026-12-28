from fastapi import APIRouter, Query

from app import schemas
from app.crud import products as crud
from app.crud.common import public_batch, public_product
from app.security import AdminUser, CurrentUser, DbSession

router = APIRouter(prefix="/api/v1", tags=["Products and Inventory"])


@router.get("/products")
def list_products(db: DbSession, _: CurrentUser, search: str | None = None,
                  skip: int = Query(0, ge=0), limit: int | None = Query(None, ge=1, le=100)):
    return [public_product(p) for p in crud.list_products(db, search, skip, limit)]


@router.get("/products/{product_id}")
def get_product(product_id: int, db: DbSession, _: CurrentUser):
    return public_product(crud.get_product(db, product_id))


@router.post("/products", status_code=201)
def create_product(data: schemas.ProductInput, db: DbSession, user: AdminUser):
    crud.create_product(db, data, user)
    return {"ok": True}


@router.put("/products/{product_id}")
def replace_product(product_id: int, data: schemas.ProductInput, db: DbSession, user: AdminUser):
    crud.update_product(db, product_id, data.model_dump(include={"name", "category", "price"}), user)
    return {"ok": True}


@router.patch("/products/{product_id}")
def patch_product(product_id: int, data: schemas.ProductPatch, db: DbSession, user: AdminUser):
    crud.update_product(db, product_id, data.model_dump(exclude_unset=True, exclude_none=True), user)
    return {"ok": True}


@router.delete("/products/{product_id}")
def delete_product(product_id: int, db: DbSession, user: AdminUser):
    crud.deactivate_product(db, product_id, user)
    return {"ok": True}


@router.get("/inventory/batches")
def list_batches(db: DbSession, _: CurrentUser, product_id: int | None = None):
    return [public_batch(b) for b in crud.list_batches(db, product_id)]


@router.post("/inventory/batches", status_code=201)
def receive_batch(data: schemas.BatchInput, db: DbSession, user: AdminUser):
    crud.receive_batch(db, data, user)
    return {"ok": True}
