from datetime import datetime, timezone

from sqlalchemy import Column, DateTime, Integer, String

from app.database import Base


def utcnow() -> datetime:
    return datetime.now(timezone.utc)


class Lead(Base):
    __tablename__ = "leads"

    id = Column(Integer, primary_key=True)
    name = Column(String(120), nullable=False)
    region = Column(String(2), nullable=False, default="RU")
    contact_type = Column(String(20), nullable=False, default="phone")
    phone = Column(String(40), nullable=True)
    email = Column(String(120), nullable=True)
    service = Column(String(120), nullable=False)
    status = Column(String(40), default="new", nullable=False)
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True)
    username = Column(String(80), unique=True, nullable=False)
    password_hash = Column(String(255), nullable=False)
