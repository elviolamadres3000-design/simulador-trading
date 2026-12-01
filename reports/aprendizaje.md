
## 2026-12-01 — re-optimización semanal
Entrenamiento: 2020-11-02 → 2025-11-28 · Holdout: 2025-11-28 → 2026-11-30

### swing
- Actual → Sharpe holdout 1.06, MaxDD -14.4%
- Candidato (mejor en entrenamiento, Sharpe 0.66) → Sharpe holdout 1.06, MaxDD -14.4%
- Cambios propuestos: ninguno
- **Decisión: se mantiene el actual**
- Peores trades del último año: NOW -27.0% (2026-10-29), INTC -14.4% (2026-10-27), AMD -13.4% (2026-11-05), TMO -14.5% (2026-02-19), LMT -12.8% (2026-05-07)

### fundamental
- Actual → Sharpe holdout 0.22, MaxDD -14.4%
- Candidato (mejor en entrenamiento, Sharpe 1.40) → Sharpe holdout 0.56, MaxDD -12.4%
- Cambios propuestos: {'peso_value': (0.5, 0.3)}
- **Decisión: ADOPTADO**
- Peores trades del último año: HON -4.9% (2026-10-13), ADBE -5.6% (2026-07-15), PYPL -2.0% (2026-03-13), ADBE -7.6% (2026-03-13), NFLX -1.9% (2026-09-14)

### claude
- Actual → Sharpe holdout 0.99, MaxDD -8.6%
- Candidato (mejor en entrenamiento, Sharpe 1.15) → Sharpe holdout 0.56, MaxDD -9.9%
- Cambios propuestos: {'lookback_mom': (252, 126), 'top_n': (15, 10), 'peso_mom': (0.5, 0.3)}
- **Decisión: se mantiene el actual**
- Peores trades del último año: LMT -15.9% (2026-05-12), CVS -9.3% (2026-09-11), TSLA -10.8% (2026-04-13), F -10.3% (2026-03-12), MO -8.5% (2026-08-12)
