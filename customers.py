from fastapi import HTTPException
from sqlalchemy import or_, select
from sqlalchemy.orm import Session

from app import models, schemas
from app.crud.common import audit


def list_customers(db: Session, search: str | None = None, skip: int = 0, limit: int | None = None):
    query = select(models.Customer).where(models.Customer.is_active == 1)
    if search:
        query = query.where(or_(models.Customer.name.contains(search, autoescape=True),
                                models.Customer.contact.contains(search, autoescape=True)))
    return db.scalars(query.order_by(models.Customer.id).offset(skip).limit(limit)).all()


def get_customer(db: Session, customer_id: int) -> models.Customer:
    customer = db.scalar(select(models.Customer).where(
        models.Customer.id == customer_id, models.Customer.is_active == 1))
    if customer is None:
        raise HTTPException(404, "Customer not found.")
    return customer


def create_customer(db: Session, data: schemas.CustomerInput, actor: models.User) -> None:
    customer = models.Customer(name=data.name, contact=data.contact, address=data.address.strip() or None)
    db.add(customer)
    db.flush()
    audit(db, actor, "customer.create", "customer", str(customer.id))
    db.commit()


def update_customer(db: Session, customer_id: int, changes: dict, actor: models.User) -> None:
    customer = get_customer(db, customer_id)
    if "address" in changes:
        changes["address"] = (changes["address"] or "").strip() or None
    for field, value in changes.items():
        setattr(customer, field, value)
    audit(db, actor, "customer.update", "customer", str(customer_id))
    db.commit()


def deactivate_customer(db: Session, customer_id: int, actor: models.User) -> None:
    get_customer(db, customer_id).is_active = 0
    audit(db, actor, "customer.deactivate", "customer", str(customer_id))
    db.commit()
