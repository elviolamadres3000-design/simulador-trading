"""Diagnóstico: cuántas veces se cumple cada condición de la estrategia Minervini con datos reales."""
import sys
sys.path.insert(0, ".")
import numpy as np
from sim import data, strategies
from sim.config import BENCHMARK, PARAMS_DEFAULT

precios = data.descargar_precios()
vol = data.cargar_volumen()
p = PARAMS_DEFAULT["minervini"]
acc = precios.drop(columns=[BENCHMARK]); vol = vol.reindex(index=acc.index, columns=acc.columns)
print("vol nulos %:", round(vol.isna().mean().mean() * 100, 1), "filas", len(acc))
sma50, sma150, sma200 = (acc.rolling(n).mean() for n in (50, 150, 200))
hi52 = acc.rolling(252, min_periods=200).max(); lo52 = acc.rolling(252, min_periods=200).min()
f = 0.4 * acc.pct_change(63) + 0.2 * acc.pct_change(126) + 0.2 * acc.pct_change(189) + 0.2 * acc.pct_change(252)
rs = f.rank(axis=1, pct=True) * 100
conds = {
    "p>150&200": (acc > sma150) & (acc > sma200), "150>200": sma150 > sma200,
    "200 sube": sma200 > sma200.shift(21), "50>150&200": (sma50 > sma150) & (sma50 > sma200),
    "p>50": acc > sma50, "30% sobre min": acc >= 1.3 * lo52, "25% de max": acc >= 0.75 * hi52, "rs>=70": rs >= 70,
}
prev = acc.shift(1); piv = prev.rolling(40).max()
conds["prof<=35%"] = (piv - prev.rolling(40).min()) / piv <= p["prof_max"]
conds["estrecho10"] = (prev.rolling(10).max() - prev.rolling(10).min()) / prev.rolling(10).max() <= p["estrechez"]
r = acc.pct_change(); conds["contrae"] = r.shift(1).rolling(10).std() < r.shift(11).rolling(30).std()
conds["ruptura"] = acc > piv
v50 = vol.shift(1).rolling(50).mean()
conds["vol ruptura"] = vol >= p["vol_ruptura"] * v50
conds["vol seco"] = vol.shift(1).rolling(10).mean() < v50
acum = None
for k, c in conds.items():
    c = c.iloc[252:]
    acum = c if acum is None else acum & c
    print(f"{k:15s} solo {c.values.mean()*100:6.2f}%   acumulado {acum.values.sum():7d}")
spy = precios[BENCHMARK]; print("regimen ok %", round((spy > spy.rolling(200).mean()).iloc[252:].mean() * 100, 1))
