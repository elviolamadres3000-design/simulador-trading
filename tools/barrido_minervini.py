"""Barrido de parámetros de Minervini: train hasta CORTE, holdout después. Imprime CSV ordenado."""
import itertools
import sys
import time

import pandas as pd

sys.path.insert(0, ".")
from sim import data, strategies  # noqa: E402
from sim.config import PARAMS_DEFAULT as PARAMS  # noqa: E402
from sim.engine import simular  # noqa: E402
from sim.metrics import metricas  # noqa: E402

CORTE = "2024-12-01"
precios = data.cargar_precios()
strategies.VOLUMEN = data.cargar_volumen()
strategies.OHLC = data.cargar_ohlc()
fund = data.cargar_fundamentales()
print("datos", precios.shape, flush=True)

base = dict(PARAMS["minervini"])
GRILLA = {
    "fund_modo": ["pit", "off"],
    "fund_min": [2, 3],
    "salida_ma": [20, 50],
    "dias_sin_avance": [15, 40],
    "trailing": [0.0, 0.12],
    "stop_loss": [0.07],
    "vol_ruptura": [1.0, 1.4],
    "regimen": ["sma50"],
    "rs_min": [70, 85],
}
filas = []
combos = list(itertools.product(*GRILLA.values()))
combos = [dict(zip(GRILLA, c)) for c in combos]
combos = [c for c in combos if not (c["fund_modo"] == "off" and c["fund_min"] == 3)]
# referencias: config actual y versión v1-like (régimen sma200)
combos = [{}, {"regimen": "sma200", "fund_modo": "pit", "fund_min": 2}] + combos
import os
SH, NSH = int(os.environ.get("SHARD", 0)), int(os.environ.get("NSHARDS", 1))
combos = combos[SH::NSH]
t0 = time.time()
for k, c in enumerate(combos):
    p = {**base, **c}
    try:
        eq, ops, _, _ = simular(precios, strategies.minervini(precios, fund, p))
    except Exception as e:  # noqa: BLE001
        print("error", c, e, flush=True)
        continue
    m = metricas(eq, ops)
    tr, ho = metricas(eq[:CORTE]), metricas(eq[CORTE:])
    filas.append({**c, "cagr": m["cagr"], "sharpe": m["sharpe"], "maxdd": m["max_drawdown"],
                  "ops": len(ops), "win": m.get("win_rate"),
                  "sharpe_train": tr["sharpe"], "cagr_train": tr["cagr"],
                  "sharpe_hold": ho["sharpe"], "cagr_hold": ho["cagr"], "dd_hold": ho["max_drawdown"]})
    print(k, f"{time.time()-t0:.0f}s", c, f"CAGR {m['cagr']:+.1%} Sh {m['sharpe']:.2f} "
          f"train {tr['sharpe']:.2f} hold {ho['sharpe']:.2f}", flush=True)
df = pd.DataFrame(filas).sort_values("sharpe_train", ascending=False)
df.to_csv(f"reports/barrido_minervini_{SH}.csv", index=False, float_format="%.4f")
pd.set_option("display.width", 250)
print(df.head(25).to_string())
spy = metricas(precios["SPY"])
print("SPY", spy)
pd.DataFrame([{"modo": "SPY", "cagr": spy["cagr"], "sharpe": spy["sharpe"], "maxdd": spy["max_drawdown"],
  "sharpe_train": metricas(precios["SPY"][:CORTE])["sharpe"], "sharpe_hold": metricas(precios["SPY"][CORTE:])["sharpe"],
  "cagr_hold": metricas(precios["SPY"][CORTE:])["cagr"]}]).to_csv("reports/spy_ref.csv", index=False)
