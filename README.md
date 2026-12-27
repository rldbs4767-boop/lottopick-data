# lottopick-data

내집마련 앱이 읽는 로또 6/45 당첨번호, 당첨금, 당첨 판매점 자료예요. 출처는 [동행복권](https://www.dhlottery.co.kr)이에요.

- `draws.json`: 1회부터 모든 회차. 한 줄은 `[회차, 번호 6개, 보너스, 1등 수, 1등 금액, 2등 수, 2등 금액, 3등 수, 3등 금액]`
- `shops/<회차>.json`: 1·2등 당첨 판매점 (262회부터 공개돼 있고, 옛 회차는 조금씩 채워요)
- 웹 주소: https://rldbs4767-boop.github.io/lottopick-data/draws.json
- `update.py`: 자료를 받아요. 토요일 추첨 뒤 GitHub이 자동으로 실행해요 (`.github/workflows/update.yml`). 하루가 지나도 새 회차가 없으면 실패로 끝나서 메일이 와요.
- `python3 test_update.py`: 검사
