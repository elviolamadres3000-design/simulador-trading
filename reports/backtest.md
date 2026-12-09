# Backtest — 2026-12-09

Periodo: 2015-11-09 → 2026-12-08 · Universo: S&P 100 · Costos: 5 bps por lado

| Estrategia | Retorno total | CAGR | Sharpe | Max DD | Volatilidad | Operaciones | Win rate |
|---|---:|---:|---:|---:|---:|---:|---:|
| Buy & hold QQQ | +518.8% | +17.9% | 0.85 | -35.1% | 22.5% | 1 | - |
| Buy & hold SPY | +316.3% | +13.8% | 0.82 | -33.7% | 17.8% | 1 | - |
| Minervini SEPA | +201.3% | +10.5% | 0.79 | -20.9% | 13.8% | 705 | 57% |
| Canasta megacaps (igual peso) | +227.2% | +11.3% | 0.69 | -30.9% | 17.9% | 7134 | 85% |
| Claude multifactor | +249.7% | +12.0% | 0.66 | -37.1% | 20.5% | 2337 | 73% |
| High Quality Dip Buying | +82.9% | +5.6% | 0.62 | -19.0% | 9.5% | 65 | 72% |
| Fundamentales (value+quality) | +185.1% | +9.9% | 0.62 | -32.4% | 17.8% | 3676 | 73% |

![backtest](backtest.png)

**Sesgos a tener en cuenta**
- *Fundamentales*: usa los fundamentales de hoy para todo el histórico (look-ahead). Su backtest está inflado; lo confiable es el paper trading.
- *Supervivencia*: el universo es la lista actual del S&P 100, no la de cada fecha.
- El calce es al precio de cierre del día de la señal (optimista vs. ejecutar al día siguiente).
