# 실행: python3 test_pension.py
import datetime
import json
import unittest

import pension
import push
import update

ROWS = json.loads(pension.PATH.read_text())


def kst(day, hour, minute):
    return datetime.datetime(2026, 12, day, hour, minute, tzinfo=push.KST)


class Test(unittest.TestCase):
    def test_저장된_회차는_빠짐없이_이어져요(self):
        self.assertEqual([r[0] for r in ROWS], list(range(1, len(ROWS) + 1)))
        self.assertEqual(ROWS[346], [347, '5329786', '080077'])

    def test_회차는_목요일_1905에_바뀌어요(self):
        self.assertEqual(update.last_round(kst(31, 19, 4), pension.FIRST), 347)
        self.assertEqual(update.last_round(kst(31, 19, 5), pension.FIRST), 348)

    def test_물어보는_시간은_7시_15분부터_50분까지(self):
        window = (kst(31, 19, 15), kst(31, 19, 50))
        self.assertIsNone(update.poll_window(kst(31, 18, 29), pension.FIRST))
        self.assertEqual(update.poll_window(kst(31, 18, 37), pension.FIRST), window)
        self.assertIsNone(update.poll_window(kst(31, 19, 50), pension.FIRST))

    def test_응답_읽기(self):
        r = {'psltEpsd': 348, 'wnBndNo': '1', 'wnRnkVl': '000012', 'bnsRnkVl': '000345'}
        self.assertEqual(pension.pension_row(r), [348, '1000012', '000345'])
        with self.assertRaises(AssertionError):
            pension.pension_row({**r, 'wnRnkVl': '12'})

    def test_푸시(self):
        m = pension.message([348, '1000012', '000345'])
        self.assertEqual(m['topic'], 'p348')
        self.assertEqual(m['data'], {'pension': '348 1000012 000345'})
        self.assertEqual(m['notification']['title'], '348회 연금복권 추첨이 끝났어요')
        self.assertEqual(m['apns']['headers']['apns-collapse-id'], '1000348')


if __name__ == '__main__':
    unittest.main()
