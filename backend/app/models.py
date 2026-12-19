from datetime import datetime

from sqlalchemy import Boolean, Column, DateTime, Float, ForeignKey, Integer, JSON, String

from .database import Base


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(100), unique=True, index=True, nullable=False)
    password = Column(String(255), nullable=False)
    role = Column(String(50), nullable=False, default="user")
    permissions = Column(JSON, nullable=False, default=list)


class Loan(Base):
    __tablename__ = "loans"

    id = Column(Integer, primary_key=True, index=True)
    amount = Column(Float, nullable=False)
    interest_rate = Column(Float, nullable=False)
    duration = Column(Integer, nullable=False)
    borrower_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    documents = Column(JSON, nullable=False, default=list)
    status = Column(String(30), nullable=False, default="active", index=True)
    due_date = Column(DateTime, nullable=True, index=True)
    created_at = Column(DateTime, nullable=False, default=datetime.utcnow)


class Collateral(Base):
    __tablename__ = "collaterals"

    id = Column(Integer, primary_key=True, index=True)
    description = Column(String(500), nullable=False)
    value = Column(Float, nullable=False)
    loan_id = Column(Integer, ForeignKey("loans.id"), nullable=False, index=True)


class Transaction(Base):
    __tablename__ = "transactions"

    id = Column(Integer, primary_key=True, index=True)
    amount = Column(Float, nullable=False)
    loan_id = Column(Integer, ForeignKey("loans.id"), nullable=False, index=True)
    date = Column(DateTime, nullable=False, default=datetime.utcnow)


class Report(Base):
    __tablename__ = "reports"

    id = Column(Integer, primary_key=True, index=True)
    description = Column(String(500), nullable=False, index=True)
    amount = Column(Float, nullable=False)


class SupportMessage(Base):
    __tablename__ = "support_messages"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(150), nullable=False)
    email = Column(String(254), nullable=False)
    message = Column(String(5000), nullable=False)
    created_at = Column(DateTime, nullable=False, default=datetime.utcnow)
