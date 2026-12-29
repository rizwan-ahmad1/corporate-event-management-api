
from datetime import date as DateType

from pydantic import BaseModel, ConfigDict, Field, EmailStr


class EventBase(BaseModel):
    """Shared fields and validation for events."""

    title: str = Field(min_length=3, max_length=200)

    description: str | None = None

    date: DateType

    location: str = Field(min_length=2, max_length=255)

    max_attendees: int = Field(gt=0)


class EventCreate(EventBase):
    """Schema for creating an event."""
    pass


class EventUpdate(BaseModel):
    """Schema for updating an event."""

    title: str | None = Field(
        default=None,
        min_length=3,
        max_length=200,
    )

    description: str | None = None

    date: DateType | None = None

    location: str | None = Field(
        default=None,
        min_length=2,
        max_length=255,
    )

    max_attendees: int | None = Field(
        default=None,
        gt=0,
    )


class EventResponse(EventBase):
    """Schema for returning event information."""

    id: int

    model_config = ConfigDict(from_attributes=True)

class RegistrationCreate(BaseModel):
    """Schema for registering an employee for an event."""

    employee_id: str = Field(
        min_length=1,
        max_length=100,
    )


class RegistrationResponse(BaseModel):
    """Schema for returning registration information."""

    id: int
    event_id: int
    employee_id: str

    model_config = ConfigDict(from_attributes=True)

class UserCreate(BaseModel):
    """Schema for creating a new user account."""

    email: EmailStr
    password: str = Field(min_length=8, max_length=128)


class UserResponse(BaseModel):
    """Schema for returning safe user information."""

    id: int
    email: EmailStr
    is_active: bool

    model_config = ConfigDict(from_attributes=True)


class Token(BaseModel):
    """Schema for JWT access token response."""

    access_token: str
    token_type: str