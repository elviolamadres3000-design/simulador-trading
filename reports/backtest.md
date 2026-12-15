# Backtest — 2026-12-15

Periodo: 2015-11-16 → 2026-12-14 · Universo: S&P 100 · Costos: 5 bps por lado

| Estrategia | Retorno total | CAGR | Sharpe | Max DD | Volatilidad | Operaciones | Win rate |
|---|---:|---:|---:|---:|---:|---:|---:|
| Claude multifactor | +334.0% | +14.2% | 0.89 | -23.0% | 16.4% | 1723 | 71% |
| Buy & hold QQQ | +513.3% | +17.8% | 0.84 | -35.1% | 22.5% | 1 | - |
| Buy & hold SPY | +305.6% | +13.5% | 0.80 | -33.7% | 17.8% | 1 | - |
| Minervini SEPA | +176.0% | +9.6% | 0.75 | -22.1% | 13.6% | 684 | 57% |
| Fundamentales (value+quality) | +223.4% | +11.2% | 0.69 | -31.9% | 17.7% | 3645 | 76% |
| High Quality Dip Buying | +89.9% | +6.0% | 0.66 | -18.3% | 9.5% | 61 | 74% |
| Canasta megacaps (igual peso) | +207.1% | +10.7% | 0.66 | -32.0% | 18.0% | 7161 | 84% |

![backtest](backtest.png)

**Sesgos a tener en cuenta**
- *Fundamentales*: usa los fundamentales de hoy para todo el histórico (look-ahead). Su backtest está inflado; lo confiable es el paper trading.
- *Supervivencia*: el universo es la lista actual del S&P 100, no la de cada fecha.
- El calce es al precio de cierre del día de la señal (optimista vs. ejecutar al día siguiente).
