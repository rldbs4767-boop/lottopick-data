# 새 회차 결과를 푸시로 보내요. r<회차>를 신청한 폰만 받고, 내 번호와 맞추는 일은 폰이 해요
# 실행: FCM_TOKEN=<구글 접근 토큰> python3 push.py  (GitHub이 토요일 밤 9시 20분에 맞춰 실행해요)
import datetime
import json
import os
import subprocess
import sys
import time
import urllib.request

import update

PROJECT = 'chamatdam-lupang'  # 표시 이름은 LottoPick
KST = datetime.timezone(datetime.timedelta(hours=9))


def wait_seconds(now, draw):
    """보내기까지 기다릴 초. 지금 보내면 안 되면 None"""
    since = now - draw
    if since < datetime.timedelta(minutes=45):  # 9시 20분 전
        return (draw + datetime.timedelta(minutes=45) - now).total_seconds()
    if since > datetime.timedelta(days=1):
        return None  # 지난 결과는 안 보내요
    return 0 if 8 <= now.astimezone(KST).hour < 23 else None  # 한밤중에는 안 깨워요. 다음 실행 때 보내요


def message(row):
    n = row[0]
    return note(f'r{n}', f'{n}회 로또', {'draw': json.dumps(row, separators=(',', ':'))}, n)


def note(topic, name, data, number):
    """number는 폰이 예약해 둔 예비 알림 번호 (앱의 lib/notify.dart)"""
    return {
        'topic': topic,
        # 폰이 번호를 못 맞춰봤을 때만 이 글이 그대로 보여요
        'notification': {'title': f'{name} 추첨이 끝났어요', 'body': '당첨됐는지 눌러서 확인하세요.'},
        'data': data,
        'apns': {
            'headers': {'apns-priority': '10', 'apns-collapse-id': str(number)},
            'payload': {'aps': {'mutable-content': 1, 'sound': 'default'}},
        },
    }


def send(message, token):
    req = urllib.request.Request(
        f'https://fcm.googleapis.com/v1/projects/{PROJECT}/messages:send',
        data=json.dumps({'message': message}).encode(),
        headers={'Authorization': f'Bearer {token}', 'Content-Type': 'application/json'},
    )
    with urllib.request.urlopen(req, timeout=30) as res:
        return json.load(res)['name']


def deliver(n, first, tag, make):
    """아직 안 보냈고 보낼 때가 됐으면, 시간을 맞춰 make()가 만든 글을 보내요"""
    git = lambda *a: subprocess.run(['git', *a], capture_output=True, text=True)
    if git('ls-remote', '--exit-code', '--tags', 'origin', tag).returncode == 0:
        return print(f'{n}회는 이미 보냈어요')
    wait = wait_seconds(datetime.datetime.now(datetime.timezone.utc), first + (n - 1) * update.WEEK)
    if wait is None:
        return print(f'{n}회는 지금 보내지 않아요')
    print(f'{wait:.0f}초 뒤에 {n}회를 보내요', flush=True)
    time.sleep(wait)
    print('보냄', send(make(), os.environ['FCM_TOKEN']))
    git('tag', tag)
    if git('push', 'origin', tag).returncode:
        sys.exit('보냈다는 표시를 못 남겼어요')


def main():
    row = json.loads((update.ROOT / 'draws.json').read_text())[-1]
    n = row[0]

    def make():
        if not row[13]:  # 금액이 늦게 올라왔으면 보내기 직전에 한 번 더 받아봐요
            try:
                return message(update.fetch(n, n)[0])
            except Exception as e:
                print('금액 다시 받기 실패:', e)
        return message(row)

    deliver(n, update.FIRST, f'pushed-{n}', make)


if __name__ == '__main__':
    main()
