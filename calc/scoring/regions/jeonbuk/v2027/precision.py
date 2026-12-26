"""Local calculation precision; each region can change it independently."""
from decimal import Decimal, ROUND_DOWN, ROUND_HALF_UP
from calc.scoring.utils import decimal_value

ZERO = Decimal("0")
SIX_PLACES = Decimal("0.000001")

def rounded(value):
    return decimal_value(value).quantize(SIX_PLACES, rounding=ROUND_HALF_UP)


def rounded_training_total(value):
    """연수성적 평정점 합계는 셋째 자리까지 계산하고 넷째 자리부터 버린다."""
    return decimal_value(value).quantize(Decimal("0.001"), rounding=ROUND_DOWN)
