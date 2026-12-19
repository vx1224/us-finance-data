"""미국 금리·환율을 연준(H.15, H.10)과 뉴욕 연은에서 받아 data/rates, data/fx 에 CSV로 저장합니다.

사용법:
    python scripts/fetch_rates.py

API 키도 외부 라이브러리도 필요 없습니다. 매번 전체 기간을 새로 받으므로 과거 수정치도 반영됩니다.
"""
import csv
import datetime as dt
import io
import json
import sys
import urllib.request
import xml.etree.ElementTree as ET
import zipfile
from pathlib import Path
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
CONFIG = Path(__file__).resolve().parent / "series.json"
START_DATE = "1990-01-01"
FED_URL = "https://www.federalreserve.gov/releases/{0}/data/FRB_{0}_xml.zip"
NYFED_URL = "https://markets.newyorkfed.org/api/rates/{}/search.json?startDate={}&endDate={}"
KST = dt.timezone(dt.timedelta(hours=9))  # 한국은 서머타임이 없어 고정 +09:00


def get(url: str) -> bytes:
    # 연준 서버는 파이썬 기본 User-Agent를 403으로 막습니다
    req = urllib.request.Request(url, headers={"User-Agent": "us-finance-data/1.0"})
    with urllib.request.urlopen(req, timeout=120) as r:
        return r.read()


def parse_fed(xml_file, codes: set[str]) -> dict[str, dict[str, str]]:
    """연준 SDMX XML에서 원하는 시리즈만 {코드: {날짜: 값}}으로 꺼냅니다."""
    out, name = {}, None
    for event, el in ET.iterparse(xml_file, ("start", "end")):
        tag = el.tag.rpartition("}")[2]
        if event == "start" and tag == "Series":
            name = el.get("SERIES_NAME")
        elif event == "end" and tag == "Obs":
            # OBS_STATUS가 A가 아니면 휴장 등으로 값이 없는 날(-9999)입니다
            if name in codes and el.get("OBS_STATUS") == "A" and el.get("TIME_PERIOD") >= START_DATE:
                out.setdefault(name, {})[el.get("TIME_PERIOD")] = el.get("OBS_VALUE")
        elif event == "end" and tag == "Series":
            el.clear()
    return out


def fetch_fed(release: str, codes: set[str]) -> dict[str, dict[str, str]]:
    z = zipfile.ZipFile(io.BytesIO(get(FED_URL.format(release.lower()))))
    with z.open(next(n for n in z.namelist() if n.endswith("_data.xml"))) as f:
        return parse_fed(f, codes)


def fetch_nyfed(codes: set[str]) -> dict[str, dict[str, str]]:
    today = dt.datetime.now(dt.timezone.utc).date()
    out = {}
    for code in codes:
        rows = json.loads(get(NYFED_URL.format(code, START_DATE, today)))["refRates"]
        out[code] = {r["effectiveDate"]: f"{r['percentRate']:.2f}" for r in rows}
    return out


def read_csv(path: Path) -> dict[str, str]:
    if not path.exists():
        return {}
    with path.open(encoding="utf-8") as f:
        return {r["date"]: r["value"] for r in csv.DictReader(f)}


def write_csv(path: Path, data: dict[str, str]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(["date", "value"])
        w.writerows(sorted(data.items()))


def updated_times() -> dict[str, str]:
    """업데이트 시각을 한국 시간과 미국 동부 시간(서머타임 반영)으로 돌려줍니다."""
    now = dt.datetime.now(dt.timezone.utc)
    out = {"updated": now.astimezone(KST).isoformat(timespec="seconds")}
    try:
        out["updated_us_eastern"] = now.astimezone(ZoneInfo("America/New_York")).isoformat(timespec="seconds")
    except ZoneInfoNotFoundError:  # tzdata가 없는 윈도우 파이썬에서는 한국 시간만 적습니다
        pass
    return out


def main() -> int:
    config = json.loads(CONFIG.read_text(encoding="utf-8"))
    series = [(g, s) for g in ("rates", "fx") for s in config[g]]

    fetched = {}
    for source in sorted({s["source"] for _, s in series}):
        codes = {s["code"] for _, s in series if s["source"] == source}
        try:
            fetched[source] = fetch_nyfed(codes) if source == "NYFED" else fetch_fed(source, codes)
        except Exception as e:  # 한 출처가 실패해도 나머지는 계속
            print(f"  ! {source}: {e}", file=sys.stderr)

    latest, failed = {}, 0
    for group, s in series:
        path = DATA / group / f"{s['id']}.csv"
        old = read_csv(path)
        new = fetched.get(s["source"], {}).get(s["code"], {})
        if not new or len(new) < len(old) * 0.9:  # 덜 받아진 파일로 기존 데이터를 덮어쓰지 않습니다
            print(f"  ! {s['id']}: {len(new)}건만 받아져 저장하지 않습니다 (기존 {len(old)}건)", file=sys.stderr)
            failed += 1
            new = old
        else:
            write_csv(path, new)
        if new:
            d = max(new)
            latest[s["id"]] = {"name": s["name"], "group": group, "date": d, "value": new[d]}
            print(f"  {s['id']:<10} {len(new):>6}건, 최신 {d} = {new[d]}")

    if failed < len(series):
        (DATA / "latest.json").write_text(
            json.dumps({**updated_times(), "series": latest}, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8")
    print(f"완료: {len(series) - failed}개 시리즈, 실패 {failed}개")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
