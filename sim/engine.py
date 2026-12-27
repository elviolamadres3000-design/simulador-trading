"""Motor de simulación: ejecuta pesos objetivo al cierre, con costos, y registra operaciones."""
import numpy as np
import pandas as pd

from .config import CAPITAL_INICIAL, COSTO_TRANSACCION


def simular(precios: pd.DataFrame, pesos: pd.DataFrame, capital: float = CAPITAL_INICIAL,
            acciones_ini: pd.Series | None = None, caja_ini: float | None = None):
    """Devuelve (curva de equity, lista de operaciones, acciones finales, caja final)."""
    precios = precios.ffill()
    cols = precios.columns
    acciones = (acciones_ini.reindex(cols).fillna(0.0) if acciones_ini is not None
                else pd.Series(0.0, index=cols))
    caja = capital if caja_ini is None else caja_ini
    equity, ops = [], []
    P = precios.to_numpy()
    W = pesos.reindex(index=precios.index, columns=cols).to_numpy()
    pe = pesos.attrs.get("px_ejec")                 # precio de ejecución intradía (opcional)
    banda = float(pesos.attrs.get("banda", 0.0) or 0.0)   # no ajustar posiciones que se desvían menos que esto
    PE = pe.reindex(index=precios.index, columns=cols).to_numpy() if pe is not None else None
    sh = acciones.to_numpy().copy()
    for i, fecha in enumerate(precios.index):
        px = np.nan_to_num(P[i])
        valor = caja + float(sh @ px)
        fila = W[i]
        if not np.all(np.isnan(fila)):
            mantener = np.isnan(fila)       # NaN dentro de una fila = no tocar esa posición
            objetivo = np.nan_to_num(fila)
            objetivo[px == 0] = 0.0
            if PE is not None:              # operaciones a precio intradía donde lo haya
                px = np.where(np.isnan(PE[i]), px, PE[i])
            sh_obj = np.where(px > 0, objetivo * valor * (1 - 2 * COSTO_TRANSACCION) / np.where(px > 0, px, 1), 0.0)
            frac = objetivo < 0                 # peso negativo = conservar esa fracción de las acciones (-0.5 = vender la mitad)
            sh_obj[frac] = sh[frac] * -objetivo[frac]
            if banda > 0 and valor > 0:
                peso_act = sh * px / valor
                mantener = mantener | ((objetivo > 0) & (sh > 0) & (np.abs(peso_act - objetivo) < banda))
            sh_obj[mantener] = sh[mantener]
            delta = sh_obj - sh
            negociado = np.abs(delta) * px
            mask = negociado > 1.0          # ignora ajustes < US$1
            if mask.any():
                costo = negociado[mask].sum() * COSTO_TRANSACCION
                caja -= float((delta[mask] * px[mask]).sum()) + costo
                sh[mask] = sh_obj[mask]
                for j in np.where(mask)[0]:
                    ops.append({"fecha": fecha.date().isoformat(), "ticker": cols[j],
                                "lado": "COMPRA" if delta[j] > 0 else "VENTA",
                                "acciones": round(float(abs(delta[j])), 4),
                                "precio": round(float(px[j]), 2),
                                "monto": round(float(negociado[j]), 2),
                                "hora": ("intradía" if PE is not None and not np.isnan(PE[i][j]) else "16:00 cierre")})
            valor = caja + float(sh @ np.nan_to_num(P[i]))
        equity.append(valor)
    return (pd.Series(equity, index=precios.index, name="equity"), ops,
            pd.Series(sh, index=cols), caja)
