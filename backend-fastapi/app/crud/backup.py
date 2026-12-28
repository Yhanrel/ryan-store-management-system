import json
from datetime import date, datetime, timezone

from fastapi import HTTPException
from sqlalchemy import select, text
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app import models
from app.crud.common import audit

# Parents first, so rows can be restored in this order.
BACKUP_TABLES = tuple(f"ryan_sms_{name}" for name in (
    "categories", "users", "customers", "products", "stock_batches", "sales", "sale_items",
    "sale_batch_deductions", "inventory_movements", "audit_logs", "login_attempts", "password_reset_requests"))


def export(db: Session) -> tuple[dict, str]:
    tables = {}
    for name in BACKUP_TABLES:
        table = models.Base.metadata.tables[name]
        tables[name] = [dict(row) for row in db.execute(select(table)).mappings()]
    backup = {"format": "ryan-store-backup-v1", "createdAt": datetime.now(timezone.utc).isoformat(), "tables": tables}
    return json.loads(json.dumps(backup, default=str)), f"ryan_store_backup_{date.today().isoformat()}.json"


def restore(db: Session, raw: bytes, filename: str, user: models.User) -> None:
    try:
        contents = json.loads(raw)
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise HTTPException(422, "The backup file is not valid JSON.") from exc
    if (not isinstance(contents, dict) or contents.get("format") != "ryan-store-backup-v1"
            or not isinstance(contents.get("tables"), dict)):
        raise HTTPException(422, "This is not a valid RYAN Store backup.")
    data = contents["tables"]
    if set(data) != set(BACKUP_TABLES) or any(
            not isinstance(data[t], list) or len(data[t]) > 100_000 for t in BACKUP_TABLES):
        raise HTTPException(422, "The backup contains unsupported or invalid table data.")

    db.commit()
    tables = models.Base.metadata.tables
    with db.get_bind().connect() as connection:  # one connection, so the FK setting stays with it
        try:
            connection.execute(text("SET FOREIGN_KEY_CHECKS = 0"))
            for name in reversed(BACKUP_TABLES):
                connection.execute(tables[name].delete())
            for name in BACKUP_TABLES:
                columns = set(tables[name].columns.keys())
                for record in data[name]:
                    if not isinstance(record, dict) or not record or not set(record) <= columns:
                        raise HTTPException(422, f"Invalid backup rows found in {name}.")
                    connection.execute(tables[name].insert().values(**record))
            with Session(bind=connection, join_transaction_mode="rollback_only") as session:
                audit(session, user, "system.restore", "system", "database", {"filename": filename})
                session.flush()
            connection.commit()
        except IntegrityError as exc:
            connection.rollback()
            raise HTTPException(422, "The backup contains conflicting or invalid records.") from exc
        except Exception:
            connection.rollback()
            raise
        finally:
            connection.execute(text("SET FOREIGN_KEY_CHECKS = 1"))
            connection.commit()
