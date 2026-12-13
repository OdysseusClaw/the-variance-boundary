"""Synthetic tests only. Run with python3 -B replication/test_hill.py."""
import math
import tempfile
import unittest
from datetime import date, timedelta
from pathlib import Path

from hill import check_sessions, estimate, hill, iso_day, load_rows, observations, window
from rebuild import fixed_sample
from validate import compare


class HillTests(unittest.TestCase):
    def test_analytic_geometric_losses_and_all_return_denominator(self):
        # The first 100 magnitudes have evenly spaced logs. Other returns
        # are gains or zero. For any k<100, sum(log Xi/X[k+1])=.02*k*(k+1)/2.
        vals = [-math.exp(.02 * i) for i in range(100)] + [0.0, 0.01] * 150
        rows = [(date(2000, 1, 1) + timedelta(days=i), v) for i, v in enumerate(vals)]
        result, tail = estimate(rows)
        self.assertEqual((result['daily_returns'], result['k_sqrt'], len(tail)), (400, 20, 20))
        for name, k in [('sqrt', 20), ('0.5pct', 2), ('1pct', 4), ('2pct', 8)]:
            self.assertAlmostEqual(result['alpha_down_' + name], 2 / (.02 * (k + 1)))
        self.assertAlmostEqual(result['threshold_neg_log_return'], math.exp(.02 * 79))

    def test_hill_rejects_undefined_tail(self):
        for losses, k in [([(1.0, 1)], 1), ([(2.0, 2), (2.0, 1)], 1), ([], 0)]:
            with self.assertRaises(ValueError):
                hill(losses, k)
        with self.assertRaises(ValueError):
            estimate([(date.today(), -.01)] * 199)

    def test_hand_calculation(self):
        # Largest losses 8 and 4, threshold 2: sum log ratios = log(8).
        fit, threshold = hill([(8, 0), (4, 0), (2, 0), (1, 0)], 2)
        self.assertAlmostEqual(fit, 2 / math.log(8))
        self.assertEqual(threshold, 2)

    def test_comparison_rejects_tampering(self):
        base = dict(series='synthetic', end='2000-01-05', alpha_down_sqrt='3.5', k_sqrt='12')
        self.assertEqual(compare([base], [base]), 0)
        for key, value in [('k_sqrt', '13'), ('alpha_down_sqrt', 'nan'), ('alpha_down_sqrt', '3.4')]:
            with self.assertRaises(ValueError):
                compare([base], [dict(base, **{key: value})])


class InputTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)

    def file(self, content, name='input.csv'):
        path = Path(self.tmp.name) / name
        path.write_text(content, encoding='utf-8')
        return path

    def test_close_returns_formed_before_selection(self):
        path = self.file('Date,Close\n2000-01-03,100\n2000-01-04,50\n2000-01-05,40\n2000-01-06,60\n')
        rows = observations(path, 'closes')
        d = iso_day('2000-01-05')
        kept = window(rows, exclude=(d, d))
        self.assertEqual([r[0].day for r in kept], [4, 6])
        self.assertAlmostEqual(kept[0][1], math.log(.5))
        self.assertAlmostEqual(kept[1][1], math.log(1.5))  # not log(60/50)
        self.assertEqual(window(rows, start=d, end=d), [rows[1]])

    def test_french_units_first_row_and_header_mapping(self):
        path = self.file('Daily factors\n,RF,SMB,Mkt-RF\n20000103,0.25,2,-1.25\n'
                         '20000104,0.1,4,1.4\n\nCopyright 2000 Example\n')
        rows = observations(path, 'french')
        self.assertEqual(len(rows), 2)
        self.assertAlmostEqual(rows[0][1], math.log(.99))
        self.assertAlmostEqual(rows[1][1], math.log(1.015))

    def test_invalid_closes_dates_and_headers(self):
        for value in ['0', '-4', 'nan', 'inf', '']:
            with self.subTest(value=value), self.assertRaises(ValueError):
                load_rows(self.file('Date,Close\n2000-01-04,' + value + '\n'), 'closes')
        for value in ['2000-01-04', '2000-01-03', '2000-04-31', '20000105']:
            with self.subTest(value=value), self.assertRaises(ValueError):
                load_rows(self.file(f'Date,Close\n2000-01-04,10\n{value},11\n'), 'closes')
        with self.assertRaises(ValueError):
            load_rows(self.file('Date,Close,Close\n2000-01-04,1,2\n'), 'closes')

    def test_french_bad_records_are_not_skipped(self):
        for line in ['20000105,-99.99,0', '20000105,-1,-999', '20000105,-100,0',
                     '20001301,0,0', 'bad,0,0', '200001,0,0', '20000105,0']:
            with self.subTest(line=line), self.assertRaises(ValueError):
                load_rows(self.file(',Mkt-RF,RF\n20000104,1,0\n' + line), 'french')

    def test_missing_short_session_and_historical_long_gap(self):
        path = self.file('Date,Close\n2000-01-03,10\n2000-01-05,8\n')
        calendar = self.file('Date\n2000-01-03\n2000-01-04\n2000-01-05\n', 'calendar.csv')
        with self.assertRaisesRegex(ValueError, '1 missing'):
            observations(path, 'closes', calendar)
        self.assertEqual(len(observations(path, 'closes')), 1)  # no calendar: unknown
        dates = [iso_day(d) for d in ['1933-03-03', '1933-03-15']]
        rows = [(d, 1) for d in dates]
        with self.assertRaisesRegex(ValueError, 'unreviewed gap'):
            check_sessions(rows)
        check_sessions(rows, dates, allowed=[tuple(dates)])

    def test_vintage_rebuild_rejects_incomplete_calendar(self):
        path = self.file('Date,Close\n1962-01-02,10\n1962-01-03,9\n')
        with self.assertRaisesRegex(ValueError, 'dates differ'):
            fixed_sample(path, 'closes')


if __name__ == '__main__':
    unittest.main()
