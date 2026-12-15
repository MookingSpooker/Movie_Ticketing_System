"""Run against a fresh, disposable movie_ticketing_web_test schema. Writes are committed."""

import argparse
from concurrent.futures import ThreadPoolExecutor
from datetime import timedelta
import os
from pathlib import Path
import sys
from threading import Barrier

from fastapi.testclient import TestClient

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "src"), str(ROOT)]

from database import get_connection
from screenings.screening_management import cinema_now
from server.main import app


def check(response, status=200):
    if response.status_code != status:
        raise AssertionError(f"{response.request.url.path}: expected {status}, got {response.status_code}")
    return response.json() if response.content else None


def verify(config):
    with get_connection(config) as db:
        if db.database != "movie_ticketing_web_test":
            raise ValueError("Use a disposable movie_ticketing_web_test database.")
        with db.cursor() as cursor:
            cursor.execute("SELECT COUNT(*) FROM screenings")
            if cursor.fetchone() != (15,):
                raise ValueError("Load schema.sql and data.sql in an empty test database first.")
            cursor.execute("SELECT movie_id, description FROM movies")
            descriptions = dict(cursor.fetchall())
    os.environ["CINEMA_CONFIG"] = str(config)

    with (
        TestClient(app, base_url="http://127.0.0.1") as buyer,
        TestClient(app, base_url="http://127.0.0.1") as admin,
    ):
        check(buyer.get("/health"))
        check(buyer.get("/screenings"), 401)
        customer = {"email": "macro.walliani@example.test", "password": "SystemCustomerDemo!"}
        check(buyer.post("/login", json={**customer, "password": "wrong"}), 401)
        invalid = buyer.post("/login", json={**customer, "role": "administrator"})
        check(invalid, 422)
        assert customer["password"] not in invalid.text
        login = buyer.post("/login", json=customer)
        assert set(check(login)) == {"user_id", "name", "role"}
        assert "httponly" in login.headers["set-cookie"].lower()
        assert check(buyer.get("/session"))["role"] == "customer"
        check(admin.post("/login", json={"email": "r.wu@example.test", "password": "SystemAdminDemo!"}))
        check(admin.get("/payment-methods"), 403)
        check(admin.get("/purchases"), 403)
        check(admin.get("/screenings"), 403)
        for report in ("options", "schedule", "revenue", "occupancy"):
            check(buyer.get("/admin/" + report), 403)

        catalog = check(buyer.get("/screenings"))
        screenings = catalog["screenings"]
        assert len(screenings) == 15
        assert len({row["screening_id"] for row in screenings}) == 15
        assert all(row["description"] == descriptions[row["movie_id"]] for row in screenings)
        assert all(row["genres"] for row in screenings)
        drama = check(buyer.get("/screenings", params={"genre": "Drama"}))
        assert drama["genres"] == catalog["genres"] == ["Action", "Comedy", "Drama", "Horror", "Science Fiction"]
        [film] = drama["screenings"]
        assert film["movie_id"] == 4 and film["genres"] == ["Comedy", "Drama"]
        filters = dict(title="Revengers", genre="Action", language="English", date="2027-01-11", time="12:00")
        result = check(buyer.get("/screenings", params=filters))["screenings"]
        assert len(result) == 1 and result[0]["screening_id"] == 8
        assert result[0]["description"] == descriptions[2]
        assert result[0]["genres"] == ["Action"]
        assert result[0]["available_seats"] == 35 and result[0]["unit_price"] == "18.40"
        assert check(buyer.get("/screenings", params={"title": "%"}))["screenings"] == []
        check(buyer.get("/screenings?date=2027-02-29"), 422)
        check(buyer.get("/screenings?time=25:00"), 422)
        assert [p["purchase_id"] for p in check(buyer.get("/purchases"))] == [5, 2, 1]
        print("PASS: login, roles, five filters, input checks and customer history")

        movies = check(admin.get("/admin/options"))["movies"]
        assert [lang["id"] for lang in movies[1]["languages"]] == [1, 2]
        revenue = check(admin.get("/admin/revenue"))
        assert len(revenue) == 8 and revenue[0]["revenue"] == "354.00"
        occupancy = check(admin.get("/admin/occupancy"))
        assert len(occupancy) == 1 and occupancy[0]["occupancy_percent"] == "27.50"
        assert check(admin.get("/admin/occupancy?threshold=27.50")) == []
        check(admin.get("/admin/occupancy?threshold=101"), 422)

        # Use a future date even after the seed's January 2027 sales close.
        day = (cinema_now().date() + timedelta(days=730)).isoformat()
        show = dict(movie_id=2, theater_id=4, language_id=1, date=day, time="12:00")
        check(buyer.post("/admin/screenings", json=show), 403)
        for bad in (dict(language_id=3), dict(time="09:59"), dict(time="22:10"),
                    dict(date="2001-01-01"), dict(movie_id=999), dict(theater_id=999)):
            check(admin.post("/admin/screenings", json={**show, **bad}), 409)

        ready = Barrier(2)

        def schedule(time):
            ready.wait(timeout=10)
            return admin.post("/admin/screenings", json={**show, "time": time}).status_code

        with ThreadPoolExecutor(max_workers=2) as pool:
            assert sorted(pool.map(schedule, ["12:00", "12:30"])) == [201, 409]
        schedule_path = "/admin/schedule?date=" + day
        [row] = check(admin.get(schedule_path))
        assert row["available_seats"] == 40
        print("PASS: revenue, occupancy, opening hours and concurrent overlap prevention")

        methods = check(buyer.get("/payment-methods"))
        assert [m["id"] for m in methods] == [1, 2]
        assert all(set(m) == {"id", "payment_type", "masked_number", "active"} for m in methods)
        assert methods[0]["masked_number"] == "**** 0001"
        check(buyer.post("/payment-methods/3/deactivate"), 404)
        card = dict(payment_type="debit_card", last_four="0123", billing_address="Demo street")
        for bad in (dict(last_four="12"), dict(billing_address=" "), dict(card_number="rejected")):
            check(buyer.post("/payment-methods", json={**card, **bad}), 422)
        key = check(buyer.post("/payment-methods", json=card), 201)["id"]

        booking = dict(screening_id=row["screening_id"], payment_method_id=key, quantity=2)
        check(admin.post("/purchases", json=booking), 403)
        for quantity in (0, -1, True, 1.5, "2", 65536):
            check(buyer.post("/purchases", json={**booking, "quantity": quantity}), 422)
        check(buyer.post("/purchases", json={**booking, "user_id": 3}), 422)
        for bad in (dict(quantity=41), dict(payment_method_id=3), dict(screening_id=11)):
            check(buyer.post("/purchases", json={**booking, **bad}), 409)
        assert check(admin.get(schedule_path))[0]["available_seats"] == 40

        receipt = check(buyer.post("/purchases", json=booking), 201)
        assert receipt["total_amount"] == "36.80" and receipt["unit_price"] == "18.40"
        check(buyer.post(f"/payment-methods/{key}/deactivate"), 204)
        check(buyer.post("/purchases", json=booking), 409)
        assert check(admin.get(schedule_path))[0]["available_seats"] == 38
        latest = check(buyer.get("/purchases"))[0]
        assert latest["purchase_id"] == receipt["purchase_id"] and latest["total_amount"] == "36.80"
        check(buyer.post("/logout"), 204)
        check(buyer.get("/purchases"), 401)
        print("PASS: masked cards, ownership, quantities, receipt, remaining seats and logout")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", type=Path, required=True)
    if not __debug__:
        parser.error("Run without -O so assertions are enabled.")
    verify(parser.parse_args().config)
