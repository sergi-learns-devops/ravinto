import atexit
import os
import shutil
import tempfile

import pytest_asyncio

_TMP_DIR = tempfile.mkdtemp(prefix="ravinto-tests-")
atexit.register(shutil.rmtree, _TMP_DIR, ignore_errors=True)
# Forced on purpose: the fixtures drop every table, so tests must never touch a
# database configured in the ambient environment.
os.environ["DATABASE_URL"] = f"sqlite+aiosqlite:///{_TMP_DIR}/test.db"
os.environ.setdefault("SECRET_KEY", "test-secret-" + "x" * 56)

from app.database import AsyncSessionLocal, Base, engine  # noqa: E402
import app.auth.models  # noqa: E402,F401  (register models on Base)
import app.foods.models  # noqa: E402,F401
import app.meals.models  # noqa: E402,F401
import app.workouts.models  # noqa: E402,F401


@pytest_asyncio.fixture(autouse=True)
async def schema():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)
        await conn.run_sync(Base.metadata.create_all)
    yield


@pytest_asyncio.fixture
async def db():
    async with AsyncSessionLocal() as session:
        yield session
