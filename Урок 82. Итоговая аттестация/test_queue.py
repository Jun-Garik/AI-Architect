import unittest
from io import StringIO

import pandas as pd

from analysis import daily_results, method_scores
from model import ROOT, rank, read_queue


class TestQueue(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        data = pd.read_csv(ROOT / 'data/demo.csv.gz')
        cls.rows = rank(data).sort_index()

    def test_limits(self):
        for share, size, sessions, model in [(1, 189, 101, 98),
                                             (20, 3783, 1934, 2097),
                                             (100, 18917, 7030, 7030)]:
            with self.subTest(share=share):
                self.assertEqual(len(self.rows) * share // 100, size)
                for field, expected in [('session_rank', sessions), ('model_rank', model)]:
                    queue = self.rows[self.rows[field] <= size]
                    self.assertEqual(len(queue), size)
                    self.assertEqual(queue.opened.sum(), expected)

    def test_days(self):
        days = daily_results(self.rows, 20)
        self.assertEqual(len(days), 32)
        self.assertEqual(days['Лимит'].sum(), 3772)
        self.assertEqual(days['По сессиям'].sum(), 1910)
        self.assertEqual(days['По модели'].sum(), 2098)
        self.assertEqual((days['Разница'] > 0).sum(), 27)

    def test_models(self):
        actual = []
        answers = self.rows.set_index('row_id').opened
        for score in method_scores(self.rows).values():
            self.assertTrue(score.index.equals(answers.index))
            actual.append(answers.loc[score.nlargest(3783).index].sum())
        self.assertEqual(actual, [1934, 1938, 1936, 1998, 2097])

    def test_example(self):
        data = read_queue(ROOT / 'example.csv')
        self.assertEqual(len(data), 100)
        self.assertNotIn('opened', data)
        queue = rank(data).head(20)
        self.assertEqual(queue.model_rank.tolist(), list(range(1, 21)))
        self.assertTrue(queue.probability.is_monotonic_decreasing)

    def test_invalid_csv(self):
        data = read_queue(ROOT / 'example.csv').head(2)
        for bad in [data.drop(columns='opens'), data.assign(row_id='1'),
                    data.assign(send_hour_msk=24), data.assign(past_rate=1.5),
                    data.assign(sessions_30d=2**53)]:
            with self.assertRaises(ValueError):
                read_queue(StringIO(bad.to_csv(index=False)))

    def test_unknown_type(self):
        data = read_queue(ROOT / 'example.csv').head(1)
        with self.assertRaises(ValueError):
            rank(data.assign(notification_type='unknown'))
