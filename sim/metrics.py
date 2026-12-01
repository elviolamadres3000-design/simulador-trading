"""Métricas de desempeño."""
import numpy as np
import pandas as pd


def metricas(equity: pd.Series, ops: list | None = None) -> dict:
    equity = equity.dropna()
    r = equity.pct_change().dropna()
    if len(r) < 2:
        return {}
    años = len(r) / 252
    total = equity.iloc[-1] / equity.iloc[0] - 1
    cagr = (1 + total) ** (1 / años) - 1 if años > 0 else np.nan
    vol = r.std() * np.sqrt(252)
    sharpe = r.mean() / r.std() * np.sqrt(252) if r.std() > 0 else 0.0
    neg = r[r < 0].std() * np.sqrt(252)
    sortino = r.mean() * 252 / neg if neg > 0 else 0.0
    dd = (equity / equity.cummax() - 1).min()
    out = {"retorno_total": total, "cagr": cagr, "volatilidad": vol, "sharpe": sharpe,
           "sortino": sortino, "max_drawdown": dd, "calmar": cagr / abs(dd) if dd < 0 else np.nan}
    if ops is not None:
        out["n_operaciones"] = len(ops)
        out.update(_win_rate(ops))
    return out


def _win_rate(ops: list) -> dict:
    """Empareja compras/ventas por ticker (FIFO por costo promedio) para estimar win rate."""
    pos: dict[str, list[float]] = {}
    resultados = []
    for o in ops:
        t = o["ticker"]
        acc, costo = pos.get(t, [0.0, 0.0])
        if o["lado"] == "COMPRA":
            pos[t] = [acc + o["acciones"], costo + o["monto"]]
        elif acc > 0:
            q = min(o["acciones"], acc)
            pm = costo / acc
            resultados.append((o["precio"] - pm) * q)
            pos[t] = [acc - q, costo - pm * q]
    if not resultados:
        return {"win_rate": np.nan, "trades_cerrados": 0}
    res = np.array(resultados)
    return {"win_rate": float((res > 0).mean()), "trades_cerrados": len(res)}
