"""Punto de entrada.

  python run.py backtest   [--sintetico]   # backtest histórico de las 4 estrategias
  python run.py diario     [--sintetico]   # paso de paper trading (GitHub Actions, L-V)
  python run.py optimizar  [--sintetico]   # aprendizaje walk-forward vs. SPY con Optuna (L-V 18:15 y sábados)
"""
import argparse
import json

import pandas as pd

from sim import data
from sim.config import PARAMS_FILE, REPORTS_DIR
from sim.engine import simular
from sim.metrics import metricas
from sim.optimize import cargar_params, optimizar
from sim.paper import EQ_FILE, OPS_FILE, paso_diario
from sim.report import reporte_backtest, reporte_paper
from sim.strategies import ESTRATEGIAS


def obtener_datos(sintetico: bool, fund_fresco: bool = True):
    if sintetico:
        return data.datos_sinteticos()
    precios = data.descargar_precios()
    from sim import strategies
    strategies.VOLUMEN = data.cargar_volumen()
    strategies.OHLC = data.cargar_ohlc()
    if not fund_fresco:
        try:
            return precios, data.cargar_fundamentales()
        except FileNotFoundError:
            pass                       # primera vez: no hay snapshot, se descarga
    try:
        fund = data.descargar_fundamentales(guardar=False)
    except Exception as e:  # noqa: BLE001
        print(f"[fund] falló la descarga, uso último snapshot: {e}")
        return precios, data.cargar_fundamentales()
    # Minervini opera en el universo amplio: fundamentales solo de sus candidatos (cumplen el Trend Template)
    cand = strategies.candidatos_minervini(precios)
    extra = [t for t in cand if t not in fund.index]
    print(f"[fund] candidatos Minervini: {len(cand)} ({len(extra)} fuera del S&P 100)")
    if extra:
        fund = pd.concat([fund, data.descargar_fundamentales(extra, guardar=False)])
    if cand:
        mas = data.fundamentales_minervini(cand)
        if len(mas.columns):              # lo nuevo pisa a lo viejo; si Yahoo no dio nada, queda lo anterior
            fund = mas.reindex(fund.index.union(mas.index)).combine_first(fund)
    data.guardar_fundamentales(fund)
    return precios, fund


def backtest(sintetico):
    precios, fund = obtener_datos(sintetico)
    params = cargar_params()
    curvas, mets = {}, {}
    for nombre, fn in ESTRATEGIAS.items():
        eq, ops, _, _ = simular(precios, fn(precios, fund, params[nombre]))
        curvas[nombre], mets[nombre] = eq, metricas(eq, ops)
        print(f"{nombre:12s} CAGR {mets[nombre]['cagr']:+.1%}  Sharpe {mets[nombre]['sharpe']:.2f}  "
              f"MaxDD {mets[nombre]['max_drawdown']:.1%}  ops {len(ops)}")
    reporte_backtest(pd.DataFrame(curvas), mets, sintetico)
    (REPORTS_DIR / "backtest_metricas.json").write_text(json.dumps(mets, indent=2, default=float))


def diario(sintetico):
    precios, fund = obtener_datos(sintetico)
    resumen = paso_diario(precios, fund, cargar_params())
    eq = pd.read_csv(EQ_FILE, index_col=0, parse_dates=True)
    ops = pd.read_csv(OPS_FILE) if OPS_FILE.exists() else pd.DataFrame()
    mets = {}
    if len(eq) > 5:
        for c in eq.columns:
            o = ops[ops["estrategia"] == c].to_dict("records") if len(ops) else []
            mets[c] = metricas(eq[c], o)
    reporte_paper(eq, resumen, mets)
    for k, v in resumen.items():
        print(k, v.get("equity"), f"{len(v.get('ops_hoy', []))} ops")


def optimizar_cmd(sintetico):
    precios, fund = obtener_datos(sintetico, fund_fresco=False) if not sintetico else data.datos_sinteticos()
    optimizar(precios, fund)
    print(PARAMS_FILE.read_text())


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("modo", choices=["backtest", "diario", "optimizar", "alpaca", "dashboard"])
    ap.add_argument("--sintetico", action="store_true")
    a = ap.parse_args()
    if a.modo == "dashboard":
        from sim.dashboard import exportar
        exportar()
    elif a.modo == "alpaca":
        import os
        from sim.alpaca_exec import cuentas_activas, sincronizar
        for est in cuentas_activas():
            print(f"== {est}")
            try:
                for r in sincronizar(est):
                    print(r)
            except Exception as e:  # noqa: BLE001  una cuenta caída no frena a las demás
                print(f"[alpaca {est}] {e}")
    else:
        {"backtest": backtest, "diario": diario, "optimizar": optimizar_cmd}[a.modo](a.sintetico)
