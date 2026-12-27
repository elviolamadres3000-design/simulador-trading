"""Datos de empresa desde SEC EDGAR (submissions) para el dashboard cuando Yahoo bloquea sus fundamentales.

Por ticker del S&P 100 y de las carteras: nombre, descripción SIC (industria) y las fechas de los 8-K con
item 2.02 ("Results of Operations"), que son los comunicados de resultados trimestrales (earnings).
Salida: data/sec_extra.csv  (ticker, nombre, industria, fechas_earnings separadas por ;)
"""
import json
import sys
import time
from pathlib import Path

import pandas as pd
import requests

sys.path.insert(0, ".")
from sim.config import BENCHMARK, STATE_DIR, UNIVERSO  # noqa: E402

H = {"User-Agent": "SimuladorTrading Research simulador.trading.research@gmail.com",
     "Accept-Encoding": "gzip, deflate"}

mapa = requests.get("https://www.sec.gov/files/company_tickers.json", headers=H, timeout=60).json()
cik = {v["ticker"].replace(".", "-"): int(v["cik_str"]) for v in mapa.values()}
extra = set()
for f in Path(STATE_DIR).glob("*.json"):
    try:
        extra |= set(json.loads(f.read_text()).get("acciones", {}))
    except Exception:  # noqa: BLE001
        pass
tickers = [t for t in dict.fromkeys(list(UNIVERSO) + sorted(extra)) if t in cik and t != BENCHMARK]
print(f"{len(tickers)} tickers con CIK")

filas = []
for t in tickers:
    try:
        r = requests.get(f"https://data.sec.gov/submissions/CIK{cik[t]:010d}.json", headers=H, timeout=60)
        if r.status_code != 200:
            print(t, r.status_code)
            continue
        j = r.json()
        rec = j.get("filings", {}).get("recent", {})
        fechas = [f for f, form, it in zip(rec.get("filingDate", []), rec.get("form", []), rec.get("items", []))
                  if form == "8-K" and "2.02" in (it or "")]
        filas.append({"ticker": t, "nombre": j.get("name"), "industria": j.get("sicDescription"),
                      "fechas_earnings": ";".join(sorted(fechas)[-12:])})
    except Exception as e:  # noqa: BLE001
        print(f"{t}: {e}")
    time.sleep(0.12)
pd.DataFrame(filas).to_csv("data/sec_extra.csv", index=False)
print(len(filas), "empresas")
