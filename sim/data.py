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


def _reintentar(fn, intentos=4, espera=30):
    for k in range(intentos):
        try:
            return fn()
        except Exception as e:  # noqa: BLE001
            if k == intentos - 1:
                raise
            print(f"[yahoo] reintento {k + 1} en {espera * 2 ** k}s: {e}")
            time.sleep(espera * 2 ** k)


def _descargar(tickers, **kw) -> pd.DataFrame:
    """yf.download por tandas de 200 con pausas y reintentos (Yahoo limita el ritmo de pedidos)."""
    import yfinance as yf
    partes, tickers = [], list(tickers)
    for i in range(0, len(tickers), 200):
        lote = tickers[i:i + 200]
        def bajar():
            r = yf.download(lote, auto_adjust=True, progress=False, threads=True, group_by="column", **kw)
            if r is None or r.empty or r["Close"].dropna(how="all", axis=1).shape[1] < 0.5 * len(lote):
                raise RuntimeError(f"tanda incompleta ({0 if r is None or r.empty else r['Close'].dropna(how='all', axis=1).shape[1]}/{len(lote)})")
            return r
        try:
            partes.append(_reintentar(bajar))
        except Exception as e:  # noqa: BLE001
            print(f"[yahoo] tanda {i // 200} sin datos: {e}")
        time.sleep(3)
    return pd.concat(partes, axis=1) if partes else pd.DataFrame()


def _guardar_campos(campos: dict):
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    campos["Close"].to_parquet(PRECIOS_FILE)
    campos["Volume"].to_parquet(VOLUMEN_FILE)
    for k, f in OHLC_FILES.items():
        campos[k].to_parquet(f)


def descargar_precios(completo: bool | None = None) -> pd.DataFrame:
    """Precios OHLCV del universo amplio. Si hay caché reciente baja solo el último mes y rehace
    el histórico de los tickers cuyo precio ajustado cambió (dividendos, splits)."""
    import os
    tickers = sorted(set(UNIVERSO_AMPLIO) | {BENCHMARK, "QQQ"})
    campos = ("Open", "High", "Low", "Close", "Volume")
    if completo is None:
        completo = os.environ.get("PRECIOS_COMPLETO") == "1" or not PRECIOS_FILE.exists()
    if not completo:
        viejo = {k: pd.read_parquet(f) for k, f in [("Close", PRECIOS_FILE), ("Volume", VOLUMEN_FILE),
                                                    *OHLC_FILES.items()]}
        if (pd.Timestamp.today() - viejo["Close"].index[-1]).days > 10:
            completo = True
    if completo:
        inicio = (dt.date.today() - dt.timedelta(days=365 * HISTORIA_AÑOS + 30)).isoformat()
        raw = _descargar(tickers, start=inicio)
        nuevo = {k: raw[k] for k in campos}
    else:
        raw = _descargar(tickers, period="1mo")
        rec = {k: raw[k] for k in campos}
        comunes = rec["Close"].index.intersection(viejo["Close"].index)[-5:]
        a, b = rec["Close"].reindex(index=comunes), viejo["Close"].reindex(index=comunes, columns=rec["Close"].columns)
        cambio = ((a / b - 1).abs() > 0.01).any() | b.isna().all()
        rehacer = [t for t in cambio[cambio].index if t in tickers]
        print(f"[precios] incremental; {len(rehacer)} tickers con ajuste o nuevos se bajan completos")
        nuevo = {}
        for k in campos:
            base = viejo[k].combine_first(rec[k]) if k != "Close" else viejo[k].combine_first(rec[k])
            base.update(rec[k])
            nuevo[k] = base
        if rehacer:
            inicio = viejo["Close"].index[0].date().isoformat()
            r2 = _descargar(rehacer, start=inicio)
            for k in campos:
                if k in r2:
                    cols = r2[k].columns
                    nuevo[k] = nuevo[k].drop(columns=[c for c in cols if c in nuevo[k].columns]).join(r2[k], how="outer")
    habiles = nuevo["Close"][BENCHMARK].dropna().index if BENCHMARK in nuevo["Close"] else nuevo["Close"].index
    close = nuevo["Close"].loc[habiles].dropna(axis=1, how="all").sort_index()
    if len(close.columns) < 0.5 * len(tickers) or BENCHMARK not in close:
        raise RuntimeError(f"Descarga insuficiente: {len(close.columns)} de {len(tickers)} tickers")
    campos_out = {k: nuevo[k].reindex(index=close.index, columns=close.columns) for k in campos}
    campos_out["Close"] = close.ffill()
    _guardar_campos(campos_out)
    print(f"[precios] {close.shape[1]} tickers, {len(close)} días, último {close.index[-1].date()}")
    return campos_out["Close"]


def cargar_volumen():
    return pd.read_parquet(VOLUMEN_FILE) if VOLUMEN_FILE.exists() else None


def cargar_ohlc() -> dict:
    return {k: pd.read_parquet(f) for k, f in OHLC_FILES.items() if f.exists()}


def descargar_fundamentales(tickers=None, guardar=True) -> pd.DataFrame:
    import yfinance as yf
    filas = []
    for t in (tickers if tickers is not None else UNIVERSO):
        try:
            info = _reintentar(lambda: yf.Ticker(t).info, intentos=3, espera=20)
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
    lista = list(tickers if tickers is not None else UNIVERSO)
    df = pd.DataFrame(filas).set_index("ticker") if filas else pd.DataFrame(index=pd.Index([], name="ticker"))
    df = df.reindex(lista)
    # Yahoo a veces bloquea .info (401 "Invalid Crumb"). Lo que no llegó se completa con la SEC
    # (valuación con el precio de hoy) y, si tampoco está ahí, con la última foto buena (nombre, sector).
    ok = df.drop(columns=["earnings"], errors="ignore").notna().any(axis=1)
    if (~ok).any():
        print(f"[fund] Yahoo sin datos para {int((~ok).sum())} de {len(df)}: se completan con SEC")
        sec = fundamentales_sec(lista)
        if sec is not None:
            sec = sec.reindex(df.index)
            sec.loc[ok.values] = np.nan
            df = df.combine_first(sec)
    try:
        previo = cargar_fundamentales()
    except FileNotFoundError:
        previo = None
    if previo is not None:
        # nombre y sector de Yahoo (más legibles que la industria SIC); números que la SEC no cubre, de la última foto
        fijos = [c for c in ("nombre", "sector") if c in previo]
        df[fijos] = previo[fijos].reindex(df.index).combine_first(df.reindex(columns=fijos))
        resto = [c for c in previo.columns if c not in fijos and c != "earnings" and c in df]
        df[resto] = df[resto].combine_first(previo[resto].reindex(df.index))
    if "earnings" in df and df["earnings"].isna().any():
        df["earnings"] = df["earnings"].combine_first(proximo_earnings_sec().reindex(df.index))
    if guardar:
        guardar_fundamentales(df)
    return df


def proximo_earnings_sec() -> pd.Series:
    """Próximo comunicado de resultados estimado con los 8-K item 2.02 de la SEC: las empresas reportan
    casi en la misma semana cada año, así que se toma la fecha del mismo trimestre del año pasado + 364 días.
    Si no hay historia de un año, último comunicado + 91 días."""
    extra = DATA_DIR / "sec_extra.csv"
    if not extra.exists():
        return pd.Series(dtype=object)
    hoy = pd.Timestamp.today().normalize()
    prox = {}
    for t, txt in pd.read_csv(extra, index_col="ticker")["fechas_earnings"].dropna().items():
        f = pd.to_datetime(pd.Series(str(txt).split(";")), errors="coerce").dropna().sort_values()
        if f.empty or (hoy - f.iloc[-1]).days > 200:
            continue
        cand = [d + pd.Timedelta(days=364) for d in f if d + pd.Timedelta(days=364) > hoy]
        if not cand:
            d = f.iloc[-1]
            while d <= hoy:
                d += pd.Timedelta(days=91)
            cand = [d]
        prox[t] = min(cand).date().isoformat()
    return pd.Series(prox, dtype=object)


def fundamentales_sec(tickers) -> pd.DataFrame | None:
    """P/E, market cap, ROE, etc. con los reportes de la SEC y el último precio, y el próximo earnings
    estimado (último reporte + ~91 días). Se usa cuando Yahoo bloquea sus fundamentales."""
    from . import fund_pit
    try:
        precio = cargar_precios().ffill().iloc[-1]
    except Exception:  # noqa: BLE001
        return None
    v = fund_pit.valuacion(pd.Timestamp.today().normalize(), precio)
    tab = fund_pit.tabla_ttm()
    if v is None or tab is None:
        return None
    out = v.reindex(list(tickers))
    # crecimiento interanual de ventas y utilidades (TTM vs. TTM de hace 4 trimestres)
    t = tab[tab["disponible"] <= pd.Timestamp.today()].groupby("ticker")
    for col, nombre in (("ventas_ttm", "crec_ventas"), ("utilidad_ttm", "crec_utilidades")):
        ult, hace = t[col].nth(-1), t[col].nth(-5)
        ult.index, hace.index = t["ticker"].nth(-1).values, t["ticker"].nth(-5).values
        g = ult / hace.reindex(ult.index).where(hace.reindex(ult.index) > 0) - 1
        out[nombre] = g.reindex(out.index)
    out["earnings"] = proximo_earnings_sec().reindex(out.index)
    extra = DATA_DIR / "sec_extra.csv"
    if extra.exists():
        ex = pd.read_csv(extra, index_col="ticker")
        out["nombre"] = ex["nombre"].str.title().reindex(out.index)
        out["sector"] = ex["industria"].str.title().reindex(out.index)
    out["pe"] = out["pe"].where(out["pe"] > 0)     # Yahoo no informa P/E negativo
    return out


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
