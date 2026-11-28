"""Pytest fixtures providing the 605-node CAPS graph and an in-memory aiosqlite session."""

from collections.abc import AsyncGenerator
from pathlib import Path

import pytest
import pytest_asyncio
from app.curriculum.graph import ImmutableCAPSGraph
from app.curriculum.loader import load_and_validate_seed_files, seed_curriculum_to_db
from app.db.models import Base
from app.db.session import get_db_session
from app.main import create_app
from httpx import ASGITransport, AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

_ROOT_DIR = Path(__file__).resolve().parent.parent


@pytest.fixture(scope="session")
def caps_graph() -> ImmutableCAPSGraph:
    """Load and validate the 605-node CAPS graph from the workspace JSON files once per test session."""
    nodes, edges = load_and_validate_seed_files(_ROOT_DIR)
    return ImmutableCAPSGraph.from_records(nodes, edges)


@pytest_asyncio.fixture()
async def db_session(caps_graph: ImmutableCAPSGraph) -> AsyncGenerator[AsyncSession, None]:
    """Provide an ephemeral in-memory aiosqlite session seeded with the 605 CAPS nodes."""
    engine = create_async_engine("sqlite+aiosqlite:///:memory:", future=True)
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    session_maker = async_sessionmaker(bind=engine, class_=AsyncSession, expire_on_commit=False)
    nodes, edges = load_and_validate_seed_files(_ROOT_DIR)

    async with session_maker() as session:
        await seed_curriculum_to_db(session, nodes, edges)
        await session.commit()
        yield session

    await engine.dispose()


@pytest_asyncio.fixture()
async def async_client(
    caps_graph: ImmutableCAPSGraph,
    db_session: AsyncSession,
) -> AsyncGenerator[AsyncClient, None]:
    """Provide an httpx.AsyncClient bound to the FastAPI app with overridden DB session."""
    application = create_app()
    application.state.caps_graph = caps_graph

    async def _override_get_db() -> AsyncGenerator[AsyncSession, None]:
        yield db_session

    application.dependency_overrides[get_db_session] = _override_get_db
    transport = ASGITransport(app=application)
    async with AsyncClient(transport=transport, base_url="http://testserver") as client:
        yield client
