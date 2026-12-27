"""Aprendizaje: busca parámetros que le ganen al SPY de forma consistente, con validación fuera de muestra.

Cómo decide (pensado para no premiar la suerte):
  1. Búsqueda inteligente (Optuna/TPE) en el periodo de ENTRENAMIENTO (todo menos los últimos 2 años).
     Cada combinación se simula una vez y se mide año por año contra el SPY.
  2. Puntaje = mediana, entre los años de entrenamiento, del information ratio vs. SPY
     (retorno extra sobre el SPY / volatilidad de ese extra), con castigo si el drawdown es mucho peor que el del SPY.
     Usar la mediana obliga a que funcione en la mayoría de los años, no en uno solo.
  3. El mejor candidato se examina en el HOLDOUT (últimos 2 años, nunca vistos al buscar).
     Se adopta solo si: (a) mejora el puntaje de entrenamiento en > MARGEN_TR, (b) le gana al actual en al menos
     el 60% de los años de entrenamiento, (c) mejora el IR del holdout en > MARGEN_HO y (d) no empeora el drawdown
     del holdout en más de 5 puntos.
  4. Arranque en caliente: cada día se vuelven a probar los mejores candidatos de días anteriores.
Todo queda registrado en reports/aprendizaje.md.
"""
import datetime as dt
import json
import math
import multiprocessing as mp
import os
import time

import numpy as np
import pandas as pd

from .config import BENCHMARK, PARAMS_DEFAULT, PARAMS_FILE, REPORTS_DIR
from .engine import simular
from .metrics import metricas
from .strategies import ESTRATEGIAS

HOLDOUT_DIAS = 504                 # 2 años de examen
VENTANA = 252                      # se mide año por año
MARGEN_TR = 0.10                   # mejora mínima del puntaje de entrenamiento (IR mediano)
MARGEN_HO = 0.15                   # mejora mínima del IR del holdout
CONSISTENCIA = 0.60                # años de entrenamiento en que el candidato le gana al actual
MINUTOS = float(os.environ.get("OPT_MINUTOS", "14"))   # presupuesto de búsqueda por estrategia
TOP_FILE = REPORTS_DIR / "aprendizaje_top.json"

# Espacios de búsqueda: ("cat", [valores]) o ("int"/"float", min, max, paso)
ESPACIOS = {
    "minervini": {
        "stop_loss": ("float", 0.05, 0.10, 0.01), "max_posiciones": ("int", 3, 8, 1),
        "objetivo": ("cat", [0.0, 0.20, 0.25, 0.30]), "rs_min": ("int", 80, 95, 5),
        "estrechez": ("float", 0.06, 0.12, 0.01), "fund_min": ("cat", [1, 2, 3]),
        "vol_ruptura": ("float", 1.0, 2.0, 0.1), "dias_sin_avance": ("cat", [10, 15, 20, 30, 45]),
        "max_bases": ("cat", [0, 2, 3, 4]), "piloto": ("cat", [0.0, 0.5]),
        "max_distribucion": ("cat", [0, 4, 5, 6]), "venta_parcial": ("cat", [0.0, 0.15, 0.20, 0.25]),
        "progresivo": ("cat", [False, True]), "caja_spy": ("cat", [True, False]),
        "salida_ma": ("cat", [20, 50]),
    },
    "fundamental": {
        "top_n": ("int", 8, 30, 1), "peso_value": ("float", 0.1, 0.9, 0.1),
        "rebalanceo_dias": ("cat", [10, 21, 42, 63]),
        "max_sector": ("cat", [1.0, 0.4, 0.3, 0.25]), "pesos_vol": ("cat", [0.0, 0.5, 1.0]),
        "banda": ("cat", [0.0, 0.01, 0.02, 0.04]),
        "universo": ("cat", [100, 200, 300]), "vol_objetivo": ("cat", [0.0, 0.12, 0.16, 0.20]),
    },
    "claude": {
        "top_n": ("int", 8, 25, 1), "peso_mom": ("float", 0.1, 0.9, 0.1),
        "peso_lowvol": ("float", 0.0, 0.6, 0.05), "peso_calidad": ("float", 0.0, 0.6, 0.05),
        "lookback_mom": ("cat", [63, 126, 189, 252]), "skip_mom": ("cat", [0, 21]),
        "lookback_vol": ("cat", [21, 63, 126]), "filtro_regimen": ("cat", [True, False]),
        "rebalanceo_dias": ("cat", [10, 21, 42]),
        "max_sector": ("cat", [1.0, 0.4, 0.3, 0.25]), "pesos_vol": ("cat", [0.0, 0.5, 1.0]),
        "banda": ("cat", [0.0, 0.01, 0.02, 0.04]),
        "universo": ("cat", [100, 200, 300]), "vol_objetivo": ("cat", [0.0, 0.12, 0.16, 0.20]),
    },
}
GRILLAS = ESPACIOS                 # compatibilidad con código anterior

_G = {}                            # datos compartidos con los procesos hijos (fork)


def cargar_params() -> dict:
    if PARAMS_FILE.exists():
        guardados = json.loads(PARAMS_FILE.read_text())
        return {k: {**PARAMS_DEFAULT[k], **guardados.get(k, {})} for k in PARAMS_DEFAULT}
    return json.loads(json.dumps(PARAMS_DEFAULT))


# ------------------------------------------------------------------ medición
def _ventanas(idx, desde, hasta):
    """Cortes de ~1 año hacia atrás desde `hasta` hasta `desde`."""
    pos = idx.searchsorted(hasta, side="right")
    ini = idx.searchsorted(desde)
    out = []
    while pos - VENTANA >= ini:
        out.append((idx[pos - VENTANA], idx[pos - 1]))
        pos -= VENTANA
    return out[::-1]


def _vs_spy(eq, spy):
    """IR vs. SPY, retorno extra anualizado y drawdowns de un tramo."""
    eq, spy = eq.dropna(), spy.reindex(eq.index).ffill()
    r, rb = eq.pct_change().dropna(), spy.pct_change().dropna()
    ex = (r - rb.reindex(r.index)).dropna()
    if len(ex) < 20 or ex.std() == 0:
        return {"ir": np.nan, "exceso": np.nan, "dd": np.nan, "dd_spy": np.nan}
    años = len(r) / 252
    cagr = (eq.iloc[-1] / eq.iloc[0]) ** (1 / años) - 1
    cagr_b = (spy.iloc[-1] / spy.iloc[0]) ** (1 / años) - 1
    return {"ir": float(ex.mean() / ex.std() * math.sqrt(252)), "exceso": float(cagr - cagr_b),
            "dd": float((eq / eq.cummax() - 1).min()), "dd_spy": float((spy / spy.cummax() - 1).min())}


def _medir(eq, spy, desde, corte):
    """Año por año en entrenamiento + el holdout completo."""
    anios = [_vs_spy(eq.loc[a:b], spy) for a, b in _ventanas(eq.index, desde, corte)]
    irs = np.array([a["ir"] for a in anios], dtype=float)
    castigo = np.nanmean([max(0.0, a["dd_spy"] - a["dd"] - 0.05) for a in anios]) if anios else 0.0
    puntaje = float(np.nanmedian(irs) - 2.0 * castigo) if np.isfinite(irs).any() else -9.0
    return {"puntaje": puntaje, "irs": irs.tolist(), "holdout": _vs_spy(eq.loc[corte:], spy)}


def _curva(nombre, params):
    precios, fund = _G["precios"], _G["fund"]
    pesos = ESTRATEGIAS[nombre](precios, fund, params)
    eq, ops, _, _ = simular(precios, pesos)
    return eq, ops


def _trabajo(args):
    nombre, params = args
    try:
        eq, _ = _curva(nombre, params)
        return _medir(eq, _G["precios"][BENCHMARK], _G["desde"], _G["corte"])
    except Exception as e:  # noqa: BLE001  una combinación inválida no frena la búsqueda
        return {"puntaje": -9.0, "irs": [], "holdout": {}, "error": str(e)[:200]}


def _valido(s, v):
    if v is None:
        return False
    if s[0] == "cat":
        return v in s[1]
    try:
        return s[1] - 1e-9 <= float(v) <= s[2] + 1e-9 and abs((float(v) - s[1]) / s[3] - round((float(v) - s[1]) / s[3])) < 1e-6
    except (TypeError, ValueError):
        return False


def _sugerir(trial, espacio):
    out = {}
    for k, s in espacio.items():
        if s[0] == "cat":
            out[k] = trial.suggest_categorical(k, s[1])
        elif s[0] == "int":
            out[k] = trial.suggest_int(k, s[1], s[2], step=s[3])
        else:
            out[k] = round(trial.suggest_float(k, s[1], s[2], step=s[3]), 4)
    return out


def _peores_trades(ops: list, n: int = 5) -> list:
    """Trades cerrados con peor resultado en el holdout (para revisar errores)."""
    pos, res = {}, []
    for o in ops:
        acc, costo = pos.get(o["ticker"], [0.0, 0.0])
        if o["lado"] == "COMPRA":
            pos[o["ticker"]] = [acc + o["acciones"], costo + o["monto"]]
        elif acc > 0:
            q = min(o["acciones"], acc)
            pm = costo / acc
            res.append({"ticker": o["ticker"], "fecha_salida": o["fecha"],
                        "pnl": round((o["precio"] - pm) * q, 2), "ret": round(o["precio"] / pm - 1, 4)})
            pos[o["ticker"]] = [acc - q, costo - pm * q]
    return sorted(res, key=lambda x: x["pnl"])[:n]


def _f(x, fmt):
    return format(x, fmt) if isinstance(x, (int, float)) and x == x else "—"


# ------------------------------------------------------------------ búsqueda
def optimizar(precios: pd.DataFrame, fund: pd.DataFrame, seed: int = 0) -> dict:
    import optuna
    optuna.logging.set_verbosity(optuna.logging.WARNING)
    params = cargar_params()
    corte = precios.index[-HOLDOUT_DIAS]
    desde = precios.index[min(VENTANA, len(precios.index) - 1)]      # primer año = calentamiento de señales
    _G.update(precios=precios, fund=fund, corte=corte, desde=desde)
    top_prev = json.loads(TOP_FILE.read_text()) if TOP_FILE.exists() else {}
    top_nuevo = {}
    n_proc = max(1, os.cpu_count() or 1)
    log = [f"\n## {dt.date.today().isoformat()} — re-optimización diaria (walk-forward vs. SPY)\n",
           f"Entrenamiento: {desde.date()} → {corte.date()} (año por año) · Holdout: {corte.date()} → "
           f"{precios.index[-1].date()} · búsqueda Optuna {MINUTOS:.0f} min por estrategia, {n_proc} procesos\n"]
    # las curvas actuales se calculan antes de abrir los procesos: así los cachés (SEC, MOAT) se heredan
    base = {}
    for nombre in ESPACIOS:
        eq_act, ops_act = _curva(nombre, params[nombre])
        base[nombre] = (eq_act, ops_act, _medir(eq_act, precios[BENCHMARK], desde, corte),
                        metricas(eq_act.loc[corte:]).get("sharpe", np.nan))
    ctx = mp.get_context("fork")
    with ctx.Pool(n_proc) as pool:
        for nombre, espacio in ESPACIOS.items():
            actual = params[nombre]
            eq_act, ops_act, m_act, sh_act = base[nombre]

            study = optuna.create_study(direction="maximize", sampler=optuna.samplers.TPESampler(seed=seed))
            semillas = [{k: actual.get(k) for k in espacio}] + [
                {k: p.get(k, actual.get(k)) for k in espacio} for p in top_prev.get(nombre, [])]
            for sem in semillas:
                if all(_valido(espacio[k], sem.get(k)) for k in espacio):
                    study.enqueue_trial(sem, skip_if_exists=True)
            resultados, t0 = [], time.time()
            while time.time() - t0 < MINUTOS * 60:
                trials = [study.ask() for _ in range(n_proc)]
                cands = [{**actual, **_sugerir(t, espacio)} for t in trials]
                for t, c, m in zip(trials, cands, pool.map(_trabajo, [(nombre, c) for c in cands])):
                    study.tell(t, m["puntaje"])
                    resultados.append((m["puntaje"], c, m))
            resultados.sort(key=lambda x: -x[0])
            top_nuevo[nombre] = [{k: c[k] for k in espacio} for _, c, _ in resultados[:10]]
            p_mejor, mejor, m_new = resultados[0] if resultados else (-9, actual, m_act)

            cambios = {k: (actual.get(k), mejor[k]) for k in espacio if mejor[k] != actual.get(k)}
            pares = [(a, b) for a, b in zip(m_new["irs"], m_act["irs"]) if a == a and b == b]
            consist = sum(a > b for a, b in pares) / len(pares) if pares else 0.0
            ho_a, ho_n = m_act["holdout"], m_new["holdout"]
            eq_new, ops_new = _curva(nombre, mejor) if cambios else (eq_act, ops_act)
            sh_new = metricas(eq_new.loc[corte:]).get("sharpe", np.nan)
            # corrección por número de pruebas: el mejor de N intentos sale inflado ~ σ·√(2·ln N) solo por azar
            pts = np.array([r[0] for r in resultados if r[0] > -9], dtype=float)
            inflado = float(0.25 * pts.std() * math.sqrt(2 * math.log(max(len(pts), 2)))) if len(pts) > 1 else 0.0
            margen = MARGEN_TR + inflado
            adoptar = bool(cambios) and (
                p_mejor > m_act["puntaje"] + margen and consist >= CONSISTENCIA
                and ho_n.get("ir", -9) > ho_a.get("ir", -9) + MARGEN_HO
                and ho_n.get("dd", -1) >= ho_a.get("dd", -1) - 0.05)

            log.append(f"\n### {nombre}\n")
            log.append(f"- Combinaciones probadas: {len(resultados)} · margen exigido por número de pruebas: "
                       f"{margen:.2f} (base {MARGEN_TR:.2f} + {inflado:.2f})\n")
            log.append(f"- Actual → Sharpe holdout {_f(sh_act, '.2f')}, MaxDD {_f(ho_a.get('dd'), '.1%')}, "
                       f"IR vs SPY holdout {_f(ho_a.get('ir'), '.2f')}, exceso vs SPY {_f(ho_a.get('exceso'), '+.1%')}/año, "
                       f"puntaje entrenamiento {_f(m_act['puntaje'], '.2f')}\n")
            log.append(f"- Candidato (mejor en entrenamiento, puntaje {_f(m_new['puntaje'], '.2f')}) → Sharpe holdout "
                       f"{_f(sh_new, '.2f')}, MaxDD {_f(ho_n.get('dd'), '.1%')}, IR vs SPY holdout {_f(ho_n.get('ir'), '.2f')}, "
                       f"exceso vs SPY {_f(ho_n.get('exceso'), '+.1%')}/año, le gana al actual en {consist:.0%} de los años\n")
            log.append(f"- Cambios propuestos: {cambios or 'ninguno'}\n")
            log.append(f"- **Decisión: {'ADOPTADO' if adoptar else 'se mantiene el actual'}**\n")
            peores = _peores_trades([o for o in ops_act if o["fecha"] >= corte.date().isoformat()])
            if peores:
                log.append("- Peores trades del último año: " + ", ".join(
                    f"{p['ticker']} {p['ret']:+.1%} ({p['fecha_salida']})" for p in peores) + "\n")
            if adoptar:
                params[nombre] = mejor
            print(f"[aprendizaje] {nombre}: {len(resultados)} combinaciones, "
                  f"{'ADOPTADO' if adoptar else 'se mantiene'}", flush=True)
    PARAMS_FILE.write_text(json.dumps(params, indent=2, ensure_ascii=False))
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    TOP_FILE.write_text(json.dumps(top_nuevo, indent=1, ensure_ascii=False))
    with open(REPORTS_DIR / "aprendizaje.md", "a", encoding="utf-8") as f:
        f.writelines(log)
    return params
