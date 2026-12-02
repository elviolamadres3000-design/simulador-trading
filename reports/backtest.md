# Backtest — 2026-12-02

Periodo: 2015-11-04 → 2026-12-01 · Universo: S&P 100 · Costos: 5 bps por lado

| Estrategia | Retorno total | CAGR | Sharpe | Max DD | Volatilidad | Operaciones | Win rate |
|---|---:|---:|---:|---:|---:|---:|---:|
| Buy & hold QQQ | +530.1% | +18.1% | 0.86 | -35.1% | 22.4% | 1 | - |
| Buy & hold SPY | +320.1% | +13.9% | 0.82 | -33.7% | 17.8% | 1 | - |
| Minervini SEPA | +182.5% | +9.9% | 0.77 | -21.2% | 13.5% | 687 | 58% |
| Claude multifactor | +299.1% | +13.4% | 0.73 | -37.1% | 20.0% | 2351 | 74% |
| Canasta megacaps (igual peso) | +226.7% | +11.3% | 0.69 | -30.8% | 17.9% | 7117 | 85% |
| Fundamentales (value+quality) | +202.3% | +10.5% | 0.66 | -33.1% | 17.7% | 3655 | 75% |
| High Quality Dip Buying | +80.6% | +5.5% | 0.62 | -19.4% | 9.4% | 60 | 63% |

![backtest](backtest.png)

**Sesgos a tener en cuenta**
- *Fundamentales*: usa los fundamentales de hoy para todo el histórico (look-ahead). Su backtest está inflado; lo confiable es el paper trading.
- *Supervivencia*: el universo es la lista actual del S&P 100, no la de cada fecha.
- El calce es al precio de cierre del día de la señal (optimista vs. ejecutar al día siguiente).
