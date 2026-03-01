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
from routers.booking_router import router as booking_router
from routers.payment_router import router as payment_router
from routers.admin_router import router as admin_router
from middleware.cors import setup_cors
from middleware.logging_middleware import LoggingMiddleware
from middleware.rate_limiter import RateLimiterMiddleware
from exceptions.exception_handlers import (
    http_exception_handler,
    validation_exception_handler,
    generic_exception_handler,
)
import models.user
import models.event
import models.seat
import models.booking
import models.booking_seat
import models.payment

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
)
logger = logging.getLogger("booking_service")


@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("Starting up Booking Service...")
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    logger.info("Database tables created successfully.")
    yield
    logger.info("Shutting down Booking Service...")


app = FastAPI(
    title="Booking Service",
    version="1.0.0",
    description="Booking, Payment & Admin Reports Microservice",
    lifespan=lifespan,
)

setup_cors(app)
app.add_middleware(LoggingMiddleware)
app.add_middleware(RateLimiterMiddleware, max_requests=100, window_seconds=60)

app.add_exception_handler(StarletteHTTPException, http_exception_handler)
app.add_exception_handler(RequestValidationError, validation_exception_handler)
app.add_exception_handler(Exception, generic_exception_handler)

app.include_router(booking_router)
app.include_router(payment_router)
app.include_router(admin_router)


@app.get("/", tags=["Health"])
async def health_check():
    return {
        "status": "healthy",
        "service": "booking_service",
        "version": "1.0.0",
    }
