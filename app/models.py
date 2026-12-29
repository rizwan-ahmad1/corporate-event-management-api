from datetime import date as DateType
from sqlalchemy import (
    Integer,
    String,
    Text,
    Date,
    ForeignKey,
    CheckConstraint,
    UniqueConstraint,
    Boolean,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db import Base


class Event(Base):
    """Database model representing a corporate event."""

    __tablename__ = "events"

    __table_args__ = (
        CheckConstraint(
            "max_attendees > 0",
            name="check_event_max_attendees_positive",
        ),
    )

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
        index=True,
    )

    title: Mapped[str] = mapped_column(
        String(200),
        nullable=False,
    )

    description: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
    )

    date: Mapped[DateType] = mapped_column(
        Date,
        nullable=False,
    )

    location: Mapped[str] = mapped_column(
        String(255),
        nullable=False,
    )

    max_attendees: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
    )

    registrations: Mapped[list["Registration"]] = relationship(
        back_populates="event",
        cascade="all, delete-orphan",
    )


class Registration(Base):
    """Database model representing an employee's event registration."""

    __tablename__ = "registrations"

    __table_args__ = (
        UniqueConstraint(
            "event_id",
            "employee_id",
            name="uq_event_employee_registration",
        ),
    )

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
        index=True,
    )

    event_id: Mapped[int] = mapped_column(
        ForeignKey("events.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )

    employee_id: Mapped[str] = mapped_column(
        String(100),
        nullable=False,
    )

    event: Mapped["Event"] = relationship(
        back_populates="registrations",
    )

class User(Base):
    """Database model representing an API user."""

    __tablename__ = "users"

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
        index=True,
    )

    email: Mapped[str] = mapped_column(
        String(255),
        unique=True,
        index=True,
        nullable=False,
    )

    hashed_password: Mapped[str] = mapped_column(
        String(255),
        nullable=False,
    )

    is_active: Mapped[bool] = mapped_column(
        Boolean,
        default=True,
        nullable=False,
    )