"""Application entry point: creates the FastAPI app and includes the routers."""
import logging

from fastapi import FastAPI, HTTPException, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from sqlalchemy.exc import IntegrityError, SQLAlchemyError

from app.config import settings
from app.routers import admin, auth, customers, products, sales, system

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("ryan_store_api")

app = FastAPI(title="RYAN Store API", version="1.0.0", description="REST API for RYAN Store Management System.")
app.add_middleware(
    CORSMiddleware,
    allow_origins=[o.strip() for o in settings.cors_origins.split(",") if o.strip()],
    allow_credentials=False,
    allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"],
    allow_headers=["Authorization", "Content-Type"],
)


@app.exception_handler(RequestValidationError)
async def validation_error(_: Request, exc: RequestValidationError):
    first = exc.errors()[0] if exc.errors() else {}
    location = ".".join(str(part) for part in first.get("loc", ()) if part != "body")
    message = first.get("msg", "Invalid request data.")
    return JSONResponse(status_code=422, content={"error": f"{location}: {message}" if location else message})


@app.exception_handler(HTTPException)
async def http_error(_: Request, exc: HTTPException):
    return JSONResponse(status_code=exc.status_code, content={"error": str(exc.detail)}, headers=exc.headers)


@app.exception_handler(SQLAlchemyError)
async def database_error(_: Request, exc: SQLAlchemyError):
    logger.error("Database request failed", exc_info=exc)
    if isinstance(exc, IntegrityError):
        return JSONResponse(status_code=409, content={"error": "The requested record conflicts with existing data."})
    return JSONResponse(status_code=503, content={
        "error": "The store database is unavailable. Check the API database configuration and MySQL service."})


@app.get("/", tags=["System"])
def root():
    return {"message": "RYAN Store API", "docs": "/docs", "health": "/api/v1/health"}


for module in (system, auth, products, customers, sales, admin):
    app.include_router(module.router)
