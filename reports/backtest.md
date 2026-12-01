# Backtest — 2026-12-01

Periodo: 2020-11-02 → 2026-11-30 · Universo: S&P 100 · Costos: 5 bps por lado

| Estrategia | Retorno total | CAGR | Sharpe | Max DD | Volatilidad | Operaciones | Win rate |
|---|---:|---:|---:|---:|---:|---:|---:|
| Fundamentales (value+quality) | +353.4% | +28.4% | 1.29 | -32.0% | 21.2% | 1090 | 93% |
| Buy & hold SPY | +140.7% | +15.6% | 0.95 | -24.5% | 16.8% | 1 | - |
| Claude multifactor | +104.7% | +12.6% | 0.89 | -19.0% | 14.4% | 1119 | 70% |
| Swing técnico (RSI-2) | +75.7% | +9.8% | 0.74 | -16.8% | 13.9% | 3855 | 67% |

![backtest](backtest.png)

**Sesgos a tener en cuenta**
- *Fundamentales*: usa los fundamentales de hoy para todo el histórico (look-ahead). Su backtest está inflado; lo confiable es el paper trading.
- *Supervivencia*: el universo es la lista actual del S&P 100, no la de cada fecha.
- El calce es al precio de cierre del día de la señal (optimista vs. ejecutar al día siguiente).
