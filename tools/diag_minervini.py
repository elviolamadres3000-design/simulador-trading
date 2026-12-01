"""Diagnóstico de Minervini: motivos de salida, exposición, setups por día, retornos por año."""
import sys

import pandas as pd

sys.path.insert(0, ".")
from sim import data, strategies  # noqa: E402
from sim.config import PARAMS_DEFAULT  # noqa: E402
from sim.engine import simular  # noqa: E402
from sim.metrics import metricas  # noqa: E402

precios = data.cargar_precios()
strategies.VOLUMEN = data.cargar_volumen()
strategies.OHLC = data.cargar_ohlc()
fund = data.cargar_fundamentales()
base = dict(PARAMS_DEFAULT["minervini"])
VARIANTES = {
    "base": {},
    "sin_fund": {"fund_modo": "off"},
    "sin_regimen": {"regimen": "ninguno"},
    "10pos": {"max_posiciones": 10},
    "laxo": {"fund_modo": "off", "regimen": "ninguno", "vol_ruptura": 1.0, "max_posiciones": 10},
    "laxo_ma50_trail": {"fund_modo": "off", "regimen": "ninguno", "vol_ruptura": 1.0, "max_posiciones": 10,
                        "salida_ma": 50, "dias_sin_avance": 40, "trailing": 0.15, "stop_loss": 0.08},
    "rs90_estrecho": {"rs_min": 90, "estrechez": 0.08},
}
pd.set_option("display.width", 250)
anual = {"SPY": precios["SPY"].resample("YE").last().pct_change()}
for nombre, c in VARIANTES.items():
    p = {**base, **c}
    w = strategies.minervini(precios, fund, p)
    eq, ops, _, _ = simular(precios, w)
    m = metricas(eq, ops)
    b = w.attrs["bitacora"].copy()
    b["ret"] = b["salida"] / b["entrada"] - 1
    ns = w.attrs["n_setups"].iloc[252:]
    expo = b["dias"].sum() / (len(precios) - 252) / p["max_posiciones"]
    print(f"\n=== {nombre} {c}\nCAGR {m['cagr']:+.1%} Sharpe {m['sharpe']:.2f} MaxDD {m['max_drawdown']:.1%} "
          f"trades {len(b)} win {(b.ret > 0).mean():.0%} ret medio {b.ret.mean():+.2%} exposición ~{expo:.0%} "
          f"días sin setups {(ns == 0).mean():.0%} setups/día {ns.mean():.1f}")
    print(b.groupby("motivo")["ret"].agg(["count", "mean", lambda r: (r > 0).mean()]).round(3).to_string())
    print("top 5:", b.nlargest(5, "ret")[["ticker", "ret", "dias", "fecha"]].to_dict("records"))
    anual[nombre] = eq.resample("YE").last().pct_change()
print(pd.DataFrame(anual).round(3).to_string())
