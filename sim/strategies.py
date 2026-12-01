"""Estrategias. Cada una devuelve un DataFrame de pesos objetivo (fechas x tickers).

- Fila con valores  -> ese día al cierre se rebalancea a esos pesos.
- Fila toda NaN     -> no se opera, las posiciones flotan.
La suma de pesos <= 1; lo que falta queda en caja.
"""
import numpy as np
import pandas as pd

from .config import BENCHMARK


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


# ---------------- 1. Swing trading técnico ----------------
def swing(precios: pd.DataFrame, fund, p: dict) -> pd.DataFrame:
    """Reversión a la media en tendencia alcista (estilo Connors RSI-2).
    Entra si precio > SMA(tendencia) y RSI corto < umbral. Sale por RSI alto, stop-loss o tiempo."""
    acciones = precios.drop(columns=[BENCHMARK], errors="ignore")
    sma = acciones.rolling(p["sma_tendencia"]).mean()
    rsi = _rsi(acciones, p["rsi_len"])
    pesos = pd.DataFrame(np.nan, index=acciones.index, columns=precios.columns)
    abiertas: dict[str, tuple[float, int]] = {}   # ticker -> (precio entrada, días)
    w = 1.0 / p["max_posiciones"]
    for i, fecha in enumerate(acciones.index):
        if i < p["sma_tendencia"]:
            continue
        px, r, s = acciones.iloc[i], rsi.iloc[i], sma.iloc[i]
        cambio = False
        salen, entran = [], []
        for t in list(abiertas):
            entrada, dias = abiertas[t]
            dias += 1
            if (r[t] > p["rsi_salida"] or px[t] < entrada * (1 - p["stop_loss"])
                    or dias >= p["max_dias"] or np.isnan(px[t])):
                del abiertas[t]
                salen.append(t)
                cambio = True
            else:
                abiertas[t] = (entrada, dias)
        cupos = p["max_posiciones"] - len(abiertas)
        if cupos > 0:
            cand = r[(px > s) & (r < p["rsi_entrada"])].drop(list(abiertas), errors="ignore")
            for t in cand.sort_values().index[:cupos]:
                abiertas[t] = (px[t], 0)
                entran.append(t)
                cambio = True
        if cambio:
            # Solo se tocan las que entran/salen; las demás quedan NaN (se mantienen sin rebalancear)
            fila = pd.Series(np.nan, index=precios.columns)
            fila[salen] = 0.0
            fila[entran] = w
            pesos.iloc[i] = fila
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


ESTRATEGIAS = {"swing": swing, "fundamental": fundamental, "claude": claude, "benchmark": benchmark}
NOMBRES = {"swing": "Swing técnico (RSI-2)", "fundamental": "Fundamentales (value+quality)",
           "claude": "Claude multifactor", "benchmark": "Buy & hold SPY"}
