"""Descarga y cacheo de datos (precios + fundamentales) vía yfinance.

Los fundamentales se guardan como snapshot diario en data/fundamentales/AAAA-MM-DD.csv.
Con el tiempo eso arma una base point-in-time que elimina el sesgo de look-ahead.
"""
import datetime as dt
import time

import numpy as np
import pandas as pd

from .config import BENCHMARK, DATA_DIR, HISTORIA_AÑOS, UNIVERSO, UNIVERSO_AMPLIO

PRECIOS_FILE = DATA_DIR / "precios.parquet"
VOLUMEN_FILE = DATA_DIR / "volumen.parquet"
OHLC_FILES = {k: DATA_DIR / f"{k.lower()}.parquet" for k in ("Open", "High", "Low")}
FUND_DIR = DATA_DIR / "fundamentales"

CAMPOS_FUND = {
    "trailingPE": "pe", "forwardPE": "pe_fwd", "priceToBook": "pb",
    "returnOnEquity": "roe", "debtToEquity": "deuda_patrimonio",
    "freeCashflow": "fcf", "marketCap": "market_cap", "profitMargins": "margen_neto",
    "revenueGrowth": "crec_ventas", "earningsQuarterlyGrowth": "crec_utilidades",
    "sector": "sector", "shortName": "nombre",
}


def descargar_precios() -> pd.DataFrame:
    import yfinance as yf
    tickers = sorted(set(UNIVERSO_AMPLIO) | {BENCHMARK})
    inicio = (dt.date.today() - dt.timedelta(days=365 * HISTORIA_AÑOS + 30)).isoformat()
    raw = yf.download(tickers, start=inicio, auto_adjust=True, progress=False, threads=True)
    habiles = raw["Close"][BENCHMARK].dropna().index          # solo días hábiles de NY
    precios = raw["Close"].loc[habiles].dropna(axis=1, how="all").ffill()
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    precios.to_parquet(PRECIOS_FILE)
    raw["Volume"].reindex(index=precios.index, columns=precios.columns).to_parquet(VOLUMEN_FILE)
    for k, f in OHLC_FILES.items():
        raw[k].reindex(index=precios.index, columns=precios.columns).to_parquet(f)
    print(f"[precios] {precios.shape[1]} tickers, {len(precios)} días")
    return precios


def cargar_volumen():
    return pd.read_parquet(VOLUMEN_FILE) if VOLUMEN_FILE.exists() else None


def cargar_ohlc() -> dict:
    return {k: pd.read_parquet(f) for k, f in OHLC_FILES.items() if f.exists()}


def descargar_fundamentales(tickers=None, guardar=True) -> pd.DataFrame:
    import yfinance as yf
    filas = []
    for t in (tickers if tickers is not None else UNIVERSO):
        try:
            info = yf.Ticker(t).info
            fila = {"ticker": t}
            fila.update({v: info.get(k) for k, v in CAMPOS_FUND.items()})
            ts = [info.get(k) for k in ("earningsTimestampStart", "earningsTimestamp")]
            futuros = [x for x in ts if x and x > time.time()]
            fila["earnings"] = (dt.datetime.utcfromtimestamp(min(futuros)).date().isoformat()
                                if futuros else None)
            filas.append(fila)
        except Exception as e:  # noqa: BLE001
            print(f"[fund] {t}: {e}")
        time.sleep(0.2)
    df = pd.DataFrame(filas).set_index("ticker")
    if guardar:
        guardar_fundamentales(df)
    return df


def fundamentales_minervini(tickers) -> pd.DataFrame:
    """Datos extra del capítulo 7-8 para los candidatos: aceleración de EPS, sorpresa y margen vs. hace un año."""
    import yfinance as yf
    filas = []
    for t in tickers:
        fila = {"ticker": t}
        try:
            tk = yf.Ticker(t)
            q = tk.quarterly_income_stmt
            if q is not None and not q.empty:
                q = q.loc[:, sorted(q.columns, reverse=True)]
                fila_eps = next((r for r in ("Diluted EPS", "Basic EPS", "Net Income") if r in q.index), None)
                if fila_eps and q.shape[1] >= 6:
                    e = q.loc[fila_eps].astype(float)
                    g0 = e.iloc[0] / abs(e.iloc[4]) - 1 if e.iloc[4] else np.nan
                    g1 = e.iloc[1] / abs(e.iloc[5]) - 1 if e.iloc[5] else np.nan
                    fila["eps_acelera"] = float(g0 > g1) if not (np.isnan(g0) or np.isnan(g1)) else np.nan
                if {"Net Income", "Total Revenue"} <= set(q.index) and q.shape[1] >= 5:
                    m = (q.loc["Net Income"].astype(float) / q.loc["Total Revenue"].astype(float))
                    fila["margen_sube"] = float(m.iloc[0] > m.iloc[4])
            h = tk.earnings_history
            if h is not None and len(h) and "surprisePercent" in h:
                fila["sorpresa"] = float(pd.to_numeric(h["surprisePercent"], errors="coerce").dropna().iloc[-1])
        except Exception as e:  # noqa: BLE001
            print(f"[fund+] {t}: {e}")
        filas.append(fila)
        time.sleep(0.15)
    return pd.DataFrame(filas).set_index("ticker")


def guardar_fundamentales(df: pd.DataFrame):
    FUND_DIR.mkdir(parents=True, exist_ok=True)
    df.to_csv(FUND_DIR / f"{dt.date.today().isoformat()}.csv")


def cargar_precios() -> pd.DataFrame:
    return pd.read_parquet(PRECIOS_FILE)


def precios_de_hoy() -> bool:
    return PRECIOS_FILE.exists() and dt.date.fromtimestamp(PRECIOS_FILE.stat().st_mtime) == dt.date.today()


def cargar_fundamentales() -> pd.DataFrame:
    archivos = sorted(FUND_DIR.glob("20*.csv"))
    if not archivos:
        raise FileNotFoundError("No hay snapshots de fundamentales")
    return pd.read_csv(archivos[-1], index_col=0)


# ---------- Datos sintéticos para pruebas locales ----------
def datos_sinteticos(seed: int = 7, años: int = 6):
    rng = np.random.default_rng(seed)
    fechas = pd.bdate_range(end=dt.date.today(), periods=252 * años)
    n = len(UNIVERSO)
    mercado = rng.normal(0.0003, 0.011, len(fechas))
    betas = rng.uniform(0.6, 1.5, n)
    drift = rng.normal(0.0002, 0.0003, n)
    idio = rng.normal(0, 0.015, (len(fechas), n))
    rets = mercado[:, None] * betas + drift + idio
    precios = pd.DataFrame(100 * np.exp(np.cumsum(rets, axis=0)), index=fechas, columns=UNIVERSO)
    precios[BENCHMARK] = 400 * np.exp(np.cumsum(mercado))
    fund = pd.DataFrame({
        "pe": rng.uniform(8, 60, n), "pe_fwd": rng.uniform(8, 50, n), "pb": rng.uniform(1, 20, n),
        "roe": rng.uniform(-0.05, 0.6, n), "deuda_patrimonio": rng.uniform(0, 300, n),
        "fcf": rng.uniform(-1e9, 5e10, n), "market_cap": rng.uniform(5e10, 3e12, n),
        "margen_neto": rng.uniform(-0.05, 0.4, n), "crec_ventas": rng.uniform(-0.1, 0.4, n),
        "crec_utilidades": rng.uniform(-0.2, 0.8, n),
    }, index=pd.Index(UNIVERSO, name="ticker"))
    volumen = pd.DataFrame(rng.lognormal(15, 0.4, precios.shape), index=precios.index, columns=precios.columns)
    volumen *= 1 + 2 * (precios.pct_change().abs() > 0.02)        # más volumen en días de movimiento fuerte
    from . import strategies
    strategies.VOLUMEN = volumen
    ruido = pd.DataFrame(np.abs(rng.normal(0, 0.008, precios.shape)), index=precios.index, columns=precios.columns)
    strategies.OHLC = {"Open": precios.shift(1).fillna(precios) * (1 + rng.normal(0, 0.003, precios.shape)),
                       "High": precios * (1 + ruido), "Low": precios * (1 - ruido)}
    return precios, fund
