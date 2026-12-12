# Backtest — 2026-12-12

Periodo: 2015-11-16 → 2026-12-11 · Universo: S&P 100 · Costos: 5 bps por lado

| Estrategia | Retorno total | CAGR | Sharpe | Max DD | Volatilidad | Operaciones | Win rate |
|---|---:|---:|---:|---:|---:|---:|---:|
| Claude multifactor | +347.7% | +14.5% | 0.91 | -23.3% | 16.4% | 1732 | 71% |
| Buy & hold QQQ | +521.9% | +18.0% | 0.85 | -35.1% | 22.5% | 1 | - |
| Buy & hold SPY | +310.1% | +13.6% | 0.81 | -33.7% | 17.8% | 1 | - |
| Minervini SEPA | +197.4% | +10.4% | 0.78 | -20.9% | 13.8% | 697 | 57% |
| Canasta megacaps (igual peso) | +225.7% | +11.3% | 0.68 | -31.5% | 18.0% | 7172 | 85% |
| Fundamentales (value+quality) | +180.3% | +9.8% | 0.61 | -31.8% | 17.8% | 3656 | 73% |
| High Quality Dip Buying | +80.6% | +5.5% | 0.61 | -19.0% | 9.5% | 65 | 72% |

![backtest](backtest.png)

**Sesgos a tener en cuenta**
- *Fundamentales*: usa los fundamentales de hoy para todo el histórico (look-ahead). Su backtest está inflado; lo confiable es el paper trading.
- *Supervivencia*: el universo es la lista actual del S&P 100, no la de cada fecha.
- El calce es al precio de cierre del día de la señal (optimista vs. ejecutar al día siguiente).
