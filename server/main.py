"""Start from the repository root with uvicorn server.main:app --app-dir src."""

import mysql.connector
from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.middleware.trustedhost import TrustedHostMiddleware

from . import admin, customer, session

app = FastAPI(title="CineRoma", docs_url=None, redoc_url=None)
app.add_middleware(TrustedHostMiddleware, allowed_hosts=["127.0.0.1", "localhost"])
app.include_router(session.router)
app.include_router(customer.router)
app.include_router(admin.router)


@app.middleware("http")
async def local_requests(request: Request, call_next):
    if request.method != "GET" and request.headers.get("origin") not in (
        None, "http://127.0.0.1:5173", "http://localhost:5173",
        "http://127.0.0.1:8000", "http://localhost:8000",
    ):
        return JSONResponse({"detail": "Local requests only."}, status_code=403)
    response = await call_next(request)
    response.headers["Cache-Control"] = "no-store"
    return response


@app.exception_handler(RequestValidationError)
async def invalid_input(request, error):
    # The default 422 response can echo a password or other submitted values.
    return JSONResponse({"detail": "Check the fields and try again."}, status_code=422)


@app.exception_handler(mysql.connector.Error)
async def database_error(request, error):
    return JSONResponse({"detail": "The database request failed."}, status_code=503)
