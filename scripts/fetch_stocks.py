"""미국 SEC의 상장사 목록을 받아 data/stocks 에 CSV로 저장합니다.

사용법:
    SEC_USER_AGENT="이름 이메일" python scripts/fetch_stocks.py

결과:
    data/stocks/nasdaq.csv, nyse.csv, cboe.csv, all.csv

SEC는 연락처가 담긴 User-Agent를 요구합니다. 외부 라이브러리는 필요 없습니다.
"""
import csv
import json
import os
import sys
import urllib.error
import urllib.request
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / "data" / "stocks"
URL = "https://www.sec.gov/files/company_tickers_exchange.json"
MARKETS = {"Nasdaq": "nasdaq", "NYSE": "nyse", "CBOE": "cboe"}  # 장외(OTC)와 거래소 미상은 뺍니다
FIELDS = ["market", "ticker", "name", "cik"]


def parse(raw: dict) -> list[dict]:
    out = []
    for values in raw["data"]:
        r = dict(zip(raw["fields"], values))
        if r["exchange"] in MARKETS:
            out.append({"market": MARKETS[r["exchange"]], "ticker": r["ticker"],
                        "name": r["name"], "cik": f"{r['cik']:010d}"})
    return sorted(out, key=lambda x: x["ticker"])


def write(path: Path, rows: list[dict], fields: list[str]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields, extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)


def main() -> int:
    ua = os.environ.get("SEC_USER_AGENT")
    if not ua:
        print('::error::SEC_USER_AGENT 환경변수가 없습니다. "이름 이메일" 형식으로 넣어 주세요.')
        return 1
    try:
        with urllib.request.urlopen(urllib.request.Request(URL, headers={"User-Agent": ua}), timeout=60) as r:
            rows = parse(json.load(r))
    except urllib.error.URLError as e:
        # ::error:: 로 시작하면 GitHub Actions 요약 화면에 이유가 표시됩니다
        print(f"::error::SEC 요청 실패: {e} (403이면 SEC_USER_AGENT의 연락처를 확인하세요)")
        return 1
    counts = {m: sum(r["market"] == m for r in rows) for m in MARKETS.values()}
    if counts["nasdaq"] < 1000 or counts["nyse"] < 1000:
        print(f"::error::종목이 너무 적어 저장하지 않습니다: {counts}")
        return 1
    for market in counts:
        write(OUT / f"{market}.csv", [r for r in rows if r["market"] == market], FIELDS[1:])
    write(OUT / "all.csv", rows, FIELDS)
    print(f"완료: 총 {len(rows)}개 종목 {counts}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
