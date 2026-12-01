"""Estrategias. Cada una devuelve un DataFrame de pesos objetivo (fechas x tickers).

- Fila con valores  -> ese día al cierre se rebalancea a esos pesos.
- Fila toda NaN     -> no se opera, las posiciones flotan.
La suma de pesos <= 1; lo que falta queda en caja.
"""
import numpy as np
import pandas as pd

from .config import BENCHMARK, UNIVERSO


def _rsi(precios: pd.DataFrame, n: int) -> pd.DataFrame:
    delta = precios.diff()
    sube = delta.clip(lower=0).ewm(alpha=1 / n, adjust=False).mean()
    baja = (-delta.clip(upper=0)).ewm(alpha=1 / n, adjust=False).mean()
    rs = sube / baja.replace(0, np.nan)
    return 100 - 100 / (1 + rs)


def _z(s: pd.Series) -> pd.Series:
    s = s.astype(float)
    s = s.clip(s.quantile(0.05), s.quantile(0.95))
    return (s - s.mean()) / (s.std() + 1e-12)


def _fechas_rebalanceo(index, cada: int):
    return index[::cada]


# ---------------- 1. Minervini SEPA ----------------
VOLUMEN: pd.DataFrame | None = None   # volumen diario (lo carga run.py / dashboard.py)


def minervini(precios: pd.DataFrame, fund, p: dict) -> pd.DataFrame:
    """SEPA de Mark Minervini (Trade Like a Stock Market Wizard), versión automatizable.

    Entrada (todas a la vez):
      - Trend Template completo (8 criterios) con fuerza relativa tipo IBD >= rs_min.
      - Régimen: SPY sobre su SMA200 (no abre posiciones en mercado bajista).
      - Base tipo VCP: base de `base_dias` con corrección <= prof_max, último tramo de 10 días
        con rango <= estrechez, volatilidad de los últimos 10 días menor que la de los 30 previos
        y volumen seco (promedio 10d < promedio 50d).
      - Ruptura: cierre por encima del máximo de la base con volumen >= vol_ruptura x promedio 50d.
      - Fundamentales: EPS trimestral interanual >= eps_min y ventas creciendo. Solo se exige en los
        últimos 63 días de la serie (cuando el snapshot de fundamentales es válido) para no meter
        look-ahead en el backtest.
    Salida: stop inicial stop_loss bajo la entrada; stop a breakeven cuando gana 3x el riesgo;
      salida si cierra bajo la SMA50. Máximo max_posiciones a igual peso.
    """
    acc = precios.drop(columns=[BENCHMARK], errors="ignore")
    vol = VOLUMEN.reindex(index=acc.index, columns=acc.columns) if VOLUMEN is not None else None
    sma50, sma150, sma200 = (acc.rolling(n).mean() for n in (50, 150, 200))
    hi52 = acc.rolling(252, min_periods=200).max()
    lo52 = acc.rolling(252, min_periods=200).min()
    fuerza = (0.4 * acc.pct_change(63) + 0.2 * acc.pct_change(126)
              + 0.2 * acc.pct_change(189) + 0.2 * acc.pct_change(252))
    rs = fuerza.rank(axis=1, pct=True) * 100
    template = ((acc > sma150) & (acc > sma200) & (sma150 > sma200)
                & (sma200 > sma200.shift(p["dias_sma200_sube"])) & (sma50 > sma150) & (sma50 > sma200)
                & (acc > sma50) & (acc >= 1.3 * lo52) & (acc >= 0.75 * hi52) & (rs >= p["rs_min"]))
    prev = acc.shift(1)
    pivote = prev.rolling(p["base_dias"]).max()
    prof = (pivote - prev.rolling(p["base_dias"]).min()) / pivote
    tramo_max, tramo_min = prev.rolling(10).max(), prev.rolling(10).min()
    estrecho = (tramo_max - tramo_min) / tramo_max <= p["estrechez"]
    ret = acc.pct_change()
    contrae = ret.shift(1).rolling(10).std() < ret.shift(11).rolling(30).std()
    setup = template & (prof <= p["prof_max"]) & estrecho & contrae & (acc > pivote)
    if vol is not None:
        v50 = vol.shift(1).rolling(50).mean()
        setup &= (vol >= p["vol_ruptura"] * v50) & (vol.shift(1).rolling(10).mean() < v50)
    spy = precios[BENCHMARK]
    regimen_ok = spy > spy.rolling(200).mean()

    # filtro fundamental (solo en el tramo reciente)
    fund_ok = pd.Series(True, index=acc.columns)
    if fund is not None and "crec_utilidades" in fund:
        eps = pd.to_numeric(fund["crec_utilidades"], errors="coerce").reindex(acc.columns)
        ventas = pd.to_numeric(fund.get("crec_ventas"), errors="coerce").reindex(acc.columns)
        fund_ok = (eps >= p["eps_min"]) & (ventas > 0)
    desde_fund = acc.index[max(0, len(acc.index) - 63)]

    pesos = pd.DataFrame(np.nan, index=acc.index, columns=precios.columns)
    abiertas: dict[str, list[float]] = {}     # ticker -> [entrada, stop]
    w = 1.0 / p["max_posiciones"]
    sl = p["stop_loss"]
    for i, fecha in enumerate(acc.index):
        if i < 252:
            continue
        px, s50 = acc.iloc[i], sma50.iloc[i]
        salen, entran = [], []
        for t, (entrada, stop) in list(abiertas.items()):
            if px[t] >= entrada * (1 + 3 * sl):
                stop = max(stop, entrada)                 # breakeven tras ganar 3R
                abiertas[t][1] = stop
            if np.isnan(px[t]) or px[t] <= stop or px[t] < s50[t]:
                del abiertas[t]
                salen.append(t)
        cupos = p["max_posiciones"] - len(abiertas)
        if cupos > 0 and regimen_ok.iloc[i]:
            cand = setup.iloc[i]
            cand = cand[cand].index.difference(list(abiertas))
            if fecha >= desde_fund:
                cand = [t for t in cand if fund_ok.get(t, False)]
            for t in rs.iloc[i].reindex(cand).sort_values(ascending=False).index[:cupos]:
                abiertas[t] = [px[t], px[t] * (1 - sl)]
                entran.append(t)
        if salen or entran:
            fila = pd.Series(np.nan, index=precios.columns)
            fila[salen] = 0.0
            fila[entran] = w
            pesos.loc[fecha] = fila
    return pesos


# ---------------- 2. Fundamentales (value + quality) ----------------
def score_fundamental(fund: pd.DataFrame, peso_value: float) -> pd.Series:
    pe = fund["pe"].where(fund["pe"] > 0)
    value = (_z(1 / pe).fillna(0) + _z(fund["fcf"] / fund["market_cap"]).fillna(0)
             + _z(1 / fund["pb"].where(fund["pb"] > 0)).fillna(0)) / 3
    calidad = (_z(fund["roe"]).fillna(0) + _z(fund["margen_neto"]).fillna(0)
               - _z(fund["deuda_patrimonio"]).fillna(0)) / 3
    return peso_value * value + (1 - peso_value) * calidad


def fundamental(precios: pd.DataFrame, fund: pd.DataFrame, p: dict) -> pd.DataFrame:
    """Top N por score value+quality, igual peso, rebalanceo periódico.
    OJO: en backtest usa el snapshot actual de fundamentales (sesgo look-ahead)."""
    score = score_fundamental(fund, p["peso_value"])
    pesos = pd.DataFrame(np.nan, index=precios.index, columns=precios.columns)
    for fecha in _fechas_rebalanceo(precios.index[1:], p["rebalanceo_dias"]):
        disponibles = precios.loc[fecha].dropna().index
        top = score.reindex(disponibles).dropna().nlargest(p["top_n"]).index
        fila = pd.Series(0.0, index=precios.columns)
        fila[top] = 1.0 / len(top)
        pesos.loc[fecha] = fila
    return pesos


# ---------------- 3. Estrategia de Claude: multifactor + régimen ----------------
def claude(precios: pd.DataFrame, fund: pd.DataFrame, p: dict) -> pd.DataFrame:
    """Momentum 12-1 + baja volatilidad + calidad, con filtro de régimen de mercado:
    si SPY < SMA(200) se reduce la exposición a acciones a 30%."""
    acciones = precios.drop(columns=[BENCHMARK], errors="ignore")
    rets = acciones.pct_change()
    mom = acciones.shift(p["skip_mom"]) / acciones.shift(p["lookback_mom"]) - 1
    vol = rets.rolling(p["lookback_vol"]).std()
    calidad = score_fundamental(fund, 0.0) if fund is not None else pd.Series(0.0, index=acciones.columns)
    spy = precios[BENCHMARK]
    regimen_ok = spy > spy.rolling(p["sma_regimen"]).mean()
    pesos = pd.DataFrame(np.nan, index=precios.index, columns=precios.columns)
    inicio = max(p["lookback_mom"], p["sma_regimen"])
    for fecha in _fechas_rebalanceo(precios.index[inicio:], p["rebalanceo_dias"]):
        m, v = mom.loc[fecha].dropna(), vol.loc[fecha].dropna()
        idx = m.index.intersection(v.index)
        if len(idx) < p["top_n"]:
            continue
        score = (p["peso_mom"] * _z(m[idx]) + p["peso_lowvol"] * -_z(v[idx])
                 + p["peso_calidad"] * _z(calidad.reindex(idx).fillna(0)))
        top = score.nlargest(p["top_n"]).index
        expo = 1.0 if (not p["filtro_regimen"] or regimen_ok.loc[fecha]) else 0.3
        fila = pd.Series(0.0, index=precios.columns)
        fila[top] = expo / len(top)
        pesos.loc[fecha] = fila
    return pesos


# ---------------- 4. Benchmark ----------------
def benchmark(precios: pd.DataFrame, fund, p: dict) -> pd.DataFrame:
    pesos = pd.DataFrame(np.nan, index=precios.index, columns=precios.columns)
    fila = pd.Series(0.0, index=precios.columns)
    fila[BENCHMARK] = 1.0
    pesos.iloc[0] = fila
    return pesos


def _solo_sp100(fn):
    """Las estrategias originales operan solo sobre el S&P 100 aunque los precios traigan el universo amplio."""
    def envuelta(precios, fund, p):
        cols = [c for c in precios.columns if c in _SP100]
        return fn(precios[cols], fund, p).reindex(columns=precios.columns)
    envuelta.__name__ = fn.__name__
    return envuelta


_SP100 = set(UNIVERSO) | {BENCHMARK}


def candidatos_minervini(precios: pd.DataFrame, dias: int = 5) -> list[str]:
    """Tickers que cumplen la parte de precio del Trend Template en los últimos `dias` (para pedir sus fundamentales)."""
    acc = precios.drop(columns=[BENCHMARK], errors="ignore").iloc[-300:]
    sma50, sma150, sma200 = (acc.rolling(n).mean() for n in (50, 150, 200))
    hi52, lo52 = acc.rolling(252, min_periods=200).max(), acc.rolling(252, min_periods=200).min()
    ok = ((acc > sma150) & (acc > sma200) & (sma150 > sma200) & (sma50 > sma150) & (acc > sma50)
          & (acc >= 1.3 * lo52) & (acc >= 0.75 * hi52))
    return list(ok.iloc[-dias:].any()[lambda x: x].index)


ESTRATEGIAS = {"minervini": minervini, "fundamental": _solo_sp100(fundamental), "claude": _solo_sp100(claude),
               "benchmark": benchmark}
NOMBRES = {"minervini": "Minervini SEPA", "fundamental": "Fundamentales (value+quality)",
           "claude": "Claude multifactor", "benchmark": "Buy & hold SPY"}
