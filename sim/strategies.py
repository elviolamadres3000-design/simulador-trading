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


# ---------------- construcción de cartera común (tope por sector, peso por volatilidad, bandas) ----------------
_SECTOR: dict = {}


def _sectores() -> pd.Series:
    if "s" not in _SECTOR:
        from .config import DATA_DIR
        f = DATA_DIR / "universo_amplio.csv"
        _SECTOR["s"] = (pd.read_csv(f).set_index("ticker")["sector"].dropna() if f.exists()
                        else pd.Series(dtype=object))
    return _SECTOR["s"]


def _cartera(ranking: pd.Index, n: int, expo: float, vol: pd.Series, p: dict) -> pd.Series:
    """Toma los mejores `n` del ranking respetando el tope por sector y reparte `expo` con pesos
    iguales (pesos_vol=0) o inversos a la volatilidad (pesos_vol=1)."""
    max_sec = float(p.get("max_sector", 1.0) or 1.0)
    sec = _sectores()
    if max_sec < 1.0:
        cupo = max(1, int(np.ceil(max_sec * n)))
        cuenta, elegidos = {}, []
        for t in ranking:
            g = sec.get(t)
            if g is not None and cuenta.get(g, 0) >= cupo:
                continue
            elegidos.append(t)
            if g is not None:
                cuenta[g] = cuenta.get(g, 0) + 1
            if len(elegidos) == n:
                break
    else:
        elegidos = list(ranking[:n])
    if not elegidos:
        return pd.Series(dtype=float)
    a = float(p.get("pesos_vol", 0.0) or 0.0)
    v = vol.reindex(elegidos)
    v = v.fillna(v.median()).clip(lower=1e-4) if v.notna().any() else pd.Series(1.0, index=elegidos)
    w = v ** (-a)
    w = w / w.sum()
    if max_sec < 1.0:                       # con pesos desiguales, el tope también se aplica al peso del sector
        g = pd.Series([sec.get(t, t) for t in w.index], index=w.index)
        for _ in range(10):
            peso_g = w.groupby(g).sum()
            exceso = peso_g[peso_g > max_sec + 1e-9]
            if exceso.empty:
                break
            for k, pg in exceso.items():
                w[g == k] *= max_sec / pg
            libres = ~g.isin(exceso.index)
            if not libres.any():
                break
            w[libres] *= (1 - w[~libres].sum()) / w[libres].sum()
    return w * expo


def _con_banda(pesos: pd.DataFrame, p: dict) -> pd.DataFrame:
    if float(p.get("banda", 0.0) or 0.0) > 0:
        pesos.attrs["banda"] = float(p["banda"])
    return pesos


# ---------------- 1. Minervini SEPA ----------------
VOLUMEN: pd.DataFrame | None = None   # volumen diario (lo carga run.py / dashboard.py)
OHLC: dict = {}                       # {"Open": df, "High": df, "Low": df} del universo amplio
_CACHE: dict = {}


def score_fundamental_minervini(fund: pd.DataFrame | None, cols, eps_min: float) -> pd.DataFrame:
    """Puntaje 0-5 del capítulo 7-8: EPS >= eps_min (obligatorio), ventas >= 10%, aceleración de EPS,
    sorpresa positiva y margen neto mayor que hace un año."""
    out = pd.DataFrame(index=cols)
    if fund is None or "crec_utilidades" not in fund:
        out["ok_eps"], out["score"] = False, 0
        return out
    f = fund.reindex(cols)
    num = lambda c: pd.to_numeric(f[c], errors="coerce") if c in f else pd.Series(np.nan, index=cols)
    out["ok_eps"] = num("crec_utilidades") >= eps_min
    out["score"] = (out["ok_eps"].astype(int) + (num("crec_ventas") >= 0.10).astype(int)
                    + (num("eps_acelera") > 0).astype(int) + (num("sorpresa") > 0).astype(int)
                    + (num("margen_sube") > 0).astype(int))
    return out


def _setup_minervini(precios: pd.DataFrame, p: dict):
    """Señales de setup (independientes de los parámetros de salida), cacheadas para el optimizador."""
    clave = (id(precios), precios.shape, precios.index[-1], p["rs_min"], p["estrechez"], p["prof_max"],
             p["precio_min"], p["liquidez_min"])
    if clave in _CACHE:
        return _CACHE[clave]
    acc = precios.drop(columns=[BENCHMARK], errors="ignore")
    idx, cols = acc.index, acc.columns
    vol = VOLUMEN.reindex(index=idx, columns=cols) if VOLUMEN is not None else None
    high = OHLC["High"].reindex(index=idx, columns=cols) if "High" in OHLC else acc
    sma50, sma150, sma200 = (acc.rolling(n).mean() for n in (50, 150, 200))
    hi52 = acc.rolling(252, min_periods=200).max()
    lo52 = acc.rolling(252, min_periods=200).min()
    fuerza = (0.4 * acc.pct_change(63) + 0.2 * acc.pct_change(126)
              + 0.2 * acc.pct_change(189) + 0.2 * acc.pct_change(252))
    rs = fuerza.rank(axis=1, pct=True) * 100
    # Trend Template (los 8 criterios)
    template = ((acc > sma150) & (acc > sma200) & (sma150 > sma200) & (sma200 > sma200.shift(21))
                & (sma50 > sma150) & (sma50 > sma200) & (acc > sma50)
                & (acc >= 1.3 * lo52) & (acc >= 0.75 * hi52) & (rs >= p["rs_min"]))
    # liquidez: precio mínimo y volumen en dólares (50 días)
    liquido = acc >= p["precio_min"]
    v50 = None
    if vol is not None:
        v50 = vol.rolling(50).mean()
        liquido &= (acc * vol).rolling(50).mean() >= p["liquidez_min"]
    # VCP: base de 5, 9 o 18 semanas dividida en 3 tramos; cada tramo corrige menos que el anterior,
    # el último es estrecho, con volumen seco, y el pivote está cerca del máximo de la base.
    setup = pd.DataFrame(False, index=idx, columns=cols)
    pivote = pd.DataFrame(np.nan, index=idx, columns=cols)
    for L in (90, 45, 24):                      # el más corto que valga gana (se escribe al final)
        seg = L // 3
        rng = []
        for k in (2, 1, 0):
            mx = acc.shift(k * seg).rolling(seg).max()
            mn = acc.shift(k * seg).rolling(seg).min()
            rng.append((mx - mn) / mx)
        d1, d2, d3 = rng
        ok = ((d1 >= 0.08) & (d1 <= p["prof_max"]) & (d2 <= 0.8 * d1) & (d3 <= 0.8 * d2) & (d3 <= p["estrechez"]))
        piv = high.rolling(seg).max()
        ok &= piv >= 0.95 * high.rolling(L).max()
        if v50 is not None:
            ok &= vol.rolling(seg).mean() < v50
        setup = setup | ok
        pivote = pivote.mask(ok, piv)
    setup &= template & liquido
    res = (setup, pivote, rs, v50)
    _CACHE.clear()
    _CACHE[clave] = res
    return res


_SECTOR_NORM = {"Finance": "Financials", "Technology": "Information Technology",
                "Basic Materials": "Materials", "Telecommunications": "Communication Services"}
_CACHE_EXTRA: dict = {}


def _extras_minervini(precios: pd.DataFrame, rs: pd.DataFrame):
    """Conteo de bases en la etapa 2, ranking del sector, edad desde el IPO y días de distribución del SPY."""
    clave = (id(precios), precios.shape, precios.index[-1])
    if clave in _CACHE_EXTRA:
        return _CACHE_EXTRA[clave]
    acc = precios.drop(columns=[BENCHMARK], errors="ignore")
    idx, cols = acc.index, acc.columns
    A = acc.to_numpy()
    S200 = acc.rolling(200).mean().to_numpy()
    # bases: cada nuevo máximo tras una corrección >= 12% cuenta una base; se reinicia bajo la SMA200
    n = len(cols)
    cuenta, pico, en_base = np.zeros(n), np.full(n, np.nan), np.zeros(n, bool)
    bases = np.zeros_like(A)
    for i in range(len(idx)):
        a = A[i]
        bajo = ~(a >= S200[i])                       # NaN cuenta como "bajo" (sin historia)
        cuenta[bajo], pico[bajo], en_base[bajo] = 0, a[bajo], False
        sube = ~bajo & (a > np.nan_to_num(pico, nan=-1))
        cuenta[sube & en_base] += 1
        en_base[sube] = False
        pico[sube] = a[sube]
        en_base |= ~bajo & (a <= 0.88 * pico)
        bases[i] = cuenta
    bases = pd.DataFrame(bases, index=idx, columns=cols)
    # liderazgo de sector: mediana del RS de sus acciones, rankeada 0-1 (1 = sector líder)
    from .config import DATA_DIR
    try:
        u = pd.read_csv(DATA_DIR / "universo_amplio.csv").drop_duplicates("ticker").set_index("ticker")["sector"]
        sector = u.replace(_SECTOR_NORM).reindex(cols).fillna("Otro")
        med = rs.T.groupby(sector).median().T
        rank_sec = med.rank(axis=1, pct=True)
        sec_rank = pd.DataFrame({c: rank_sec[sector[c]] for c in cols}, index=idx) if len(cols) < 50 else \
            rank_sec.reindex(columns=sector.values).set_axis(cols, axis=1)
    except FileNotFoundError:
        sec_rank = pd.DataFrame(1.0, index=idx, columns=cols)
    # IPO joven: primer precio disponible dentro de los últimos 3 años (y no al inicio de los datos)
    primero = acc.apply(lambda c: c.first_valid_index())
    inicio = idx[0] + pd.Timedelta(days=30)
    joven = pd.DataFrame({c: (idx - primero[c]).days < 3 * 365 if (pd.notna(primero[c]) and primero[c] > inicio)
                          else np.zeros(len(idx), bool) for c in cols}, index=idx)
    # días de distribución del SPY (baja >= 0.2% con más volumen que ayer) en las últimas 25 sesiones
    spy = precios[BENCHMARK]
    if VOLUMEN is not None and BENCHMARK in VOLUMEN:
        v = VOLUMEN[BENCHMARK].reindex(idx)
        dist = ((spy.pct_change() <= -0.002) & (v > v.shift(1))).astype(int).rolling(25).sum()
    else:
        dist = pd.Series(0, index=idx)
    res = (bases, sec_rank, joven, dist)
    _CACHE_EXTRA.clear()
    _CACHE_EXTRA[clave] = res
    return res


def minervini(precios: pd.DataFrame, fund, p: dict) -> pd.DataFrame:
    """SEPA de Mark Minervini (Trade Like a Stock Market Wizard), versión automatizable.

    Setup al cierre del día t: Trend Template completo + RS >= rs_min, liquidez (precio y US$ negociado),
      base VCP (3 contracciones decrecientes, la última <= estrechez, volumen seco) y fundamentales
      (EPS >= eps_min obligatorio y puntaje >= fund_min de 5; solo en los últimos 63 días, cuando el
      snapshot de fundamentales es válido, para no meter look-ahead).
    Entrada el día t+1 (orden buy-stop en el pivote): compra si el máximo supera el pivote, a
      max(apertura, pivote); no persigue si abre más de max_persecucion por encima; exige volumen del día
      >= vol_ruptura x promedio 50d. Solo con mercado en régimen permitido (SPY sobre su SMA 200 o 50).
    Salida: stop intradía stop_loss bajo la entrada; stop a breakeven tras ganar 3x el riesgo; objetivo
      opcional (venta límite); salida al cierre bajo la SMA salida_ma; salida si tras dias_sin_avance
      sigue en pérdida. Máximo max_posiciones a igual peso.
    Devuelve pesos con pesos.attrs["px_ejec"] = precio de ejecución de cada operación.
    """
    setup, pivote, rs, v50 = _setup_minervini(precios, p)
    acc = precios.drop(columns=[BENCHMARK], errors="ignore")
    idx, cols = acc.index, acc.columns
    opn = OHLC["Open"].reindex(index=idx, columns=cols) if "Open" in OHLC else acc
    high = OHLC["High"].reindex(index=idx, columns=cols) if "High" in OHLC else acc
    low = OHLC["Low"].reindex(index=idx, columns=cols) if "Low" in OHLC else acc
    vol = VOLUMEN.reindex(index=idx, columns=cols) if VOLUMEN is not None else None
    ma_sal = acc.rolling(p["salida_ma"]).mean()
    spy = precios[BENCHMARK]
    regimen_ok = (spy > spy.rolling(200 if p["regimen"] == "sma200" else 50).mean()) | (p["regimen"] == "ninguno")
    bases, sec_rank, joven, dist = _extras_minervini(precios, rs)
    if p.get("max_distribucion", 0):
        regimen_ok &= dist < p["max_distribucion"]
    BASES, SEC, JOV = bases.to_numpy(), sec_rank.to_numpy(), joven.to_numpy()
    max_bases, sec_min = p.get("max_bases", 0), p.get("sector_min", 0.0)
    bono_ipo, piloto = p.get("bono_ipo", 0), p.get("piloto", 0.0)
    modo = p.get("fund_modo", "pit")
    FPIT = None
    if modo == "pit":                         # fundamentales históricos de la SEC (sin look-ahead)
        from .fund_pit import matriz
        m = matriz(idx, cols, p["eps_min"], p["fund_min"])
        FPIT = m.to_numpy() if m is not None else None
    fs = score_fundamental_minervini(fund, cols, p["eps_min"])
    fund_ok = fs["ok_eps"] & (fs["score"] >= p["fund_min"])
    desde_fund = idx[max(0, len(idx) - 63)] if modo != "off" else idx[-1] + pd.Timedelta(days=1)

    A, O, H, Lo = acc.to_numpy(), opn.to_numpy(), high.to_numpy(), low.to_numpy()
    MA, PIV, SET = ma_sal.to_numpy(), pivote.to_numpy(), setup.to_numpy()
    VOL = vol.to_numpy() if vol is not None else None
    V50 = v50.to_numpy() if v50 is not None else None
    RS = rs.to_numpy()
    FOK = fund_ok.reindex(cols).fillna(False).to_numpy()
    col_i = {c: j for j, c in enumerate(cols)}
    pesos = np.full((len(idx), len(precios.columns)), np.nan)
    px_ejec = np.full_like(pesos, np.nan)
    pcol = {c: j for j, c in enumerate(precios.columns)}
    abiertas: dict[int, list] = {}           # j -> [entrada, stop, dias, pico]
    completas: set = set()                   # posiciones piloto ya completadas
    parcial = p.get("venta_parcial", 0.0)    # vende la mitad al ganar este % (vender en fuerza)
    vendidas: set = set()
    progresivo = p.get("progresivo", False)  # exposición progresiva: mitad de tamaño tras 2 de 3 pérdidas
    ultimos: list = []
    caja_spy = p.get("caja_spy", False)      # la caja ociosa se estaciona en SPY (solo con régimen alcista)
    j_spy = pcol.get(BENCHMARK)
    w_spy_prev = 0.0
    tr = p.get("trailing", 0.0)
    bitacora = []                            # (ticker, fecha_ent, fecha_sal, ent, salida, motivo, dias)
    n_pend = np.zeros(len(idx))
    w, sl = 1.0 / p["max_posiciones"], p["stop_loss"]
    pend: list[tuple[int, float]] = []       # órdenes buy-stop para hoy (j, pivote)
    for i in range(len(idx)):
        fila = {}
        # 1) salidas intradía (stop, objetivo) y al cierre (media, tiempo)
        for j, (ent, stop, dias, pico) in list(abiertas.items()):
            dias += 1
            precio = motivo = None
            if dias == 1 and stop < 0:                     # tocó el stop el mismo día de la compra
                precio, motivo = -stop, "stop_dia1"         # se registra hoy al precio del stop
            elif not np.isnan(Lo[i, j]) and Lo[i, j] <= stop:
                precio = min(O[i, j], stop) if not np.isnan(O[i, j]) else stop
                motivo = "stop" if stop < ent * 0.999 else "stop_be_trailing"
            elif p["objetivo"] and H[i, j] >= ent * (1 + p["objetivo"]):
                precio, motivo = max(O[i, j], ent * (1 + p["objetivo"])), "objetivo"
            elif A[i, j] < MA[i, j] or np.isnan(A[i, j]):
                precio, motivo = A[i, j], "media"
            elif dias >= p["dias_sin_avance"] and A[i, j] < ent:
                precio, motivo = A[i, j], "tiempo"
            if precio is not None:
                del abiertas[j]
                completas.discard(j)
                vendidas.discard(j)
                ultimos = (ultimos + [precio > ent])[-3:]
                bitacora.append((cols[j], dias, ent, precio, motivo, idx[i]))
                if motivo in ("media", "tiempo"):     # se vende al cierre: sin precio intradía
                    fila[j] = (0.0, np.nan)
                    continue
                fila[j] = (0.0, precio)
                continue
            if A[i, j] >= ent * (1 + 3 * sl):
                stop = max(stop, ent)                   # breakeven tras ganar 3R
            if parcial and j not in vendidas and H[i, j] >= ent * (1 + parcial):
                vendidas.add(j)                         # vende la mitad en fuerza (orden límite)
                fila[j] = (-0.5, max(O[i, j], ent * (1 + parcial)))
                stop = max(stop, ent)                   # el resto queda protegido en breakeven
            if piloto and j not in completas and A[i, j] >= ent * 1.03 and dias <= 10:
                completas.add(j)                        # la piloto funciona: se completa la posición
                fila[j] = (w, A[i, j])
            pico = max(pico, A[i, j])
            if tr and pico >= ent * (1 + 2 * sl):       # trailing stop una vez que gana 2R
                stop = max(stop, pico * (1 - tr))
            abiertas[j] = [ent, stop, dias, pico]
        # 2) entradas: órdenes buy-stop colocadas ayer
        for j, piv in pend:
            if len(abiertas) >= p["max_posiciones"] or j in abiertas or j in fila:
                continue
            if np.isnan(H[i, j]) or H[i, j] < piv or O[i, j] > piv * (1 + p["max_persecucion"]):
                continue
            if VOL is not None and not (VOL[i, j] >= p["vol_ruptura"] * V50[i - 1, j]):
                continue
            ent = min(max(O[i, j], piv), H[i, j])
            stop0 = ent * (1 - sl)
            # si el mismo día tocó el stop, se marca (stop negativo) y se vende al stop en la próxima fila
            abiertas[j] = [ent, -stop0 if Lo[i, j] <= stop0 else stop0, 0, ent]
            tam = w * (0.5 if progresivo and sum(1 for x in ultimos if not x) >= 2 else 1.0)
            fila[j] = (tam * piloto if piloto else tam, ent)
        # 3) órdenes para mañana con los setups de hoy (ordenadas por fuerza relativa)
        pend = []
        if i >= 252 and regimen_ok.iloc[i]:
            js = np.where(SET[i])[0]
            if FPIT is not None:
                js = js[FPIT[i, js]]
            elif idx[i] >= desde_fund:
                js = js[FOK[js]]
            js = [j for j in js if j not in abiertas and A[i, j] < PIV[i, j]
                  and (not max_bases or BASES[i, j] < max_bases)
                  and (not sec_min or SEC[i, j] >= sec_min)]
            orden = sorted(js, key=lambda j: -(RS[i, j] + bono_ipo * JOV[i, j]))
            pend = [(j, PIV[i, j]) for j in orden[:2 * p["max_posiciones"]]]
            n_pend[i] = len(js)
        for j, (wt, px) in fila.items():
            if not np.isnan(wt):
                pesos[i, pcol[cols[j]]] = wt
                px_ejec[i, pcol[cols[j]]] = px
        if caja_spy and j_spy is not None:
            w_spy = max(0.0, 1.0 - len(abiertas) * w) if (i >= 252 and regimen_ok.iloc[i]) else 0.0
            if fila or abs(w_spy - w_spy_prev) > 1e-9:
                pesos[i, j_spy] = w_spy
                w_spy_prev = w_spy
    out = pd.DataFrame(pesos, index=idx, columns=precios.columns)
    out.attrs["px_ejec"] = pd.DataFrame(px_ejec, index=idx, columns=precios.columns)
    out.attrs["bitacora"] = pd.DataFrame(bitacora, columns=["ticker", "dias", "entrada", "salida", "motivo", "fecha"])
    out.attrs["n_setups"] = pd.Series(n_pend, index=idx)
    return out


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
        expo = 1.0 if (not p["filtro_regimen"] or regimen_ok.loc[fecha]) else 0.3
        w = _cartera(score.sort_values(ascending=False).index, p["top_n"], expo, v, p)
        fila = pd.Series(0.0, index=precios.columns)
        fila[w.index] = w.values
        pesos.loc[fecha] = fila
    return _con_banda(pesos, p)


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


def candidatos_minervini(precios: pd.DataFrame, dias: int = 5, maximo: int = 150) -> list[str]:
    """Tickers que cumplen la parte de precio del Trend Template en los últimos `dias` (para pedir sus fundamentales)."""
    acc = precios.drop(columns=[BENCHMARK], errors="ignore").iloc[-300:]
    sma50, sma150, sma200 = (acc.rolling(n).mean() for n in (50, 150, 200))
    hi52, lo52 = acc.rolling(252, min_periods=200).max(), acc.rolling(252, min_periods=200).min()
    ok = ((acc > sma150) & (acc > sma200) & (sma150 > sma200) & (sma50 > sma150) & (acc > sma50)
          & (acc >= 1.3 * lo52) & (acc >= 0.75 * hi52))
    if VOLUMEN is not None:
        v = VOLUMEN.reindex(index=acc.index, columns=acc.columns)
        ok &= (acc >= 10) & ((acc * v).rolling(50).mean() >= 5e6)
    ok &= acc >= 0.85 * hi52                      # cerca de máximos: donde se forman las bases
    sel = ok.iloc[-dias:].any()
    fuerza = acc.iloc[-1] / acc.iloc[-252] - 1 if len(acc) > 252 else acc.iloc[-1] / acc.iloc[0] - 1
    return list(fuerza[sel[sel].index].sort_values(ascending=False).index[:maximo])


# ---------------- versiones sin look-ahead: universo = 100 más grandes por capitalización en cada fecha
def _expo_vol(precios: pd.DataFrame, p: dict) -> pd.Series:
    """Factor de exposición para apuntar a una volatilidad objetivo (usa la del SPY de 63 días como guía)."""
    vo = float(p.get("vol_objetivo", 0.0) or 0.0)
    if vo <= 0:
        return pd.Series(1.0, index=precios.index)
    v = precios[BENCHMARK].pct_change().rolling(63, min_periods=20).std() * np.sqrt(252)
    return (vo / v).clip(upper=1.0).fillna(1.0)


def _top_capitalizacion(val: pd.DataFrame, n: int = 100) -> pd.DataFrame:
    return val.dropna(subset=["market_cap"]).nlargest(n, "market_cap")


def fundamental_pit(precios: pd.DataFrame, fund, p: dict) -> pd.DataFrame:
    """Value + quality con fundamentales publicados hasta cada fecha (SEC) y universo = top 100 por market cap."""
    from .fund_pit import disponible, valuacion
    if not disponible():
        return _solo_sp100(fundamental)(precios, fund, p)
    pesos = pd.DataFrame(np.nan, index=precios.index, columns=precios.columns)
    vol = precios.pct_change().rolling(63, min_periods=20).std()
    fexpo = _expo_vol(precios, p)
    for fecha in _fechas_rebalanceo(precios.index[1:], p["rebalanceo_dias"]):
        val = valuacion(fecha, precios.loc[fecha].dropna())
        if val is None or len(val) < 50:
            continue
        u = _top_capitalizacion(val, int(p.get("universo", 100)))
        ranking = score_fundamental(u, p["peso_value"]).dropna().sort_values(ascending=False).index
        w = _cartera(ranking, p["top_n"], float(fexpo.loc[fecha]), vol.loc[fecha], p)
        fila = pd.Series(0.0, index=precios.columns)
        fila[w.index] = w.values
        pesos.loc[fecha] = fila
    return _con_banda(pesos, p)


def claude_pit(precios: pd.DataFrame, fund, p: dict) -> pd.DataFrame:
    """Momentum 12-1 + baja volatilidad + calidad (SEC a la fecha) sobre el top 100 por market cap de cada fecha."""
    from .fund_pit import disponible, valuacion
    if not disponible():
        return _solo_sp100(claude)(precios, fund, p)
    acciones = precios.drop(columns=[BENCHMARK], errors="ignore")
    rets = acciones.pct_change()
    mom = acciones.shift(p["skip_mom"]) / acciones.shift(p["lookback_mom"]) - 1
    vol = rets.rolling(p["lookback_vol"]).std()
    spy = precios[BENCHMARK]
    regimen_ok = spy > spy.rolling(p["sma_regimen"]).mean()
    fexpo = _expo_vol(precios, p)
    pesos = pd.DataFrame(np.nan, index=precios.index, columns=precios.columns)
    inicio = max(p["lookback_mom"], p["sma_regimen"])
    for fecha in _fechas_rebalanceo(precios.index[inicio:], p["rebalanceo_dias"]):
        val = valuacion(fecha, acciones.loc[fecha].dropna())
        if val is None or len(val) < 50:
            continue
        u = _top_capitalizacion(val, int(p.get("universo", 100)))
        m, v = mom.loc[fecha].reindex(u.index).dropna(), vol.loc[fecha].reindex(u.index).dropna()
        idx = m.index.intersection(v.index)
        if len(idx) < p["top_n"]:
            continue
        calidad = score_fundamental(u.loc[idx], 0.0)
        score = (p["peso_mom"] * _z(m[idx]) + p["peso_lowvol"] * -_z(v[idx])
                 + p["peso_calidad"] * _z(calidad.fillna(0)))
        expo = (1.0 if (not p["filtro_regimen"] or regimen_ok.loc[fecha]) else 0.3) * float(fexpo.loc[fecha])
        w = _cartera(score.sort_values(ascending=False).index, p["top_n"], expo, v, p)
        fila = pd.Series(0.0, index=precios.columns)
        fila[w.index] = w.values
        pesos.loc[fecha] = fila
    return _con_banda(pesos, p)


from .hqdb import canasta_megacaps, hqdb, qqq  # noqa: E402

ESTRATEGIAS = {"minervini": minervini, "fundamental": fundamental_pit, "claude": claude_pit,
               "hqdb": hqdb, "canasta": canasta_megacaps, "qqq": qqq, "benchmark": benchmark}
NOMBRES = {"minervini": "Minervini SEPA", "fundamental": "Fundamentales (value+quality)",
           "claude": "Claude multifactor", "hqdb": "High Quality Dip Buying",
           "canasta": "Canasta megacaps (igual peso)", "qqq": "Buy & hold QQQ", "benchmark": "Buy & hold SPY"}
