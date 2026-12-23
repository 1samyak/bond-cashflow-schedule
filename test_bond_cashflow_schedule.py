import unittest
from bond_cashflow_schedule import run


class TestTool(unittest.TestCase):
    def test_semiannual(self):
        r=run(dict(issue_date='2025-06-30',maturity_date='2026-06-30',face='1000',coupon_rate='0.06'))
        self.assertEqual([p['date'] for p in r['payments']],['2025-12-31','2026-06-30'])
        self.assertEqual(r['payments'][-1]['total'],'1030.00')
        self.assertEqual(r['total_coupon'],'60.00')
    def test_leap_eom(self):
        r=run(dict(issue_date='2024-02-29',maturity_date='2025-02-28',face=100,coupon_rate=0))
        self.assertEqual(r['payments'][0]['date'],'2024-08-31')
    def test_no_eom(self):
        r=run(dict(issue_date='2025-06-30',maturity_date='2026-06-30',face=100,coupon_rate=0,preserve_end_of_month=False))
        self.assertEqual(r['payments'][0]['date'],'2025-12-30')
    def test_stub_rejected(self):
        with self.assertRaises(ValueError): run(dict(issue_date='2025-07-01',maturity_date='2026-06-30',face=100,coupon_rate=0))
    def test_frequency(self):
        with self.assertRaises(ValueError): run(dict(issue_date='2025-06-30',maturity_date='2026-06-30',face=100,coupon_rate=0,payments_per_year=5))
    def test_negative(self):
        with self.assertRaises(ValueError): run(dict(issue_date='2025-06-30',maturity_date='2026-06-30',face=100,coupon_rate=-1))


if __name__ == "__main__":
    unittest.main()
