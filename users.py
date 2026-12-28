from fastapi import HTTPException
from sqlalchemy import func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app import models, schemas
from app.crud.common import audit
from app.security import hash_password


def get_by_username(db: Session, username: str) -> models.User | None:
    return db.scalar(select(models.User).where(models.User.username == username))


def list_users(db: Session):
    return db.scalars(select(models.User).order_by(models.User.id)).all()


def add_user(db: Session, username: str, password: str, full_name: str, role: str, status: str, duplicate: str) -> models.User:
    """Insert a user (not committed yet)."""
    user = models.User(username=username, password_hash=hash_password(password), full_name=full_name,
                       role=role, status=status)
    db.add(user)
    try:
        db.flush()
    except IntegrityError as exc:
        raise HTTPException(409, duplicate) from exc
    db.refresh(user)
    return user


def create_user(db: Session, data: schemas.UserInput, actor: models.User) -> None:
    if len(data.password) < 12:
        raise HTTPException(422, "New passwords must contain at least 12 characters.")
    user = add_user(db, data.username, data.password, data.full_name, data.role, data.status,
                    "Username already exists. Please choose another.")
    audit(db, actor, "user.create", "user", str(user.id), {"role": data.role})
    db.commit()


def _lock_user(db: Session, user_id: int) -> models.User:
    user = db.scalar(select(models.User).where(models.User.id == user_id).with_for_update()
                     .execution_options(populate_existing=True))
    if user is None:
        raise HTTPException(404, "User not found.")
    return user


def _keep_one_admin(db: Session) -> None:
    admins = db.scalars(select(models.User.id).where(models.User.role == "Admin", models.User.status == "Active")
                        .with_for_update()).all()
    if len(admins) <= 1:
        raise HTTPException(422, "At least one active administrator account must remain.")


def update_user(db: Session, user_id: int, data: schemas.UserInput, actor: models.User) -> None:
    if data.password and len(data.password) < 12:
        raise HTTPException(422, "Passwords must contain at least 12 characters.")
    db.commit()  # end the read transaction so the locks below see current data
    user = _lock_user(db, user_id)
    if user.role == "Admin" and user.status == "Active" and (data.role != "Admin" or data.status != "Active"):
        _keep_one_admin(db)
    user.full_name, user.username, user.role, user.status = data.full_name, data.username, data.role, data.status
    if data.password:
        user.password_hash = hash_password(data.password)
    audit(db, actor, "user.update", "user", str(user_id), {"role": data.role, "status": data.status})
    try:
        db.commit()
    except IntegrityError as exc:
        raise HTTPException(409, "Username already exists. Please choose another.") from exc


def deactivate_user(db: Session, user_id: int, actor: models.User) -> None:
    if user_id == actor.id:
        raise HTTPException(422, "You cannot deactivate your own account.")
    db.commit()
    user = _lock_user(db, user_id)
    if user.role == "Admin" and user.status == "Active":
        _keep_one_admin(db)
    if user.status == "Inactive":
        raise HTTPException(409, "User is already inactive.")
    user.status = "Inactive"
    audit(db, actor, "user.deactivate", "user", str(user_id))
    db.commit()


def pending_resets(db: Session) -> list[dict]:
    rows = db.scalars(select(models.PasswordResetRequest).where(models.PasswordResetRequest.status == "Pending")
                      .order_by(models.PasswordResetRequest.created_at).limit(100))
    return [{"id": r.id, "username": r.username_input, "status": r.status, "createdAt": r.created_at} for r in rows]


def resolve_reset(db: Session, request_id: int, password: str, actor: models.User) -> None:
    db.commit()
    reset = db.scalar(select(models.PasswordResetRequest).where(
        models.PasswordResetRequest.id == request_id, models.PasswordResetRequest.status == "Pending"
    ).with_for_update())
    if reset is None:
        raise HTTPException(404, "Password reset request not found or already resolved.")
    account = db.scalar(select(models.User).where(func.lower(models.User.username) == func.lower(reset.username_input))
                        .limit(1).with_for_update())
    if account:
        account.password_hash = hash_password(password)
    reset.status, reset.resolved_by, reset.resolved_at = "Resolved", actor.id, func.now()
    audit(db, actor, "password-reset.resolve", "password-reset-request", str(request_id))
    db.commit()


def audit_logs(db: Session) -> list[dict]:
    rows = db.scalars(select(models.AuditLog).order_by(models.AuditLog.id.desc()).limit(100))
    return [{"actor": r.actor_name, "action": r.action, "entityType": r.entity_type,
             "entityId": r.entity_id, "createdAt": r.created_at} for r in rows]
