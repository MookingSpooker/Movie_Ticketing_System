"""Translate customer actions into calls to the existing Python code."""

from typing import Literal

from fastapi import APIRouter, Depends, HTTPException, Path, Query
from pydantic import Field

from screenings.screening_management import cinema_now
from screenings.screening_search import find_screening, parse_date, parse_time
from ticketing.booking import BookingRejected, MAX_SCREENING_ID, purchase_tickets
from ticketing.payment_methods import (
    MAX_PAYMENT_METHOD_ID, disable_payment_method, fetch_payment_methods, save_payment_method,
)
from ticketing.pricing import ticket_price
from ticketing.purchase_history import fetch_purchases

from .session import Input, connection, customer

router = APIRouter(dependencies=[Depends(customer)])


def screening_genres(db, rows):
    """Keep the full filter list and all genres for each matching movie."""
    by_movie = {row["movie_id"]: [] for row in rows}
    genres = []
    with db.cursor() as cursor:
        # A separate lookup keeps one row per screening even for multi-genre films.
        cursor.execute("""
            SELECT g.name, mg.movie_id
            FROM genres AS g
            LEFT JOIN movie_genres AS mg ON mg.genre_id = g.genre_id
            ORDER BY g.name, mg.movie_id
        """)
        for name, movie_id in cursor.fetchall():
            if not genres or genres[-1] != name:
                genres.append(name)
            if movie_id in by_movie:
                by_movie[movie_id].append(name)
    return genres, by_movie


@router.get("/screenings")
def screenings(
    title: str = Query("", max_length=255),
    genre: str = Query("", max_length=100),
    language: str = Query("", max_length=100),
    date: str = "",
    time: str = "",
    db=Depends(connection),
):
    try:
        day, start = parse_date(date), parse_time(time)
    except ValueError as error:
        raise HTTPException(422, str(error)) from None
    rows = find_screening(
        db, title=title.strip(), genre=genre.strip(), language=language.strip(),
        screening_date=day, screening_time=start,
    )
    genres, by_movie = screening_genres(db, rows)
    now = cinema_now()
    for row in rows:
        row["genres"] = by_movie[row["movie_id"]]
        row["unit_price"] = str(ticket_price(
            row["supports_3d"], row["enhanced_sound"], row.pop("release_date"), row["starts_at"]
        ))
        row["sales_open"] = row["starts_at"] > now
        row["supports_3d"] = bool(row["supports_3d"])
        row["enhanced_sound"] = bool(row["enhanced_sound"])

    with db.cursor() as cursor:
        cursor.execute("SELECT name FROM languages ORDER BY name")
        languages = [name for name, in cursor.fetchall()]
    return {"screenings": rows, "genres": genres, "languages": languages}


class Booking(Input):
    screening_id: int = Field(gt=0, le=MAX_SCREENING_ID)
    quantity: int = Field(gt=0, le=65535)
    payment_method_id: int = Field(gt=0, le=MAX_PAYMENT_METHOD_ID)


@router.post("/purchases", status_code=201)
def book(data: Booking, db=Depends(connection), user=Depends(customer)):
    try:
        purchase_id, total = purchase_tickets(
            db, user, data.screening_id, data.quantity, data.payment_method_id
        )
    except BookingRejected as error:
        raise HTTPException(409, str(error)) from None
    # One price per purchase. Use the committed amount, never a browser estimate.
    return {
        "purchase_id": purchase_id, "ticket_quantity": data.quantity,
        "unit_price": f"{total / data.quantity:.2f}", "total_amount": str(total),
    }


@router.get("/purchases")
def history(db=Depends(connection), user=Depends(customer)):
    rows = fetch_purchases(db, user["user_id"])
    return [{**row, "total_amount": str(row["total_amount"])} for row in rows]


@router.get("/payment-methods")
def methods(db=Depends(connection), user=Depends(customer)):
    return [
        {"id": key, "payment_type": kind, "masked_number": masked, "active": active}
        for key, kind, masked, active in fetch_payment_methods(db, user["user_id"])
    ]


class Card(Input):
    payment_type: Literal["credit_card", "debit_card"]
    last_four: str = Field(pattern=r"^[0-9]{4}$")
    billing_address: str = Field(min_length=1, max_length=255)


@router.post("/payment-methods", status_code=201)
def add_card(data: Card, db=Depends(connection), user=Depends(customer)):
    address = data.billing_address.strip()
    if not address:
        raise HTTPException(422, "Enter a fictional billing address.")
    # Same zero-prefixed synthetic format as the seed. Never accept full card numbers.
    key = save_payment_method(
        db, user["user_id"], data.payment_type, data.last_four.zfill(16), address
    )
    return {"id": key}


@router.post("/payment-methods/{method_id}/deactivate", status_code=204)
def deactivate(
    method_id: int = Path(gt=0, le=MAX_PAYMENT_METHOD_ID),
    db=Depends(connection), user=Depends(customer),
):
    if not disable_payment_method(db, user["user_id"], method_id):
        raise HTTPException(404, "Active payment method not found.")
