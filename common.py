"""Helpers shared by the CRUD modules: audit log and JSON shapes."""
import json

from sqlalchemy.orm import Session

from app import models


def audit(db: Session, user: models.User, action: str, entity_type: str, entity_id: str | None, details: dict | None = None) -> None:
    db.add(models.AuditLog(
        actor_id=user.id, actor_name=user.full_name, action=action, entity_type=entity_type,
        entity_id=entity_id, details=json.dumps(details, ensure_ascii=False) if details else None,
    ))


def public_user(u: models.User) -> dict:
    return {"id": u.id, "fullName": u.full_name, "username": u.username, "role": u.role,
            "status": u.status, "dateAdded": u.date_added}


def public_product(p: models.Product) -> dict:
    return {"id": p.id, "name": p.name, "category": p.category.name, "price": float(p.price), "stock": p.stock}


def public_customer(c: models.Customer) -> dict:
    return {"id": c.id, "name": c.name, "contact": c.contact, "address": c.address,
            "totalPurchases": float(c.total_purchases), "lastPurchase": c.last_purchase}


def public_batch(b: models.StockBatch) -> dict:
    return {"id": b.id, "productId": b.product_id, "batchCode": b.batch_code,
            "receivedQuantity": b.received_quantity, "remainingQuantity": b.remaining_quantity,
            "receivedAt": b.received_at}


def public_items(sale: models.Sale) -> list[dict]:
    return [{"name": i.product_name, "quantity": i.quantity, "unitPrice": float(i.unit_price)} for i in sale.details]


def public_sale(s: models.Sale) -> dict:
    return {"dbId": s.id, "id": s.sale_code, "customer": s.customer_name, "items": s.item_count,
            "subtotal": float(s.subtotal), "discount": float(s.discount), "total": float(s.total),
            "cashier": s.cashier_name, "date": s.created_at, "status": s.status,
            "paymentMethod": s.payment_method, "voidReason": s.void_reason, "voidedAt": s.voided_at,
            "details": public_items(s)}
