# lottopick-data

내집마련 앱이 읽는 로또 6/45 당첨번호, 당첨금, 당첨 판매점과 연금복권720+ 당첨번호 자료예요. 출처는 [동행복권](https://www.dhlottery.co.kr)이에요.

- `draws.json`: 1회부터 모든 회차. 한 줄은 `[회차, 번호 6개, 보너스, 1등 수, 1등 금액, 2등 수, 2등 금액, 3등 수, 3등 금액]`
- `shops/<회차>.json`: 1·2등 당첨 판매점 (262회부터 공개돼 있고, 옛 회차는 조금씩 채워요)
- `pension.json`: 연금복권 1회부터 모든 회차. 한 줄은 `[회차, 1등 조와 여섯 자리, 보너스 여섯 자리]`
- 웹 주소: https://rldbs4767-boop.github.io/lottopick-data/draws.json
- `update.py`: 자료를 받아요. 토요일 추첨 뒤 GitHub이 자동으로 실행해요 (`.github/workflows/update.yml`). 하루가 지나도 새 회차가 없으면 실패로 끝나서 메일이 와요.
- `pension.py`: 연금복권을 목요일 추첨 뒤에 받고 결과 푸시를 보내요 (`.github/workflows/pension.yml`)
- `python3 test_update.py`, `test_push.py`, `test_pension.py`: 검사
