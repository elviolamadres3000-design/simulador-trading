"""Paper trading incremental: cada día procesa solo las fechas nuevas.

Estado por estrategia en state/<estrategia>.json (acciones, caja, última fecha, params usados).
Operaciones en state/operaciones.csv y equity diario en state/equity.csv.
Los cambios de parámetros solo afectan de ahí en adelante (no reescriben el pasado).
"""
import json

import pandas as pd

from .config import CAPITAL_INICIAL, STATE_DIR
from .engine import simular
from .strategies import ESTRATEGIAS

OPS_FILE = STATE_DIR / "operaciones.csv"
EQ_FILE = STATE_DIR / "equity.csv"


def _estado(nombre):
    f = STATE_DIR / f"{nombre}.json"
    return json.loads(f.read_text()) if f.exists() else None


def paso_diario(precios: pd.DataFrame, fund: pd.DataFrame, params: dict) -> dict:
    STATE_DIR.mkdir(parents=True, exist_ok=True)
    resumen = {}
    eq_hist = pd.read_csv(EQ_FILE, index_col=0, parse_dates=True) if EQ_FILE.exists() else pd.DataFrame()
    nuevas_ops = []
    for nombre, fn in ESTRATEGIAS.items():
        p = params[nombre]
        pesos = fn(precios, fund, p)
        st = _estado(nombre)
        if st is None:
            # Arranque: entra hoy a la posición objetivo vigente
            hoy = precios.index[-1]
            fechas = precios.index[precios.index >= hoy]
            pw = pesos.loc[fechas].copy()
            pw.attrs = {}                   # la entrada inicial es al cierre
            # Cartera objetivo vigente = la que tendría la estrategia hoy según su historia
            eq_h, _, sh_h, _ = simular(precios, pesos)
            px_hoy = precios.loc[hoy].fillna(0)
            pw.iloc[0] = (sh_h * px_hoy / eq_h.iloc[-1]).fillna(0.0)
            acciones, caja = None, CAPITAL_INICIAL
        else:
            ultima = pd.Timestamp(st["ultima_fecha"])
            fechas = precios.index[precios.index > ultima]
            if len(fechas) == 0:
                resumen[nombre] = {"sin_cambios": True}
                continue
            pw = pesos.loc[fechas]
            pw.attrs = dict(pesos.attrs)
            acciones, caja = pd.Series(st["acciones"], dtype=float), st["caja"]
        eq, ops, acc_fin, caja_fin = simular(precios.loc[fechas], pw, acciones_ini=acciones, caja_ini=caja)
        for o in ops:
            o["estrategia"] = nombre
        nuevas_ops += ops
        for f, v in eq.items():
            eq_hist.loc[f, nombre] = round(v, 2)
        px = precios.loc[fechas[-1]].fillna(0)
        posiciones = {t: {"acciones": round(float(a), 4), "valor": round(float(a * px[t]), 2)}
                      for t, a in acc_fin.items() if a > 1e-6}
        (STATE_DIR / f"{nombre}.json").write_text(json.dumps({
            "ultima_fecha": fechas[-1].date().isoformat(),
            "acciones": {t: float(a) for t, a in acc_fin.items() if a > 1e-6},
            "caja": caja_fin, "params": p,
            "fecha_inicio": st["fecha_inicio"] if st else fechas[0].date().isoformat(),
        }, indent=2))
        resumen[nombre] = {"equity": round(float(eq.iloc[-1]), 2), "caja": round(caja_fin, 2),
                           "posiciones": posiciones, "ops_hoy": ops}
    eq_hist.sort_index().to_csv(EQ_FILE)
    if nuevas_ops:
        df = pd.DataFrame(nuevas_ops)
        if OPS_FILE.exists():
            # reescribe completo: si cambian las columnas (p. ej. "hora"), el encabezado se mantiene consistente
            df = pd.concat([pd.read_csv(OPS_FILE), df], ignore_index=True)
        df.to_csv(OPS_FILE, index=False)
    return resumen
