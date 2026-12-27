import datetime
import json
import pathlib
import unittest

from update import last_round, merge, shops_done

UTC = datetime.timezone.utc
DRAWS = json.loads((pathlib.Path(__file__).parent / 'draws.json').read_text())


class Test(unittest.TestCase):
    def test_회차는_토요일_2035에_바뀌어요(self):
        self.assertEqual(last_round(datetime.datetime(2026, 12, 26, 11, 34, tzinfo=UTC)), 1255)
        self.assertEqual(last_round(datetime.datetime(2026, 12, 26, 11, 35, tzinfo=UTC)), 1256)

    def test_저장된_회차는_빠짐없이_이어져요(self):
        self.assertEqual([d[0] for d in DRAWS], list(range(1, len(DRAWS) + 1)))
        self.assertTrue(all(len(d) == 14 for d in DRAWS))

    def test_붙이기(self):
        have = [[1, 0], [2, 0]]
        self.assertEqual(merge(have, [[5, 9], [3, 9], [2, 9]]), [[1, 0], [2, 9], [3, 9]])

    def test_판매점이_다_올라왔는지(self):
        rows = [{'wnShpRnk': 1}] * 15 + [{'wnShpRnk': 2}] * 76
        self.assertTrue(shops_done(rows, DRAWS[1255]))
        self.assertFalse(shops_done(rows[1:], DRAWS[1255]))


if __name__ == '__main__':
    unittest.main()
