from typing import Literal

from fastapi import APIRouter, HTTPException

from app import schemas
from app.crud import sales as crud
from app.crud.common import public_sale
from app.security import AdminUser, DbSession, SellerUser

router = APIRouter(prefix="/api/v1", tags=["Sales and Reports"])


@router.get("/sales")
def list_sales(db: DbSession, user: SellerUser):
    return [public_sale(s) for s in crud.list_sales(db, user)]


@router.get("/sales/{sale_code}")
def get_sale(sale_code: str, db: DbSession, user: SellerUser):
    return public_sale(crud.get_sale(db, sale_code, user))


@router.post("/sales", status_code=201)
def create_sale(data: schemas.SaleInput, db: DbSession, user: SellerUser):
    return crud.create_sale(db, data, user)


@router.post("/sales/{sale_code}/void")
def void_sale(sale_code: str, data: schemas.VoidSaleInput, db: DbSession, user: AdminUser):
    if data.sale_id != sale_code:
        raise HTTPException(422, "The sale identifier does not match the request.")
    crud.void_sale(db, sale_code, data.reason, user)
    return {"ok": True}


@router.get("/reports")
def reports(db: DbSession, user: SellerUser, range: Literal["daily", "weekly", "monthly", "yearly"] = "daily"):
    return crud.report(db, user, range)
