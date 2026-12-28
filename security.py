"""Password hashing, JWT tokens, and the authentication / role dependencies."""
import hashlib
import hmac
from datetime import datetime, timedelta, timezone
from typing import Annotated

import bcrypt
from fastapi import Depends, HTTPException, Request
from fastapi.security import OAuth2PasswordBearer
from jose import JWTError, jwt
from sqlalchemy.orm import Session

from app.config import settings
from app.database import get_db
from app.models import User

ALGORITHM = "HS256"
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/v1/auth/login")
DbSession = Annotated[Session, Depends(get_db)]


def hash_password(password: str) -> str:
    if len(password.encode()) > 72:
        raise HTTPException(422, "Passwords must be no more than 72 UTF-8 bytes.")
    return bcrypt.hashpw(password.encode(), bcrypt.gensalt(rounds=12)).decode("ascii")


def verify_password(password: str, password_hash: str) -> bool:
    try:
        return bcrypt.checkpw(password.encode(), password_hash.encode("ascii"))
    except (ValueError, TypeError):
        return False


def _fingerprint(password_hash: str) -> str:
    return hashlib.sha256(password_hash.encode("ascii")).hexdigest()


def make_token(user: User) -> str:
    now = datetime.now(timezone.utc)
    claims = {
        "sub": str(user.id),
        "pwd": _fingerprint(user.password_hash),  # old tokens stop working after a password change
        "iat": now,
        "exp": now + timedelta(minutes=settings.jwt_expire_minutes),
    }
    return jwt.encode(claims, settings.jwt_secret, algorithm=ALGORITHM)


def client_hashes(request: Request, username: str) -> tuple[str, str]:
    remote = request.client.host if request.client else "unknown"

    def digest(value: str) -> str:
        return hmac.new(settings.jwt_secret.encode(), value.encode(), hashlib.sha256).hexdigest()

    return digest(remote), digest(username.strip().lower())


def current_user(token: Annotated[str, Depends(oauth2_scheme)], db: DbSession) -> User:
    unauthorized = HTTPException(
        401, "Your sign-in is invalid or has expired. Please sign in again.", headers={"WWW-Authenticate": "Bearer"}
    )
    try:
        payload = jwt.decode(token, settings.jwt_secret, algorithms=[ALGORITHM])
    except JWTError as exc:
        raise unauthorized from exc
    subject = str(payload.get("sub", ""))
    if not subject.isdigit():
        raise unauthorized
    user = db.get(User, int(subject))
    if (
        user is None
        or user.status != "Active"
        or not hmac.compare_digest(str(payload.get("pwd", "")), _fingerprint(user.password_hash))
    ):
        raise unauthorized
    return user


CurrentUser = Annotated[User, Depends(current_user)]


def require_roles(*roles: str):
    def dependency(user: CurrentUser) -> User:
        if user.role not in roles:
            raise HTTPException(403, "Your account does not have permission to perform this action.")
        return user

    return dependency


AdminUser = Annotated[User, Depends(require_roles("Admin"))]
SellerUser = Annotated[User, Depends(require_roles("Admin", "Cashier"))]
