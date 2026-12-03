# Backtest — 2026-12-03

Periodo: 2015-11-04 → 2026-12-02 · Universo: S&P 100 · Costos: 5 bps por lado

| Estrategia | Retorno total | CAGR | Sharpe | Max DD | Volatilidad | Operaciones | Win rate |
|---|---:|---:|---:|---:|---:|---:|---:|
| Buy & hold QQQ | +526.6% | +18.1% | 0.85 | -35.1% | 22.4% | 1 | - |
| Buy & hold SPY | +320.0% | +13.9% | 0.82 | -33.7% | 17.8% | 1 | - |
| Minervini SEPA | +183.2% | +9.9% | 0.77 | -21.2% | 13.5% | 687 | 58% |
| Claude multifactor | +298.5% | +13.3% | 0.73 | -37.2% | 20.0% | 2351 | 74% |
| Canasta megacaps (igual peso) | +226.6% | +11.3% | 0.69 | -30.8% | 17.9% | 7117 | 85% |
| Fundamentales (value+quality) | +202.0% | +10.5% | 0.65 | -33.1% | 17.7% | 3655 | 75% |
| High Quality Dip Buying | +81.6% | +5.6% | 0.62 | -19.4% | 9.4% | 60 | 63% |

![backtest](backtest.png)

**Sesgos a tener en cuenta**
- *Fundamentales*: usa los fundamentales de hoy para todo el histórico (look-ahead). Su backtest está inflado; lo confiable es el paper trading.
- *Supervivencia*: el universo es la lista actual del S&P 100, no la de cada fecha.
- El calce es al precio de cierre del día de la señal (optimista vs. ejecutar al día siguiente).
