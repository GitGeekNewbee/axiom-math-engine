"""FastAPI application entrypoint and lifespan manager for the Axiom Mathematics Engine."""

from collections.abc import AsyncIterator, Awaitable, Callable
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request, Response
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.gzip import GZipMiddleware

from app import __version__
from app.api.auth import router as auth_router
from app.api.curriculum import router as curriculum_router
from app.api.dev import router as dev_router
from app.api.placement import router as placement_router
from app.api.practice import router as practice_router
from app.api.sync import router as sync_router
from app.api.teacher import router as teacher_router
from app.config import get_settings
from app.curriculum.graph import ImmutableCAPSGraph
from app.curriculum.loader import load_and_validate_seed_files
from app.db.session import init_db_tables


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    """Load and validate the 605-node CAPS curriculum DAG and initialize DB tables at startup."""
    settings = get_settings()
    settings.validate_runtime_security()
    nodes, edges = load_and_validate_seed_files(settings.curriculum_data_dir)
    app.state.caps_graph = ImmutableCAPSGraph.from_records(
        nodes, edges, data_dir=settings.curriculum_data_dir
    )
    await init_db_tables()
    yield


def create_app() -> FastAPI:
    """Create and configure the FastAPI application instance."""
    application = FastAPI(
        title="Axiom Adaptive Mathematics Engine API",
        description="South African CAPS Grades 4-12 Adaptive Mathematics Backend",
        version=__version__,
        lifespan=lifespan,
    )

    settings = get_settings()
    extra_origins = [
        o.strip().rstrip("/")
        for o in settings.cors_allowed_origins.split(",")
        if o.strip()
    ]

    application.add_middleware(GZipMiddleware, minimum_size=500, compresslevel=5)

    application.add_middleware(
        CORSMiddleware,
        allow_origins=["http://localhost:3000", "http://127.0.0.1:3000", *extra_origins],
        allow_origin_regex=(
            r"^http://(localhost|127\.0\.0\.1|"
            r"192\.168\.\d{1,3}\.\d{1,3}|"
            r"10\.\d{1,3}\.\d{1,3}\.\d{1,3}|"
            r"172\.(1[6-9]|2\d|3[0-1])\.\d{1,3}\.\d{1,3}):3000$"
        ),
        allow_credentials=False,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    @application.middleware("http")
    async def add_robots_noindex_header(
        request: Request,
        call_next: Callable[[Request], Awaitable[Response]],
    ) -> Response:
        response = await call_next(request)
        response.headers["X-Robots-Tag"] = "noindex, nofollow"
        return response

    application.include_router(auth_router)
    application.include_router(placement_router)
    application.include_router(practice_router)
    application.include_router(sync_router)
    application.include_router(curriculum_router)
    application.include_router(teacher_router)
    application.include_router(dev_router)

    @application.get("/healthz", tags=["health"])
    async def healthcheck() -> dict[str, object]:
        graph: ImmutableCAPSGraph = application.state.caps_graph
        return {
            "status": "ok",
            "version": __version__,
            "nodes_loaded": graph.node_count,
            "edges_loaded": graph.edge_count,
        }

    return application


app = create_app()