"""Verify ticket prices against the demo data scenarios in docs/demo_data.md"""

from datetime import date, datetime
from decimal import Decimal
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from pricing import ticket_price


# (screening ID, 3D, enhanced sound, release date, screening start, expected)
# The 0/1 flags match what MySQL returns for BOOLEAN columns
CASES = [
    (1, 0, 0, date(2026, 9, 1), datetime(2027, 1, 11, 10, 0), "15.00"),
    (2, 0, 0, date(2022, 5, 20), datetime(2027, 1, 11, 11, 40), "12.00"),
    (3, 1, 0, date(2026, 7, 10), datetime(2027, 1, 11, 10, 0), "20.00"),
    (4, 1, 0, date(2021, 6, 18), datetime(2027, 1, 11, 12, 0), "16.00"),
    (5, 0, 1, date(2026, 10, 2), datetime(2027, 1, 11, 10, 0), "18.00"),
    (6, 0, 1, date(2020, 3, 6), datetime(2027, 1, 11, 12, 0), "14.40"),
    (7, 1, 1, date(2026, 9, 1), datetime(2027, 1, 11, 10, 0), "23.00"),
    (8, 1, 1, date(2022, 5, 20), datetime(2027, 1, 11, 12, 0), "18.40"),
    (9, 0, 0, date(2025, 1, 11), datetime(2027, 1, 11, 15, 0), "15.00"),
    (10, 0, 0, date(2025, 1, 11), datetime(2027, 1, 12, 15, 0), "12.00"),
    (11, 0, 0, date(2024, 2, 29), datetime(2026, 2, 28, 15, 0), "15.00"),
    (12, 0, 0, date(2024, 2, 29), datetime(2026, 3, 1, 15, 0), "12.00"),
]


def main():
    failures = 0

    for screening_id, supports_3d, enhanced_sound, release, start, expected in CASES:
        price = ticket_price(supports_3d, enhanced_sound, release, start)

        if price != Decimal(expected):
            print(
                f"FAIL: screening {screening_id} expected EUR {expected}, "
                f"got EUR {price}",
                file=sys.stderr,
            )
            failures += 1

    if failures:
        print(f"{failures} of {len(CASES)} pricing checks failed", file=sys.stderr)
        return 1

    print(f"PASS: all {len(CASES)} pricing scenarios match docs/demo_data.md")
    return 0


if __name__ == "__main__":
    sys.exit(main())
