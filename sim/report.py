"""Reportes en Markdown + gráficos PNG (se ven directo en GitHub)."""
import datetime as dt

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

from .config import REPORTS_DIR
from .strategies import NOMBRES

COLORES = {"minervini": "#1f4e79", "fundamental": "#7f7f7f", "claude": "#c55a11", "benchmark": "#000000"}


def _grafico(curvas: pd.DataFrame, archivo, titulo):
    fig, ax = plt.subplots(figsize=(10, 4.5), dpi=110)
    for c in curvas.columns:
        ax.plot(curvas.index, curvas[c], label=NOMBRES.get(c, c), color=COLORES.get(c),
                lw=2.2 if c == "claude" else 1.4, ls="--" if c == "benchmark" else "-")
    ax.set_title(titulo, loc="left", fontsize=12)
    ax.set_ylabel("US$")
    ax.grid(alpha=0.25)
    ax.spines[["top", "right"]].set_visible(False)
    ax.legend(frameon=False, fontsize=9)
    fig.tight_layout()
    fig.savefig(archivo)
    plt.close(fig)


def _tabla(mets: dict) -> str:
    filas = ["| Estrategia | Retorno total | CAGR | Sharpe | Max DD | Volatilidad | Operaciones | Win rate |",
             "|---|---:|---:|---:|---:|---:|---:|---:|"]
    orden = sorted(mets, key=lambda k: mets[k].get("sharpe", -9), reverse=True)
    for k in orden:
        m = mets[k]
        wr = m.get("win_rate")
        filas.append(f"| {NOMBRES.get(k, k)} | {m['retorno_total']:+.1%} | {m['cagr']:+.1%} | "
                     f"{m['sharpe']:.2f} | {m['max_drawdown']:.1%} | {m['volatilidad']:.1%} | "
                     f"{m.get('n_operaciones', '-')} | {'-' if wr is None or wr != wr else f'{wr:.0%}'} |")
    return "\n".join(filas)


def reporte_backtest(curvas: pd.DataFrame, mets: dict, sintetico: bool = False):
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    _grafico(curvas, REPORTS_DIR / "backtest.png", "Backtest: US$10,000 por estrategia")
    aviso = "\n> ⚠️ DATOS SINTÉTICOS (prueba del motor, no son resultados reales)\n" if sintetico else ""
    md = f"""# Backtest — {dt.date.today().isoformat()}
{aviso}
Periodo: {curvas.index[0].date()} → {curvas.index[-1].date()} · Universo: S&P 100 · Costos: 5 bps por lado

{_tabla(mets)}

![backtest](backtest.png)

**Sesgos a tener en cuenta**
- *Fundamentales*: usa los fundamentales de hoy para todo el histórico (look-ahead). Su backtest está inflado; lo confiable es el paper trading.
- *Supervivencia*: el universo es la lista actual del S&P 100, no la de cada fecha.
- El calce es al precio de cierre del día de la señal (optimista vs. ejecutar al día siguiente).
"""
    (REPORTS_DIR / "backtest.md").write_text(md, encoding="utf-8")


def reporte_paper(eq: pd.DataFrame, resumen: dict, mets: dict):
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    if len(eq) > 1:
        _grafico(eq, REPORTS_DIR / "paper.png", "Paper trading en vivo (desde el inicio)")
    hoy = eq.index[-1].date().isoformat() if len(eq) else dt.date.today().isoformat()
    lineas = [f"# Paper trading — actualizado {hoy}\n",
              "Señales generadas al cierre de NY. **Simulación: no son órdenes reales.**\n"]
    if mets:
        lineas += ["## Ranking\n", _tabla(mets), "\n![paper](paper.png)\n"]
    else:
        lineas += ["## Valor actual\n", "| Estrategia | Valor (US$) |", "|---|---:|"]
        lineas += [f"| {NOMBRES.get(k, k)} | {eq[k].iloc[-1]:,.2f} |" for k in eq.columns]
    lineas.append("\n## Señales de hoy\n")
    for k, v in resumen.items():
        if "ops_hoy" not in v:
            continue
        lineas.append(f"### {NOMBRES[k]}\n")
        if v["ops_hoy"]:
            lineas += ["| Acción | Ticker | Acciones | Precio | Monto |", "|---|---|---:|---:|---:|"]
            lineas += [f"| {o['lado']} | {o['ticker']} | {o['acciones']:.2f} | {o['precio']:.2f} | {o['monto']:,.2f} |"
                       for o in v["ops_hoy"]]
        else:
            lineas.append("Sin operaciones hoy (MANTENER).")
        tot = v["equity"]
        pos = sorted(v["posiciones"].items(), key=lambda x: -x[1]["valor"])
        if pos:
            lineas.append("\nCartera: " + ", ".join(f"{t} {d['valor'] / tot:.0%}" for t, d in pos)
                          + f" · caja {v['caja'] / tot:.0%}\n")
    (REPORTS_DIR / "README.md").write_text("\n".join(lineas), encoding="utf-8")
