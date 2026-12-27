"""Prueba de humo: corre todas las estrategias, el motor y las métricas con datos sintéticos.

Se ejecuta en cada push (workflow «Pruebas»). Si algo se rompe, falla aquí y no en la corrida diaria.
"""
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, ".")
from sim import strategies as st  # noqa: E402
from sim.config import BENCHMARK, PARAMS_DEFAULT  # noqa: E402
from sim.data import datos_sinteticos  # noqa: E402
from sim.engine import simular  # noqa: E402
from sim.metrics import metricas  # noqa: E402
from sim.optimize import ESPACIOS, _medir, _valido  # noqa: E402

precios, fund = datos_sinteticos()
st._SECTOR["s"] = pd.Series({t: ["Tech", "Fin", "Salud", "Energía"][i % 4] for i, t in enumerate(precios.columns)})
errores = []


def chequear(nombre, p):
    pesos = st.ESTRATEGIAS[nombre](precios, fund, p)
    eq, ops, sh, caja = simular(precios, pesos)
    assert len(eq) == len(precios), "curva de equity con largo distinto"
    assert np.isfinite(eq).all() and (eq > 0).all(), "equity no finita o <= 0"
    assert caja > -1.0, f"caja negativa: {caja:.2f}"
    filas = pesos.dropna(how="all")
    if len(filas):
        assert (filas.fillna(0).clip(lower=0).sum(axis=1) <= 1.0001).all(), "pesos que suman más de 100%"
    m = metricas(eq, ops)
    assert "sharpe" in m
    return eq, ops


for nombre in st.ESTRATEGIAS:
    try:
        eq, ops = chequear(nombre, PARAMS_DEFAULT[nombre])
        print(f"OK  {nombre:12s} equity final {eq.iloc[-1]:>12,.0f}  operaciones {len(ops)}")
    except Exception as e:  # noqa: BLE001
        errores.append(f"{nombre}: {e}")

# opciones de cartera nuevas (tope por sector, pesos por volatilidad, bandas, vol objetivo)
for nombre in ("fundamental", "claude"):
    p = {**PARAMS_DEFAULT[nombre], "max_sector": 0.25, "pesos_vol": 1.0, "banda": 0.02, "vol_objetivo": 0.15}
    try:
        pesos = st.ESTRATEGIAS[nombre](precios, fund, p)
        ult = pesos.dropna(how="all").iloc[-1]
        ult = ult[ult > 0]
        por_sector = ult.groupby(st._SECTOR["s"].reindex(ult.index)).sum()
        assert por_sector.max() <= 0.25 + 1e-6, f"tope por sector violado: {por_sector.max():.2f}"
        chequear(nombre, p)
        print(f"OK  {nombre:12s} con tope por sector / pesos por vol / bandas")
    except Exception as e:  # noqa: BLE001
        errores.append(f"{nombre} (opciones): {e}")

# el espacio de búsqueda acepta los parámetros por defecto
for nombre, esp in ESPACIOS.items():
    malos = [k for k in esp if k in PARAMS_DEFAULT[nombre] and PARAMS_DEFAULT[nombre][k] is not None
             and not _valido(esp[k], PARAMS_DEFAULT[nombre][k])]
    if malos:
        errores.append(f"espacio {nombre}: valores por defecto fuera del espacio {malos}")
spy = precios[BENCHMARK]
mas = spy * np.exp(np.arange(len(spy)) * 0.05 / 252)          # SPY + 5% anual exacto
m = _medir(mas, spy, precios.index[252], precios.index[-504])
assert abs(m["holdout"]["exceso"] - 0.05) < 0.01, f"exceso vs SPY mal medido: {m['holdout']['exceso']:.3f}"
print("OK  medición vs. SPY")

if errores:
    print("\nFALLAS:\n- " + "\n- ".join(errores))
    sys.exit(1)
print("\nTodo bien.")
