from datetime import datetime
from enum import Enum
from typing import Optional

from sqlalchemy import DateTime, String, func, ForeignKey, Numeric
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column


class Base(DeclarativeBase):
    pass


class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(primary_key=True)
    username: Mapped[str] = mapped_column(String(50), nullable=False, unique=True)
    email: Mapped[str] = mapped_column(String(100), nullable=False, unique=True)
    password_hash: Mapped[str | None] = mapped_column(String(255), nullable=True)
    created_at: Mapped[datetime | None] = mapped_column(
        DateTime, nullable=True, server_default=func.current_timestamp()
    )


class CalculationType(str, Enum):
    """Enum for supported calculation types."""
    ADD = "Add"
    SUBTRACT = "Sub"
    MULTIPLY = "Multiply"
    DIVIDE = "Divide"


class Calculation(Base):
    """SQLAlchemy Calculation model for storing calculation records.
    
    Stores calculation operations with their operands and optional results.
    Optionally references a User for tracking calculation history by user.
    """
    __tablename__ = "calculations"

    id: Mapped[int] = mapped_column(primary_key=True)
    a: Mapped[float] = mapped_column(Numeric(precision=15, scale=4), nullable=False)
    b: Mapped[float] = mapped_column(Numeric(precision=15, scale=4), nullable=False)
    type: Mapped[str] = mapped_column(String(50), nullable=False)
    result: Mapped[Optional[float]] = mapped_column(Numeric(precision=15, scale=4), nullable=True)
    user_id: Mapped[Optional[int]] = mapped_column(ForeignKey("users.id"), nullable=True)
    created_at: Mapped[datetime | None] = mapped_column(
        DateTime, nullable=True, server_default=func.current_timestamp()
    )
