# Backtest — 2026-12-11

Periodo: 2015-11-09 → 2026-12-10 · Universo: S&P 100 · Costos: 5 bps por lado

| Estrategia | Retorno total | CAGR | Sharpe | Max DD | Volatilidad | Operaciones | Win rate |
|---|---:|---:|---:|---:|---:|---:|---:|
| Buy & hold QQQ | +502.5% | +17.6% | 0.84 | -35.1% | 22.5% | 1 | - |
| Buy & hold SPY | +304.3% | +13.5% | 0.80 | -33.7% | 17.8% | 1 | - |
| Minervini SEPA | +200.6% | +10.5% | 0.79 | -20.9% | 13.8% | 706 | 57% |
| Canasta megacaps (igual peso) | +218.2% | +11.0% | 0.67 | -30.9% | 17.9% | 7134 | 85% |
| Claude multifactor | +242.8% | +11.8% | 0.65 | -37.1% | 20.5% | 2337 | 73% |
| Fundamentales (value+quality) | +178.9% | +9.7% | 0.61 | -32.4% | 17.8% | 3676 | 73% |
| High Quality Dip Buying | +79.4% | +5.4% | 0.60 | -19.0% | 9.5% | 65 | 72% |

![backtest](backtest.png)

**Sesgos a tener en cuenta**
- *Fundamentales*: usa los fundamentales de hoy para todo el histórico (look-ahead). Su backtest está inflado; lo confiable es el paper trading.
- *Supervivencia*: el universo es la lista actual del S&P 100, no la de cada fecha.
- El calce es al precio de cierre del día de la señal (optimista vs. ejecutar al día siguiente).
