from fastapi import FastAPI, HTTPException, Request, status
from pydantic import BaseModel
from typing import Dict
import datetime
import logging
import logging.config
import json
import time
import traceback
import os

# ============================================================
# JSON Formatter
# ============================================================

class JsonFormatter(logging.Formatter):
    def format(self, record):
        log_record = {
            "timestamp": datetime.datetime.utcnow().isoformat(),
            "level": record.levelname,
            "logger": record.name,
            "message": record.getMessage(),
        }

        if hasattr(record, "method"):
            log_record["method"] = record.method

        if hasattr(record, "url"):
            log_record["url"] = record.url

        if hasattr(record, "status_code"):
            log_record["status_code"] = record.status_code

        if hasattr(record, "duration_ms"):
            log_record["duration_ms"] = record.duration_ms

        if record.exc_info:
            log_record["exception"] = self.formatException(record.exc_info)

        return json.dumps(log_record)

# ============================================================
# Logs directory
# ============================================================

os.makedirs("logs", exist_ok=True)

# ============================================================
# Logging configuration
# ============================================================

logging.config.fileConfig(
    "logging.conf",
    disable_existing_loggers=False
)

logger = logging.getLogger("app")

# ============================================================
# FastAPI
# ============================================================

app = FastAPI()

# ============================================================
# Model
# ============================================================

class User(BaseModel):
    id: int
    username: str
    email: str
    created_at: datetime.datetime
    is_active: bool


# ============================================================
# In-memory database
# ============================================================

users: Dict[int, User] = {}

# ============================================================
# Middleware HTTP Logging
# ============================================================

@app.middleware("http")
async def log_requests(request: Request, call_next):

    start_time = time.perf_counter()

    try:
        response = await call_next(request)

        duration_ms = round(
            (time.perf_counter() - start_time) * 1000,
            2
        )

        logger.info(
            "HTTP Request",
            extra={
                "method": request.method,
                "url": str(request.url),
                "status_code": response.status_code,
                "duration_ms": duration_ms
            }
        )

        return response

    except Exception:

        duration_ms = round(
            (time.perf_counter() - start_time) * 1000,
            2
        )

        logger.exception(
            "Unhandled HTTP exception",
            extra={
                "method": request.method,
                "url": str(request.url),
                "duration_ms": duration_ms
            }
        )

        raise

# ============================================================
# Global Exception Handler
# ============================================================

@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):

    logger.exception(
        "Unhandled application exception",
        extra={
            "method": request.method,
            "url": str(request.url)
        }
    )

    return HTTPException(
        status_code=500,
        detail="Internal Server Error"
    )

# ============================================================
# Routes
# ============================================================

@app.post("/users", response_model=User)
async def create_user(user: User):

    logger.debug(f"Attempting to create user {user.username}")

    if any(u.username == user.username for u in users.values()):

        logger.warning(
            f"Username already exists: {user.username}"
        )

        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Username already exists"
        )

    users[user.id] = user

    logger.info(
        f"User created: {user.username}"
    )

    return user


@app.get("/users")
async def get_users():

    logger.debug("Listing all users")

    return list(users.values())


@app.get("/users/{user_id}")
async def get_user(user_id: int):

    logger.debug(f"Searching user {user_id}")

    if user_id not in users:

        logger.warning(
            f"User not found: {user_id}"
        )

        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )

    return users[user_id]


@app.put("/users/{user_id}")
async def update_user(user_id: int, user: User):

    if user_id not in users:

        logger.warning(
            f"Update failed. User not found: {user_id}"
        )

        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )

    users[user_id] = user

    logger.info(
        f"User updated: {user_id}"
    )

    return user


@app.delete("/users/{user_id}")
async def delete_user(user_id: int):

    if user_id not in users:

        logger.warning(
            f"Delete failed. User not found: {user_id}"
        )

        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )

    del users[user_id]

    logger.info(
        f"User deleted: {user_id}"
    )

    return {"message": "User deleted"}