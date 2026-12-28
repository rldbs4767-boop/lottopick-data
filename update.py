# 동행복권에서 새 회차와 당첨 판매점을 받아 draws.json, shops/<회차>.json에 저장해요
# 실행: python3 update.py [채울 옛 판매점 회차 수]  (GitHub이 토요일 밤마다 자동으로 실행해요)
# draws.json 한 줄: [회차, 번호 6개, 보너스, 1등 수, 1등 금액, 2등 수, 2등 금액, 3등 수, 3등 금액]
import datetime
import json
import pathlib
import sys
import time
import urllib.parse
import urllib.request

HOST = 'https://www.dhlottery.co.kr'
ROOT = pathlib.Path(__file__).parent
FIRST = datetime.datetime(2002, 12, 7, 11, 35, tzinfo=datetime.timezone.utc)  # 1회, 한국 20:35
FIRST_SHOP = 262  # 판매점은 262회부터 공개돼 있어요
WEEK = datetime.timedelta(weeks=1)
SHOP_KEYS = ('ltShpId', 'wnShpRnk', 'shpNm', 'shpAddr', 'shpLat', 'shpLot', 'atmtPsvYnTxt')


def last_round(now, first=FIRST):
    """이미 추첨한 마지막 회차"""
    return (now - first) // WEEK + 1


def get(path, key='list', **query):
    time.sleep(5)  # 몰아서 물어보면 막혀요. 한 번에 하나씩, 5초 쉬고
    url = f'{HOST}{path}?{urllib.parse.urlencode(query)}'
    with urllib.request.urlopen(url, timeout=30) as res:
        return json.load(res)['data'][key] or []


def draw_row(r):
    nums = sorted(r[f'tm{k}WnNo'] for k in range(1, 7))
    bonus = r['bnsWnNo']
    assert len({*nums, bonus}) == 7 and all(1 <= n <= 45 for n in [*nums, bonus]), r['ltEpsd']
    return [r['ltEpsd'], *nums, bonus] + [r[f'rnk{k}{f}'] for k in (1, 2, 3) for f in ('WnNope', 'WnAmt')]


def fetch(start, last):
    got = get('/lt645/selectPstLt645Info.do', srchStrLtEpsd=start, srchEndLtEpsd=last)
    return [draw_row(r) for r in got]


def merge(draws, rows):
    """이미 있는 회차는 바꾸고, 바로 다음 회차만 붙여요"""
    out = list(draws)
    for row in sorted(rows):
        if 1 <= row[0] <= len(out):
            out[row[0] - 1] = row
        elif row[0] == len(out) + 1:
            out.append(row)
    return out


def shops_done(rows, draw):
    """1등, 2등 판매점 수가 당첨자 수와 같으면 다 올라온 거예요"""
    return all(sum(r['wnShpRnk'] == k for r in rows) == draw[6 + 2 * k] for k in (1, 2))


def poll_window(now, first=FIRST):
    """추첨 앞뒤(35분 전~45분 뒤)면 (물어보기 시작할 때, 그만둘 때). 아니면 None"""
    minute = datetime.timedelta(minutes=1)
    draw = first + (last_round(now + 35 * minute, first) - 1) * WEEK
    return (draw + 10 * minute, draw + 45 * minute) if now < draw + 45 * minute else None


def main(backfill):
    now = datetime.datetime.now(datetime.timezone.utc)
    window = poll_window(now)
    if window and now < window[0]:
        print(f'{window[0]}까지 기다려요', flush=True)
        time.sleep((window[0] - now).total_seconds())
        now = window[0]
    last = last_round(now)
    path = ROOT / 'draws.json'
    draws = json.loads(path.read_text())
    if len(draws) < last or not draws[-1][13]:
        start = len(draws) + (1 if draws[-1][13] else 0)  # 금액이 비었으면 그 회차부터 다시
        draws = merge(draws, fetch(start, last))
        # 추첨 직후면 올라올 때까지 2분에 한 번만 다시 물어봐요
        while window and len(draws) < last and datetime.datetime.now(datetime.timezone.utc) < window[1]:
            time.sleep(120)
            draws = merge(draws, fetch(start, last))
        path.write_text('[\n' + ',\n'.join(json.dumps(d, separators=(',', ':')) for d in draws) + '\n]\n')
    print(f'당첨번호 {len(draws)}회까지, 추첨은 {last}회까지')

    folder = ROOT / 'shops'
    folder.mkdir(exist_ok=True)
    missing = [n for n in range(len(draws), FIRST_SHOP - 1, -1) if not (folder / f'{n}.json').exists()]
    new = [n for n in missing if n > len(draws) - 2]
    for n in new + [n for n in missing if n not in new][:backfill]:
        rows = get('/wnprchsplcsrch/selectLtWnShp.do', srchWnShpRnk='all', srchLtEpsd=n)
        # 새 회차는 다 올라온 뒤에만 저장해요. 옛 회차는 있는 그대로
        if rows and (n not in new or shops_done(rows, draws[n - 1])):
            save_shops(folder / f'{n}.json', rows)
        print(f'판매점 {n}회 {len(rows)}줄')

    # 하루가 지나도 새 회차가 없으면 실패로 끝내서 GitHub이 메일로 알려주게 해요
    late = now - (FIRST + (last - 1) * WEEK) > datetime.timedelta(days=1)
    if late and (len(draws) < last or not draws[-1][13]):
        sys.exit(f'{last}회 당첨번호를 아직 못 받았어요')


def save_shops(path, rows):
    # 동행복권 응답과 같은 모양으로, 앱이 쓰는 값만 남겨요
    small = [{k: r[k] for k in SHOP_KEYS} for r in rows]
    path.write_text(json.dumps({'data': {'list': small}}, ensure_ascii=False, separators=(',', ':')))


if __name__ == '__main__':
    main(int(sys.argv[1]) if len(sys.argv) > 1 else 5)
