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


# ------------------------------------------------------------------ valuación point-in-time
_PANEL: dict = {}
_SPLITS = (2, 3, 4, 5, 6, 8, 10, 15, 20, 25, 30, 40, 50)


def _acciones_ajustadas(s: pd.Series) -> pd.Series:
    """Lleva las acciones en circulación a unidades de hoy detectando splits (saltos ~enteros entre reportes),
    para que cuadren con los precios ajustados de Yahoo."""
    s = s.dropna()
    if len(s) < 2:
        return s
    v = s.to_numpy().astype(float)
    factor = np.ones(len(v))
    for k in range(len(v) - 1, 0, -1):
        r = v[k] / v[k - 1] if v[k - 1] > 0 else 1.0
        f = 1.0
        for n in _SPLITS:
            if abs(r - n) / n < 0.06:
                f = n
            elif r > 0 and abs(1 / r - n) / n < 0.06:
                f = 1 / n
        factor[:k] *= f
    return pd.Series(v * factor, index=s.index)


def tabla_ttm() -> pd.DataFrame | None:
    """Por ticker y trimestre: flujos de los últimos 12 meses (suma de 4 trimestres seguidos) y saldos."""
    if "ttm" in _PANEL:
        return _PANEL["ttm"]
    if not ARCHIVO.exists():
        return None
    df = pd.read_csv(ARCHIVO, parse_dates=["end", "filed"])
    if "cfo" not in df or "acciones" not in df:
        return None
    filas = []
    for t, g in df.sort_values("end").groupby("ticker"):
        g = g.drop_duplicates("end", keep="last").set_index("end")
        seguidos = (g.index.to_series().diff(3).dt.days.between(250, 300))
        out = pd.DataFrame({"ticker": t, "filed": g["filed"]})
        for c in ("utilidad", "ventas", "cfo", "capex"):
            out[c + "_ttm"] = g[c].rolling(4, min_periods=4).sum().where(seguidos)
        out["patrimonio"] = g["patrimonio"].ffill(limit=1)
        out["deuda"] = g["deuda"].ffill(limit=2)
        out["acciones"] = _acciones_ajustadas(g["acciones"]).reindex(g.index).ffill(limit=2)
        filas.append(out.reset_index())
    tab = pd.concat(filas).dropna(subset=["filed"]).sort_values("filed")
    tab["disponible"] = tab["filed"] + pd.Timedelta(days=1)
    _PANEL["ttm"] = tab
    return tab


def valuacion(fecha, precio: pd.Series) -> pd.DataFrame | None:
    """Métricas de value y calidad con lo publicado hasta `fecha` y el precio de ese día.
    Columnas compatibles con score_fundamental: pe, pb, fcf, market_cap, roe, margen_neto, deuda_patrimonio."""
    tab = tabla_ttm()
    if tab is None:
        return None
    fecha = pd.Timestamp(fecha)
    ult = tab[(tab["disponible"] <= fecha) & (tab["disponible"] > fecha - pd.Timedelta(days=200))]
    ult = ult.groupby("ticker").last()
    ult = ult[ult.index.isin(precio.index)]
    px = precio.reindex(ult.index)
    mcap = px * ult["acciones"]
    pat = ult["patrimonio"].where(ult["patrimonio"] > 0)
    return pd.DataFrame({
        "market_cap": mcap,
        "pe": mcap / ult["utilidad_ttm"],
        "pb": mcap / pat,
        "fcf": ult["cfo_ttm"] - ult["capex_ttm"].fillna(0),
        "roe": ult["utilidad_ttm"] / pat,
        "margen_neto": ult["utilidad_ttm"] / ult["ventas_ttm"].where(ult["ventas_ttm"] > 0),
        "deuda_patrimonio": ult["deuda"].fillna(0) / pat,
    }).replace([np.inf, -np.inf], np.nan)


def disponible() -> bool:
    return tabla_ttm() is not None
