# Backtest — 2026-12-05

Periodo: 2015-11-09 → 2026-12-04 · Universo: S&P 100 · Costos: 5 bps por lado

| Estrategia | Retorno total | CAGR | Sharpe | Max DD | Volatilidad | Operaciones | Win rate |
|---|---:|---:|---:|---:|---:|---:|---:|
| Buy & hold QQQ | +523.3% | +18.0% | 0.85 | -35.1% | 22.5% | 1 | - |
| Buy & hold SPY | +318.4% | +13.8% | 0.82 | -33.7% | 17.8% | 1 | - |
| Minervini SEPA | +175.9% | +9.6% | 0.75 | -21.2% | 13.5% | 685 | 58% |
| Canasta megacaps (igual peso) | +219.4% | +11.1% | 0.68 | -31.0% | 17.9% | 7140 | 85% |
| Claude multifactor | +263.6% | +12.4% | 0.67 | -37.1% | 20.5% | 2354 | 73% |
| High Quality Dip Buying | +83.3% | +5.6% | 0.63 | -20.1% | 9.4% | 65 | 76% |
| Fundamentales (value+quality) | +186.5% | +10.0% | 0.62 | -32.5% | 17.8% | 3672 | 75% |

![backtest](backtest.png)

**Sesgos a tener en cuenta**
- *Fundamentales*: usa los fundamentales de hoy para todo el histórico (look-ahead). Su backtest está inflado; lo confiable es el paper trading.
- *Supervivencia*: el universo es la lista actual del S&P 100, no la de cada fecha.
- El calce es al precio de cierre del día de la señal (optimista vs. ejecutar al día siguiente).
