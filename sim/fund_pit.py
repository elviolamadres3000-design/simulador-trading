"""Fundamentales point-in-time (SEC EDGAR) para Minervini: puntaje 0-4 por (fecha, ticker),
válido desde la fecha en que se publicó cada trimestre (sin look-ahead)."""
from pathlib import Path

import numpy as np
import pandas as pd

ARCHIVO = Path("data/sec_fundamentales.csv.gz")


def _crec(actual, base):
    """Crecimiento interanual; con base <= 0 solo cuenta como crecimiento si pasa a positivo."""
    g = (actual - base) / base.abs()
    alt = pd.Series(np.where(base.notna() & actual.notna() & (actual > 0), 1.0, np.nan), index=g.index)
    return g.where(base > 0, alt)


def puntajes(eps_min: float = 0.20) -> pd.DataFrame | None:
    if not ARCHIVO.exists():
        return None
    df = pd.read_csv(ARCHIVO, parse_dates=["end", "filed"]).sort_values(["ticker", "end"])
    filas = []
    for t, g in df.groupby("ticker"):
        g = g.set_index("end").sort_index()
        # trimestre equivalente del año anterior (350-380 días antes)
        prev = g.reindex(g.index - pd.Timedelta(days=365), method="nearest", tolerance=pd.Timedelta(days=20))
        prev.index = g.index
        ce = _crec(g["eps"], prev["eps"])
        cv = _crec(g["ventas"], prev["ventas"])
        margen = g["utilidad"] / g["ventas"]
        margen_prev = prev["utilidad"] / prev["ventas"]
        ok_eps = ce >= eps_min
        score = (ok_eps.astype(int) + (cv >= 0.10).astype(int)
                 + (ce > ce.shift(1)).astype(int) + (margen > margen_prev).astype(int))
        filas.append(pd.DataFrame({"ticker": t, "filed": g["filed"].values,
                                   "ok_eps": ok_eps.values, "score": score.values}))
    out = pd.concat(filas).dropna(subset=["filed"])
    return out


def matriz(idx, cols, eps_min: float, fund_min: int) -> pd.DataFrame | None:
    """Booleano fecha x ticker: el último trimestre publicado cumple EPS >= eps_min y score >= fund_min.
    Válido 1 día hábil después del filing y hasta 120 días (si no hay nuevo reporte, caduca)."""
    p = puntajes(eps_min)
    if p is None:
        return None
    p = p[p["ticker"].isin(cols)]
    p["ok"] = p["ok_eps"] & (p["score"] >= fund_min)
    p["filed"] = p["filed"] + pd.Timedelta(days=1)
    p = p.sort_values("filed").drop_duplicates(["ticker", "filed"], keep="last")
    m = p.pivot(index="filed", columns="ticker", values="ok").astype(float)
    todas = m.index.union(idx)
    m = m.reindex(todas).ffill(limit=None)
    vigente = p.pivot(index="filed", columns="ticker", values="filed").reindex(todas).ffill()
    edad = (pd.Series(todas, index=todas).values[:, None] - vigente.values).astype("timedelta64[D]").astype(float)
    m = m.where(edad <= 120)
    return m.reindex(index=idx, columns=cols).fillna(0).astype(bool)
