"""Generate transparent fixed-coupon payment schedules and detect irregular periods."""
import argparse
import json
import sys
from pathlib import Path
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
from datetime import date, timedelta
import calendar


def whole(value, name, low=1, high=1200):
    if isinstance(value, bool) or not isinstance(value, int) or not low <= value <= high:
        raise ValueError(f"{name} must be an integer from {low} to {high}")
    return value

def day(value, name):
    try:
        if not isinstance(value, str) or len(value) != 10:
            raise ValueError()
        return date.fromisoformat(value)
    except ValueError:
        raise ValueError(f"{name} must be YYYY-MM-DD") from None

def money(value, name):
    if isinstance(value, bool) or not isinstance(value, (int, float, str)):
        raise ValueError(f"{name} must be numeric")
    try:
        result = Decimal(str(value))
    except InvalidOperation:
        raise ValueError(f"{name} must be numeric") from None
    if not result.is_finite():
        raise ValueError(f"{name} must be finite")
    return result

def monthback(anchor, months, preserve_eom):
    total = anchor.year * 12 + anchor.month - 1 - months
    year, month0 = divmod(total, 12)
    month = month0 + 1
    last = calendar.monthrange(year, month)[1]
    is_eom = anchor.day == calendar.monthrange(anchor.year, anchor.month)[1]
    return date(year, month, last if preserve_eom and is_eom else min(anchor.day, last))


def run(data):
    issue = day(data['issue_date'], 'issue_date')
    maturity = day(data['maturity_date'], 'maturity_date')
    face = money(data['face'], 'face')
    rate = money(data['coupon_rate'], 'coupon_rate')
    freq = whole(data.get('payments_per_year', 2), 'payments_per_year', 1, 12)
    eom = data.get('preserve_end_of_month', True)
    if not isinstance(eom, bool) or 12 % freq or issue >= maturity or face <= 0 or rate < 0:
        raise ValueError('invalid bond terms: use positive face, nonnegative rate, issue before maturity, frequency dividing 12 and Boolean end-of-month flag')
    months = 12 // freq
    if (maturity.year-issue.year)*12+maturity.month-issue.month > 1200:
        raise ValueError('term exceeds 100 years')
    dates = []
    for i in range(1201):
        payment = monthback(maturity, i * months, eom)
        if payment == issue:
            break
        if payment < issue:
            raise ValueError('irregular first coupon: supply a regular schedule or use an explicit stub convention elsewhere')
        dates.append(payment)
    else:
        raise ValueError('schedule too long')
    coupon = (face * rate / freq).quantize(Decimal('0.01'), rounding=ROUND_HALF_UP)
    schedule = []
    for payment in reversed(dates):
        principal = face if payment == maturity else Decimal(0)
        schedule.append({'date': payment.isoformat(), 'coupon': str(coupon), 'principal': str(principal), 'total': str(coupon+principal)})
    return {'payments': schedule, 'total_coupon': str(coupon*len(schedule)), 'convention': 'unadjusted calendar, regular maturity-anchored coupons'}

def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('input', help='JSON file, or - for stdin')
    args = parser.parse_args(argv)
    try:
        raw = sys.stdin.read() if args.input == '-' else Path(args.input).read_text(encoding='utf-8')
        data = json.loads(raw)
        if not isinstance(data, dict):
            raise ValueError('input must be a JSON object')
        print(json.dumps(run(data), indent=2, allow_nan=False))
    except (ValueError, TypeError, KeyError, ArithmeticError, OSError) as error:
        print(f'error: {error}', file=sys.stderr)
        return 2
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
