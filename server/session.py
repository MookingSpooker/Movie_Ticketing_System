"""Use an opaque cookie to identify a login in this one local server process."""

import os
import secrets
from threading import Lock
from time import monotonic

import mysql.connector
from fastapi import APIRouter, Depends, HTTPException, Request, Response
from pydantic import BaseModel, ConfigDict, Field

from database import CONFIG_FILE, get_connection
from login import find_user

router = APIRouter()
COOKIE = "cinema_session"
LIFETIME = 4 * 60 * 60
sessions: dict[str, tuple[int, float]] = {}
session_lock = Lock()


class Input(BaseModel):
    # Reject fields such as a browser-supplied user_id, role or price.
    model_config = ConfigDict(extra="forbid", strict=True)


class Credentials(Input):
    email: str = Field(min_length=1, max_length=254)
    password: str = Field(min_length=1, max_length=255)


def connection():
    """FastAPI shares this dependency within a request, never between requests."""
    try:
        db = get_connection(os.environ.get("CINEMA_CONFIG", CONFIG_FILE))
    except (OSError, ValueError, mysql.connector.Error):
        raise HTTPException(503, "Check the local database and configuration.") from None
    with db:
        try:
            yield db
        finally:
            # End any outstanding reads or failed writes. CLI helpers commit successes.
            db.rollback()


@router.get("/health")
def health(db=Depends(connection)):
    with db.cursor() as cursor:
        cursor.execute("SELECT COUNT(*) FROM screenings")
        cursor.fetchone()
    return {"status": "ok"}


@router.post("/login")
def login(data: Credentials, request: Request, response: Response, db=Depends(connection)):
    user = find_user(db, data.email.strip(), data.password)
    if user is None:
        raise HTTPException(401, "Incorrect email or password.")
    token = secrets.token_urlsafe(32)
    now = monotonic()
    with session_lock:
        for key, (_, expires) in list(sessions.items()):
            if expires <= now:
                del sessions[key]
        sessions.pop(request.cookies.get(COOKIE), None)
        sessions[token] = (user["user_id"], now + LIFETIME)
    response.set_cookie(COOKIE, token, httponly=True, samesite="strict", max_age=LIFETIME)
    return user


def current_user(request: Request, db=Depends(connection)):
    with session_lock:
        session = sessions.get(request.cookies.get(COOKIE))
    if not session or session[1] <= monotonic():
        raise HTTPException(401, "Sign in to continue.")
    with db.cursor(dictionary=True) as cursor:
        cursor.execute("SELECT user_id, name, role FROM users WHERE user_id = %s", (session[0],))
        user = cursor.fetchone()
    # Booking needs a fresh transaction, with the screening lock as its first read.
    db.rollback()
    if not user:
        raise HTTPException(401, "Sign in to continue.")
    return user


def customer(user=Depends(current_user)):
    if user["role"] != "customer":
        raise HTTPException(403, "Customers only.")
    return user


def administrator(user=Depends(current_user)):
    if user["role"] != "administrator":
        raise HTTPException(403, "Administrators only.")
    return user


@router.get("/session")
def session(user=Depends(current_user)):
    return user


@router.post("/logout", status_code=204)
def logout(request: Request, response: Response):
    with session_lock:
        sessions.pop(request.cookies.get(COOKIE), None)
    response.delete_cookie(COOKIE)
