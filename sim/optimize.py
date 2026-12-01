"""Aprendizaje: re-optimiza parámetros con validación fuera de muestra.

Regla para adoptar parámetros nuevos (evita sobreajuste):
  1. Se elige el mejor set por Sharpe en el periodo de ENTRENAMIENTO (todo menos los últimos 12 meses).
  2. Se evalúa ese set y el set actual en los últimos 12 meses (HOLDOUT, no vistos al optimizar).
  3. Solo se adopta si mejora el Sharpe del holdout en > MARGEN y no empeora el max drawdown en > 5 pp.
Todo queda registrado en reports/aprendizaje.md.
"""
import datetime as dt
import itertools
import json
import random

import pandas as pd

from .config import PARAMS_DEFAULT, PARAMS_FILE, REPORTS_DIR
from .engine import simular
from .metrics import metricas
from .strategies import ESTRATEGIAS

MARGEN = 0.10
HOLDOUT_DIAS = 252
MAX_COMBOS = 40

GRILLAS = {
    "minervini": {"stop_loss": [0.06, 0.07, 0.08], "max_posiciones": [3, 4, 6], "objetivo": [0.0, 0.25],
                  "rs_min": [85, 90], "estrechez": [0.08, 0.10], "fund_min": [2, 3],
                  "vol_ruptura": [1.0, 1.2, 1.5], "dias_sin_avance": [15, 30],
                  "max_bases": [0, 3], "piloto": [0.0, 0.5], "max_distribucion": [0, 5],
                  "venta_parcial": [0.0, 0.2], "progresivo": [False, True], "caja_spy": [True, False]},
    "fundamental": {"top_n": [10, 15, 25], "peso_value": [0.3, 0.5, 0.7]},
    "claude": {"top_n": [10, 15, 20], "peso_mom": [0.3, 0.5, 0.7], "lookback_mom": [126, 252],
               "filtro_regimen": [True, False]},
}


def cargar_params() -> dict:
    if PARAMS_FILE.exists():
        guardados = json.loads(PARAMS_FILE.read_text())
        return {k: {**PARAMS_DEFAULT[k], **guardados.get(k, {})} for k in PARAMS_DEFAULT}
    return json.loads(json.dumps(PARAMS_DEFAULT))


def _evaluar(nombre, params, precios, fund, corte):
    pesos = ESTRATEGIAS[nombre](precios, fund, params)
    eq, ops, _, _ = simular(precios, pesos)
    ops_tr = [o for o in ops if o["fecha"] < corte.date().isoformat()]
    ops_ho = [o for o in ops if o["fecha"] >= corte.date().isoformat()]
    return metricas(eq.loc[:corte], ops_tr), metricas(eq.loc[corte:], ops_ho), ops_ho


def _peores_trades(ops: list, n: int = 5) -> list:
    """Trades cerrados con peor resultado en el holdout (para revisar errores)."""
    pos, res = {}, []
    for o in ops:
        acc, costo = pos.get(o["ticker"], [0.0, 0.0])
        if o["lado"] == "COMPRA":
            pos[o["ticker"]] = [acc + o["acciones"], costo + o["monto"]]
        elif acc > 0:
            q = min(o["acciones"], acc)
            pm = costo / acc
            res.append({"ticker": o["ticker"], "fecha_salida": o["fecha"],
                        "pnl": round((o["precio"] - pm) * q, 2),
                        "ret": round(o["precio"] / pm - 1, 4)})
            pos[o["ticker"]] = [acc - q, costo - pm * q]
    return sorted(res, key=lambda x: x["pnl"])[:n]


def optimizar(precios: pd.DataFrame, fund: pd.DataFrame, seed: int = 0) -> dict:
    params = cargar_params()
    corte = precios.index[-HOLDOUT_DIAS]
    log = [f"\n## {dt.date.today().isoformat()} — re-optimización diaria\n",
           f"Entrenamiento: {precios.index[0].date()} → {corte.date()} · Holdout: {corte.date()} → {precios.index[-1].date()}\n"]
    rng = random.Random(seed)
    for nombre, grilla in GRILLAS.items():
        actual = params[nombre]
        tr_act, ho_act, ops_ho = _evaluar(nombre, actual, precios, fund, corte)
        combos = [dict(zip(grilla, v)) for v in itertools.product(*grilla.values())]
        rng.shuffle(combos)
        mejor, mejor_tr = None, -1e9
        for c in combos[:MAX_COMBOS]:
            cand = {**actual, **c}
            tr, _, _ = _evaluar(nombre, cand, precios.loc[:corte], fund, precios.loc[:corte].index[-1])
            if tr.get("sharpe", -1e9) > mejor_tr:
                mejor, mejor_tr = cand, tr["sharpe"]
        _, ho_new, _ = _evaluar(nombre, mejor, precios, fund, corte)
        adoptar = (ho_new.get("sharpe", -9) > ho_act.get("sharpe", -9) + MARGEN
                   and ho_new.get("max_drawdown", -1) >= ho_act.get("max_drawdown", -1) - 0.05)
        cambios = {k: (actual.get(k), mejor[k]) for k in mejor if mejor[k] != actual.get(k)}
        log.append(f"\n### {nombre}\n")
        log.append(f"- Actual → Sharpe holdout {ho_act.get('sharpe', 0):.2f}, MaxDD {ho_act.get('max_drawdown', 0):.1%}\n")
        log.append(f"- Candidato (mejor en entrenamiento, Sharpe {mejor_tr:.2f}) → Sharpe holdout "
                   f"{ho_new.get('sharpe', 0):.2f}, MaxDD {ho_new.get('max_drawdown', 0):.1%}\n")
        log.append(f"- Cambios propuestos: {cambios or 'ninguno'}\n")
        log.append(f"- **Decisión: {'ADOPTADO' if adoptar and cambios else 'se mantiene el actual'}**\n")
        peores = _peores_trades(ops_ho)
        if peores:
            log.append("- Peores trades del último año: " + ", ".join(
                f"{p['ticker']} {p['ret']:+.1%} ({p['fecha_salida']})" for p in peores) + "\n")
        if adoptar and cambios:
            params[nombre] = mejor
    PARAMS_FILE.write_text(json.dumps(params, indent=2, ensure_ascii=False))
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    with open(REPORTS_DIR / "aprendizaje.md", "a", encoding="utf-8") as f:
        f.writelines(log)
    return params
