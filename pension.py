# 연금복권720+ 새 회차를 받아 pension.json에 저장하고, 결과를 푸시로 보내요
# 실행: python3 pension.py, FCM_TOKEN=<구글 접근 토큰> python3 pension.py push  (GitHub이 목요일 저녁마다 실행해요)
# pension.json 한 줄: [회차, 1등 조와 여섯 자리, 보너스 여섯 자리]
import datetime
import json
import re
import sys
import time

import push
import update

FIRST = datetime.datetime(2020, 5, 7, 10, 5, tzinfo=datetime.timezone.utc)  # 1회, 한국 목요일 19:05
PATH = update.ROOT / 'pension.json'


def pension_row(r):
    row = [r['psltEpsd'], r['wnBndNo'] + r['wnRnkVl'], r['bnsRnkVl']]
    assert re.fullmatch(r'[1-5]\d{6}', row[1]) and re.fullmatch(r'\d{6}', row[2]), row
    return row


def fetch():
    return [pension_row(r) for r in update.get('/pt720/selectPstPt720WnList.do', key='result')]


def main():
    clock = lambda: datetime.datetime.now(datetime.timezone.utc)
    now = clock()
    window = update.poll_window(now, FIRST)
    if window and now < window[0]:
        print(f'{window[0]}까지 기다려요', flush=True)
        time.sleep((window[0] - now).total_seconds())
        now = window[0]
    last = update.last_round(now, FIRST)
    rows = json.loads(PATH.read_text())
    while len(rows) < last:
        rows = update.merge(rows, fetch())
        # 추첨 직후면 올라올 때까지 2분에 한 번만 다시 물어봐요
        if len(rows) >= last or not window or clock() >= window[1]:
            break
        time.sleep(120)
    PATH.write_text('[\n' + ',\n'.join(json.dumps(r, separators=(',', ':')) for r in rows) + '\n]\n')
    print(f'연금복권 {len(rows)}회까지, 추첨은 {last}회까지')
    # 하루가 지나도 없으면 실패로 끝내서 GitHub이 메일로 알려주게 해요
    if len(rows) < last and now - (FIRST + (last - 1) * update.WEEK) > datetime.timedelta(days=1):
        sys.exit(f'연금복권 {last}회 당첨번호를 아직 못 받았어요')


def message(row):
    n = row[0]
    return push.note(f'p{n}', f'{n}회 연금복권', {'pension': ' '.join(map(str, row))}, 1000000 + n)


def send():
    row = json.loads(PATH.read_text())[-1]
    push.deliver(row[0], FIRST, f'pushed-p{row[0]}', lambda: message(row))


if __name__ == '__main__':
    send() if sys.argv[1:] == ['push'] else main()
