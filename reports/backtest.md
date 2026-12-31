# Backtest — 2026-12-31

Periodo: 2015-11-30 → 2026-12-30 · Universo: S&P 100 · Costos: 5 bps por lado

| Estrategia | Retorno total | CAGR | Sharpe | Max DD | Volatilidad | Operaciones | Win rate |
|---|---:|---:|---:|---:|---:|---:|---:|
| Buy & hold QQQ | +536.5% | +18.2% | 0.86 | -35.1% | 22.5% | 1 | - |
| Buy & hold SPY | +319.5% | +13.8% | 0.82 | -33.7% | 17.8% | 1 | - |
| Minervini SEPA | +202.1% | +10.5% | 0.80 | -21.2% | 13.6% | 686 | 57% |
| Fundamentales (value+quality) | +332.2% | +14.2% | 0.79 | -30.5% | 19.2% | 1684 | 78% |
| High Quality Dip Buying | +93.6% | +6.2% | 0.73 | -15.8% | 8.7% | 63 | 79% |
| Claude multifactor | +233.5% | +11.5% | 0.70 | -30.9% | 18.0% | 1754 | 70% |
| Canasta megacaps (igual peso) | +234.2% | +11.5% | 0.70 | -30.7% | 18.0% | 7405 | 85% |

![backtest](backtest.png)

**Sesgos a tener en cuenta**
- *Fundamentales*: usa los fundamentales de hoy para todo el histórico (look-ahead). Su backtest está inflado; lo confiable es el paper trading.
- *Supervivencia*: el universo es la lista actual del S&P 100, no la de cada fecha.
- El calce es al precio de cierre del día de la señal (optimista vs. ejecutar al día siguiente).
