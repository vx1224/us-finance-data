# us-finance-data

[한국어](README.md) | English

US stock listings, interest rates and FX rates as **plain CSV files you can use without installing anything**.
GitHub Actions updates them after the US market close (16:20 US Eastern, Mon-Fri).
**No API key or sign-up is needed to use the data.**

For Korean data, see [kr-finance-data](https://github.com/vx1224/kr-finance-data).

## What's inside

| Folder | Contents | Source |
| --- | --- | --- |
| `data/stocks/` | Nasdaq, NYSE and CBOE listings (ticker, company name, SEC CIK) | U.S. SEC |
| `data/rates/` | Effective fed funds rate, SOFR, Treasuries 3M-30Y, TIPS 5Y and 10Y | Federal Reserve H.15, New York Fed |
| `data/fx/` | KRW, JPY and CNY per USD, USD per EUR, broad dollar index | Federal Reserve H.10 |
| `data/latest.json` | Latest value of every series at a glance | — |

Rate and FX files have two columns, `date,value`, starting in 1990 (or when the series began). Days without a value have no row.

| File | Series | Equivalent FRED ID |
| --- | --- | --- |
| `rates/effr.csv` | Effective fed funds rate (%, includes weekends) | `DFF` |
| `rates/sofr.csv` | SOFR (%) | `SOFR` |
| `rates/ust_3m.csv`, `ust_6m`, `ust_1y`, `ust_2y`, `ust_5y`, `ust_10y`, `ust_30y` | Treasury constant maturity yields (%) | `DGS3MO`, `DGS6MO`, `DGS1`, `DGS2`, `DGS5`, `DGS10`, `DGS30` |
| `rates/tips_5y.csv`, `tips_10y` | Inflation-indexed (real) yields (%) | `DFII5`, `DFII10` |
| `fx/usd_krw.csv`, `usd_jpy`, `usd_cny` | KRW, JPY, CNY per 1 USD | `DEXKOUS`, `DEXJPUS`, `DEXCHUS` |
| `fx/eur_usd.csv` | USD per 1 EUR | `DEXUSEU` |
| `fx/usd_broad.csv` | Nominal broad dollar index (not the DXY) | `DTWEXBGS` |

**Publication lag:** rates usually lag by one business day. The Fed releases FX rates weekly, on Mondays for the previous week, so they can be more than a week old. This is not a real-time feed.

In `latest.json`, `updated` is Korea time, `updated_us_eastern` is the same moment in New York, and each key under `series` matches a CSV file name. `date` is the reference date and `value` is a string. Series names are in Korean.

## Quick start

```python
import pandas as pd

base = "https://raw.githubusercontent.com/vx1224/us-finance-data/main/data"
stocks = pd.read_csv(f"{base}/stocks/all.csv", dtype=str, keep_default_na=False)  # keeps a ticker like "NA" as text
y10 = pd.read_csv(f"{base}/rates/ust_10y.csv", index_col="date", parse_dates=True)["value"]
```

## Running it yourself

Only Python 3.10+ is needed, no third-party packages.

```bash
python scripts/fetch_rates.py
SEC_USER_AGENT="Your Name your@email" python scripts/fetch_stocks.py
python scripts/test_parse.py   # parser self-check
```

- The SEC asks clients to identify themselves. This is not an API key, just a `Name email` string, and it is sent only to the SEC.
- Add or remove series in `scripts/series.json`.
- In a fork, add `SEC_USER_AGENT` under **Settings → Secrets and variables → Actions**, then enable workflows in the **Actions** tab and run `데이터 업데이트` (Data update) once manually.

## Sources and terms

- Treasury and fed funds rates (H.15), FX (H.10): Board of Governors of the Federal Reserve System
- Listings: U.S. Securities and Exchange Commission
- SOFR: The SOFR data is subject to the Terms of Use posted at newyorkfed.org. The New York Fed is not responsible for publication of the SOFR data by us-finance-data, does not sanction or endorse any particular republication, and has no liability for your use.

Please credit the original sources. This repository is not an official source, may differ from the originals, and is not investment advice.
The code in `scripts/` is MIT-licensed.
