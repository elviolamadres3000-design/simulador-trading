"""Replica en Alpaca (SOLO PAPER) la cartera de una estrategia del simulador.

- Lee la cartera vigente de state/<estrategia>.json (pesos por ticker).
- Escala esos pesos al equity de la cuenta paper de Alpaca.
- Envía órdenes market DAY: primero ventas, luego compras. Corre después del cierre,
  así que las órdenes se ejecutan en la apertura del día siguiente (más realista).
- Claves en GitHub Secrets: ALPACA_KEY, ALPACA_SECRET. Estrategia en ALPACA_ESTRATEGIA.
"""
import json
import os

import requests

from .config import REPORTS_DIR, STATE_DIR

BASE = "https://paper-api.alpaca.markets"   # fijo en paper: nunca apunta a la cuenta real
MIN_ORDEN = 5.0                             # US$: ignora ajustes chicos


def _h():
    return {"APCA-API-KEY-ID": os.environ["ALPACA_KEY"],
            "APCA-API-SECRET-KEY": os.environ["ALPACA_SECRET"]}


def _sym(t: str) -> str:
    return t.replace("-", ".")               # BRK-B -> BRK.B


def _get(path):
    r = requests.get(BASE + path, headers=_h(), timeout=30)
    r.raise_for_status()
    return r.json()


def sincronizar(estrategia: str) -> list[dict]:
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
    _reporte(estrategia, equity, resultados)
    return resultados


def _reporte(estrategia, equity, res):
    lineas = [f"# Alpaca paper — estrategia `{estrategia}`\n",
              f"Equity de la cuenta: US$ {equity:,.2f}\n",
              "Órdenes enviadas (se ejecutan en la próxima apertura):\n",
              "| Lado | Ticker | Monto US$ | Estado |", "|---|---|---:|---|"]
    lineas += [f"| {r['side'].upper()} | {r['symbol']} | {r['notional']:,.2f} | {r['detalle']} |" for r in res]
    if not res:
        lineas.append("| — | — | — | sin cambios |")
    REPORTS_DIR.mkdir(exist_ok=True)
    (REPORTS_DIR / "alpaca.md").write_text("\n".join(lineas), encoding="utf-8")
