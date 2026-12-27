# 실행: python3 test_push.py
import datetime
import json
import unittest

import push
import update


def kst(day, hour, minute):
    return datetime.datetime(2027, 1, day, hour, minute, tzinfo=push.KST)


class Test(unittest.TestCase):
    draw = kst(2, 20, 35)  # 1257회 토요일

    def test_wait(self):
        wait = lambda *t: push.wait_seconds(kst(*t), self.draw)
        self.assertEqual(wait(2, 20, 47), 33 * 60)
        self.assertEqual(wait(2, 21, 20), 0)
        self.assertEqual(wait(2, 22, 59), 0)
        self.assertIsNone(wait(2, 23, 0))  # 한밤중
        self.assertIsNone(wait(3, 0, 23))
        self.assertEqual(wait(3, 10, 23), 0)  # 일요일 아침
        self.assertIsNone(wait(4, 10, 23))  # 지난 결과

    def test_window(self):
        window = (kst(2, 20, 45), kst(2, 21, 20))
        self.assertIsNone(update.poll_window(kst(2, 19, 59)))
        for t in ((2, 20, 7), (2, 20, 40), (2, 21, 19)):
            self.assertEqual(update.poll_window(kst(*t)), window)
        self.assertIsNone(update.poll_window(kst(2, 21, 20)))
        self.assertEqual(update.last_round(window[0]), 1257)

    def test_message(self):
        row = [1257, 1, 2, 3, 4, 5, 6, 7, 10, 2000000000, 70, 60000000, 3000, 1500000]
        m = push.message(row)
        self.assertEqual(m['topic'], 'r1257')
        self.assertEqual(json.loads(m['data']['draw']), row)
        self.assertEqual(m['apns']['headers']['apns-collapse-id'], '1257')


if __name__ == '__main__':
    unittest.main()
