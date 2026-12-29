from fastapi import Depends, FastAPI, HTTPException, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.db import get_db
from app.schemas import (
    EventCreate,
    EventResponse,
    EventUpdate,
    RegistrationCreate,
    RegistrationResponse,
)
from app.services import (
    create_event,
    get_events,
    get_event,
    update_event,
    delete_event,
    create_registration,
    get_event_registrations,
    delete_registration,
)

from fastapi.security import OAuth2PasswordRequestForm
from app.schemas import UserCreate, UserResponse, Token

from app.services import create_user, authenticate_user
from app.security import create_access_token

from app.dependencies import get_current_user
from app.models import User


"""
Main application entry point.
"""

from fastapi import FastAPI

app = FastAPI(
    title="Corporate Event Management API",
    description=(
        "REST API for managing corporate events "
        "and employee registrations at Acme Corp."
    ),
    version="1.0.0"
)


@app.get("/", tags=["General"])
async def root():
    """Return a welcome message."""

    return {
        "message": "Welcome to Acme Corp Event Management API"
    }


@app.get("/health", tags=["General"])
async def health_check():
    """Check whether the API is running."""

    return {
        "status": "healthy",
        "application": "Corporate Event Management API"
    }


@app.post(
    "/events",
    response_model=EventResponse,
    status_code=status.HTTP_201_CREATED,
    tags=["Events"],
)
async def create_event_endpoint(
    event_data: EventCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),

):
    """Create a new corporate event."""
    return await create_event(db, event_data)


@app.get(
    "/events",
    response_model=list[EventResponse],
    tags=["Events"],
)
async def read_events(
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=100, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
):
    """Retrieve all events with pagination."""
    return await get_events(db, skip=skip, limit=limit)


@app.get(
    "/events/{event_id}",
    response_model=EventResponse,
    tags=["Events"],
)
async def read_event(
    event_id: int,
    db: AsyncSession = Depends(get_db),
):
    """Retrieve a specific event by ID."""
    event = await get_event(db, event_id)

    if event is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Event not found.",
        )

    return event


@app.put(
    "/events/{event_id}",
    response_model=EventResponse,
    tags=["Events"],
)
async def edit_event(
    event_id: int,
    event_data: EventUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),

):
    """Update an existing event."""
    try:
        event = await update_event(db, event_id, event_data)
    except ValueError as error:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=str(error),
        ) from error

    if event is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Event not found.",
        )

    return event


@app.delete(
    "/events/{event_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    tags=["Events"],
)
async def remove_event(
    event_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),

):
    """Delete an existing event."""
    deleted = await delete_event(db, event_id)

    if not deleted:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Event not found.",
        )

    return None


@app.post(
    "/events/{event_id}/registrations",
    response_model=RegistrationResponse,
    status_code=status.HTTP_201_CREATED,
    tags=["Registrations"],
)
async def register_employee(
    event_id: int,
    registration_data: RegistrationCreate,
    db: AsyncSession = Depends(get_db),
):
    """Register an employee for a corporate event."""

    try:
        return await create_registration(
            db,
            event_id,
            registration_data,
        )
    except ValueError as error:
        if str(error) == "Event not found.":
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=str(error),
            ) from error

        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=str(error),
        ) from error


@app.get(
    "/events/{event_id}/registrations",
    response_model=list[RegistrationResponse],
    tags=["Registrations"],
)
async def read_event_registrations(
    event_id: int,
    db: AsyncSession = Depends(get_db),
):
    """Retrieve all registrations for a specific event."""

    try:
        return await get_event_registrations(db, event_id)
    except ValueError as error:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(error),
        ) from error


@app.delete(
    "/registrations/{registration_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    tags=["Registrations"],
)
async def cancel_registration(
    registration_id: int,
    db: AsyncSession = Depends(get_db),
):
    """Cancel an existing employee registration."""

    deleted = await delete_registration(db, registration_id)

    if not deleted:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Registration not found.",
        )

    return None


@app.post(
    "/auth/register",
    response_model=UserResponse,
    status_code=status.HTTP_201_CREATED,
    tags=["Authentication"],
)
async def register_user(
    user_data: UserCreate,
    db: AsyncSession = Depends(get_db),
):
    """Register a new API user."""

    try:
        return await create_user(db, user_data)

    except ValueError as error:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=str(error),
        ) from error


@app.post(
    "/auth/login",
    response_model=Token,
    tags=["Authentication"],
)
async def login_user(
    form_data: OAuth2PasswordRequestForm = Depends(),
    db: AsyncSession = Depends(get_db),
):
    """Authenticate a user and generate an access token."""

    user = await authenticate_user(
        db,
        form_data.username,
        form_data.password,
    )

    if user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password.",
            headers={"WWW-Authenticate": "Bearer"},
        )

    access_token = create_access_token(
        data={"sub": str(user.id)}
    )

    return {
        "access_token": access_token,
        "token_type": "bearer",
    }