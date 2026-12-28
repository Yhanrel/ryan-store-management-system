"""Registration, login, profile and password reset requests."""
import hashlib
from datetime import datetime

from fastapi import APIRouter, HTTPException, Request
from sqlalchemy import func, select, text
from sqlalchemy.dialects.mysql import insert

from app import models, schemas
from app.crud import users
from app.crud.common import audit, public_user
from app.security import CurrentUser, DbSession, client_hashes, hash_password, make_token, verify_password

router = APIRouter(prefix="/api/v1/auth", tags=["Authentication"])
WINDOW = text("DATE_SUB(NOW(), INTERVAL 15 MINUTE)")


def token_response(user: models.User) -> dict:
    return {"access_token": make_token(user), "token_type": "bearer", "user": public_user(user)}


@router.post("/register", status_code=201)
def register(data: schemas.RegisterInput, db: DbSession):
    # The role is fixed here: nobody can register themselves as Admin.
    user = users.add_user(db, data.username, data.password, data.full_name, "Staff", "Active",
                          "That username is already registered.")
    db.commit()
    return token_response(user)


@router.post("/login")
def login(data: schemas.LoginInput, request: Request, db: DbSession):
    ip_hash, username_hash = client_hashes(request, data.username)
    attempts = models.LoginAttempt
    same = (attempts.ip_hash == ip_hash, attempts.username_hash == username_hash)
    locked_until = db.scalar(select(attempts.locked_until).where(*same))
    ip_failures = db.scalar(select(func.coalesce(func.sum(attempts.failed_attempts), 0)).where(
        attempts.ip_hash == ip_hash, attempts.window_started_at >= WINDOW))
    if (locked_until and locked_until > datetime.now()) or int(ip_failures) >= 20:
        raise HTTPException(429, "Too many unsuccessful sign-in attempts. Try again in 15 minutes.",
                            headers={"Retry-After": "900"})

    user = users.get_by_username(db, data.username)
    if not user or user.status != "Active" or not verify_password(data.password, user.password_hash):
        statement = insert(attempts).values(ip_hash=ip_hash, username_hash=username_hash, failed_attempts=1,
                                            window_started_at=func.now(), locked_until=None)
        old = "window_started_at < DATE_SUB(NOW(), INTERVAL 15 MINUTE)"
        db.execute(statement.on_duplicate_key_update([  # order matters in MySQL
            ("failed_attempts", text(f"IF({old}, 1, failed_attempts + 1)")),
            ("window_started_at", text(f"IF({old}, NOW(), window_started_at)")),
            ("locked_until", text("IF(failed_attempts >= 4, DATE_ADD(NOW(), INTERVAL 15 MINUTE), NULL)")),
        ]))
        db.commit()
        raise HTTPException(401, "Invalid username or password.")

    db.execute(attempts.__table__.delete().where(*same))
    db.commit()
    return token_response(user)


@router.get("/me")
def get_me(user: CurrentUser):
    return {"user": public_user(user)}


@router.put("/me")
def update_me(data: schemas.ProfileInput, user: CurrentUser, db: DbSession):
    # The record to change always comes from the token, never from the request.
    if data.new_password:
        if len(data.new_password) < 12:
            raise HTTPException(422, "New passwords must contain at least 12 characters.")
        if not verify_password(data.current_password, user.password_hash):
            raise HTTPException(422, "The current password is incorrect.")
        user.password_hash = hash_password(data.new_password)
    audit(db, user, "profile.update", "user", str(user.id))
    user.full_name = data.full_name
    db.commit()
    return token_response(user)


@router.post("/password-reset-requests", status_code=202)
def password_reset_request(data: schemas.PasswordResetRequestInput, request: Request, db: DbSession):
    username = data.username.strip()
    ip_hash, _ = client_hashes(request, username)
    table = models.PasswordResetRequest
    recent = db.scalar(select(func.count()).select_from(table).where(
        table.ip_hash == ip_hash, table.created_at >= WINDOW))
    if recent >= 5:
        raise HTTPException(429, "Too many requests. Please try again later.")
    db.add(table(username_input=username, username_hash=hashlib.sha256(username.lower().encode()).hexdigest(),
                 ip_hash=ip_hash))
    db.commit()
    return {"ok": True}
