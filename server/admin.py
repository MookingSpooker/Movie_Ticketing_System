"""Administrator endpoints for the existing schedule and SQL reports."""

from datetime import date, datetime, timedelta
from decimal import Decimal
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import Field

from analytics import fetch_movie_revenue
from screenings.screening_management import (
    MAX_ID, create_screening, fetch_movie_languages, fetch_movies, fetch_schedule, fetch_theaters,
)
from screenings.screening_search import parse_date, parse_time

from .session import Input, administrator, connection

router = APIRouter(prefix="/admin", dependencies=[Depends(administrator)])


def screening_day(value):
    try:
        day = parse_date(value)
    except ValueError as error:
        raise HTTPException(422, str(error)) from None
    # The existing same-day lookup calculates the start of the following day.
    if day == date.max:
        raise HTTPException(422, "Choose a date before 9999-12-31.")
    return day


@router.get("/schedule")
def schedule(date: str = "", db=Depends(connection)):
    rows = fetch_schedule(db, screening_day(date))
    return [
        {
            "screening_id": key, "theater_id": theater, "title": title, "language": language,
            "starts_at": start, "ends_at": start + timedelta(minutes=duration),
            "capacity": capacity, "tickets_sold": sold, "available_seats": remaining,
        }
        for key, theater, title, language, start, duration, capacity, sold, remaining in rows
    ]


@router.get("/options")
def options(db=Depends(connection)):
    movies = []
    for key, title, duration in fetch_movies(db):
        languages = [
            {"id": language_id, "name": name, "original": bool(original)}
            for language_id, name, original in fetch_movie_languages(db, key)
        ]
        movies.append({"id": key, "title": title, "minutes": duration, "languages": languages})
    theaters = [
        {"id": key, "capacity": capacity, "supports_3d": bool(three_d), "enhanced_sound": bool(sound)}
        for key, capacity, three_d, sound in fetch_theaters(db)
    ]
    return {"movies": movies, "theaters": theaters}


Id = Annotated[int, Field(gt=0, le=MAX_ID)]


class NewScreening(Input):
    movie_id: Id
    theater_id: Id
    language_id: Id
    date: str
    time: str


@router.post("/screenings", status_code=201)
def add_screening(data: NewScreening, db=Depends(connection)):
    day = screening_day(data.date)
    try:
        start = parse_time(data.time)
    except ValueError as error:
        raise HTTPException(422, str(error)) from None
    if day is None or start is None:
        raise HTTPException(422, "Enter both date and time.")
    starts_at = datetime.combine(day, start)
    problem = create_screening(db, data.movie_id, data.theater_id, data.language_id, starts_at)
    if problem:
        raise HTTPException(409, problem)
    return {"starts_at": starts_at}


@router.get("/revenue")
def revenue(db=Depends(connection)):
    return [
        {"title": title, "tickets_sold": int(sold), "revenue": f"{amount:.2f}"}
        for title, sold, amount in fetch_movie_revenue(db)
    ]


# Query 5 from sql/queries.sql. Bind the threshold instead of setting a session variable.
OCCUPANCY_SQL = """
SELECT m.movie_id, m.title, COUNT(*) AS screening_count,
       SUM(s.tickets_sold) AS tickets_sold, SUM(t.capacity) AS total_capacity,
       ROUND(100.00 * SUM(s.tickets_sold) / SUM(t.capacity), 2) AS occupancy_percent
FROM screenings AS s
JOIN movies AS m ON m.movie_id = s.movie_id
JOIN theaters AS t ON t.theater_id = s.theater_id
GROUP BY m.movie_id, m.title
HAVING 100.00 * SUM(s.tickets_sold) > %s * SUM(t.capacity)
ORDER BY occupancy_percent DESC, m.title, m.movie_id
"""


@router.get("/occupancy")
def occupancy(threshold: Decimal = Query(Decimal("15"), ge=0, le=100), db=Depends(connection)):
    with db.cursor(dictionary=True) as cursor:
        cursor.execute(OCCUPANCY_SQL, (threshold,))
        rows = cursor.fetchall()
    for row in rows:
        row["tickets_sold"] = int(row["tickets_sold"])
        row["total_capacity"] = int(row["total_capacity"])
        row["occupancy_percent"] = str(row["occupancy_percent"])
    return rows
