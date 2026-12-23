# Bond cash-flow schedule

A one-year bond issued on 30 June and maturing the following 30 June might pay on 31 December rather than 30 December. A pricing model needs the dates, not just the number of payments. This script creates an explicit maturity-anchored schedule and rejects terms that imply a coupon stub.

## Try it

Python 3.10+; standard library only. From the repository root:

```sh
python bond_cashflow_schedule.py example.json
```

`example.json` describes a 1,000 face-value bond paying a 6% annual coupon twice a year. It generates the following cash flows:

| Payment date | Coupon | Principal | Total |
|---|---:|---:|---:|
| 2025-12-31 | 30.00 | 0 | 30.00 |
| 2026-06-30 | 30.00 | 1,000 | 1,030.00 |

Total coupon: 60.00. Currency units are the same as the input face value.

## Conventions and limits

Work backward from maturity by `12 / payments_per_year` calendar months. The frequency must divide 12. When `preserve_end_of_month` is true and maturity falls on the last day, use month-end dates. Coupons equal face × annual decimal rate ÷ frequency, rounded half-up to cents. Redemption is the original face value. Odd first or last coupons require an explicit stub convention and are rejected; no holiday rolling or business-day adjustments are made.

[TreasuryDirect: Treasury notes](https://www.treasurydirect.gov/marketable-securities/treasury-notes/) is an example of semiannual fixed-rate payments, not a claim of full Treasury convention support.

## Develop

The script accepts a JSON filename or `-` for stdin and writes JSON to stdout. Its `run(data)` function accepts a loaded JSON object. Invalid CLI input exits with code 2.

```sh
python -m unittest discover -v
```

MIT license.
