
"""
Test the asynchronous PostgreSQL connection.
"""

import asyncio

from sqlalchemy import text

from app.db import engine


async def test_database_connection():
    """Verify that PostgreSQL is reachable."""

    try:
        async with engine.connect() as connection:

            result = await connection.execute(
                text("SELECT version()")
            )

            database_version = result.scalar_one()

            print("Database connection successful!")
            print(f"PostgreSQL version: {database_version}")

    except Exception as error:
        print("Database connection failed!")
        print(f"Error: {error}")

    finally:
        await engine.dispose()


if __name__ == "__main__":
    asyncio.run(test_database_connection())
