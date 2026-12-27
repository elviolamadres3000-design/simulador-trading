# Backtest — 2026-12-27

Periodo: 2015-11-30 → 2026-12-24 · Universo: S&P 100 · Costos: 5 bps por lado

| Estrategia | Retorno total | CAGR | Sharpe | Max DD | Volatilidad | Operaciones | Win rate |
|---|---:|---:|---:|---:|---:|---:|---:|
| Buy & hold QQQ | +547.0% | +18.4% | 0.86 | -35.1% | 22.5% | 1 | - |
| Buy & hold SPY | +325.5% | +14.0% | 0.83 | -33.7% | 17.8% | 1 | - |
| Minervini SEPA | +170.0% | +9.4% | 0.73 | -22.3% | 13.5% | 685 | 56% |
| High Quality Dip Buying | +93.2% | +6.1% | 0.72 | -16.2% | 8.8% | 63 | 79% |
| Canasta megacaps (igual peso) | +241.9% | +11.8% | 0.71 | -30.8% | 18.0% | 7136 | 85% |
| Fundamentales (value+quality) | +233.6% | +11.5% | 0.70 | -33.0% | 17.8% | 3654 | 74% |
| Claude multifactor | +209.1% | +10.8% | 0.66 | -30.8% | 17.9% | 1742 | 71% |

![backtest](backtest.png)

**Sesgos a tener en cuenta**
- *Fundamentales*: usa los fundamentales de hoy para todo el histórico (look-ahead). Su backtest está inflado; lo confiable es el paper trading.
- *Supervivencia*: el universo es la lista actual del S&P 100, no la de cada fecha.
- El calce es al precio de cierre del día de la señal (optimista vs. ejecutar al día siguiente).
