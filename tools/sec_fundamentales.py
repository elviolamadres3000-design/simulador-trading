"""Fundamentales point-in-time desde SEC EDGAR (companyfacts), con la fecha de publicación (filed) de cada dato.

Flujos trimestrales (de 10-Q/10-K; los acumulados del año se convierten a trimestre por diferencia):
  eps, ventas, utilidad, cfo (flujo operativo), capex
Saldos al cierre del trimestre: patrimonio, deuda (largo plazo), acciones (en circulación, portada del reporte)
Salida: data/sec_fundamentales.csv.gz  (ticker, end, filed, columnas anteriores)
"""
import sys
import time

import numpy as np
import pandas as pd
import requests

sys.path.insert(0, ".")
from sim.config import UNIVERSO_AMPLIO  # noqa: E402

H = {"User-Agent": "SimuladorTrading Research simulador.trading.research@gmail.com",
     "Accept-Encoding": "gzip, deflate"}
FLUJOS = {
    "eps": ["EarningsPerShareDiluted", "EarningsPerShareBasic"],
    "ventas": ["Revenues", "RevenueFromContractWithCustomerExcludingAssessedTax", "SalesRevenueNet",
               "RevenueFromContractWithCustomerIncludingAssessedTax"],
    "utilidad": ["NetIncomeLoss", "ProfitLoss"],
    "cfo": ["NetCashProvidedByUsedInOperatingActivities",
            "NetCashProvidedByUsedInOperatingActivitiesContinuingOperations"],
    "capex": ["PaymentsToAcquirePropertyPlantAndEquipment", "PaymentsToAcquireProductiveAssets"],
}
SALDOS = {
    "patrimonio": ["StockholdersEquity", "StockholdersEquityIncludingPortionAttributableToNoncontrollingInterest"],
    "deuda": ["LongTermDebt", "LongTermDebtNoncurrent", "LongTermDebtAndCapitalLeaseObligations"],
}

_r = requests.get("https://www.sec.gov/files/company_tickers.json", headers=H, timeout=60)
print("company_tickers:", _r.status_code)
mapa = _r.json()
cik = {v["ticker"].replace(".", "-"): int(v["cik_str"]) for v in mapa.values()}
tickers = [t for t in UNIVERSO_AMPLIO if t in cik]
print(f"{len(tickers)} de {len(UNIVERSO_AMPLIO)} tickers con CIK")


def _datos(hechos, nombres, unidad):
    """Primer concepto con datos; devuelve DataFrame con start/end/filed/val."""
    for n in nombres:
        u = hechos.get(n, {}).get("units", {})
        datos = u.get(unidad) or (next(iter(u.values())) if u else None)
        if not datos:
            continue
        df = pd.DataFrame(datos)
        if "filed" not in df or "end" not in df:
            continue
        for c in ("start", "end", "filed"):
            df[c] = pd.to_datetime(df[c], errors="coerce") if c in df else pd.NaT
        return df
    return None


def flujo_trimestral(hechos, nombres, unidad):
    df = _datos(hechos, nombres, unidad)
    if df is None or df["start"].isna().all():
        return pd.DataFrame(columns=["end", "filed", "val"])
    df = df.dropna(subset=["start", "end"])
    df["dur"] = (df["end"] - df["start"]).dt.days
    df = df.sort_values("filed").drop_duplicates(["start", "end"], keep="first")
    q = df[(df["dur"] >= 80) & (df["dur"] <= 100)][["end", "filed", "val"]]
    ya = set(q["end"])
    # acumulados del año (6, 9 y 12 meses) menos el acumulado anterior del mismo año fiscal
    acum = df[df["dur"] > 100]
    extra = []
    for _, a in acum.iterrows():
        if a["end"] in ya:
            continue
        prev = df[(df["start"] == a["start"]) & ((a["end"] - df["end"]).dt.days.between(75, 105))]
        if len(prev):
            p = prev.iloc[0]
            extra.append({"end": a["end"], "filed": a["filed"], "val": a["val"] - p["val"]})
            ya.add(a["end"])
    out = pd.concat([q, pd.DataFrame(extra)], ignore_index=True) if extra else q
    return out.sort_values("end").drop_duplicates("end", keep="first")


def saldo(hechos, nombres, unidad):
    df = _datos(hechos, nombres, unidad)
    if df is None:
        return pd.DataFrame(columns=["end", "filed", "val"])
    return (df.dropna(subset=["end"]).sort_values("filed").drop_duplicates("end", keep="first")
            [["end", "filed", "val"]].sort_values("end"))


filas = []
for k, t in enumerate(tickers):
    try:
        r = requests.get(f"https://data.sec.gov/api/xbrl/companyfacts/CIK{cik[t]:010d}.json", headers=H, timeout=60)
        if r.status_code != 200:
            continue
        f = r.json().get("facts", {})
        gaap, dei = f.get("us-gaap", {}), f.get("dei", {})
        partes = {c: flujo_trimestral(gaap, n, "USD/shares" if c == "eps" else "USD") for c, n in FLUJOS.items()}
        partes.update({c: saldo(gaap, n, "USD") for c, n in SALDOS.items()})
        acc = saldo(dei, ["EntityCommonStockSharesOutstanding"], "shares")
        if acc.empty:
            acc = saldo(gaap, ["CommonStockSharesOutstanding"], "shares")
        partes["acciones"] = acc
        base = None
        for c, df in partes.items():
            if df.empty:
                continue
            df = df.rename(columns={"val": c, "filed": f"filed_{c}"})
            if c == "acciones":                 # la portada se fecha distinto: se asigna al trimestre más cercano
                continue
            base = df if base is None else base.merge(df, on="end", how="outer")
        if base is None or base.empty:
            continue
        base = base.sort_values("end")
        if not partes["acciones"].empty:
            a = partes["acciones"].rename(columns={"val": "acciones", "filed": "filed_acciones"}).sort_values("end")
            base = pd.merge_asof(base, a.rename(columns={"end": "end_acc"}), left_on="end", right_on="end_acc",
                                 direction="nearest", tolerance=pd.Timedelta(days=75)).drop(columns="end_acc")
        base["filed"] = base[[c for c in base.columns if c.startswith("filed_")]].max(axis=1)
        base["ticker"] = t
        cols = ["ticker", "end", "filed"] + [c for c in list(FLUJOS) + list(SALDOS) + ["acciones"] if c in base]
        filas.append(base[cols])
    except Exception as e:  # noqa: BLE001
        print(f"{t}: {e}")
    time.sleep(0.12)                     # SEC permite ~10 pedidos/segundo
    if k % 500 == 0:
        print(k, "procesados", flush=True)
out = pd.concat(filas, ignore_index=True)
out = out[out["end"] >= "2013-01-01"]
for c in list(FLUJOS) + list(SALDOS) + ["acciones"]:
    if c not in out:
        out[c] = np.nan
out.to_csv("data/sec_fundamentales.csv.gz", index=False, float_format="%.6g")
print(out.shape, out["ticker"].nunique(), "empresas")
print(out.notna().mean().round(2).to_string())
