from fastapi import APIRouter, File, HTTPException, UploadFile
from fastapi.responses import JSONResponse

from app import schemas
from app.crud import backup, users
from app.crud.common import public_user
from app.security import AdminUser, DbSession

router = APIRouter(prefix="/api/v1/admin", tags=["Administration"])


@router.get("/users")
def list_users(db: DbSession, _: AdminUser):
    return [public_user(u) for u in users.list_users(db)]


@router.post("/users", status_code=201)
def create_user(data: schemas.UserInput, db: DbSession, user: AdminUser):
    users.create_user(db, data, user)
    return {"ok": True}


@router.put("/users/{user_id}")
def update_user(user_id: int, data: schemas.UserInput, db: DbSession, user: AdminUser):
    users.update_user(db, user_id, data, user)
    return {"ok": True}


@router.delete("/users/{user_id}")
def delete_user(user_id: int, db: DbSession, user: AdminUser):
    users.deactivate_user(db, user_id, user)
    return {"ok": True}


@router.get("/password-reset-requests")
def reset_requests(db: DbSession, _: AdminUser):
    return users.pending_resets(db)


@router.post("/password-reset-requests/{request_id}/resolve")
def resolve_reset(request_id: int, data: schemas.PasswordResetInput, db: DbSession, user: AdminUser):
    if data.request_id != request_id:
        raise HTTPException(422, "The reset request ID does not match the request.")
    users.resolve_reset(db, request_id, data.password, user)
    return {"ok": True}


@router.get("/audit-logs")
def audit_logs(db: DbSession, _: AdminUser):
    return users.audit_logs(db)


@router.get("/backup")
def download_backup(db: DbSession, _: AdminUser):
    content, filename = backup.export(db)
    return JSONResponse(content, headers={"Content-Disposition": f'attachment; filename="{filename}"'})


@router.post("/backup/restore")
def restore_backup(db: DbSession, user: AdminUser, backup_file: UploadFile = File(..., alias="backup")):
    if not backup_file.filename or not backup_file.filename.lower().endswith(".json"):
        raise HTTPException(422, "Choose a valid JSON backup file.")
    raw = backup_file.file.read(20 * 1024 * 1024 + 1)
    if not raw or len(raw) > 20 * 1024 * 1024:
        raise HTTPException(422, "The backup must be a JSON file smaller than 20 MB.")
    backup.restore(db, raw, backup_file.filename, user)
    return {"ok": True}
