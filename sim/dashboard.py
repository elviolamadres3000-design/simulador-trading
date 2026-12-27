"""Exporta todos los datos del dashboard a reports/dashboard/*.csv.

Corre en GitHub Actions después del paso diario (necesita internet para precios e índices).
"""
import datetime as dt
import json
import os
import re

import numpy as np
import pandas as pd

from .config import BENCHMARK, CAPITAL_INICIAL, REPORTS_DIR, ROOT, STATE_DIR, UNIVERSO
from .engine import simular
from .metrics import metricas
from .optimize import cargar_params
from .strategies import ESTRATEGIAS, NOMBRES

OUT = REPORTS_DIR / "dashboard"
EST = ["minervini", "fundamental", "claude", "hqdb", "canasta", "qqq", "benchmark"]
DESCRIPCION = {
    "minervini": "SEPA de Mark Minervini: solo acciones que cumplen los 8 criterios del Trend Template (etapa 2 y fuerza "
                 "relativa alta), con mercado alcista, utilidades creciendo +20% y una base que se estrecha (VCP). Compra en "
                 "la ruptura con volumen (máx. 4 posiciones de 25%, mitad de tamaño tras 2 pérdidas de 3); stop de 7%, vende la "
                 "mitad a +20% y el resto sale si pierde la media de 50 días. La caja sin usar se estaciona en SPY mientras "
                 "el mercado esté alcista.",
    "fundamental": "Toma las 100 empresas más grandes por capitalización en cada fecha, las ordena por valor (P/E, FCF "
                   "yield, P/B) y calidad (ROE, margen, deuda) con los estados financieros publicados a esa fecha (SEC) "
                   "y compra las 15 mejores a igual peso. Rebalancea cada ~21 días hábiles.",
    "claude": "Sobre las 100 más grandes por capitalización en cada fecha, combina momentum 12-1 meses, baja volatilidad "
              "y calidad (SEC, publicada a esa fecha); compra las 15 mejores a igual peso cada mes. "
              "Si el SPY cae bajo su SMA200 reduce la exposición a acciones al 30%.",
    "hqdb": "High Quality Dip Buying: entre las 50 empresas más grandes por capitalización (en cada fecha), compra las "
            "que tienen MOAT cuantitativo >= 70/100 (plantilla, con datos SEC publicados a la fecha) cuando caen 20% o más "
            "desde su máximo de 52 semanas y su P/E está bajo su promedio de los años previos. Vende cuando el P/E vuelve a "
            "su promedio, si el MOAT baja de 70 o tras 24 meses sin recuperar. Hasta 10 posiciones de 10%.",
    "canasta": "Vara de comparación: las mismas 50 megacaps de cada fecha a igual peso, rebalanceo mensual, sin esperar caídas.",
    "qqq": "Compra el ETF QQQ (Nasdaq-100) y lo mantiene.",
    "benchmark": "Compra el ETF SPY (S&P 500) y lo mantiene. Es la vara para saber si alguna estrategia aporta.",
}
INDICES = [("S&P 500", "^GSPC"), ("Nasdaq 100", "^NDX"), ("Dow Jones", "^DJI"), ("Russell 2000", "^RUT"),
           ("VIX", "^VIX"), ("US 10Y (%)", "^TNX"), ("Dólar DXY", "DX-Y.NYB"), ("Oro", "GC=F"),
           ("Petróleo WTI", "CL=F"), ("Bitcoin", "BTC-USD")]


def _w(df: pd.DataFrame, nombre: str):
    OUT.mkdir(parents=True, exist_ok=True)
    df = df.replace([np.inf, -np.inf], np.nan)
    df.to_csv(OUT / f"{nombre}.csv", index=False, float_format="%.6g")


def _var(s: pd.Series, dias: int):
    s = s.dropna()
    return s.iloc[-1] / s.iloc[-1 - dias] - 1 if len(s) > dias else np.nan


def _ytd(s: pd.Series):
    s = s.dropna()
    prev = s[s.index.year < s.index[-1].year]
    return s.iloc[-1] / prev.iloc[-1] - 1 if len(prev) else np.nan


def _rsi(s: pd.Series, n=14):
    d = s.diff()
    up = d.clip(lower=0).ewm(alpha=1 / n, adjust=False).mean()
    dn = (-d.clip(upper=0)).ewm(alpha=1 / n, adjust=False).mean()
    return 100 - 100 / (1 + up / dn.replace(0, np.nan))


def _tenencias_extra():
    extra = set()
    for f in STATE_DIR.glob("*.json"):
        try:
            extra |= set(json.loads(f.read_text()).get("acciones", {}))
        except Exception:  # noqa: BLE001
            pass
    return sorted(extra - set(UNIVERSO) - {BENCHMARK})


def descargar_ohlc():
    """Acciones desde el caché del universo amplio; Yahoo solo para índices y lo que falte."""
    from . import data as _data
    acciones = UNIVERSO + [BENCHMARK] + _tenencias_extra()
    campos = {"Close": _data.cargar_precios(), "Volume": _data.cargar_volumen(), **_data.cargar_ohlc()}
    desde = campos["Close"].index[-1] - pd.Timedelta(days=365 * 5)
    loc = {k: v.loc[v.index >= desde, [t for t in acciones if t in v.columns]] for k, v in campos.items()}
    faltan = [t for _, t in INDICES] + [t for t in acciones if t not in campos["Close"].columns]
    ext = _data._descargar(faltan, period="5y")
    for k in loc:
        if k in ext:
            loc[k] = loc[k].join(ext[k], how="outer")
    return pd.concat(loc, axis=1)


# ------------------------------------------------------------------ mercado
def exportar_mercado(raw, fund):
    # solo días hábiles de NY (BTC cotiza fines de semana y metería filas sin volumen)
    habiles = raw["Close"][BENCHMARK].dropna().index
    close = raw["Close"].loc[habiles].ffill()
    filas = []
    for i, (nombre, t) in enumerate(INDICES):
        if t not in raw["Close"] or raw["Close"][t].dropna().empty:
            continue
        s = raw["Close"][t].dropna()
        filas.append({"orden": i, "nombre": nombre, "ticker": t, "nivel": s.iloc[-1], "var_dia": _var(s, 1),
                      "var_semana": _var(s, 5), "var_ytd": _ytd(s), "fecha": s.index[-1].date().isoformat()})
    _w(pd.DataFrame(filas), "mercado")

    filas, sin_datos = [], []
    for t in UNIVERSO:
        s = close[t].dropna() if t in close else pd.Series(dtype=float)
        if len(s) < 30:
            sin_datos.append(t)
            continue
        f = fund.loc[t] if t in fund.index else pd.Series(dtype=object)
        sma = s.rolling(200).mean().iloc[-1]
        filas.append({"ticker": t, "nombre": f.get("nombre") if pd.notna(f.get("nombre")) else t,
                      "sector": f.get("sector") if pd.notna(f.get("sector")) else "Sin sector",
                      "precio": s.iloc[-1], "var_dia": _var(s, 1), "var_semana": _var(s, 5),
                      "var_mes": _var(s, 21), "var_ytd": _ytd(s), "pe": f.get("pe"), "roe": f.get("roe"),
                      "market_cap": f.get("market_cap"), "dist_sma200": s.iloc[-1] / sma - 1 if sma == sma else np.nan,
                      "rsi14": _rsi(s).iloc[-1], "earnings": f.get("earnings")})
    acc = pd.DataFrame(filas)
    _w(acc, "acciones")

    sec = []
    for nombre, g in acc.groupby("sector"):
        w = g["market_cap"].fillna(g["market_cap"].median()).astype(float)
        w = w / w.sum()
        sec.append({"sector": nombre, "n_acciones": len(g), "market_cap": g["market_cap"].sum(),
                    **{c: float((g[c] * w).sum()) for c in ["var_dia", "var_semana", "var_mes", "var_ytd"]}})
    _w(pd.DataFrame(sec, columns=["sector", "n_acciones", "market_cap", "var_dia", "var_semana", "var_mes", "var_ytd"])
       .sort_values("market_cap", ascending=False), "sectores")

    # precios para el gráfico: OHLCV diario 1 año + cierre diario 5 años
    tick_graf = UNIVERSO + [BENCHMARK] + [t for _, t in INDICES] + _tenencias_extra()
    largo, smas = [], {}
    for t in tick_graf:
        if t not in close:
            continue
        d = pd.DataFrame({c.lower(): raw[c][t] for c in ["Open", "High", "Low", "Close", "Volume"]}).dropna(subset=["close"])
        d["sma50"] = d["close"].rolling(50).mean()
        d["sma200"] = d["close"].rolling(200).mean()
        smas[t] = d[["sma50", "sma200"]]
        d = d.iloc[-252:]
        d.insert(0, "ticker", t)
        d.insert(0, "fecha", d.index.date.astype(str))
        largo.append(d)
    _w(pd.concat(largo), "precios_1a")
    c5 = close[[t for t in tick_graf if t in close]].iloc[::5]   # semanal, 5 años
    c5 = c5.rename_axis("fecha").reset_index().melt(id_vars="fecha", var_name="ticker", value_name="close").dropna()
    c5["sma50"] = [smas[t]["sma50"].get(f, np.nan) if t in smas else np.nan for f, t in zip(c5["fecha"], c5["ticker"])]
    c5["sma200"] = [smas[t]["sma200"].get(f, np.nan) if t in smas else np.nan for f, t in zip(c5["fecha"], c5["ticker"])]
    c5["fecha"] = pd.to_datetime(c5["fecha"]).dt.date.astype(str)
    _w(c5, "precios_5a")
    return acc, sin_datos, close


# ------------------------------------------------------------------ estrategias
def _alpha_beta(eq: pd.Series, spy: pd.Series):
    r = eq.pct_change().dropna()
    m = spy.pct_change().reindex(r.index).dropna()
    r = r.reindex(m.index)
    if len(r) < 10 or m.var() == 0:
        return np.nan, np.nan
    beta = r.cov(m) / m.var()
    return (r.mean() - beta * m.mean()) * 252, beta


def _trades(ops: pd.DataFrame):
    """Empareja ventas con costo promedio: P&L realizado y días en cartera."""
    pos, cerrados, filas = {}, [], []
    for o in ops.sort_values("fecha", kind="stable").to_dict("records"):
        acc, costo, f0 = pos.get(o["ticker"], [0.0, 0.0, o["fecha"]])
        pnl = np.nan
        if o["lado"] == "COMPRA":
            pos[o["ticker"]] = [acc + o["acciones"], costo + o["monto"], f0 if acc > 0 else o["fecha"]]
        elif acc > 0:
            q = min(o["acciones"], acc)
            pm = costo / acc
            pnl = (o["precio"] - pm) * q
            dias = (pd.Timestamp(o["fecha"]) - pd.Timestamp(f0)).days
            cerrados.append({"pnl": pnl, "ret": o["precio"] / pm - 1, "dias": dias})
            pos[o["ticker"]] = [acc - q, costo - pm * q, f0]
        filas.append({**o, "pnl_realizado": pnl})
    return pd.DataFrame(filas), cerrados, pos


def _stats(cerr):
    if not cerr:
        return {"trades_cerrados": 0}
    p = np.array([c["pnl"] for c in cerr])
    g, l = p[p > 0], p[p <= 0]
    return {"trades_cerrados": len(p), "win_rate": (p > 0).mean(), "ganancia_prom": g.mean() if len(g) else np.nan,
            "perdida_prom": l.mean() if len(l) else np.nan,
            "profit_factor": g.sum() / abs(l.sum()) if len(l) and l.sum() != 0 else np.nan,
            "mejor_trade": p.max(), "peor_trade": p.min(),
            "holding_prom_dias": np.mean([c["dias"] for c in cerr])}


def _mensual(eq: pd.Series, estrategia, modo):
    m = eq.resample("ME").last()
    base = pd.concat([pd.Series([eq.iloc[0]], index=[eq.index[0] - pd.Timedelta(days=1)]), m])
    r = base.pct_change().dropna()
    return [{"modo": modo, "estrategia": estrategia, "anio": d.year, "mes": d.month, "retorno": v} for d, v in r.items()]


AÑOS_BT = 10


SECTOR_YAHOO = {
    "Information Technology": "Technology", "Health Care": "Healthcare", "Consumer Discretionary": "Consumer Cyclical",
    "Consumer Staples": "Consumer Defensive", "Financials": "Financial Services", "Finance": "Financial Services",
    "Materials": "Basic Materials", "Telecommunications": "Communication Services",
}


def exportar_estrategias(close, acc, amplio):
    params = cargar_params()
    sector = {}
    ua = ROOT / "data" / "universo_amplio.csv"
    if ua.exists():
        sector = pd.read_csv(ua).set_index("ticker")["sector"].dropna().to_dict()
        # el universo amplio mezcla nombres GICS/Nasdaq: se llevan a los de Yahoo que usa el S&P 100
        sector = {t: SECTOR_YAHOO.get(s, s) for t, s in sector.items()}
    sector.update(acc.set_index("ticker")["sector"].to_dict())
    sector.update({"SPY": "ETF", "QQQ": "ETF"})
    precio = amplio.ffill().iloc[-1].combine_first(close.ffill().iloc[-1])

    filas_eq, filas_met, filas_pos, filas_ops, filas_stats, filas_mens, filas_sen, filas_earn = [], [], [], [], [], [], [], []
    precio_vivo = precio

    def _bloque_paper(sdir, modo, capital, vivo):
        if not (sdir / "equity.csv").exists():   # temporada recién reseteada: arranca en la próxima corrida diaria
            return pd.DataFrame()
        eq = pd.read_csv(sdir / "equity.csv", index_col=0, parse_dates=True)
        ops_all = pd.read_csv(sdir / "operaciones.csv") if (sdir / "operaciones.csv").exists() else pd.DataFrame(
            columns=["fecha", "ticker", "lado", "acciones", "precio", "monto", "estrategia"])
        # intradía: agrega una fila provisional de hoy valorizando las carteras al último precio
        fecha_px = amplio.index[-1]
        if vivo and fecha_px > eq.index[-1]:
            prov = {}
            for e in eq.columns:
                fj = sdir / f"{e}.json"
                if fj.exists():
                    st0 = json.loads(fj.read_text())
                    prov[e] = st0["caja"] + sum(a * precio_vivo.get(t, np.nan) for t, a in st0["acciones"].items())
            eq.loc[fecha_px] = pd.Series(prov)
        spy_px = amplio[BENCHMARK].reindex(eq.index).ffill()
        spy_eq = spy_px / spy_px.iloc[0]

        for e in EST:
            if e not in eq or not (sdir / f"{e}.json").exists():
                continue                      # estrategia nueva: su cartera paper arranca en la próxima corrida
            s = eq[e].dropna()
            dd = s / s.cummax() - 1
            for f, v in s.items():
                filas_eq.append({"fecha": f.date().isoformat(), "estrategia": e, "equity": v, "drawdown": dd[f],
                                 "spy_equity": spy_eq[f] * s.iloc[0], "modo": modo})
            ops_e = ops_all[ops_all["estrategia"] == e]
            ops_pnl, cerr, lotes = _trades(ops_e)
            filas_ops.extend([{**o, "modo": modo} for o in ops_pnl.to_dict("records")])
            st = json.loads((sdir / f"{e}.json").read_text())
            precio = precio_vivo if vivo else amplio.ffill().loc[:eq.index[-1]].iloc[-1]
            valor_pos = {t: a * precio.get(t, np.nan) for t, a in st["acciones"].items()}
            total = sum(valor_pos.values()) + st["caja"]
            for t, a in st["acciones"].items():
                l = lotes.get(t, [a, np.nan, st.get("fecha_inicio")])
                pm = l[1] / l[0] if l[0] else np.nan
                filas_pos.append({"modo": modo, "estrategia": e, "ticker": t, "sector": sector.get(t, "ETF" if t == BENCHMARK else "—"),
                                  "acciones": a, "precio_prom": pm, "precio": precio.get(t), "valor": valor_pos[t],
                                  "peso": valor_pos[t] / total, "pnl": valor_pos[t] - a * pm,
                                  "pnl_pct": precio.get(t) / pm - 1 if pm == pm else np.nan,
                                  "dias": (pd.Timestamp(eq.index[-1]) - pd.Timestamp(l[2])).days if l[2] else np.nan})
                fe = acc.set_index("ticker")["earnings"].get(t) if t in set(acc["ticker"]) else None
                if vivo and isinstance(fe, str):
                    filas_earn.append({"estrategia": e, "ticker": t, "fecha": fe})
            m = metricas(s, ops_e.to_dict("records")) if len(s) > 2 else {}
            a, b = _alpha_beta(s, spy_px)
            filas_met.append({"modo": modo, "estrategia": e, "nombre": NOMBRES[e], "valor": total,
                              "pnl": total - capital, "pnl_pct": total / capital - 1,
                              "pnl_dia": s.iloc[-1] - s.iloc[-2] if len(s) > 1 else np.nan,
                              "caja": st["caja"], "exposicion": 1 - st["caja"] / total,
                              "ret_spy_mismo_periodo": spy_eq.iloc[-1] - 1, "alpha": a, "beta": b,
                              "n_operaciones": len(ops_e), "inicio": st.get("fecha_inicio"), **m})
            filas_stats.append({"modo": modo, "estrategia": e, **_stats(cerr)})
            filas_mens.extend(_mensual(s, e, modo))
            if not vivo:
                continue
            hoy = ops_e[ops_e["fecha"] == ops_e["fecha"].max()] if len(ops_e) else ops_e
            hoy_t = set(hoy["ticker"])
            for o in hoy.to_dict("records"):
                filas_sen.append({"estrategia": e, "accion": "COMPRAR" if o["lado"] == "COMPRA" else "VENDER",
                                  "ticker": o["ticker"], "acciones": o["acciones"], "precio": o["precio"],
                                  "monto": o["monto"], "fecha": o["fecha"]})
            for t in st["acciones"]:
                if t not in hoy_t:
                    filas_sen.append({"estrategia": e, "accion": "MANTENER", "ticker": t, "acciones": st["acciones"][t],
                                      "precio": precio.get(t), "monto": valor_pos[t], "fecha": eq.index[-1].date().isoformat()})
        return eq

    eq = _bloque_paper(STATE_DIR, "paper", CAPITAL_INICIAL, True)
    if (STATE_DIR / "temporadas" / "t1" / "equity.csv").exists():
        _bloque_paper(STATE_DIR / "temporadas" / "t1", "t1", 10_000.0, False)

    # ---- backtest 10 años (mismos parámetros vigentes)
    from .data import cargar_fundamentales
    fund = cargar_fundamentales()
    todo = amplio.dropna(how="all")
    px_bt = todo.iloc[-252 * AÑOS_BT:]              # ventana evaluada
    curvas = {}
    for e in EST:
        # señales con toda la historia (así el año de calentamiento de las medias queda antes de la ventana)
        w_full = ESTRATEGIAS[e](todo, fund, params[e])
        w_bt = w_full.loc[px_bt.index].copy()
        if e not in ("minervini", "hqdb"):   # carteras por rebalanceo: arrancan la ventana con la cartera vigente
            w_bt.iloc[0] = w_full.ffill().loc[px_bt.index[0]]
        if "px_ejec" in w_full.attrs:
            w_bt.attrs["px_ejec"] = w_full.attrs["px_ejec"].loc[px_bt.index]
        eq_bt, ops_bt, sh_bt, caja_bt = simular(px_bt, w_bt)
        curvas[e] = eq_bt
        a, b = _alpha_beta(eq_bt, px_bt[BENCHMARK])
        m = metricas(eq_bt, ops_bt)
        spy_bt = px_bt[BENCHMARK].dropna()
        val_bt = eq_bt.iloc[-1]
        filas_met.append({"modo": "backtest", "estrategia": e, "nombre": NOMBRES[e], "valor": val_bt,
                          "pnl": val_bt - CAPITAL_INICIAL, "pnl_pct": val_bt / CAPITAL_INICIAL - 1,
                          "pnl_dia": eq_bt.iloc[-1] - eq_bt.iloc[-2], "caja": caja_bt,
                          "exposicion": 1 - caja_bt / val_bt,
                          "ret_spy_mismo_periodo": spy_bt.iloc[-1] / spy_bt.iloc[0] - 1,
                          "alpha": a, "beta": b, "inicio": eq_bt.index[0].date().isoformat(), **m})
        ops_pnl_bt, cerr, lotes_bt = _trades(pd.DataFrame(ops_bt)) if ops_bt else (pd.DataFrame(), [], {})
        filas_ops += [{**o, "estrategia": e, "modo": "backtest"} for o in ops_pnl_bt.to_dict("records")]
        px_fin = px_bt.ffill().iloc[-1]
        for t, a_ in sh_bt[sh_bt > 1e-9].items():
            l = lotes_bt.get(t, [a_, np.nan, None])
            pm = l[1] / l[0] if l[0] else np.nan
            v = a_ * px_fin[t]
            filas_pos.append({"modo": "backtest", "estrategia": e, "ticker": t,
                              "sector": sector.get(t, "ETF" if t == BENCHMARK else "—"), "acciones": a_,
                              "precio_prom": pm, "precio": px_fin[t], "valor": v, "peso": v / val_bt,
                              "pnl": v - a_ * pm, "pnl_pct": px_fin[t] / pm - 1 if pm == pm else np.nan,
                              "dias": (px_bt.index[-1] - pd.Timestamp(l[2])).days if l[2] else np.nan})
        filas_stats.append({"modo": "backtest", "estrategia": e, **_stats(cerr)})
        filas_mens += _mensual(eq_bt, e, "backtest")
    bt = pd.DataFrame(curvas)
    bt_dd = bt / bt.cummax() - 1
    bt_l = bt.iloc[::2].rename_axis("fecha").reset_index().melt(id_vars="fecha", var_name="estrategia", value_name="equity")
    bt_l["drawdown"] = [bt_dd.loc[f, e] for f, e in zip(bt_l["fecha"], bt_l["estrategia"])]
    bt_l["fecha"] = pd.to_datetime(bt_l["fecha"]).dt.date.astype(str)
    corr = bt.pct_change().corr()
    filas_corr = [{"a": NOMBRES[a], "b": NOMBRES[b], "correlacion": corr.loc[a, b]} for a in EST for b in EST]

    _w(pd.DataFrame(filas_eq), "equity_paper")
    _w(bt_l, "equity_backtest")
    _w(pd.DataFrame(filas_met), "metricas")
    _w(pd.DataFrame(filas_pos), "posiciones")
    if filas_ops:
        for o in filas_ops:
            if not isinstance(o.get("hora"), str):
                o["hora"] = "16:00 cierre"
    _w(pd.DataFrame(filas_ops).sort_values("fecha", ascending=False, kind="stable") if filas_ops
       else pd.DataFrame(columns=["fecha"]), "operaciones")
    _w(pd.DataFrame(filas_stats), "trade_stats")
    _w(pd.DataFrame(filas_mens), "mensual")
    _w(pd.DataFrame(filas_sen), "senales")
    _w(pd.DataFrame(filas_corr), "correlacion")
    _w(pd.DataFrame(filas_earn or [], columns=["estrategia", "ticker", "fecha"]).sort_values("fecha"), "earnings")
    _w(pd.DataFrame([{"estrategia": e, "nombre": NOMBRES[e], "descripcion": DESCRIPCION[e]} for e in EST]), "estrategias")
    _w(pd.DataFrame([{"estrategia": e, "parametro": k, "valor": json.dumps(v)} for e in EST for k, v in params[e].items()]),
       "parametros")
    return pd.DataFrame(filas_met), eq


# ------------------------------------------------------------------ aprendizaje
def exportar_aprendizaje():
    f = REPORTS_DIR / "aprendizaje.md"
    filas = []
    if f.exists():
        fecha = None
        for bloque in re.split(r"\n(?=## |### )", f.read_text(encoding="utf-8")):
            m = re.match(r"## (\d{4}-\d{2}-\d{2})", bloque)
            if m:
                fecha = m.group(1)
                continue
            m = re.match(r"### (\w+)", bloque)
            if not (m and fecha):
                continue
            g = lambda pat: (re.search(pat, bloque) or [None, None])[1]
            filas.append({"fecha": fecha, "estrategia": m.group(1),
                          "sharpe_actual_holdout": g(r"Actual → Sharpe holdout (-?[\d.]+)"),
                          "dd_actual_holdout": g(r"Actual → Sharpe holdout -?[\d.]+, MaxDD (-?[\d.]+%)"),
                          "sharpe_candidato_entrenamiento": g(r"entrenamiento, (?:Sharpe|puntaje) (-?[\d.]+)"),
                          "ir_actual_holdout": g(r"Actual → .*?IR vs SPY holdout (-?[\d.]+)"),
                          "ir_candidato_holdout": g(r"Candidato .*?IR vs SPY holdout (-?[\d.]+)"),
                          "exceso_actual": g(r"Actual → .*?exceso vs SPY ([+-]?[\d.]+%)"),
                          "exceso_candidato": g(r"Candidato .*?exceso vs SPY ([+-]?[\d.]+%)"),
                          "consistencia": g(r"le gana al actual en (\d+%)"),
                          "combinaciones": g(r"Combinaciones probadas: (\d+)"),
                          "sharpe_candidato_holdout": g(r"\) → Sharpe holdout (-?[\d.]+)"),
                          "cambios": g(r"Cambios propuestos: (.+)"),
                          "decision": g(r"Decisión: ([^*]+)\*\*"),
                          "peores_trades": g(r"Peores trades del último año: (.+)")})
    _w(pd.DataFrame(filas, columns=["fecha", "estrategia", "sharpe_actual_holdout", "dd_actual_holdout",
                                    "sharpe_candidato_entrenamiento", "sharpe_candidato_holdout", "cambios",
                                    "decision", "peores_trades", "ir_actual_holdout", "ir_candidato_holdout",
                                    "exceso_actual", "exceso_candidato", "consistencia", "combinaciones"]).iloc[::-1],
       "aprendizaje")


# ------------------------------------------------------------------ alpaca (solo lectura)
def exportar_alpaca(eq_sim):
    """Una cuenta paper por estrategia. Tablas en formato largo con columna `estrategia`."""
    import requests
    from .alpaca_exec import BASE, CUENTAS, claves
    archivo = STATE_DIR / "alpaca_cuentas.csv"
    cols = ["fecha", "estrategia", "equity_alpaca"]
    hist = pd.read_csv(archivo) if archivo.exists() else pd.DataFrame(columns=cols)
    hoy = dt.date.today().isoformat()
    pos, ordenes = [], []
    for est in CUENTAS:
        h = claves(est)
        if not h:
            continue
        try:
            a = requests.get(BASE + "/v2/account", headers=h, timeout=30).json()
            hist = hist[~((hist["fecha"] == hoy) & (hist["estrategia"] == est))]
            hist.loc[len(hist)] = [hoy, est, float(a["equity"])]
            for p in requests.get(BASE + "/v2/positions", headers=h, timeout=30).json():
                pos.append({"estrategia": est, "ticker": p["symbol"], "acciones": float(p["qty"]),
                            "precio_prom": float(p["avg_entry_price"]), "precio": float(p["current_price"]),
                            "valor": float(p["market_value"]), "pnl": float(p["unrealized_pl"]),
                            "pnl_pct": float(p["unrealized_plpc"])})
        except Exception as e:  # noqa: BLE001
            print(f"[alpaca {est}] {e}")
        f = REPORTS_DIR / f"alpaca_{est}.md"
        if f.exists():
            for l in f.read_text().splitlines():
                m = re.match(r"\| (BUY|SELL) \| (\S+) \| ([\d,\.]+) \| (.+) \|", l)
                if m:
                    ordenes.append({"estrategia": est, "lado": "COMPRA" if m[1] == "BUY" else "VENTA",
                                    "ticker": m[2], "monto": float(m[3].replace(",", "")), "estado": m[4]})
                m = re.match(r"\| STOP \| (\S+) \| (\d+) \| ([\d,\.]+) \| (.+) \|", l)
                if m:
                    ordenes.append({"estrategia": est, "lado": "STOP", "ticker": m[1],
                                    "monto": float(m[3].replace(",", "")) * int(m[2]), "estado": m[4]})
    hist = hist.sort_values(["estrategia", "fecha"]).reset_index(drop=True)
    hist.to_csv(archivo, index=False)
    sim, dif = [], []
    for _, r in hist.iterrows():
        s = eq_sim[r["estrategia"]].dropna() if r["estrategia"] in eq_sim else pd.Series(dtype=float)
        sub = hist[hist["estrategia"] == r["estrategia"]]
        f0 = pd.Timestamp(sub["fecha"].iloc[0])
        s0, s1 = s[s.index <= f0], s[s.index <= pd.Timestamp(r["fecha"])]
        v = sub["equity_alpaca"].iloc[0] * s1.iloc[-1] / s0.iloc[-1] if len(s0) and len(s1) else np.nan
        sim.append(v); dif.append(r["equity_alpaca"] - v)
    hist["equity_sim_escalado"], hist["diferencia"] = sim, dif
    _w(hist, "alpaca_equity")
    _w(pd.DataFrame(pos, columns=["estrategia", "ticker", "acciones", "precio_prom", "precio", "valor", "pnl", "pnl_pct"]),
       "alpaca_posiciones")
    _w(pd.DataFrame(ordenes, columns=["estrategia", "lado", "ticker", "monto", "estado"]), "alpaca_ordenes")
    return ordenes


# ------------------------------------------------------------------ sistema y alertas
def _corridas():
    repo, token = os.environ.get("GITHUB_REPOSITORY"), os.environ.get("GITHUB_TOKEN")
    if not (repo and token):
        return []
    import requests
    try:
        r = requests.get(f"https://api.github.com/repos/{repo}/actions/runs?per_page=30",
                         headers={"Authorization": f"Bearer {token}"}, timeout=30).json()
        return [{"workflow": x["name"], "inicio": x["run_started_at"], "estado": x["status"],
                 "resultado": x["conclusion"] or "en curso", "url": x["html_url"]} for x in r.get("workflow_runs", [])]
    except Exception as e:  # noqa: BLE001
        print(f"[runs] {e}")
        return []


def exportar_sistema(sin_datos, mets, close, ordenes):
    corr = _corridas()
    _w(pd.DataFrame(corr, columns=["workflow", "inicio", "estado", "resultado", "url"]), "corridas")
    spy = close[BENCHMARK].dropna()
    sma = spy.rolling(200).mean().iloc[-1]
    ahora = dt.datetime.now(dt.timezone(dt.timedelta(hours=-5)))

    def proxima(dias_semana, hh, mm):
        d = ahora
        try:
            import exchange_calendars as xcals
            habil = xcals.get_calendar("XNYS").is_session
        except Exception:  # noqa: BLE001
            def habil(_):
                return True
        for _ in range(15):
            cand = d.replace(hour=hh, minute=mm, second=0, microsecond=0)
            if cand.weekday() in dias_semana and cand > ahora and habil(cand.date().isoformat()):
                return cand.strftime("%Y-%m-%d %H:%M")
            d = (d + dt.timedelta(days=1)).replace(hour=0, minute=0)
        return ""

    _w(pd.DataFrame([
        {"clave": "generado_en", "valor": ahora.strftime("%Y-%m-%d %H:%M") + " (Lima)"},
        {"clave": "datos_al_cierre", "valor": spy.index[-1].date().isoformat()},
        {"clave": "proxima_diaria", "valor": proxima({0, 1, 2, 3, 4}, 17, 30)},
        {"clave": "proxima_semanal", "valor": proxima({0, 1, 2, 3, 4}, 18, 15)},
        {"clave": "tickers_sin_datos", "valor": ", ".join(sin_datos) or "ninguno"},
        {"clave": "regimen_mercado", "valor": "ALCISTA (SPY > SMA200)" if spy.iloc[-1] > sma else "BAJISTA (SPY < SMA200)"},
        {"clave": "spy_vs_sma200", "valor": f"{spy.iloc[-1] / sma - 1:+.2%}"},
    ]), "sistema")

    alertas = []
    if spy.iloc[-1] < sma:
        alertas.append({"nivel": "alerta", "mensaje": "Régimen bajista: el SPY está debajo de su SMA200."})
    for r in mets[mets["modo"] == "paper"].to_dict("records"):
        if r.get("max_drawdown", 0) == r.get("max_drawdown", 0) and r.get("max_drawdown", 0) < -0.10:
            alertas.append({"nivel": "alerta", "mensaje": f"{r['nombre']}: drawdown de {r['max_drawdown']:.1%}"})
    for o in ordenes:
        if o["estado"].strip() != "ok":
            alertas.append({"nivel": "error", "mensaje": f"Alpaca {o['estrategia']}: falló la orden {o['lado']} {o['ticker']}"})
    try:                                # fallos en días sin bolsa (feriados, fines de semana) no cuentan
        import exchange_calendars as xcals
        _nyse = xcals.get_calendar("XNYS")

        def _dia_habil(iso):
            f = pd.Timestamp(iso).tz_convert("America/New_York").date().isoformat() if pd.Timestamp(iso).tzinfo \
                else iso[:10]
            return _nyse.is_session(f)
    except Exception:  # noqa: BLE001
        def _dia_habil(iso):
            return pd.Timestamp(iso[:10]).dayofweek < 5
    vistos = set()
    for c in corr:                      # solo la corrida más reciente de cada workflow
        if c["workflow"] in vistos:
            continue
        vistos.add(c["workflow"])       # una corrida en curso (p. ej. la que exporta esto) tapa fallos anteriores
        if c["estado"] == "completed" and c["resultado"] == "failure" and _dia_habil(c["inicio"]):
            alertas.append({"nivel": "error", "mensaje": f"Falló la última corrida «{c['workflow']}» ({c['inicio'][:10]})"})
    if sin_datos:
        alertas.append({"nivel": "info", "mensaje": f"Sin datos de precio: {', '.join(sin_datos)}"})
    _w(pd.DataFrame(alertas, columns=["nivel", "mensaje"]), "alertas")


def exportar():
    from .data import cargar_fundamentales
    fund = cargar_fundamentales()
    from . import data as _data, strategies
    import os
    if os.environ.get("INTRADIA") or not _data.precios_de_hoy():
        _data.descargar_precios()           # en intradía trae el último precio del día en curso
    raw = descargar_ohlc()
    amplio = _data.cargar_precios()
    strategies.VOLUMEN = _data.cargar_volumen()
    strategies.OHLC = _data.cargar_ohlc()
    acc, sin_datos, close = exportar_mercado(raw, fund)
    mets, eq = exportar_estrategias(close, acc, amplio)
    exportar_aprendizaje()
    ordenes = exportar_alpaca(eq)
    exportar_sistema(sin_datos, mets, close, ordenes)
    print("Dashboard exportado:", sorted(p.name for p in OUT.glob("*.csv")))
