# Backtest — 2026-12-27

Periodo: 2015-11-30 → 2026-12-24 · Universo: S&P 100 · Costos: 5 bps por lado

| Estrategia | Retorno total | CAGR | Sharpe | Max DD | Volatilidad | Operaciones | Win rate |
|---|---:|---:|---:|---:|---:|---:|---:|
| Buy & hold QQQ | +547.1% | +18.4% | 0.86 | -35.1% | 22.5% | 1 | - |
| Buy & hold SPY | +325.6% | +14.0% | 0.83 | -33.7% | 17.8% | 1 | - |
| Minervini SEPA | +205.1% | +10.6% | 0.81 | -21.2% | 13.6% | 685 | 57% |
| Fundamentales (value+quality) | +338.0% | +14.3% | 0.79 | -30.5% | 19.2% | 1684 | 78% |
| High Quality Dip Buying | +95.1% | +6.2% | 0.74 | -15.8% | 8.7% | 63 | 79% |
| Canasta megacaps (igual peso) | +238.1% | +11.7% | 0.70 | -30.7% | 18.0% | 7405 | 85% |
| Claude multifactor | +233.3% | +11.5% | 0.70 | -30.9% | 18.0% | 1754 | 70% |

![backtest](backtest.png)

**Sesgos a tener en cuenta**
- *Fundamentales*: usa los fundamentales de hoy para todo el histórico (look-ahead). Su backtest está inflado; lo confiable es el paper trading.
- *Supervivencia*: el universo es la lista actual del S&P 100, no la de cada fecha.
- El calce es al precio de cierre del día de la señal (optimista vs. ejecutar al día siguiente).
