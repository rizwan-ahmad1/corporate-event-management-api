from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import Event, Registration
from app.schemas import (
    EventCreate,
    EventUpdate,
    RegistrationCreate,
)
from sqlalchemy.exc import IntegrityError

from app.models import User
from app.schemas import UserCreate
from app.security import hash_password, verify_password




async def create_event(
    db: AsyncSession,
    event_data: EventCreate,
) -> Event:
    """Create and save a new event."""

    new_event = Event(**event_data.model_dump())

    db.add(new_event)

    await db.commit()
    await db.refresh(new_event)

    return new_event


async def get_events(
    db: AsyncSession,
    skip: int = 0,
    limit: int = 100,
) -> list[Event]:
    """Retrieve a paginated list of events."""

    result = await db.execute(
        select(Event)
        .order_by(Event.id)
        .offset(skip)
        .limit(limit)
    )

    return list(result.scalars().all())


async def get_event(
    db: AsyncSession,
    event_id: int,
) -> Event | None:
    """Retrieve a single event by its ID."""

    result = await db.execute(
        select(Event).where(Event.id == event_id)
    )

    return result.scalar_one_or_none()


async def update_event(
    db: AsyncSession,
    event_id: int,
    event_data: EventUpdate,
) -> Event | None:
    """Update an existing event."""

    event = await get_event(db, event_id)

    if event is None:
        return None

    update_data = event_data.model_dump(exclude_unset=True)

    # Required database fields cannot be changed to NULL.
    required_fields = {"title", "date", "location", "max_attendees"}

    for field, value in update_data.items():
        if value is None and field in required_fields:
            raise ValueError(f"{field} cannot be null.")

        setattr(event, field, value)

    await db.commit()
    await db.refresh(event)

    return event


async def delete_event(
    db: AsyncSession,
    event_id: int,
) -> bool:
    """Delete an existing event."""

    event = await get_event(db, event_id)

    if event is None:
        return False

    await db.delete(event)
    await db.commit()

    return True



async def create_registration(
    db: AsyncSession,
    event_id: int,
    registration_data: RegistrationCreate,
) -> Registration:
    """Register an employee while protecting event capacity."""

    # 1. Lock the event row and verify that it exists.
    event_result = await db.execute(
        select(Event)
        .where(Event.id == event_id)
        .with_for_update()
    )

    event = event_result.scalar_one_or_none()

    if event is None:
        raise ValueError("Event not found.")

    # 2. Check whether this employee is already registered.
    existing_registration = await db.execute(
        select(Registration).where(
            Registration.event_id == event_id,
            Registration.employee_id == registration_data.employee_id,
        )
    )

    if existing_registration.scalar_one_or_none():
        raise ValueError(
            "Employee is already registered for this event."
        )

    # 3. Count existing registrations.
    registration_count = await db.execute(
        select(func.count(Registration.id)).where(
            Registration.event_id == event_id
        )
    )

    total_registrations = registration_count.scalar_one()

    # 4. Check available capacity.
    if total_registrations >= event.max_attendees:
        raise ValueError(
            "Event has reached its maximum capacity."
        )

    # 5. Create the registration.
    new_registration = Registration(
        event_id=event_id,
        employee_id=registration_data.employee_id,
    )

    db.add(new_registration)

    # 6. Save the transaction.
    await db.commit()
    await db.refresh(new_registration)

    return new_registration


async def get_event_registrations(
    db: AsyncSession,
    event_id: int,
) -> list[Registration]:
    """Retrieve all registrations for a specific event."""

    # Verify that the event exists.
    event = await get_event(db, event_id)

    if event is None:
        raise ValueError("Event not found.")

    result = await db.execute(
        select(Registration)
        .where(Registration.event_id == event_id)
        .order_by(Registration.id)
    )

    return list(result.scalars().all())


async def delete_registration(
    db: AsyncSession,
    registration_id: int,
) -> bool:
    """Cancel an employee's event registration."""

    result = await db.execute(
        select(Registration).where(
            Registration.id == registration_id
        )
    )

    registration = result.scalar_one_or_none()

    if registration is None:
        return False

    await db.delete(registration)
    await db.commit()

    return True

async def create_user(
    db: AsyncSession,
    user_data: UserCreate,
) -> User:
    """Create a new user account with a hashed password."""

    hashed_password = hash_password(user_data.password)

    new_user = User(
        email=user_data.email,
        hashed_password=hashed_password,
    )

    db.add(new_user)

    try:
        await db.commit()
        await db.refresh(new_user)
    except IntegrityError as error:
        await db.rollback()
        raise ValueError(
            "An account with this email already exists."
        ) from error

    return new_user


async def authenticate_user(
    db: AsyncSession,
    email: str,
    password: str,
) -> User | None:
    """Authenticate a user using their email and password."""

    result = await db.execute(
        select(User).where(User.email == email)
    )

    user = result.scalar_one_or_none()

    if user is None:
        return None

    if not user.is_active:
        return None

    if not verify_password(
        password,
        user.hashed_password,
    ):
        return None

    return user