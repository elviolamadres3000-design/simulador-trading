# Backtest — 2026-12-05

Periodo: 2015-11-04 → 2026-12-04 · Universo: S&P 100 · Costos: 5 bps por lado

| Estrategia | Retorno total | CAGR | Sharpe | Max DD | Volatilidad | Operaciones | Win rate |
|---|---:|---:|---:|---:|---:|---:|---:|
| Buy & hold QQQ | +515.4% | +17.9% | 0.84 | -35.1% | 22.5% | 1 | - |
| Buy & hold SPY | +313.9% | +13.7% | 0.81 | -33.7% | 17.8% | 1 | - |
| Minervini SEPA | +181.1% | +9.8% | 0.76 | -21.2% | 13.5% | 689 | 58% |
| Claude multifactor | +294.4% | +13.2% | 0.72 | -37.2% | 20.0% | 2351 | 74% |
| Canasta megacaps (igual peso) | +225.6% | +11.3% | 0.69 | -30.8% | 17.9% | 7117 | 85% |
| Fundamentales (value+quality) | +197.5% | +10.4% | 0.65 | -33.1% | 17.7% | 3655 | 75% |
| High Quality Dip Buying | +80.5% | +5.5% | 0.61 | -19.4% | 9.4% | 60 | 63% |

![backtest](backtest.png)

**Sesgos a tener en cuenta**
- *Fundamentales*: usa los fundamentales de hoy para todo el histórico (look-ahead). Su backtest está inflado; lo confiable es el paper trading.
- *Supervivencia*: el universo es la lista actual del S&P 100, no la de cada fecha.
- El calce es al precio de cierre del día de la señal (optimista vs. ejecutar al día siguiente).
