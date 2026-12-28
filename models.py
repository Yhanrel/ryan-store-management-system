"""ORM models. Each class is one MySQL table (same structure as database/schema.sql)."""
from datetime import datetime

from sqlalchemy import CHAR, DECIMAL, Enum, ForeignKey, Index, String, Text, UniqueConstraint, text
from sqlalchemy.dialects.mysql import BIGINT, DATETIME, INTEGER, SMALLINT, TINYINT
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base

UInt = INTEGER(unsigned=True)
UBig = BIGINT(unsigned=True)
Money = DECIMAL(12, 2)
NOW = text("CURRENT_TIMESTAMP")


def pk(kind=UInt):
    return mapped_column(kind, primary_key=True, autoincrement=True)


def fk(target: str, kind=UInt, nullable=False, ondelete=None):
    return mapped_column(kind, ForeignKey(target, ondelete=ondelete), nullable=nullable)


def created():
    return mapped_column(DATETIME, nullable=False, server_default=NOW)


class User(Base):
    __tablename__ = "ryan_sms_users"
    id: Mapped[int] = pk()
    username: Mapped[str] = mapped_column(String(80), unique=True)
    password_hash: Mapped[str] = mapped_column(String(255))
    full_name: Mapped[str] = mapped_column(String(150))
    role: Mapped[str] = mapped_column(Enum("Admin", "Cashier", "Staff"), server_default="Staff")
    status: Mapped[str] = mapped_column(Enum("Active", "Inactive"), server_default="Active")
    date_added: Mapped[datetime] = created()


class Category(Base):
    __tablename__ = "ryan_sms_categories"
    id: Mapped[int] = pk()
    name: Mapped[str] = mapped_column(String(100), unique=True)


class Product(Base):
    __tablename__ = "ryan_sms_products"
    id: Mapped[int] = pk()
    name: Mapped[str] = mapped_column(String(180))
    category_id: Mapped[int] = fk("ryan_sms_categories.id")
    price: Mapped[float] = mapped_column(Money)
    stock: Mapped[int] = mapped_column(UInt, server_default=text("0"))
    is_active: Mapped[int] = mapped_column(TINYINT(1), server_default=text("1"))
    created_at: Mapped[datetime] = created()
    updated_at: Mapped[datetime] = mapped_column(
        DATETIME, nullable=False, server_default=text("CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP")
    )
    category: Mapped[Category] = relationship(lazy="joined")


class Customer(Base):
    __tablename__ = "ryan_sms_customers"
    id: Mapped[int] = pk()
    name: Mapped[str] = mapped_column(String(150))
    contact: Mapped[str] = mapped_column(String(40))
    address: Mapped[str | None] = mapped_column(String(500))
    total_purchases: Mapped[float] = mapped_column(Money, server_default=text("0"))
    last_purchase: Mapped[datetime | None] = mapped_column(DATETIME)
    is_active: Mapped[int] = mapped_column(TINYINT(1), server_default=text("1"))
    created_at: Mapped[datetime] = created()


class Sale(Base):
    __tablename__ = "ryan_sms_sales"
    id: Mapped[int] = pk(UBig)
    sale_code: Mapped[str] = mapped_column(String(40), unique=True)
    customer_id: Mapped[int | None] = fk("ryan_sms_customers.id", nullable=True, ondelete="SET NULL")
    customer_name: Mapped[str] = mapped_column(String(150))
    item_count: Mapped[int] = mapped_column(UInt)
    subtotal: Mapped[float] = mapped_column(Money)
    discount: Mapped[float] = mapped_column(Money, server_default=text("0"))
    total: Mapped[float] = mapped_column(Money)
    cashier_id: Mapped[int | None] = fk("ryan_sms_users.id", nullable=True, ondelete="SET NULL")
    cashier_name: Mapped[str] = mapped_column(String(150))
    idempotency_key: Mapped[str] = mapped_column(CHAR(36))
    request_hash: Mapped[str] = mapped_column(CHAR(64))
    status: Mapped[str] = mapped_column(Enum("Completed", "Voided"), server_default="Completed")
    payment_method: Mapped[str] = mapped_column(Enum("Cash", "Card", "Mobile Wallet", "Other"), server_default="Cash")
    void_reason: Mapped[str | None] = mapped_column(String(500))
    voided_by: Mapped[int | None] = fk("ryan_sms_users.id", nullable=True, ondelete="SET NULL")
    voided_at: Mapped[datetime | None] = mapped_column(DATETIME)
    created_at: Mapped[datetime] = created()
    details: Mapped[list["SaleItem"]] = relationship(order_by="SaleItem.id", lazy="selectin", viewonly=True)
    __table_args__ = (
        UniqueConstraint("idempotency_key", name="uq_ryan_sms_sales_idempotency"),
        Index("idx_ryan_sms_sales_created_at", "created_at"),
        Index("idx_ryan_sms_sales_cashier_created", "cashier_id", "created_at"),
    )


class SaleItem(Base):
    __tablename__ = "ryan_sms_sale_items"
    id: Mapped[int] = pk(UBig)
    sale_id: Mapped[int] = fk("ryan_sms_sales.id", UBig, ondelete="CASCADE")
    product_id: Mapped[int | None] = fk("ryan_sms_products.id", nullable=True, ondelete="SET NULL")
    product_name: Mapped[str] = mapped_column(String(180))
    quantity: Mapped[int] = mapped_column(UInt)
    unit_price: Mapped[float] = mapped_column(Money)


class StockBatch(Base):
    __tablename__ = "ryan_sms_stock_batches"
    id: Mapped[int] = pk(UBig)
    product_id: Mapped[int] = fk("ryan_sms_products.id")
    batch_code: Mapped[str] = mapped_column(String(80))
    received_quantity: Mapped[int] = mapped_column(UInt)
    remaining_quantity: Mapped[int] = mapped_column(UInt)
    received_at: Mapped[datetime] = mapped_column(DATETIME)
    received_by: Mapped[int | None] = fk("ryan_sms_users.id", nullable=True, ondelete="SET NULL")
    received_by_name: Mapped[str] = mapped_column(String(150))
    created_at: Mapped[datetime] = created()
    __table_args__ = (
        UniqueConstraint("product_id", "batch_code", name="uq_ryan_sms_batch_product_code"),
        Index("idx_ryan_sms_batches_fifo", "product_id", "received_at", "id"),
    )


class BatchDeduction(Base):
    __tablename__ = "ryan_sms_sale_batch_deductions"
    id: Mapped[int] = pk(UBig)
    sale_id: Mapped[int] = fk("ryan_sms_sales.id", UBig, ondelete="CASCADE")
    sale_item_id: Mapped[int] = fk("ryan_sms_sale_items.id", UBig, ondelete="CASCADE")
    batch_id: Mapped[int] = fk("ryan_sms_stock_batches.id", UBig)
    quantity: Mapped[int] = mapped_column(UInt)


class InventoryMovement(Base):
    __tablename__ = "ryan_sms_inventory_movements"
    id: Mapped[int] = pk(UBig)
    product_id: Mapped[int | None] = fk("ryan_sms_products.id", nullable=True, ondelete="SET NULL")
    product_name: Mapped[str] = mapped_column(String(180))
    movement_type: Mapped[str] = mapped_column(Enum("initial", "adjustment", "sale", "void"))
    quantity_change: Mapped[int] = mapped_column(BIGINT)
    reference_sale_id: Mapped[int | None] = fk("ryan_sms_sales.id", UBig, nullable=True, ondelete="SET NULL")
    reason: Mapped[str] = mapped_column(String(500))
    actor_id: Mapped[int | None] = fk("ryan_sms_users.id", nullable=True, ondelete="SET NULL")
    actor_name: Mapped[str] = mapped_column(String(150))
    created_at: Mapped[datetime] = created()
    __table_args__ = (
        Index("idx_ryan_sms_movements_product_created", "product_id", "created_at"),
        Index("idx_ryan_sms_movements_sale", "reference_sale_id"),
    )


class AuditLog(Base):
    __tablename__ = "ryan_sms_audit_logs"
    id: Mapped[int] = pk(UBig)
    actor_id: Mapped[int | None] = fk("ryan_sms_users.id", nullable=True, ondelete="SET NULL")
    actor_name: Mapped[str] = mapped_column(String(150))
    action: Mapped[str] = mapped_column(String(80))
    entity_type: Mapped[str] = mapped_column(String(60))
    entity_id: Mapped[str | None] = mapped_column(String(80))
    details: Mapped[str | None] = mapped_column(Text)
    created_at: Mapped[datetime] = created()
    __table_args__ = (
        Index("idx_ryan_sms_audit_created", "created_at"),
        Index("idx_ryan_sms_audit_entity", "entity_type", "entity_id"),
    )


class LoginAttempt(Base):
    __tablename__ = "ryan_sms_login_attempts"
    ip_hash: Mapped[str] = mapped_column(CHAR(64), primary_key=True)
    username_hash: Mapped[str] = mapped_column(CHAR(64), primary_key=True)
    failed_attempts: Mapped[int] = mapped_column(SMALLINT(unsigned=True), server_default=text("0"))
    window_started_at: Mapped[datetime] = mapped_column(DATETIME)
    locked_until: Mapped[datetime | None] = mapped_column(DATETIME)
    __table_args__ = (Index("idx_ryan_sms_login_attempt_window", "window_started_at"),)


class PasswordResetRequest(Base):
    __tablename__ = "ryan_sms_password_reset_requests"
    id: Mapped[int] = pk(UBig)
    username_input: Mapped[str] = mapped_column(String(80))
    username_hash: Mapped[str] = mapped_column(CHAR(64))
    ip_hash: Mapped[str] = mapped_column(CHAR(64))
    status: Mapped[str] = mapped_column(Enum("Pending", "Resolved"), server_default="Pending")
    created_at: Mapped[datetime] = created()
    resolved_by: Mapped[int | None] = fk("ryan_sms_users.id", nullable=True, ondelete="SET NULL")
    resolved_at: Mapped[datetime | None] = mapped_column(DATETIME)
    __table_args__ = (
        Index("idx_ryan_sms_reset_status_created", "status", "created_at"),
        Index("idx_ryan_sms_reset_ip_created", "ip_hash", "created_at"),
    )
