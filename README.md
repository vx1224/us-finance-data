# us-finance-data

한국어 | [English](README.en.md)

미국 상장 종목 목록과 금리·환율을 **설치 없이 바로 받아 쓸 수 있는 CSV**로 모아 둔 저장소입니다.
미국 장 마감 후(미국 동부 16:20, 한국시간 화~토 06:20·서머타임 05:20) GitHub Actions가 자동으로 업데이트합니다.
데이터를 쓰는 데는 **API 키도 가입도 필요 없습니다.**

한국 데이터는 [kr-finance-data](https://github.com/vx1224/kr-finance-data)에 있습니다.

## 들어 있는 데이터

| 폴더 | 내용 | 출처 |
| --- | --- | --- |
| `data/stocks/` | 나스닥·NYSE·CBOE 상장 종목 (티커, 회사명, SEC 고유번호 CIK) | 미국 증권거래위원회(SEC) |
| `data/rates/` | 연방기금 실효금리, SOFR, 국채 3개월~30년, 물가연동국채 5년·10년 | 연준 H.15, 뉴욕 연은 |
| `data/fx/` | 원·엔·위안/달러, 달러/유로, 달러지수(광의) | 연준 H.10 |
| `data/latest.json` | 각 시리즈의 최신 값 한눈에 보기 | — |

금리·환율 파일은 모두 `date,value` 두 열이고 1990년부터 있습니다(그 뒤에 시작된 지표는 시작일부터). 값이 없는 휴장일은 행이 없습니다.

| 파일 | 지표 | 같은 FRED 코드 |
| --- | --- | --- |
| `rates/effr.csv` | 연방기금 실효금리 (%, 주말 포함) | `DFF` |
| `rates/sofr.csv` | SOFR (%) | `SOFR` |
| `rates/ust_3m.csv`, `ust_6m`, `ust_1y`, `ust_2y`, `ust_5y`, `ust_10y`, `ust_30y` | 국채 금리 (%) | `DGS3MO`, `DGS6MO`, `DGS1`, `DGS2`, `DGS5`, `DGS10`, `DGS30` |
| `rates/tips_5y.csv`, `tips_10y` | 물가연동국채(실질) 금리 (%) | `DFII5`, `DFII10` |
| `fx/usd_krw.csv`, `usd_jpy`, `usd_cny` | 1달러당 원, 엔, 위안 | `DEXKOUS`, `DEXJPUS`, `DEXCHUS` |
| `fx/eur_usd.csv` | 1유로당 달러 | `DEXUSEU` |
| `fx/usd_broad.csv` | 달러지수 (광의, 명목). 흔히 보는 DXY와 다른 지수입니다 | `DTWEXBGS` |

**발표 시차:** 금리는 보통 1영업일 늦고, 환율은 연준이 매주 월요일에 지난주 값을 한꺼번에 발표해 최대 일주일 넘게 늦을 수 있습니다. 실시간 시세 용도로는 맞지 않습니다.

### `latest.json` 형식

```json
{
  "updated": "2026-12-19T07:15:40+09:00",
  "updated_us_eastern": "2026-12-18T17:15:40-05:00",
  "series": {
    "ust_10y": {"name": "미국채 10년", "group": "rates", "date": "2026-12-17", "value": "4.99"}
  }
}
```

`series`의 키는 CSV 파일 이름과 같고, `date`는 그 값의 기준일, `value`는 문자열입니다.

## 바로 쓰기

```python
import pandas as pd

base = "https://raw.githubusercontent.com/vx1224/us-finance-data/main/data"
stocks = pd.read_csv(f"{base}/stocks/all.csv", dtype=str, keep_default_na=False)  # 티커 NA가 빈 값으로 바뀌지 않게
y10 = pd.read_csv(f"{base}/rates/ust_10y.csv", index_col="date", parse_dates=True)["value"]
```

## 직접 실행하기

외부 라이브러리 없이 파이썬 3.10 이상만 있으면 됩니다.

```bash
python scripts/fetch_rates.py
SEC_USER_AGENT="이름 이메일" python scripts/fetch_stocks.py
python scripts/test_parse.py   # 파서 점검
```

- SEC는 요청에 연락처를 적도록 요구합니다. API 키가 아니라 `이름 이메일` 형식의 문자열이며, SEC에만 전송됩니다.
- 수집 항목은 `scripts/series.json`에서 추가하거나 뺄 수 있습니다.
- 포크했다면 **Settings → Secrets and variables → Actions**에 `SEC_USER_AGENT`를 등록하고, **Actions** 탭에서 워크플로를 활성화하고 `데이터 업데이트`를 한 번 수동 실행하세요.

## 출처와 이용 조건

- 국채·연방기금 금리(H.15), 환율(H.10): Board of Governors of the Federal Reserve System
- 상장 종목: U.S. Securities and Exchange Commission
- SOFR: The SOFR data is subject to the Terms of Use posted at newyorkfed.org. The New York Fed is not responsible for publication of the SOFR data by us-finance-data, does not sanction or endorse any particular republication, and has no liability for your use.

이용 시 원출처를 밝혀 주세요. 이 저장소는 공식 자료가 아니며 원본과 차이가 있을 수 있습니다. 투자 권유가 아닙니다.
코드(`scripts/`)는 MIT 라이선스입니다.

## 기여

빠진 지표나 잘못된 값을 발견하면 이슈나 PR로 알려 주세요.
