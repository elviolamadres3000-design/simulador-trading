# Backtest — 2027-01-01

Periodo: 2015-11-30 → 2026-12-31 · Universo: S&P 100 · Costos: 5 bps por lado

| Estrategia | Retorno total | CAGR | Sharpe | Max DD | Volatilidad | Operaciones | Win rate |
|---|---:|---:|---:|---:|---:|---:|---:|
| Buy & hold QQQ | +529.7% | +18.1% | 0.85 | -35.1% | 22.5% | 1 | - |
| Buy & hold SPY | +315.9% | +13.8% | 0.81 | -33.7% | 17.8% | 1 | - |
| Minervini SEPA | +201.5% | +10.5% | 0.80 | -21.2% | 13.6% | 686 | 57% |
| Fundamentales (value+quality) | +327.6% | +14.0% | 0.78 | -30.5% | 19.2% | 1684 | 78% |
| High Quality Dip Buying | +91.4% | +6.0% | 0.72 | -15.8% | 8.7% | 63 | 79% |
| Claude multifactor | +231.0% | +11.4% | 0.69 | -30.9% | 18.0% | 1754 | 70% |
| Canasta megacaps (igual peso) | +231.3% | +11.4% | 0.69 | -30.7% | 18.0% | 7405 | 85% |

![backtest](backtest.png)

**Sesgos a tener en cuenta**
- *Fundamentales*: usa los fundamentales de hoy para todo el histórico (look-ahead). Su backtest está inflado; lo confiable es el paper trading.
- *Supervivencia*: el universo es la lista actual del S&P 100, no la de cada fecha.
- El calce es al precio de cierre del día de la señal (optimista vs. ejecutar al día siguiente).
