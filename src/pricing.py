"""Calculate ticket prices from the theater equipment and movie release date"""

from datetime import date, datetime
from decimal import Decimal, ROUND_HALF_UP


BASE_PRICE = Decimal("15.00")
SURCHARGE_3D = Decimal("5.00")
SURCHARGE_ENHANCED_SOUND = Decimal("3.00")
DISCOUNT_RATE = Decimal("0.20")
DISCOUNT_AFTER_YEARS = 2
CENT = Decimal("0.01")


def second_anniversary(release_date):
    """Return the last screening date that gets no discount (A12)"""
    year = release_date.year + DISCOUNT_AFTER_YEARS

    try:
        return release_date.replace(year=year)
    except ValueError:
        # A February 29 release has its anniversary on February 28
        return date(year, 2, 28)


def ticket_price(supports_3d, enhanced_sound, release_date, screening_start):
    """Return the price of one ticket in EUR, rounded to two decimal places"""
    if isinstance(screening_start, datetime):
        screening_date = screening_start.date()
    else:
        screening_date = screening_start

    price = BASE_PRICE

    if supports_3d:
        price += SURCHARGE_3D

    if enhanced_sound:
        price += SURCHARGE_ENHANCED_SOUND

    # The discount applies after the surcharges, only after the anniversary
    if screening_date > second_anniversary(release_date):
        price *= 1 - DISCOUNT_RATE

    return price.quantize(CENT, rounding=ROUND_HALF_UP)
