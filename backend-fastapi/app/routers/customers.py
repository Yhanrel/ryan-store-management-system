from fastapi import APIRouter, Query

from app import schemas
from app.crud import customers as crud
from app.crud.common import public_customer
from app.security import AdminUser, DbSession, SellerUser

router = APIRouter(prefix="/api/v1/customers", tags=["Customers"])


@router.get("")
def list_customers(db: DbSession, _: SellerUser, search: str | None = None,
                   skip: int = Query(0, ge=0), limit: int | None = Query(None, ge=1, le=100)):
    return [public_customer(c) for c in crud.list_customers(db, search, skip, limit)]


@router.get("/{customer_id}")
def get_customer(customer_id: int, db: DbSession, _: SellerUser):
    return public_customer(crud.get_customer(db, customer_id))


@router.post("", status_code=201)
def create_customer(data: schemas.CustomerInput, db: DbSession, user: SellerUser):
    crud.create_customer(db, data, user)
    return {"ok": True}


@router.put("/{customer_id}")
def replace_customer(customer_id: int, data: schemas.CustomerInput, db: DbSession, user: SellerUser):
    crud.update_customer(db, customer_id, data.model_dump(include={"name", "contact", "address"}), user)
    return {"ok": True}


@router.patch("/{customer_id}")
def patch_customer(customer_id: int, data: schemas.CustomerPatch, db: DbSession, user: SellerUser):
    crud.update_customer(db, customer_id, data.model_dump(exclude_unset=True, exclude_none=True), user)
    return {"ok": True}


@router.delete("/{customer_id}")
def delete_customer(customer_id: int, db: DbSession, user: AdminUser):
    crud.deactivate_customer(db, customer_id, user)
    return {"ok": True}
