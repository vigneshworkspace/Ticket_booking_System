import sys
import os
sys.path.insert(0, os.path.dirname(__file__))

import logging
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.exceptions import RequestValidationError
from starlette.exceptions import HTTPException as StarletteHTTPException

from core.config import settings
from database.session import engine
from database.base import Base
from routers.auth_router import router as auth_router
from routers.user_router import router as user_router
from middleware.cors import setup_cors
from middleware.logging_middleware import LoggingMiddleware
from middleware.rate_limiter import RateLimiterMiddleware
from exceptions.exception_handlers import (
    http_exception_handler,
    validation_exception_handler,
    generic_exception_handler,
)
import models.user

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
)
logger = logging.getLogger("auth_service")


@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("Starting up Auth Service...")
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    logger.info("Database tables created successfully.")
    yield
    logger.info("Shutting down Auth Service...")


app = FastAPI(
    title="Auth Service",
    version="1.0.0",
    description="Authentication & User Management Microservice",
    lifespan=lifespan,
)

setup_cors(app)
app.add_middleware(LoggingMiddleware)
app.add_middleware(RateLimiterMiddleware, max_requests=100, window_seconds=60)

app.add_exception_handler(StarletteHTTPException, http_exception_handler)
app.add_exception_handler(RequestValidationError, validation_exception_handler)
app.add_exception_handler(Exception, generic_exception_handler)

app.include_router(auth_router)
app.include_router(user_router)


@app.get("/", tags=["Health"])
async def health_check():
    return {
        "status": "healthy",
        "service": "auth_service",
        "version": "1.0.0",
    }
