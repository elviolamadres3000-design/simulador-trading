"""Variantes informativas de High Quality Dip Buying (las reglas de señal no cambian)."""
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, ".")
from sim import data, strategies  # noqa: E402
from sim.config import PARAMS_DEFAULT  # noqa: E402
from sim.engine import simular  # noqa: E402

precios = data.cargar_precios()
strategies.VOLUMEN = data.cargar_volumen()
strategies.OHLC = data.cargar_ohlc()
px = precios.dropna(how="all")
ventana = px.index[-252 * 10]


def met(s):
    s = s.dropna()
    yrs = (s.index[-1] - s.index[0]).days / 365.25
    r = s.pct_change().dropna()
    return (f"CAGR {(s.iloc[-1] / s.iloc[0]) ** (1 / yrs) - 1:+.1%} Sh {r.mean() / r.std() * np.sqrt(252):.2f} "
            f"DD {(s / s.cummax() - 1).min():.1%}")


base = PARAMS_DEFAULT["hqdb"]
for nombre, c in {"base": {}, "caja_en_SPY": {"caja_spy": True}, "5_posiciones": {"max_posiciones": 5},
                  "5_pos_caja_SPY": {"max_posiciones": 5, "caja_spy": True}, "top20": {"universo": 20}}.items():
    w = strategies.hqdb(px, None, {**base, **c})
    w = w.loc[ventana:]
    eq, ops, _, _ = simular(px.loc[ventana:], w)
    inv = (w.drop(columns=["SPY"], errors="ignore").ffill().fillna(0) > 0).sum(axis=1) * (1 / (base | c)["max_posiciones"])
    print(f"{nombre:16s} total {met(eq)} | 2016-21 {met(eq[:'2021'])} | 2022-26 {met(eq['2022':])} | "
          f"exposición prom. {inv.mean():.0%} | ops {len(ops)}", flush=True)
for t in ["SPY", "QQQ"]:
    if t in px:
        s = px[t].loc[ventana:]
        print(t, met(s), "| primer dato", px[t].first_valid_index())
