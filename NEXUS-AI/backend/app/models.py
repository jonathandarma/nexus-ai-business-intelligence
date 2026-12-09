from sqlalchemy import Boolean, Float, ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column
from .database import Base

class Customer(Base):
    __tablename__ = "customers"
    id: Mapped[str] = mapped_column(String, primary_key=True)
    pseudonymous_id: Mapped[str] = mapped_column(String, index=True)
    product: Mapped[str] = mapped_column(String, index=True)
    registered: Mapped[str] = mapped_column(String)
    channel: Mapped[str] = mapped_column(String)
    segment: Mapped[str] = mapped_column(String, index=True)
    transactions: Mapped[int] = mapped_column(Integer, default=0)
    spending: Mapped[float] = mapped_column(Float, default=0)
    last_activity: Mapped[str] = mapped_column(String)
    sessions: Mapped[int] = mapped_column(Integer, default=0)
    engagement: Mapped[float] = mapped_column(Float, default=0)
    activated: Mapped[bool] = mapped_column(Boolean, default=False)
    retained: Mapped[bool] = mapped_column(Boolean, default=False)
    churn_risk: Mapped[bool] = mapped_column(Boolean, default=False)
    consent: Mapped[str] = mapped_column(String, default="unknown")

class Transaction(Base):
    __tablename__ = "transactions"
    id: Mapped[str] = mapped_column(String, primary_key=True)
    customer_id: Mapped[str] = mapped_column(ForeignKey("customers.id"), index=True)
    product: Mapped[str] = mapped_column(String)
    amount: Mapped[float] = mapped_column(Float)
    occurred_at: Mapped[str] = mapped_column(String)
    status: Mapped[str] = mapped_column(String)
    fraud_flag: Mapped[bool] = mapped_column(Boolean, default=False)
    review_status: Mapped[str] = mapped_column(String, default="open")

class Interaction(Base):
    __tablename__ = "interactions"
    id: Mapped[str] = mapped_column(String, primary_key=True)
    customer_id: Mapped[str] = mapped_column(ForeignKey("customers.id"), index=True)
    item_id: Mapped[str] = mapped_column(String, index=True)
    product: Mapped[str] = mapped_column(String)
    score: Mapped[float] = mapped_column(Float)
