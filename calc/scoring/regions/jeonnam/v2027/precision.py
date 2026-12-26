"""Precision used by the existing Jeonnam 2027 calculation."""

from decimal import Decimal, ROUND_HALF_UP
from calc.scoring.utils import decimal_value

ZERO = Decimal("0")
SIX_PLACES = Decimal("0.000001")
FOUR_PLACES = Decimal("0.0001")
THREE_PLACES = Decimal("0.001")

def rounded(value, places=SIX_PLACES):
    return decimal_value(value).quantize(places, rounding=ROUND_HALF_UP)
