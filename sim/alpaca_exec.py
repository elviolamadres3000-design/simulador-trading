"""Replica en Alpaca (SOLO PAPER) la cartera de una estrategia del simulador.

- Lee la cartera vigente de state/<estrategia>.json (pesos por ticker).
- Escala esos pesos al equity de la cuenta paper de Alpaca.
- Envía órdenes market DAY: primero ventas, luego compras. Corre después del cierre,
  así que las órdenes se ejecutan en la apertura del día siguiente (más realista).
- Una cuenta paper por estrategia. Claves en GitHub Secrets: ALPACA_KEY_<EST> y ALPACA_SECRET_<EST>
  (EST = CLAUDE, MINERVINI, FUNDAMENTAL). ALPACA_KEY/ALPACA_SECRET sin sufijo = cuenta de Claude (legado).
"""
import json
import os

import requests

from .config import BENCHMARK, REPORTS_DIR, STATE_DIR

BASE = "https://paper-api.alpaca.markets"   # fijo en paper: nunca apunta a la cuenta real
MIN_ORDEN = 5.0                             # US$: ignora ajustes chicos


CUENTAS = ["claude", "minervini", "fundamental"]


def claves(est: str):
    k, s = os.environ.get(f"ALPACA_KEY_{est.upper()}"), os.environ.get(f"ALPACA_SECRET_{est.upper()}")
    if not (k and s) and est == "claude":
        k, s = os.environ.get("ALPACA_KEY"), os.environ.get("ALPACA_SECRET")
    return {"APCA-API-KEY-ID": k, "APCA-API-SECRET-KEY": s} if k and s else None


def cuentas_activas() -> list[str]:
    return [e for e in CUENTAS if claves(e)]


_EST = {"actual": "claude"}


def _h():
    return claves(_EST["actual"])


def _sym(t: str) -> str:
    return t.replace("-", ".")               # BRK-B -> BRK.B


def _get(path):
    r = requests.get(BASE + path, headers=_h(), timeout=30)
    r.raise_for_status()
    return r.json()


def sincronizar(estrategia: str) -> list[dict]:
    _EST["actual"] = estrategia
    st = json.loads((STATE_DIR / f"{estrategia}.json").read_text())
    # pesos actuales de la estrategia en el simulador
    from .data import cargar_precios
    px = cargar_precios().iloc[-1]
    valores = {t: a * px[t] for t, a in st["acciones"].items()}
    total = sum(valores.values()) + st["caja"]
    pesos = {_sym(t): v / total for t, v in valores.items()}

    cuenta = _get("/v2/account")
    equity = float(cuenta["equity"])
    posiciones = {p["symbol"]: float(p["market_value"]) for p in _get("/v2/positions")}
    requests.delete(BASE + "/v2/orders", headers=_h(), timeout=30)   # limpia órdenes pendientes

    ordenes = []
    for sym in set(pesos) | set(posiciones):
        delta = pesos.get(sym, 0.0) * equity - posiciones.get(sym, 0.0)
        if abs(delta) >= MIN_ORDEN:
            ordenes.append({"symbol": sym, "side": "buy" if delta > 0 else "sell",
                            "notional": round(abs(delta), 2)})
    ordenes.sort(key=lambda o: o["side"] != "sell")                # ventas primero
    resultados = []
    for o in ordenes:
        body = {"symbol": o["symbol"], "side": o["side"], "type": "market", "time_in_force": "day"}
        if o["side"] == "sell" and pesos.get(o["symbol"], 0) == 0:
            # cierre total de la posición
            r = requests.delete(f"{BASE}/v2/positions/{o['symbol']}", headers=_h(), timeout=30)
        else:
            body["notional"] = str(o["notional"])
            r = requests.post(BASE + "/v2/orders", headers=_h(), json=body, timeout=30)
        resultados.append({**o, "status": r.status_code, "detalle": r.text[:200] if r.status_code >= 300 else "ok"})
    stops = _stops_minervini(st, pesos, {r["symbol"] for r in resultados}) if estrategia == "minervini" else []
    _reporte(estrategia, equity, resultados, stops)
    return resultados + stops


def _stops_minervini(st: dict, pesos: dict, con_orden: set) -> list[dict]:
    """Stop loss real en Alpaca para cada posición de Minervini (como pide el libro: se ejecuta apenas toca el
    precio, no al cierre). Stop = precio de entrada × (1 − stop_loss); si ya subió lo de la venta parcial, se
    sube al precio de entrada (breakeven). Órdenes DAY por acciones enteras: se renuevan en cada corrida diaria.
    Se saltan las acciones con orden de compra/venta pendiente hoy (su stop se pone en la próxima corrida)."""
    p = st.get("params", {})
    sl, vp = float(p.get("stop_loss", 0.07) or 0.07), float(p.get("venta_parcial", 0.0) or 0.0)
    out = []
    for pos in _get("/v2/positions"):
        sym = pos["symbol"]
        if sym in con_orden or sym == _sym(BENCHMARK) or pesos.get(sym, 0) <= 0:
            continue
        qty = int(float(pos["qty"]))
        if qty < 1:
            continue
        entrada, actual = float(pos["avg_entry_price"]), float(pos["current_price"])
        stop = entrada * (1 - sl)
        if vp > 0 and actual >= entrada * (1 + vp):
            stop = entrada
        stop = round(min(stop, actual * 0.995), 2)       # nunca por encima del precio actual
        body = {"symbol": sym, "side": "sell", "type": "stop", "time_in_force": "day",
                "qty": str(qty), "stop_price": str(stop)}
        r = requests.post(BASE + "/v2/orders", headers=_h(), json=body, timeout=30)
        out.append({"symbol": sym, "side": "stop", "notional": round(qty * stop, 2), "stop": stop, "qty": qty,
                    "status": r.status_code, "detalle": r.text[:200] if r.status_code >= 300 else "ok"})
    return out


def _reporte(estrategia, equity, res, stops=()):
    lineas = [f"# Alpaca paper — estrategia `{estrategia}`\n",
              f"Equity de la cuenta: US$ {equity:,.2f}\n",
              "Órdenes enviadas (se ejecutan en la próxima apertura):\n",
              "| Lado | Ticker | Monto US$ | Estado |", "|---|---|---:|---|"]
    lineas += [f"| {r['side'].upper()} | {r['symbol']} | {r['notional']:,.2f} | {r['detalle']} |" for r in res]
    if not res:
        lineas.append("| — | — | — | sin cambios |")
    if stops:
        lineas += ["", "Stops vigentes para la próxima sesión:", "",
                   "| Lado | Ticker | Acciones | Stop US$ | Estado |", "|---|---|---:|---:|---|"]
        lineas += [f"| STOP | {r['symbol']} | {r['qty']} | {r['stop']:,.2f} | {r['detalle']} |" for r in stops]
    REPORTS_DIR.mkdir(exist_ok=True)
    (REPORTS_DIR / f"alpaca_{estrategia}.md").write_text("\n".join(lineas), encoding="utf-8")
