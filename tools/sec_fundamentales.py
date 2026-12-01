"""Fundamentales point-in-time desde SEC EDGAR (companyfacts): EPS diluido, ventas y utilidad neta
trimestrales con su fecha de publicación (filed). Salida: data/sec_fundamentales.csv.gz"""
import sys
import time

import pandas as pd
import requests

sys.path.insert(0, ".")
from sim.config import UNIVERSO_AMPLIO  # noqa: E402

H = {"User-Agent": "SimuladorTrading Research simulador.trading.research@gmail.com",
     "Accept-Encoding": "gzip, deflate"}
CONCEPTOS = {
    "eps": ["EarningsPerShareDiluted", "EarningsPerShareBasic"],
    "ventas": ["Revenues", "RevenueFromContractWithCustomerExcludingAssessedTax", "SalesRevenueNet",
               "RevenueFromContractWithCustomerIncludingAssessedTax"],
    "utilidad": ["NetIncomeLoss", "ProfitLoss"],
}

_r = requests.get("https://www.sec.gov/files/company_tickers.json", headers=H, timeout=60)
print("company_tickers:", _r.status_code, _r.text[:200].replace("\n", " "))
mapa = _r.json()
cik = {v["ticker"].replace(".", "-"): int(v["cik_str"]) for v in mapa.values()}
tickers = [t for t in UNIVERSO_AMPLIO if t in cik]
print(f"{len(tickers)} de {len(UNIVERSO_AMPLIO)} tickers con CIK")


def trimestrales(hechos, nombres, unidad):
    for n in nombres:
        u = hechos.get(n, {}).get("units", {})
        datos = u.get(unidad) or (next(iter(u.values())) if u else None)
        if not datos:
            continue
        df = pd.DataFrame(datos)
        if "start" not in df or "filed" not in df:
            continue
        df["start"], df["end"], df["filed"] = (pd.to_datetime(df[c], errors="coerce") for c in ("start", "end", "filed"))
        dur = (df["end"] - df["start"]).dt.days
        q = df[(dur >= 80) & (dur <= 100)].sort_values("filed").drop_duplicates("end", keep="first")
        anual = df[(dur >= 350) & (dur <= 380)].sort_values("filed").drop_duplicates("end", keep="first")
        # Q4 = año fiscal - Q1..Q3 (cuando el 10-K no reporta el trimestre suelto)
        extra = []
        for _, a in anual.iterrows():
            if (q["end"] == a["end"]).any():
                continue
            prev = q[(q["end"] > a["start"]) & (q["end"] < a["end"])]
            if len(prev) == 3:
                extra.append({"end": a["end"], "filed": a["filed"], "val": a["val"] - prev["val"].sum()})
        q = pd.concat([q[["end", "filed", "val"]], pd.DataFrame(extra)], ignore_index=True)
        return q.sort_values("end")
    return pd.DataFrame(columns=["end", "filed", "val"])


filas = []
for k, t in enumerate(tickers):
    try:
        r = requests.get(f"https://data.sec.gov/api/xbrl/companyfacts/CIK{cik[t]:010d}.json", headers=H, timeout=60)
        if r.status_code != 200:
            continue
        hechos = r.json().get("facts", {}).get("us-gaap", {})
        partes = {c: trimestrales(hechos, n, "USD/shares" if c == "eps" else "USD") for c, n in CONCEPTOS.items()}
        base = None
        for c, df in partes.items():
            df = df.rename(columns={"val": c, "filed": f"filed_{c}"})
            base = df if base is None else base.merge(df, on="end", how="outer")
        if base is None or base.empty:
            continue
        base["filed"] = base[[c for c in base.columns if c.startswith("filed_")]].max(axis=1)
        base["ticker"] = t
        filas.append(base[["ticker", "end", "filed", "eps", "ventas", "utilidad"]])
    except Exception as e:  # noqa: BLE001
        print(f"{t}: {e}")
    time.sleep(0.12)                     # SEC permite ~10 pedidos/segundo
    if k % 500 == 0:
        print(k, "procesados")
out = pd.concat(filas, ignore_index=True)
out = out[out["end"] >= "2017-01-01"]
out.to_csv("data/sec_fundamentales.csv.gz", index=False, float_format="%.6g")
print(out.shape, out["ticker"].nunique(), "empresas")
