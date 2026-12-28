"""Pydantic schemas: the data the API accepts (server-side validation)."""
from datetime import date
from decimal import Decimal
from typing import Annotated, Literal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, StringConstraints

Username = Annotated[str, StringConstraints(min_length=3, max_length=80, pattern=r"^[A-Za-z0-9._-]+$")]
FullName = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=150)]
Money = Annotated[Decimal, Field(ge=Decimal("0"), max_digits=12, decimal_places=2)]


class APIModel(BaseModel):
    model_config = ConfigDict(populate_by_name=True, extra="ignore")


class RegisterInput(APIModel):
    full_name: FullName = Field(alias="fullName")
    username: Username
    password: Annotated[str, Field(min_length=12, max_length=1024)]


class LoginInput(APIModel):
    username: Annotated[str, Field(min_length=1, max_length=80)]
    password: Annotated[str, Field(min_length=1, max_length=1024)]


class ProfileInput(APIModel):
    full_name: FullName = Field(alias="fullName")
    current_password: str = Field(default="", max_length=1024, alias="currentPassword")
    new_password: str = Field(default="", max_length=1024, alias="newPassword")


class ProductInput(APIModel):
    id: int = Field(default=0, ge=0)
    name: Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=180)]
    category: Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=100)]
    price: Money
    stock: int = Field(default=0, ge=0, le=4294967295)
    batch_code: Annotated[str, StringConstraints(strip_whitespace=True, max_length=80)] = Field(default="", alias="batchCode")
    received_on: date | None = Field(default=None, alias="receivedOn")


class BatchInput(APIModel):
    product_id: int = Field(alias="productId", ge=1)
    batch_code: Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=80)] = Field(alias="batchCode")
    quantity: int = Field(ge=1, le=4294967295)
    received_on: date = Field(alias="receivedOn")


class CustomerInput(APIModel):
    id: int = Field(default=0, ge=0)
    name: Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=150)]
    contact: Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=40)]
    address: Annotated[str, Field(default="", max_length=500)]


class UserInput(APIModel):
    id: int = Field(default=0, ge=0)
    full_name: FullName = Field(alias="fullName")
    username: Username
    password: Annotated[str, Field(default="", max_length=1024)]
    role: Literal["Admin", "Cashier", "Staff"]
    status: Literal["Active", "Inactive"]


class PasswordResetInput(APIModel):
    request_id: int = Field(alias="requestId", ge=1)
    password: Annotated[str, Field(min_length=12, max_length=1024)]


class SaleItemInput(APIModel):
    id: int = Field(ge=1)
    qty: int = Field(ge=1, le=1_000_000)


class SaleInput(APIModel):
    items: Annotated[list[SaleItemInput], Field(min_length=1, max_length=100)]
    customer_id: int | Literal["walkin"] = Field(default="walkin", alias="customerId")
    discount: Money = Decimal("0")
    payment_method: Literal["Cash", "Card", "Mobile Wallet", "Other"] = Field(
        default="Cash", alias="paymentMethod"
    )
    idempotency_key: UUID = Field(alias="idempotencyKey")


class VoidSaleInput(APIModel):
    sale_id: Annotated[str, Field(alias="saleId", min_length=1, max_length=40)]
    reason: Annotated[str, StringConstraints(strip_whitespace=True, min_length=8, max_length=500)]


class PasswordResetRequestInput(APIModel):
    username: Annotated[str, Field(min_length=1, max_length=80)]


class ProductPatch(APIModel):
    """PATCH: send only the fields you want to change."""
    name: Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=180)] | None = None
    category: Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=100)] | None = None
    price: Money | None = None


class CustomerPatch(APIModel):
    name: Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=150)] | None = None
    contact: Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=40)] | None = None
    address: Annotated[str, Field(max_length=500)] | None = None
