from datetime import date, datetime

from fastapi import HTTPException
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app import models, schemas
from app.crud.common import audit

MAX_STOCK = 4294967295
DUPLICATE_BATCH = "That batch number already exists for this product."


def list_products(db: Session, search: str | None = None, skip: int = 0, limit: int | None = None):
    query = select(models.Product).where(models.Product.is_active == 1)
    if search:
        query = query.where(models.Product.name.contains(search, autoescape=True))
    return db.scalars(query.order_by(models.Product.id).offset(skip).limit(limit)).all()


def get_product(db: Session, product_id: int, lock: bool = False) -> models.Product:
    query = select(models.Product).where(models.Product.id == product_id, models.Product.is_active == 1)
    if lock:
        query = query.with_for_update().execution_options(populate_existing=True)
    product = db.scalar(query)
    if product is None:
        raise HTTPException(404, "Product not found.")
    return product


def category_named(db: Session, name: str) -> models.Category:
    category = db.scalar(select(models.Category).where(models.Category.name == name))
    if category is None:
        raise HTTPException(422, "Select a valid product category.")
    return category


def _add_batch(db: Session, product: models.Product, code: str, quantity: int, received_on: date,
               actor: models.User, movement: str, reason: str) -> models.StockBatch:
    batch = models.StockBatch(
        product_id=product.id, batch_code=code, received_quantity=quantity, remaining_quantity=quantity,
        received_at=datetime.combine(received_on, datetime.min.time()),
        received_by=actor.id, received_by_name=actor.full_name,
    )
    db.add(batch)
    try:
        db.flush()
    except IntegrityError as exc:
        raise HTTPException(409, DUPLICATE_BATCH) from exc
    db.add(models.InventoryMovement(
        product_id=product.id, product_name=product.name, movement_type=movement, quantity_change=quantity,
        reason=reason + code, actor_id=actor.id, actor_name=actor.full_name,
    ))
    return batch


def create_product(db: Session, data: schemas.ProductInput, actor: models.User) -> None:
    if data.stock and not data.batch_code:
        raise HTTPException(422, "A batch number is required when initial stock is greater than zero.")
    category = category_named(db, data.category)
    product = models.Product(name=data.name, category_id=category.id, price=data.price, stock=data.stock)
    db.add(product)
    db.flush()
    if data.stock:
        _add_batch(db, product, data.batch_code, data.stock, data.received_on or date.today(), actor,
                   "initial", "Initial stock batch ")
    audit(db, actor, "product.create", "product", str(product.id), {"name": data.name})
    db.commit()


def update_product(db: Session, product_id: int, changes: dict, actor: models.User) -> None:
    """Used by both PUT (all fields) and PATCH (some fields)."""
    category = changes.pop("category", None)
    if category is not None:
        changes["category_id"] = category_named(db, category).id
    product = get_product(db, product_id)
    for field, value in changes.items():
        setattr(product, field, value)
    audit(db, actor, "product.update", "product", str(product_id), {"name": product.name})
    db.commit()


def deactivate_product(db: Session, product_id: int, actor: models.User) -> None:
    get_product(db, product_id).is_active = 0
    audit(db, actor, "product.deactivate", "product", str(product_id))
    db.commit()


def list_batches(db: Session, product_id: int | None = None):
    query = select(models.StockBatch).order_by(
        models.StockBatch.product_id, models.StockBatch.received_at, models.StockBatch.id)
    if product_id is not None:
        query = query.where(models.StockBatch.product_id == product_id)
    return db.scalars(query).all()


def receive_batch(db: Session, data: schemas.BatchInput, actor: models.User) -> None:
    db.commit()
    product = get_product(db, data.product_id, lock=True)
    if product.stock + data.quantity > MAX_STOCK:
        raise HTTPException(409, "The received quantity exceeds the maximum supported stock.")
    batch = _add_batch(db, product, data.batch_code, data.quantity, data.received_on, actor,
                       "adjustment", "Received batch ")
    product.stock = models.Product.stock + data.quantity
    audit(db, actor, "inventory.batch-receive", "stock-batch", str(batch.id))
    db.commit()
