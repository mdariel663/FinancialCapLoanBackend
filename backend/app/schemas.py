from datetime import datetime
import re
from typing import List, Optional

from pydantic import BaseModel, Field, validator


if hasattr(BaseModel, "model_validate"):
    class APIModel(BaseModel):
        model_config = {"from_attributes": True, "populate_by_name": True}
else:
    class APIModel(BaseModel):
        class Config:
            orm_mode = True
            allow_population_by_field_name = True


class UserCreate(BaseModel):
    username: str = Field(min_length=1, max_length=100)
    password: str = Field(min_length=1)
    role: str = Field(default="user", min_length=1, max_length=50)


class UserUpdate(BaseModel):
    username: Optional[str] = Field(default=None, min_length=1, max_length=100)
    role: Optional[str] = Field(default=None, min_length=1, max_length=50)
    permissions: Optional[List[str]] = None


class UserResponse(APIModel):
    id: int
    username: str
    role: str
    permissions: List[str] = Field(default_factory=list)


class LoginRequest(BaseModel):
    username: str
    password: str


class LoanBase(APIModel):
    amount: float = Field(gt=0)
    interest_rate: float = Field(alias="interestRate", ge=0)
    duration: int = Field(gt=0)
    borrower_id: int = Field(alias="borrowerId", gt=0)
    documents: Optional[List[str]] = None
    status: str = "active"
    due_date: Optional[datetime] = Field(default=None, alias="dueDate")


class LoanCreate(LoanBase):
    pass


class LoanUpdate(APIModel):
    amount: Optional[float] = Field(default=None, gt=0)
    interest_rate: Optional[float] = Field(default=None, alias="interestRate", ge=0)
    duration: Optional[int] = Field(default=None, gt=0)
    borrower_id: Optional[int] = Field(default=None, alias="borrowerId", gt=0)
    documents: Optional[List[str]] = None
    status: Optional[str] = None
    due_date: Optional[datetime] = Field(default=None, alias="dueDate")


class Loan(APIModel):
    id: int
    amount: float
    interest_rate: float = Field(alias="interestRate")
    duration: int
    borrower_id: int = Field(alias="borrowerId")
    documents: Optional[List[str]]
    status: str
    due_date: Optional[datetime] = Field(alias="dueDate")
    created_at: datetime = Field(alias="createdAt")


class CollateralBase(APIModel):
    description: str = Field(min_length=1, max_length=500)
    value: float = Field(gt=0)
    loan_id: int = Field(alias="loanId", gt=0)


class CollateralCreate(CollateralBase):
    pass


class CollateralUpdate(BaseModel):
    description: Optional[str] = Field(default=None, min_length=1, max_length=500)
    value: Optional[float] = Field(default=None, gt=0)


class Collateral(CollateralBase, APIModel):
    id: int


class TransactionBase(APIModel):
    amount: float = Field(gt=0)
    loan_id: int = Field(alias="loanId", gt=0)
    date: Optional[datetime] = None


class TransactionCreate(TransactionBase):
    pass


class Transaction(TransactionBase, APIModel):
    id: int
    date: datetime


class ReportCreate(BaseModel):
    description: str = Field(min_length=1, max_length=500)
    amount: float = Field(ge=0)


class Report(APIModel):
    id: int
    description: str
    amount: float


class SupportMessageCreate(BaseModel):
    name: str = Field(min_length=1, max_length=150)
    email: str = Field(min_length=3, max_length=254)
    message: str = Field(min_length=1, max_length=5000)

    @validator("email")
    def validate_email(cls, value):
        if not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", value):
            raise ValueError("Debe proporcionar un correo electrónico válido")
        return value


class SupportMessageResponse(APIModel):
    id: int
    name: str
    email: str
    message: str
    created_at: datetime
