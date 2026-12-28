from __future__ import annotations

import os
import uuid
from pathlib import Path
from typing import Any

import pymysql
import pytest
from fastapi import HTTPException
from fastapi.testclient import TestClient

if os.getenv("RYAN_TEST_DB_NAME") == "ryan_store_api_test":
    os.environ["RYAN_DB_NAME"] = "ryan_store_api_test"  # before the app creates its engine

from app import main
from app.database import get_db

DB_SETTINGS: dict[str, Any] = {}


@pytest.fixture(scope="session", autouse=True)
def mysql_test_database() -> None:
    if os.getenv("RYAN_TEST_DB_NAME") != "ryan_store_api_test":
        pytest.fail("Set RYAN_TEST_DB_NAME=ryan_store_api_test; the tests must not use the application database.")

    settings = {
        "host": os.getenv("RYAN_DB_HOST", "127.0.0.1"),
        "port": int(os.getenv("RYAN_DB_PORT", "3306")),
        "user": os.getenv("RYAN_DB_USER", "root"),
        "password": os.getenv("RYAN_DB_PASSWORD", ""),
        "database": "ryan_store_api_test",
        "charset": "utf8mb4",
        "autocommit": True,
        "cursorclass": pymysql.cursors.DictCursor,
    }
    server = pymysql.connect(**{key: value for key, value in settings.items() if key != "database"})
    try:
        with server.cursor() as cursor:
            cursor.execute(
                "CREATE DATABASE IF NOT EXISTS ryan_store_api_test "
                "CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci"
            )
    finally:
        server.close()

    schema_file = Path(__file__).resolve().parents[2] / "database" / "schema.sql"
    statements = schema_file.read_text(encoding="utf-8").split(";")
    connection = pymysql.connect(**settings)
    try:
        with connection.cursor() as cursor:
            for statement in statements:
                clean = statement.strip()
                if not clean or clean.upper().startswith(("CREATE DATABASE", "USE ")):
                    continue
                cursor.execute(clean)
    finally:
        connection.close()

    DB_SETTINGS.update(settings)


@pytest.fixture()
def client(mysql_test_database: None):
    with TestClient(main.app) as test_client:
        yield test_client


def new_user(client: TestClient, role: str = "Staff") -> tuple[dict[str, Any], str]:
    username = "t" + uuid.uuid4().hex[:15]
    password = "Strong-Test-Password-123!"
    response = client.post(
        "/api/v1/auth/register",
        json={"fullName": "Integration Tester", "username": username, "password": password},
    )
    assert response.status_code == 201
    body = response.json()
    if role != "Staff":
        connection = pymysql.connect(**DB_SETTINGS)
        try:
            with connection.cursor() as cursor:
                cursor.execute("UPDATE ryan_sms_users SET role = %s WHERE id = %s", (role, body["user"]["id"]))
            connection.commit()
        finally:
            connection.close()
    return body, password


def test_registration_login_and_me(client: TestClient) -> None:
    registered, password = new_user(client)
    login_response = client.post(
        "/api/v1/auth/login",
        json={"username": registered["user"]["username"], "password": password},
    )
    assert login_response.status_code == 200
    token = login_response.json()["access_token"]
    me = client.get("/api/v1/auth/me", headers={"Authorization": f"Bearer {token}"})
    assert me.status_code == 200
    assert me.json()["user"]["id"] == registered["user"]["id"]


def test_invalid_bearer_token_is_rejected(client: TestClient) -> None:
    response = client.get("/api/v1/bootstrap", headers={"Authorization": "Bearer not-a-jwt"})
    assert response.status_code == 401
    assert response.json()["error"]


def test_role_restriction_rejects_staff_product_write(client: TestClient) -> None:
    registered, _ = new_user(client)
    token = registered["access_token"]
    response = client.post(
        "/api/v1/products",
        headers={"Authorization": f"Bearer {token}"},
        json={"name": "Forbidden Product", "category": "Snacks", "price": "1.00", "stock": 0},
    )
    assert response.status_code == 403


def test_duplicate_user_and_invalid_registration(client: TestClient) -> None:
    registered, password = new_user(client)
    duplicate = client.post(
        "/api/v1/auth/register",
        json={
            "fullName": "Duplicate User",
            "username": registered["user"]["username"],
            "password": password,
        },
    )
    invalid = client.post(
        "/api/v1/auth/register",
        json={"fullName": "", "username": "x", "password": "short"},
    )
    assert duplicate.status_code == 409
    assert invalid.status_code == 422


def test_sale_creation_is_persisted_and_idempotent(client: TestClient) -> None:
    registered, _ = new_user(client, "Admin")
    headers = {"Authorization": f"Bearer {registered['access_token']}"}
    suffix = uuid.uuid4().hex[:10]
    product = client.post(
        "/api/v1/products",
        headers=headers,
        json={
            "name": f"Integration Product {suffix}",
            "category": "Snacks",
            "price": "12.50",
            "stock": 8,
            "batchCode": f"TEST-{suffix}",
            "receivedOn": "2026-01-02",
        },
    )
    assert product.status_code == 201

    connection = pymysql.connect(**DB_SETTINGS)
    try:
        with connection.cursor() as cursor:
            cursor.execute("SELECT id FROM ryan_sms_products WHERE name = %s", (f"Integration Product {suffix}",))
            product_id = int(cursor.fetchone()["id"])
    finally:
        connection.close()

    sale_payload = {
        "items": [{"id": product_id, "qty": 2}],
        "customerId": "walkin",
        "discount": "0.00",
        "paymentMethod": "Cash",
        "idempotencyKey": str(uuid.uuid4()),
    }
    first = client.post("/api/v1/sales", headers=headers, json=sale_payload)
    second = client.post("/api/v1/sales", headers=headers, json=sale_payload)
    assert first.status_code == 201
    assert second.status_code == 201
    assert first.json()["sale"]["id"] == second.json()["sale"]["id"]
    assert second.json()["sale"]["replayed"] is True

    bootstrap = client.get("/api/v1/bootstrap", headers=headers).json()
    persisted_product = next(row for row in bootstrap["products"] if row["id"] == product_id)
    assert persisted_product["stock"] == 6
    assert any(row["id"] == first.json()["sale"]["id"] for row in bootstrap["sales"])


def test_cashier_cannot_read_another_cashiers_sale(client: TestClient) -> None:
    owner, owner_password = new_user(client, "Cashier")
    other, _ = new_user(client, "Cashier")
    foreign_sale = "OWNERSHIP-" + uuid.uuid4().hex[:12]
    connection = pymysql.connect(**DB_SETTINGS)
    try:
        with connection.cursor() as cursor:
            cursor.execute(
                "INSERT INTO ryan_sms_sales "
                "(sale_code, customer_name, item_count, subtotal, discount, total, cashier_id, cashier_name, "
                "idempotency_key, request_hash) VALUES (%s, 'Walk-in Customer', 0, 0, 0, 0, %s, 'Owner', %s, %s)",
                (
                    foreign_sale,
                    other["user"]["id"],
                    str(uuid.uuid4()),
                    uuid.uuid4().hex * 2,
                ),
            )
        connection.commit()
    finally:
        connection.close()

    login = client.post(
        "/api/v1/auth/login",
        json={"username": owner["user"]["username"], "password": owner_password},
    )
    headers = {"Authorization": f"Bearer {login.json()['access_token']}"}
    response = client.get(f"/api/v1/sales/{foreign_sale}", headers=headers)
    listing = client.get("/api/v1/sales", headers=headers)
    assert response.status_code == 404
    assert all(row["id"] != foreign_sale for row in listing.json())


def test_blank_names_are_rejected(client: TestClient) -> None:
    admin, _ = new_user(client, "Admin")
    headers = {"Authorization": f"Bearer {admin['access_token']}"}
    response = client.post("/api/v1/customers", headers=headers, json={"name": "   ", "contact": "  "})
    assert response.status_code == 422


def test_profile_update_changes_only_the_token_owner(client: TestClient) -> None:
    registered, _ = new_user(client)
    headers = {"Authorization": f"Bearer {registered['access_token']}"}
    response = client.put("/api/v1/auth/me", headers=headers, json={"fullName": "New Name", "id": 1, "role": "Admin"})
    assert response.status_code == 200
    assert response.json()["user"]["id"] == registered["user"]["id"]
    assert response.json()["user"]["role"] == "Staff"
    assert client.put("/api/v1/auth/me", json={"fullName": "X"}).status_code == 401


def test_database_unavailable_is_reported_as_503(client: TestClient) -> None:
    def unavailable():
        raise HTTPException(status_code=503, detail="The store database is unavailable.")

    main.app.dependency_overrides[get_db] = unavailable
    try:
        response = client.get("/api/v1/health")
    finally:
        main.app.dependency_overrides.pop(get_db, None)
    assert response.status_code == 503
    assert "unavailable" in response.json()["error"].lower()
