# Backtest — 2026-12-10

Periodo: 2015-11-09 → 2026-12-09 · Universo: S&P 100 · Costos: 5 bps por lado

| Estrategia | Retorno total | CAGR | Sharpe | Max DD | Volatilidad | Operaciones | Win rate |
|---|---:|---:|---:|---:|---:|---:|---:|
| Buy & hold QQQ | +522.6% | +18.0% | 0.85 | -35.1% | 22.5% | 1 | - |
| Buy & hold SPY | +316.5% | +13.8% | 0.82 | -33.7% | 17.8% | 1 | - |
| Minervini SEPA | +201.0% | +10.5% | 0.79 | -20.9% | 13.8% | 706 | 57% |
| Canasta megacaps (igual peso) | +228.3% | +11.4% | 0.69 | -30.9% | 17.9% | 7134 | 85% |
| Claude multifactor | +256.6% | +12.2% | 0.66 | -37.1% | 20.5% | 2337 | 73% |
| High Quality Dip Buying | +83.9% | +5.7% | 0.63 | -19.0% | 9.5% | 65 | 72% |
| Fundamentales (value+quality) | +187.2% | +10.0% | 0.63 | -32.4% | 17.8% | 3676 | 73% |

![backtest](backtest.png)

**Sesgos a tener en cuenta**
- *Fundamentales*: usa los fundamentales de hoy para todo el histórico (look-ahead). Su backtest está inflado; lo confiable es el paper trading.
- *Supervivencia*: el universo es la lista actual del S&P 100, no la de cada fecha.
- El calce es al precio de cierre del día de la señal (optimista vs. ejecutar al día siguiente).
