"""Checkout, voiding and reports. Each write is one database transaction."""
import hashlib
import hmac
import json
import re
import secrets
from datetime import datetime
from decimal import Decimal

from fastapi import HTTPException
from sqlalchemy import func, select, text, update
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app import models, schemas
from app.config import settings
from app.crud.common import audit, public_items

STOCK_CHANGED = "Stock changed during checkout. Refresh and try again."
MAX_STOCK = 4294967295


def _visible(user: models.User):
    """Ownership rule: a cashier only sees their own sales."""
    query = select(models.Sale)
    return query if user.role == "Admin" else query.where(models.Sale.cashier_id == user.id)


def list_sales(db: Session, user: models.User):
    return db.scalars(_visible(user).order_by(models.Sale.created_at.desc(), models.Sale.id.desc()).limit(100)).all()


def get_sale(db: Session, sale_code: str, user: models.User) -> models.Sale:
    sale = db.scalar(_visible(user).where(models.Sale.sale_code == sale_code))
    if sale is None:
        raise HTTPException(404, "Sale not found.")
    return sale


def receipt(db: Session, sale_id: int, replayed: bool = False) -> dict:
    sale = db.get(models.Sale, sale_id, populate_existing=True)
    result = {"id": sale.sale_code, "subtotal": float(sale.subtotal), "discount": float(sale.discount),
              "total": float(sale.total), "customer": sale.customer_name, "cashier": sale.cashier_name,
              "paymentMethod": sale.payment_method, "date": sale.created_at, "items": public_items(sale)}
    if replayed:
        result["replayed"] = True
    return result


def _normalize(data: schemas.SaleInput, customer_id: int | None) -> tuple[dict[int, int], str]:
    quantities: dict[int, int] = {}
    for item in data.items:
        quantities[item.id] = quantities.get(item.id, 0) + item.qty
    ordered = dict(sorted(quantities.items()))
    canonical = {"items": ordered, "customerId": customer_id, "discountCents": int(data.discount * 100),
                 "paymentMethod": data.payment_method}
    return ordered, hashlib.sha256(json.dumps(canonical, sort_keys=True).encode()).hexdigest()


def _by_key(db: Session, data: schemas.SaleInput):
    return db.scalar(select(models.Sale).where(models.Sale.idempotency_key == str(data.idempotency_key)))


def _take_stock(db: Session, product_id: int, quantity: int):
    """Lock the product and deduct from its oldest batches first (FIFO)."""
    product = db.scalar(select(models.Product).where(
        models.Product.id == product_id, models.Product.is_active == 1
    ).with_for_update().execution_options(populate_existing=True))
    if product is None or product.stock < quantity:
        raise HTTPException(409, "A product is unavailable or has insufficient stock. Refresh and review the cart.")
    batches = db.scalars(select(models.StockBatch).where(
        models.StockBatch.product_id == product_id, models.StockBatch.remaining_quantity > 0
    ).order_by(models.StockBatch.received_at, models.StockBatch.id).with_for_update()
        .execution_options(populate_existing=True)).all()
    remaining, allocations = quantity, []
    for batch in batches:
        if remaining <= 0:
            break
        deducted = min(remaining, batch.remaining_quantity)
        batch.remaining_quantity -= deducted
        allocations.append((batch.id, deducted))
        remaining -= deducted
    if remaining:
        raise HTTPException(409, "Batch stock is out of sync. Refresh inventory before completing this sale.")
    changed = db.execute(update(models.Product)
                         .where(models.Product.id == product_id, models.Product.stock >= quantity)
                         .values(stock=models.Product.stock - quantity))
    if changed.rowcount != 1:
        raise HTTPException(409, STOCK_CHANGED)
    return product, allocations


def _check_discount(user: models.User, discount: int, subtotal: int) -> None:
    """Amounts are in centavos."""
    if discount > subtotal:
        raise HTTPException(422, "The discount cannot exceed the subtotal.")
    if user.role == "Cashier":
        limit = settings.cashier_max_discount_percent
        if not re.fullmatch(r"(?:100(?:\.0{1,2})?|[0-9]{1,2}(?:\.[0-9]{1,2})?)", limit):
            raise HTTPException(500, "The store cashier discount setting is invalid.")
        if Decimal(discount) * 100 > Decimal(subtotal) * Decimal(limit):
            raise HTTPException(403, "The discount exceeds the cashier discount limit.")


def _write_sale(db: Session, data: schemas.SaleInput, user: models.User, customer_id: int | None,
                quantities: dict[int, int], request_hash: str) -> int:
    customer = None
    if customer_id is not None:
        customer = db.scalar(select(models.Customer).where(
            models.Customer.id == customer_id, models.Customer.is_active == 1).with_for_update())
        if customer is None:
            raise HTTPException(409, "The selected customer no longer exists.")

    subtotal, total_items, lines = 0, 0, []
    for product_id, quantity in quantities.items():
        product, allocations = _take_stock(db, product_id, quantity)
        unit = int(Decimal(product.price) * 100)  # price comes from the database, not the browser
        subtotal += unit * quantity
        total_items += quantity
        if total_items > 10_000 or subtotal > 999_999_999_999:
            raise HTTPException(409, "The cart exceeds supported transaction limits.")
        lines.append((product, quantity, unit, allocations))

    discount = int(data.discount * 100)
    _check_discount(user, discount, subtotal)
    total = Decimal(subtotal - discount) / 100
    sale = models.Sale(
        sale_code="pending-" + secrets.token_hex(8), customer_id=customer_id,
        customer_name=customer.name if customer else "Walk-in Customer", item_count=total_items,
        subtotal=Decimal(subtotal) / 100, discount=Decimal(discount) / 100, total=total,
        cashier_id=user.id, cashier_name=user.full_name, idempotency_key=str(data.idempotency_key),
        request_hash=request_hash, payment_method=data.payment_method,
    )
    db.add(sale)
    db.flush()
    sale.sale_code = f"SL-{datetime.now():%y%m%d}-{sale.id}"

    for product, quantity, unit, allocations in lines:
        item = models.SaleItem(sale_id=sale.id, product_id=product.id, product_name=product.name,
                               quantity=quantity, unit_price=Decimal(unit) / 100)
        db.add(item)
        db.flush()
        for batch_id, taken in allocations:
            db.add(models.BatchDeduction(sale_id=sale.id, sale_item_id=item.id, batch_id=batch_id, quantity=taken))
        db.add(models.InventoryMovement(
            product_id=product.id, product_name=product.name, movement_type="sale", quantity_change=-quantity,
            reference_sale_id=sale.id, reason="Sale " + sale.sale_code, actor_id=user.id, actor_name=user.full_name))
    if customer:
        customer.total_purchases = models.Customer.total_purchases + total
        customer.last_purchase = func.now()
    audit(db, user, "sale.create", "sale", sale.sale_code,
          {"total": str(total), "paymentMethod": data.payment_method})
    db.commit()
    return sale.id


def create_sale(db: Session, data: schemas.SaleInput, user: models.User) -> dict:
    customer_id = None if data.customer_id == "walkin" else int(data.customer_id)
    if customer_id is not None and customer_id < 1:
        raise HTTPException(422, "Select a valid customer.")
    quantities, request_hash = _normalize(data, customer_id)

    existing = _by_key(db, data)
    if existing:  # same checkout sent twice (double click or retry)
        if not hmac.compare_digest(existing.request_hash, request_hash):
            raise HTTPException(409, "This checkout key was already used for a different cart.")
        return {"ok": True, "sale": receipt(db, existing.id, replayed=True)}

    db.commit()
    try:
        sale_id = _write_sale(db, data, user, customer_id, quantities, request_hash)
    except IntegrityError as exc:
        db.rollback()
        existing = _by_key(db, data)
        if existing and hmac.compare_digest(existing.request_hash, request_hash):
            return {"ok": True, "sale": receipt(db, existing.id, replayed=True)}
        raise HTTPException(409, "The checkout conflicts with an existing transaction.") from exc
    return {"ok": True, "sale": receipt(db, sale_id)}


def void_sale(db: Session, sale_code: str, reason: str, user: models.User) -> None:
    db.commit()
    sale = db.scalar(select(models.Sale).where(models.Sale.sale_code == sale_code)
                     .with_for_update().execution_options(populate_existing=True))
    if sale is None:
        raise HTTPException(404, "Sale not found.")
    if sale.status != "Completed":
        raise HTTPException(409, "Only completed sales can be voided.")

    for item in sale.details:
        if item.product_id is None:
            continue
        product = db.scalar(select(models.Product).where(models.Product.id == item.product_id)
                            .with_for_update().execution_options(populate_existing=True))
        if product is None or product.stock + item.quantity > MAX_STOCK:
            raise HTTPException(409, "Stock cannot be restored safely for this sale.")
        deductions = db.scalars(select(models.BatchDeduction).where(
            models.BatchDeduction.sale_item_id == item.id)).all()
        if deductions:
            batch = models.StockBatch
            for d in deductions:
                changed = db.execute(update(batch).where(
                    batch.id == d.batch_id, batch.remaining_quantity + d.quantity <= batch.received_quantity
                ).values(remaining_quantity=batch.remaining_quantity + d.quantity))
                if changed.rowcount != 1:
                    raise HTTPException(409, "The original stock batch cannot be restored safely.")
            if sum(d.quantity for d in deductions) != item.quantity:
                raise HTTPException(409, "Sale batch records are incomplete; stock was not changed.")
        else:
            db.add(models.StockBatch(
                product_id=item.product_id, batch_code=f"VOID-{sale.id}-{item.id}", received_quantity=item.quantity,
                remaining_quantity=item.quantity, received_at=func.now(), received_by=user.id,
                received_by_name=user.full_name))
        product.stock = models.Product.stock + item.quantity
        db.add(models.InventoryMovement(
            product_id=item.product_id, product_name=item.product_name, movement_type="void",
            quantity_change=item.quantity, reference_sale_id=sale.id, reason=f"Void {sale_code}: {reason}",
            actor_id=user.id, actor_name=user.full_name))

    sale.status, sale.void_reason, sale.voided_by, sale.voided_at = "Voided", reason, user.id, func.now()
    db.flush()
    if sale.customer_id is not None:
        last = db.scalar(select(func.max(models.Sale.created_at)).where(
            models.Sale.customer_id == sale.customer_id, models.Sale.status == "Completed"))
        db.execute(update(models.Customer).where(models.Customer.id == sale.customer_id).values(
            total_purchases=func.greatest(models.Customer.total_purchases - sale.total, 0), last_purchase=last))
    audit(db, user, "sale.void", "sale", sale_code, {"reason": reason})
    try:
        db.commit()
    except IntegrityError as exc:
        raise HTTPException(409, "The sale could not be voided because of a database conflict.") from exc


def report(db: Session, user: models.User, period: str) -> dict:
    start = {
        "daily": "CURDATE()",
        "weekly": "DATE_SUB(CURDATE(), INTERVAL 6 DAY)",
        "monthly": "DATE_FORMAT(CURDATE(), '%Y-%m-01')",
        "yearly": "MAKEDATE(YEAR(CURDATE()), 1)",
    }[period]  # fixed SQL fragments only, never user input
    sale = models.Sale
    query = select(func.coalesce(func.sum(sale.total), 0), func.count(), func.coalesce(func.sum(sale.item_count), 0),
                   func.coalesce(func.avg(sale.total), 0)).where(sale.status == "Completed",
                                                                 sale.created_at >= text(start))
    if user.role != "Admin":
        query = query.where(sale.cashier_id == user.id)
    total, count, items, average = db.execute(query).one()
    return {"range": period, "totalSales": float(total), "transactions": int(count), "itemsSold": int(items),
            "averageSale": float(average)}


def top_seller(db: Session) -> dict | None:
    item, sale = models.SaleItem, models.Sale
    sold = func.sum(item.quantity).label("quantity_sold")
    row = db.execute(select(item.product_name, sold).join(sale, sale.id == item.sale_id)
                     .where(sale.status == "Completed").group_by(item.product_id, item.product_name)
                     .order_by(sold.desc(), item.product_name).limit(1)).first()
    return {"name": row.product_name, "quantitySold": int(row.quantity_sold)} if row else None
