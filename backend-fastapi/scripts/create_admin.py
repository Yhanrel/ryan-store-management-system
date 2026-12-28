from __future__ import annotations

import getpass
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from sqlalchemy.exc import IntegrityError, SQLAlchemyError

from app.database import SessionLocal
from app.models import User
from app.security import hash_password


def main() -> int:
    full_name = input("Administrator full name: ").strip()
    username = input("Administrator username: ").strip()
    if not full_name or len(full_name) > 150:
        print("Enter a full name of 1 to 150 characters.", file=sys.stderr)
        return 2
    if not re.fullmatch(r"[A-Za-z0-9._-]{3,80}", username):
        print("Username must be 3-80 letters, numbers, dots, underscores or hyphens.", file=sys.stderr)
        return 2
    password = getpass.getpass("Administrator password (minimum 12 characters): ")
    if len(password) < 12:
        print("Password must contain at least 12 characters.", file=sys.stderr)
        return 2

    try:
        with SessionLocal() as db:
            db.add(User(username=username, password_hash=hash_password(password), full_name=full_name,
                        role="Admin", status="Active"))
            db.commit()
    except IntegrityError:
        print("That username already exists.", file=sys.stderr)
        return 2
    except SQLAlchemyError as exc:
        print(f"Could not connect to MySQL: {exc}", file=sys.stderr)
        return 1

    print("Administrator account created. Sign in through the RYAN Store frontend.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
