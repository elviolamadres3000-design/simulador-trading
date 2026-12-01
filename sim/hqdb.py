"""High Quality Dip Buying (estrategia de Miguel), sin mirar el futuro.

Reglas congeladas antes de correr el backtest (hoja "Plantilla MOAT — High Quality Dip Buying"):
- Universo: las 50 empresas más grandes por capitalización en cada fecha (acciones SEC x precio de ese día).
- MOAT cuantitativo >= 70/100 con los 10 criterios de la plantilla, con datos publicados a la fecha.
- Compra: cae >= 20% desde su máximo de 52 semanas y su P/E está bajo su promedio de los años PREVIOS
  (5 años; mínimo 2 si no hay más historia).
- Venta: el P/E vuelve a su promedio, o el MOAT baja de 70, o pasan 24 meses sin recuperar el precio de compra.
- Hasta max_posiciones a igual peso; revisión semanal, ejecución al cierre del día siguiente.
"""
import numpy as np
import pandas as pd

from .config import BENCHMARK
from . import fund_pit

EXCLUIR = {BENCHMARK, "QQQ"}
_CACHE: dict = {}
PESOS = {"roe_prom": 20, "roe_min": 10, "margen_prom": 15, "margen_desv": 10, "ventas_suben": 10,
         "fcf_utilidad": 10, "deuda_pat": 10, "escala": 5, "resiliencia": 5, "acciones": 5}


def _moat_parcial() -> pd.DataFrame | None:
    """Por ticker y fecha de publicación: puntos de los criterios que salen de los estados financieros."""
    tab = fund_pit.tabla_ttm()
    if tab is None:
        return None
    filas = []
    for t, g in tab.sort_values("end").groupby("ticker"):
        g = g.reset_index(drop=True)
        pat = g["patrimonio"].where(g["patrimonio"] > 0)
        roe = g["utilidad_ttm"] / pat
        mg = g["utilidad_ttm"] / g["ventas_ttm"].where(g["ventas_ttm"] > 0)
        r3 = pd.concat([roe, roe.shift(4), roe.shift(8)], axis=1)
        m3 = pd.concat([mg, mg.shift(4), mg.shift(8)], axis=1)
        v = g["ventas_ttm"]
        fcf = g["cfo_ttm"] - g["capex_ttm"].fillna(0)
        f3 = fcf + fcf.shift(4) + fcf.shift(8)
        u3 = g["utilidad_ttm"] + g["utilidad_ttm"].shift(4) + g["utilidad_ttm"].shift(8)
        acc = g["acciones"]
        crec = (acc / acc.shift(12)) ** (1 / 3) - 1
        d = pd.DataFrame({
            "roe_prom": r3.mean(axis=1, skipna=False) >= 0.15,
            "roe_min": r3.min(axis=1, skipna=False) >= 0.10,
            "margen_prom": m3.mean(axis=1, skipna=False) >= 0.15,
            "margen_desv": m3.std(axis=1, ddof=0, skipna=False) * 100 <= 5,
            "ventas_suben": ((v > v.shift(4)).astype(int) + (v.shift(4) > v.shift(8)).astype(int)
                             + (v.shift(8) > v.shift(12)).astype(int)) >= 2,
            "fcf_utilidad": (f3 / u3.where(u3 > 0)) >= 0.80,
            "deuda_pat": (g["deuda"].fillna(0) / pat) <= 1.0,
            "acciones": crec <= 0.02,
        })
        pts = sum(d[c].fillna(False).astype(int) * PESOS[c] for c in d.columns)
        filas.append(pd.DataFrame({"ticker": t, "disponible": g["disponible"], "pts": pts.values}))
    return pd.concat(filas).sort_values("disponible")


def _resiliencia(px: pd.Series) -> pd.Series:
    """Para cada día: meses que tardó la última recuperación completa de una caída >= 20% (0 si no hubo)."""
    v = px.to_numpy()
    out = np.zeros(len(v))
    pico, i_pico, en_caida, ult = np.nan, 0, False, 0.0
    idx = px.index
    for i, x in enumerate(v):
        if np.isnan(x):
            out[i] = ult
            continue
        if np.isnan(pico) or x >= pico:
            if en_caida:
                ult = (idx[i] - idx[i_pico]).days / 30.4
                en_caida = False
            pico, i_pico = x, i
        elif x <= 0.8 * pico:
            en_caida = True
        out[i] = ult
    return pd.Series(out, index=idx)


def preparar(precios: pd.DataFrame, cada: int = 5):
    clave = (id(precios), precios.shape, precios.index[-1], cada)
    if clave in _CACHE:
        return _CACHE[clave]
    acc = precios.drop(columns=[c for c in EXCLUIR if c in precios], errors="ignore")
    fechas = acc.index[::cada]
    mc, pe = {}, {}
    for f in fechas:
        val = fund_pit.valuacion(f, acc.loc[f].dropna())
        if val is None or not len(val):
            continue
        mc[f], pe[f] = val["market_cap"], val["pe"]
    MC = pd.DataFrame(mc).T.reindex(fechas)
    PE = pd.DataFrame(pe).T.reindex(fechas).where(lambda x: x > 0)
    rank = MC.rank(axis=1, ascending=False)
    # promedio de P/E de los años previos (5 años = 260 semanas; mínimo 2 años = 104)
    pe_prom = PE.shift(1).rolling(260, min_periods=104).mean()
    # puntos de estados financieros a cada fecha
    parc = _moat_parcial()
    PTS = pd.DataFrame(0.0, index=fechas, columns=MC.columns)
    if parc is not None:
        for t, g in parc.groupby("ticker"):
            if t in PTS:
                s = g.drop_duplicates("disponible", keep="last").set_index("disponible")["pts"]
                PTS[t] = s.reindex(fechas, method="ffill").fillna(0).to_numpy()
    # resiliencia (solo para los que alguna vez fueron top 50)
    alguna_vez = rank.columns[(rank <= 50).any()]
    RES = pd.DataFrame(np.nan, index=fechas, columns=MC.columns)
    for t in alguna_vez:
        RES[t] = _resiliencia(acc[t]).reindex(fechas).to_numpy()
    score = PTS + (rank <= 20) * PESOS["escala"] + (RES <= 18) * PESOS["resiliencia"]
    hi52 = acc.rolling(252, min_periods=200).max().reindex(fechas)
    px = acc.reindex(fechas)
    res = {"fechas": fechas, "rank": rank, "pe": PE, "pe_prom": pe_prom, "score": score,
           "caida": px / hi52 - 1, "px": px}
    _CACHE.clear()
    _CACHE[clave] = res
    return res


def hqdb(precios: pd.DataFrame, fund, p: dict) -> pd.DataFrame:
    d = preparar(precios)
    idx, cols = precios.index, precios.columns
    pos = {c: j for j, c in enumerate(cols)}
    pesos = np.full((len(idx), len(cols)), np.nan)
    w = 1.0 / p["max_posiciones"]
    tenencia: dict[str, tuple] = {}            # ticker -> (fecha entrada, precio entrada)
    j_spy = pos.get(BENCHMARK)
    spy_prev = 0.0
    loc = {f: i for i, f in enumerate(idx)}
    for f in d["fechas"]:
        i = loc[f] + 1                          # se ejecuta al cierre del día siguiente
        if i >= len(idx) or f not in d["rank"].index:
            continue
        rk, pe, pp, sc, cd, px = (d[k].loc[f] for k in ("rank", "pe", "pe_prom", "score", "caida", "px"))
        fila = {}
        for t, (f0, p0) in list(tenencia.items()):
            vencido = (f - f0).days >= 730 and px.get(t, np.nan) < p0
            if (pe.get(t, np.nan) >= pp.get(t, np.nan)) or sc.get(t, 0) < p["moat_min"] or vencido \
                    or np.isnan(px.get(t, np.nan)):
                fila[t] = 0.0
                del tenencia[t]
        libres = p["max_posiciones"] - len(tenencia)
        if libres > 0:
            ok = ((rk <= p["universo"]) & (sc >= p["moat_min"]) & (cd <= -p["caida_min"])
                  & (pe > 0) & (pe < pp))
            cand = [t for t in ok[ok].index if t not in tenencia and t not in fila]
            cand = sorted(cand, key=lambda t: pe[t] / pp[t])[:libres]   # el más barato contra su historia primero
            for t in cand:
                fila[t] = w
                tenencia[t] = (f, px[t])
        for t, v in fila.items():
            pesos[i, pos[t]] = v
        if p.get("caja_spy") and j_spy is not None:
            s = max(0.0, 1.0 - len(tenencia) * w)
            if fila or abs(s - spy_prev) > 1e-9:
                pesos[i, j_spy] = s
                spy_prev = s
    return pd.DataFrame(pesos, index=idx, columns=cols)


def canasta_megacaps(precios: pd.DataFrame, fund, p: dict) -> pd.DataFrame:
    """Vara de comparación: las mismas 50 megacaps (por fecha) a igual peso, sin esperar caídas. Rebalanceo mensual."""
    d = preparar(precios)
    pesos = pd.DataFrame(np.nan, index=precios.index, columns=precios.columns)
    for k, f in enumerate(d["fechas"]):
        if k % 4:
            continue
        top = d["rank"].loc[f]
        top = top[top <= p.get("universo", 50)].index
        if not len(top):
            continue
        fila = pd.Series(0.0, index=precios.columns)
        fila[top] = 1.0 / len(top)
        pesos.loc[f] = fila
    return pesos


def qqq(precios: pd.DataFrame, fund, p: dict) -> pd.DataFrame:
    pesos = pd.DataFrame(np.nan, index=precios.index, columns=precios.columns)
    if "QQQ" in precios:
        primero = precios["QQQ"].first_valid_index()
        fila = pd.Series(0.0, index=precios.columns)
        fila["QQQ"] = 1.0
        pesos.loc[primero] = fila
    return pesos
