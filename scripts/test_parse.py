"""파서 점검: python scripts/test_parse.py (네트워크를 쓰지 않습니다)"""
import io

from fetch_rates import parse_fed
from fetch_stocks import parse

XML = b"""<m xmlns:f="urn:f"><f:Series SERIES_NAME="A">
<f:Obs OBS_STATUS="A" OBS_VALUE="9" TIME_PERIOD="1989-12-29"/>
<f:Obs OBS_STATUS="A" OBS_VALUE="4.10" TIME_PERIOD="2026-01-02"/>
<f:Obs OBS_STATUS="ND" OBS_VALUE="-9999" TIME_PERIOD="2026-01-03"/></f:Series>
<f:Series SERIES_NAME="B"><f:Obs OBS_STATUS="A" OBS_VALUE="1" TIME_PERIOD="2026-01-02"/></f:Series></m>"""
assert parse_fed(io.BytesIO(XML), {"A"}) == {"A": {"2026-01-02": "4.10"}}

SEC = {"fields": ["cik", "name", "ticker", "exchange"],
       "data": [[320193, "Apple Inc.", "AAPL", "Nasdaq"], [1, "Otc Co", "OTCX", "OTC"], [2, "None Co", "NONE", None]]}
assert parse(SEC) == [{"market": "nasdaq", "ticker": "AAPL", "name": "Apple Inc.", "cik": "0000320193"}]
print("ok")
