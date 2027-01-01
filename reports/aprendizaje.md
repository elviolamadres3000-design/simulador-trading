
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

## 2026-12-01 — re-optimización diaria
Entrenamiento: 2015-11-04 → 2025-12-01 · Holdout: 2025-12-01 → 2026-12-01

### minervini
- Actual → Sharpe holdout 0.48, MaxDD -14.5%
- Candidato (mejor en entrenamiento, Sharpe 0.87) → Sharpe holdout 0.08, MaxDD -9.0%
- Cambios propuestos: {'estrechez': (0.08, 0.1), 'fund_min': (2, 3), 'vol_ruptura': (1.2, 1.5), 'stop_loss': (0.07, 0.06), 'dias_sin_avance': (15, 30), 'max_posiciones': (4, 6), 'venta_parcial': (0.2, 0.0), 'max_bases': (None, 3), 'piloto': (None, 0.0), 'max_distribucion': (None, 0)}
- **Decisión: se mantiene el actual**
- Peores trades del último año: SPY -5.6% (2026-11-19), SPY -4.1% (2026-03-20), RELY -15.2% (2026-11-05), PARR -7.0% (2026-09-21), LPG -7.0% (2026-09-23)

### fundamental
- Actual → Sharpe holdout 0.32, MaxDD -24.7%
- Candidato (mejor en entrenamiento, Sharpe 0.67) → Sharpe holdout 0.50, MaxDD -19.6%
- Cambios propuestos: {'top_n': (15, 25)}
- **Decisión: ADOPTADO**
- Peores trades del último año: FTNT -28.6% (2026-11-16), STX -20.0% (2026-11-16), WDC -19.1% (2026-10-16), MPC -15.9% (2026-11-16), NFLX -8.8% (2026-08-18)

### claude
- Actual → Sharpe holdout 0.55, MaxDD -37.1%
- Candidato (mejor en entrenamiento, Sharpe 0.90) → Sharpe holdout 0.30, MaxDD -49.9%
- Cambios propuestos: {'top_n': (15, 10), 'peso_mom': (0.5, 0.7)}
- **Decisión: se mantiene el actual**
- Peores trades del último año: WDC -23.7% (2026-11-13), FTNT -25.9% (2026-11-13), VRT -19.2% (2026-06-16), VLO -14.5% (2026-11-13), INTC -12.8% (2026-07-17)

## 2026-12-02 — re-optimización diaria
Entrenamiento: 2015-11-04 → 2025-12-01 · Holdout: 2025-12-01 → 2026-12-01

### minervini
- Actual → Sharpe holdout 0.48, MaxDD -14.5%
- Candidato (mejor en entrenamiento, Sharpe 0.87) → Sharpe holdout 0.08, MaxDD -9.0%
- Cambios propuestos: {'estrechez': (0.08, 0.1), 'fund_min': (2, 3), 'vol_ruptura': (1.2, 1.5), 'stop_loss': (0.07, 0.06), 'dias_sin_avance': (15, 30), 'max_posiciones': (4, 6), 'venta_parcial': (0.2, 0.0), 'max_bases': (None, 3), 'piloto': (None, 0.0), 'max_distribucion': (None, 0)}
- **Decisión: se mantiene el actual**
- Peores trades del último año: SPY -5.6% (2026-11-19), SPY -4.1% (2026-03-20), RELY -15.2% (2026-11-05), PARR -7.0% (2026-09-21), LPG -7.0% (2026-09-23)

### fundamental
- Actual → Sharpe holdout 0.50, MaxDD -19.6%
- Candidato (mejor en entrenamiento, Sharpe 0.67) → Sharpe holdout 0.50, MaxDD -19.6%
- Cambios propuestos: ninguno
- **Decisión: se mantiene el actual**
- Peores trades del último año: FTNT -28.6% (2026-11-16), STX -20.4% (2026-11-16), WDC -19.5% (2026-10-16), MPC -15.9% (2026-11-16), NEM -11.2% (2026-11-16)

### claude
- Actual → Sharpe holdout 0.55, MaxDD -37.1%
- Candidato (mejor en entrenamiento, Sharpe 0.90) → Sharpe holdout 0.30, MaxDD -49.9%
- Cambios propuestos: {'top_n': (15, 10), 'peso_mom': (0.5, 0.7)}
- **Decisión: se mantiene el actual**
- Peores trades del último año: WDC -23.7% (2026-11-13), FTNT -25.9% (2026-11-13), VRT -19.2% (2026-06-16), VLO -14.5% (2026-11-13), INTC -12.8% (2026-07-17)

## 2026-12-03 — re-optimización diaria
Entrenamiento: 2015-11-04 → 2025-12-02 · Holdout: 2025-12-02 → 2026-12-02

### minervini
- Actual → Sharpe holdout 0.48, MaxDD -14.5%
- Candidato (mejor en entrenamiento, Sharpe 0.87) → Sharpe holdout 0.07, MaxDD -9.0%
- Cambios propuestos: {'estrechez': (0.08, 0.1), 'fund_min': (2, 3), 'vol_ruptura': (1.2, 1.5), 'stop_loss': (0.07, 0.06), 'dias_sin_avance': (15, 30), 'max_posiciones': (4, 6), 'venta_parcial': (0.2, 0.0), 'max_bases': (None, 3), 'piloto': (None, 0.0), 'max_distribucion': (None, 0)}
- **Decisión: se mantiene el actual**
- Peores trades del último año: SPY -5.6% (2026-11-19), SPY -4.1% (2026-03-20), RELY -15.2% (2026-11-05), PARR -7.0% (2026-09-21), LPG -7.0% (2026-09-23)

### fundamental
- Actual → Sharpe holdout 0.50, MaxDD -19.6%
- Candidato (mejor en entrenamiento, Sharpe 0.67) → Sharpe holdout 0.50, MaxDD -19.6%
- Cambios propuestos: ninguno
- **Decisión: se mantiene el actual**
- Peores trades del último año: FTNT -28.6% (2026-11-16), STX -20.4% (2026-11-16), WDC -19.5% (2026-10-16), MPC -15.9% (2026-11-16), NEM -11.2% (2026-11-16)

### claude
- Actual → Sharpe holdout 0.53, MaxDD -37.2%
- Candidato (mejor en entrenamiento, Sharpe 0.91) → Sharpe holdout 0.25, MaxDD -49.9%
- Cambios propuestos: {'top_n': (15, 10), 'peso_mom': (0.5, 0.7)}
- **Decisión: se mantiene el actual**
- Peores trades del último año: WDC -23.7% (2026-11-13), FTNT -25.9% (2026-11-13), VRT -19.2% (2026-06-16), VLO -14.5% (2026-11-13), INTC -12.8% (2026-07-17)

## 2026-12-04 — re-optimización diaria
Entrenamiento: 2015-11-04 → 2025-12-03 · Holdout: 2025-12-03 → 2026-12-03

### minervini
- Actual → Sharpe holdout 0.49, MaxDD -14.5%
- Candidato (mejor en entrenamiento, Sharpe 0.87) → Sharpe holdout 0.03, MaxDD -9.0%
- Cambios propuestos: {'estrechez': (0.08, 0.1), 'fund_min': (2, 3), 'vol_ruptura': (1.2, 1.5), 'stop_loss': (0.07, 0.06), 'dias_sin_avance': (15, 30), 'max_posiciones': (4, 6), 'venta_parcial': (0.2, 0.0), 'max_bases': (None, 3), 'piloto': (None, 0.0), 'max_distribucion': (None, 0)}
- **Decisión: se mantiene el actual**
- Peores trades del último año: SPY -5.6% (2026-11-19), SPY -4.1% (2026-03-20), RELY -15.2% (2026-11-05), PARR -7.0% (2026-09-21), LPG -7.0% (2026-09-23)

### fundamental
- Actual → Sharpe holdout 0.46, MaxDD -19.6%
- Candidato (mejor en entrenamiento, Sharpe 0.67) → Sharpe holdout 0.46, MaxDD -19.6%
- Cambios propuestos: ninguno
- **Decisión: se mantiene el actual**
- Peores trades del último año: FTNT -28.6% (2026-11-16), STX -20.4% (2026-11-16), WDC -19.5% (2026-10-16), MPC -15.9% (2026-11-16), NEM -11.2% (2026-11-16)

### claude
- Actual → Sharpe holdout 0.56, MaxDD -37.2%
- Candidato (mejor en entrenamiento, Sharpe 0.91) → Sharpe holdout 0.32, MaxDD -49.9%
- Cambios propuestos: {'top_n': (15, 10), 'peso_mom': (0.5, 0.7)}
- **Decisión: se mantiene el actual**
- Peores trades del último año: WDC -23.7% (2026-11-13), FTNT -25.9% (2026-11-13), VRT -19.2% (2026-06-16), VLO -14.5% (2026-11-13), INTC -12.8% (2026-07-17)

## 2026-12-05 — re-optimización diaria
Entrenamiento: 2015-11-04 → 2025-12-04 · Holdout: 2025-12-04 → 2026-12-04

### minervini
- Actual → Sharpe holdout 0.45, MaxDD -14.5%
- Candidato (mejor en entrenamiento, Sharpe 0.88) → Sharpe holdout -0.08, MaxDD -9.5%
- Cambios propuestos: {'estrechez': (0.08, 0.1), 'fund_min': (2, 3), 'vol_ruptura': (1.2, 1.5), 'stop_loss': (0.07, 0.06), 'dias_sin_avance': (15, 30), 'max_posiciones': (4, 6), 'venta_parcial': (0.2, 0.0), 'max_bases': (None, 3), 'piloto': (None, 0.0), 'max_distribucion': (None, 0)}
- **Decisión: se mantiene el actual**
- Peores trades del último año: SPY -5.6% (2026-11-19), SPY -4.1% (2026-03-20), RELY -15.2% (2026-11-05), PARR -7.0% (2026-09-21), LPG -7.0% (2026-09-23)

### fundamental
- Actual → Sharpe holdout 0.35, MaxDD -19.6%
- Candidato (mejor en entrenamiento, Sharpe 0.67) → Sharpe holdout 0.35, MaxDD -19.6%
- Cambios propuestos: ninguno
- **Decisión: se mantiene el actual**
- Peores trades del último año: FTNT -28.6% (2026-11-16), STX -20.4% (2026-11-16), WDC -19.5% (2026-10-16), MPC -15.9% (2026-11-16), NEM -11.2% (2026-11-16)

### claude
- Actual → Sharpe holdout 0.47, MaxDD -37.2%
- Candidato (mejor en entrenamiento, Sharpe 0.91) → Sharpe holdout 0.19, MaxDD -49.9%
- Cambios propuestos: {'top_n': (15, 10), 'peso_mom': (0.5, 0.7)}
- **Decisión: se mantiene el actual**
- Peores trades del último año: WDC -23.7% (2026-11-13), FTNT -25.9% (2026-11-13), VRT -19.2% (2026-06-16), VLO -14.5% (2026-11-13), INTC -12.8% (2026-07-17)

## 2026-12-05 — re-optimización diaria
Entrenamiento: 2015-11-09 → 2025-12-04 · Holdout: 2025-12-04 → 2026-12-04

### minervini
- Actual → Sharpe holdout 0.45, MaxDD -14.5%
- Candidato (mejor en entrenamiento, Sharpe 0.86) → Sharpe holdout -0.08, MaxDD -9.5%
- Cambios propuestos: {'estrechez': (0.08, 0.1), 'fund_min': (2, 3), 'vol_ruptura': (1.2, 1.5), 'stop_loss': (0.07, 0.06), 'dias_sin_avance': (15, 30), 'max_posiciones': (4, 6), 'venta_parcial': (0.2, 0.0), 'max_bases': (None, 3), 'piloto': (None, 0.0), 'max_distribucion': (None, 0)}
- **Decisión: se mantiene el actual**
- Peores trades del último año: SPY -5.6% (2026-11-19), SPY -4.1% (2026-03-20), RELY -15.2% (2026-11-05), PARR -7.0% (2026-09-21), LPG -7.0% (2026-09-23)

### fundamental
- Actual → Sharpe holdout 0.31, MaxDD -19.2%
- Candidato (mejor en entrenamiento, Sharpe 0.66) → Sharpe holdout 0.24, MaxDD -26.1%
- Cambios propuestos: {'top_n': (25, 10)}
- **Decisión: se mantiene el actual**
- Peores trades del último año: FTNT -24.6% (2026-11-19), MPC -21.2% (2026-11-19), COF -15.8% (2026-11-19), NEM -10.7% (2026-10-21), GOOG -9.7% (2026-06-23)

### claude
- Actual → Sharpe holdout 0.23, MaxDD -37.1%
- Candidato (mejor en entrenamiento, Sharpe 1.06) → Sharpe holdout 0.14, MaxDD -25.0%
- Cambios propuestos: {'lookback_mom': (252, 126), 'top_n': (15, 10), 'peso_mom': (0.5, 0.3)}
- **Decisión: se mantiene el actual**
- Peores trades del último año: INTC -40.6% (2026-11-18), WDC -30.4% (2026-11-18), FTNT -24.8% (2026-11-18), APP -27.2% (2026-02-19), MPC -21.1% (2026-11-18)

## 2026-12-08 — re-optimización diaria
Entrenamiento: 2015-11-09 → 2025-12-05 · Holdout: 2025-12-05 → 2026-12-07

### minervini
- Actual → Sharpe holdout 0.68, MaxDD -13.4%
- Candidato (mejor en entrenamiento, Sharpe 0.87) → Sharpe holdout 0.18, MaxDD -12.7%
- Cambios propuestos: {'estrechez': (0.08, 0.1), 'fund_min': (2, 3), 'vol_ruptura': (1.2, 1.5), 'stop_loss': (0.07, 0.06), 'dias_sin_avance': (15, 30), 'max_posiciones': (4, 6), 'venta_parcial': (0.2, 0.0), 'max_bases': (None, 3), 'piloto': (None, 0.0), 'max_distribucion': (None, 0)}
- **Decisión: se mantiene el actual**
- Peores trades del último año: SPY -5.8% (2026-11-19), SPY -4.4% (2026-03-20), RELY -15.2% (2026-11-05), PARR -7.0% (2026-09-21), LPG -7.0% (2026-09-23)

### fundamental
- Actual → Sharpe holdout 0.25, MaxDD -19.2%
- Candidato (mejor en entrenamiento, Sharpe 0.73) → Sharpe holdout 0.16, MaxDD -26.1%
- Cambios propuestos: {'top_n': (25, 10)}
- **Decisión: se mantiene el actual**
- Peores trades del último año: FTNT -24.6% (2026-11-19), MPC -21.2% (2026-11-19), COF -15.8% (2026-11-19), NEM -17.3% (2026-03-23), NEM -10.7% (2026-10-21)

### claude
- Actual → Sharpe holdout 0.14, MaxDD -37.1%
- Candidato (mejor en entrenamiento, Sharpe 1.04) → Sharpe holdout 0.17, MaxDD -24.3%
- Cambios propuestos: {'lookback_mom': (252, 126), 'top_n': (15, 10), 'peso_mom': (0.5, 0.3)}
- **Decisión: se mantiene el actual**
- Peores trades del último año: INTC -40.6% (2026-11-18), WDC -30.4% (2026-11-18), FTNT -24.8% (2026-11-18), APP -27.2% (2026-02-19), MPC -21.1% (2026-11-18)

## 2026-12-09 — re-optimización diaria
Entrenamiento: 2015-11-09 → 2025-12-08 · Holdout: 2025-12-08 → 2026-12-08

### minervini
- Actual → Sharpe holdout 0.69, MaxDD -13.4%
- Candidato (mejor en entrenamiento, Sharpe 0.87) → Sharpe holdout 0.20, MaxDD -12.7%
- Cambios propuestos: {'estrechez': (0.08, 0.1), 'fund_min': (2, 3), 'vol_ruptura': (1.2, 1.5), 'stop_loss': (0.07, 0.06), 'dias_sin_avance': (15, 30), 'max_posiciones': (4, 6), 'venta_parcial': (0.2, 0.0), 'max_bases': (None, 3), 'piloto': (None, 0.0), 'max_distribucion': (None, 0)}
- **Decisión: se mantiene el actual**
- Peores trades del último año: SPY -5.8% (2026-11-19), SPY -4.4% (2026-03-20), RELY -15.2% (2026-11-05), PARR -7.0% (2026-09-21), LPG -7.0% (2026-09-23)

### fundamental
- Actual → Sharpe holdout 0.33, MaxDD -19.2%
- Candidato (mejor en entrenamiento, Sharpe 0.73) → Sharpe holdout 0.17, MaxDD -26.1%
- Cambios propuestos: {'top_n': (25, 10)}
- **Decisión: se mantiene el actual**
- Peores trades del último año: FTNT -24.6% (2026-11-19), MPC -21.2% (2026-11-19), COF -15.8% (2026-11-19), NEM -17.3% (2026-03-23), NEM -10.7% (2026-10-21)

### claude
- Actual → Sharpe holdout 0.14, MaxDD -37.1%
- Candidato (mejor en entrenamiento, Sharpe 1.04) → Sharpe holdout 0.17, MaxDD -24.3%
- Cambios propuestos: {'lookback_mom': (252, 126), 'top_n': (15, 10), 'peso_mom': (0.5, 0.3)}
- **Decisión: se mantiene el actual**
- Peores trades del último año: INTC -40.6% (2026-11-18), WDC -30.4% (2026-11-18), FTNT -24.8% (2026-11-18), APP -27.2% (2026-02-19), MPC -21.1% (2026-11-18)

## 2026-12-10 — re-optimización diaria
Entrenamiento: 2015-11-09 → 2025-12-09 · Holdout: 2025-12-09 → 2026-12-09

### minervini
- Actual → Sharpe holdout 0.69, MaxDD -13.4%
- Candidato (mejor en entrenamiento, Sharpe 0.87) → Sharpe holdout 0.20, MaxDD -12.7%
- Cambios propuestos: {'estrechez': (0.08, 0.1), 'fund_min': (2, 3), 'vol_ruptura': (1.2, 1.5), 'stop_loss': (0.07, 0.06), 'dias_sin_avance': (15, 30), 'max_posiciones': (4, 6), 'venta_parcial': (0.2, 0.0), 'max_bases': (None, 3), 'piloto': (None, 0.0), 'max_distribucion': (None, 0)}
- **Decisión: se mantiene el actual**
- Peores trades del último año: SPY -5.8% (2026-11-19), SPY -4.4% (2026-03-20), RELY -15.2% (2026-11-05), PARR -7.0% (2026-09-21), LPG -7.0% (2026-09-23)

### fundamental
- Actual → Sharpe holdout 0.40, MaxDD -19.2%
- Candidato (mejor en entrenamiento, Sharpe 0.72) → Sharpe holdout 0.28, MaxDD -26.1%
- Cambios propuestos: {'top_n': (25, 10)}
- **Decisión: se mantiene el actual**
- Peores trades del último año: FTNT -24.6% (2026-11-19), MPC -21.2% (2026-11-19), COF -15.8% (2026-11-19), NEM -17.3% (2026-03-23), NEM -10.7% (2026-10-21)

### claude
- Actual → Sharpe holdout 0.17, MaxDD -37.1%
- Candidato (mejor en entrenamiento, Sharpe 1.04) → Sharpe holdout 0.15, MaxDD -24.3%
- Cambios propuestos: {'lookback_mom': (252, 126), 'top_n': (15, 10), 'peso_mom': (0.5, 0.3)}
- **Decisión: se mantiene el actual**
- Peores trades del último año: INTC -40.6% (2026-11-18), WDC -30.4% (2026-11-18), FTNT -24.8% (2026-11-18), APP -27.2% (2026-02-19), MPC -21.1% (2026-11-18)

## 2026-12-11 — re-optimización diaria
Entrenamiento: 2015-11-09 → 2025-12-10 · Holdout: 2025-12-10 → 2026-12-10

### minervini
- Actual → Sharpe holdout 0.64, MaxDD -13.4%
- Candidato (mejor en entrenamiento, Sharpe 0.87) → Sharpe holdout 0.16, MaxDD -12.7%
- Cambios propuestos: {'estrechez': (0.08, 0.1), 'fund_min': (2, 3), 'vol_ruptura': (1.2, 1.5), 'stop_loss': (0.07, 0.06), 'dias_sin_avance': (15, 30), 'max_posiciones': (4, 6), 'venta_parcial': (0.2, 0.0), 'max_bases': (None, 3), 'piloto': (None, 0.0), 'max_distribucion': (None, 0)}
- **Decisión: se mantiene el actual**
- Peores trades del último año: SPY -5.8% (2026-11-19), SPY -4.4% (2026-03-20), RELY -15.2% (2026-11-05), PARR -7.0% (2026-09-21), LPG -7.0% (2026-09-23)

### fundamental
- Actual → Sharpe holdout 0.18, MaxDD -19.2%
- Candidato (mejor en entrenamiento, Sharpe 0.72) → Sharpe holdout 0.11, MaxDD -26.1%
- Cambios propuestos: {'top_n': (25, 10)}
- **Decisión: se mantiene el actual**
- Peores trades del último año: FTNT -24.6% (2026-11-19), MPC -21.2% (2026-11-19), COF -15.8% (2026-11-19), NEM -17.3% (2026-03-23), NEM -10.7% (2026-10-21)

### claude
- Actual → Sharpe holdout 0.04, MaxDD -37.1%
- Candidato (mejor en entrenamiento, Sharpe 1.04) → Sharpe holdout 0.09, MaxDD -24.3%
- Cambios propuestos: {'lookback_mom': (252, 126), 'top_n': (15, 10), 'peso_mom': (0.5, 0.3)}
- **Decisión: se mantiene el actual**
- Peores trades del último año: INTC -40.6% (2026-11-18), WDC -30.4% (2026-11-18), FTNT -24.8% (2026-11-18), APP -27.2% (2026-02-19), MPC -21.1% (2026-11-18)

## 2026-12-12 — re-optimización diaria
Entrenamiento: 2015-11-09 → 2025-12-11 · Holdout: 2025-12-11 → 2026-12-11

### minervini
- Actual → Sharpe holdout 0.57, MaxDD -13.4%
- Candidato (mejor en entrenamiento, Sharpe 0.87) → Sharpe holdout 0.15, MaxDD -12.7%
- Cambios propuestos: {'estrechez': (0.08, 0.1), 'fund_min': (2, 3), 'vol_ruptura': (1.2, 1.5), 'stop_loss': (0.07, 0.06), 'dias_sin_avance': (15, 30), 'max_posiciones': (4, 6), 'venta_parcial': (0.2, 0.0), 'max_bases': (None, 3), 'piloto': (None, 0.0), 'max_distribucion': (None, 0)}
- **Decisión: se mantiene el actual**
- Peores trades del último año: SPY -5.8% (2026-11-19), SPY -4.4% (2026-03-20), RELY -15.2% (2026-11-05), PARR -7.0% (2026-09-21), LPG -7.0% (2026-09-23)

### fundamental
- Actual → Sharpe holdout 0.11, MaxDD -19.2%
- Candidato (mejor en entrenamiento, Sharpe 0.73) → Sharpe holdout 0.08, MaxDD -26.1%
- Cambios propuestos: {'top_n': (25, 10)}
- **Decisión: se mantiene el actual**
- Peores trades del último año: FTNT -24.6% (2026-11-19), MPC -21.2% (2026-11-19), COF -15.8% (2026-11-19), NEM -17.3% (2026-03-23), NEM -10.7% (2026-10-21)

### claude
- Actual → Sharpe holdout 0.03, MaxDD -37.1%
- Candidato (mejor en entrenamiento, Sharpe 1.04) → Sharpe holdout 0.10, MaxDD -24.3%
- Cambios propuestos: {'lookback_mom': (252, 126), 'top_n': (15, 10), 'peso_mom': (0.5, 0.3)}
- **Decisión: se mantiene el actual**
- Peores trades del último año: INTC -40.6% (2026-11-18), WDC -30.4% (2026-11-18), FTNT -24.8% (2026-11-18), APP -27.2% (2026-02-19), MPC -21.1% (2026-11-18)

## 2026-12-12 — re-optimización diaria
Entrenamiento: 2015-11-16 → 2025-12-11 · Holdout: 2025-12-11 → 2026-12-11

### minervini
- Actual → Sharpe holdout 0.57, MaxDD -13.4%
- Candidato (mejor en entrenamiento, Sharpe 0.87) → Sharpe holdout 0.15, MaxDD -12.7%
- Cambios propuestos: {'estrechez': (0.08, 0.1), 'fund_min': (2, 3), 'vol_ruptura': (1.2, 1.5), 'stop_loss': (0.07, 0.06), 'dias_sin_avance': (15, 30), 'max_posiciones': (4, 6), 'venta_parcial': (0.2, 0.0), 'max_bases': (None, 3), 'piloto': (None, 0.0), 'max_distribucion': (None, 0)}
- **Decisión: se mantiene el actual**
- Peores trades del último año: SPY -5.8% (2026-11-19), SPY -4.4% (2026-03-20), RELY -15.2% (2026-11-05), PARR -7.0% (2026-09-21), LPG -7.0% (2026-09-23)

### fundamental
- Actual → Sharpe holdout 0.02, MaxDD -18.8%
- Candidato (mejor en entrenamiento, Sharpe 0.67) → Sharpe holdout -0.12, MaxDD -16.5%
- Cambios propuestos: {'peso_value': (0.3, 0.5)}
- **Decisión: se mantiene el actual**
- Peores trades del último año: WDC -32.7% (2026-11-27), PLTR -16.8% (2026-07-30), FTNT -20.7% (2026-11-27), MPC -18.1% (2026-11-27), NEM -14.9% (2026-06-30)

### claude
- Actual → Sharpe holdout 0.20, MaxDD -36.0%
- Candidato (mejor en entrenamiento, Sharpe 0.99) → Sharpe holdout 0.48, MaxDD -23.3%
- Cambios propuestos: {'lookback_mom': (252, 126), 'top_n': (15, 10), 'peso_mom': (0.5, 0.3)}
- **Decisión: ADOPTADO**
- Peores trades del último año: INTC -41.9% (2026-11-25), WDC -33.1% (2026-11-25), MRVL -48.0% (2026-11-25), FTNT -23.5% (2026-11-25), AMAT -21.6% (2026-11-25)

## 2026-12-15 — re-optimización diaria
Entrenamiento: 2015-11-16 → 2025-12-12 · Holdout: 2025-12-12 → 2026-12-14

### minervini
- Actual → Sharpe holdout 0.63, MaxDD -13.6%
- Candidato (mejor en entrenamiento, Sharpe 0.82) → Sharpe holdout -0.04, MaxDD -10.7%
- Cambios propuestos: {'estrechez': (0.08, 0.1), 'fund_min': (2, 3), 'vol_ruptura': (1.2, 1.5), 'stop_loss': (0.07, 0.06), 'dias_sin_avance': (15, 30), 'max_posiciones': (4, 6), 'venta_parcial': (0.2, 0.0), 'max_bases': (None, 3), 'piloto': (None, 0.0), 'max_distribucion': (None, 0)}
- **Decisión: se mantiene el actual**
- Peores trades del último año: SPY -5.8% (2026-11-19), SPY -5.1% (2026-03-20), RELY -15.2% (2026-11-05), PARR -7.0% (2026-09-21), LPG -7.0% (2026-09-23)

### fundamental
- Actual → Sharpe holdout -0.16, MaxDD -18.8%
- Candidato (mejor en entrenamiento, Sharpe 0.75) → Sharpe holdout -0.16, MaxDD -18.8%
- Cambios propuestos: ninguno
- **Decisión: se mantiene el actual**
- Peores trades del último año: WDC -32.7% (2026-11-27), PLTR -16.9% (2026-07-30), FTNT -20.7% (2026-11-27), MPC -18.1% (2026-11-27), NEM -14.9% (2026-06-30)

### claude
- Actual → Sharpe holdout 0.54, MaxDD -23.0%
- Candidato (mejor en entrenamiento, Sharpe 0.96) → Sharpe holdout 0.54, MaxDD -23.0%
- Cambios propuestos: ninguno
- **Decisión: se mantiene el actual**
- Peores trades del último año: FTNT -24.7% (2026-11-11), GOOGL -18.1% (2026-11-11), GEV -16.6% (2026-09-14), MPC -15.5% (2026-11-11), PANW -15.5% (2026-11-11)

## 2026-12-16 — re-optimización diaria
Entrenamiento: 2015-11-16 → 2025-12-15 · Holdout: 2025-12-15 → 2026-12-15

### minervini
- Actual → Sharpe holdout 0.64, MaxDD -13.7%
- Candidato (mejor en entrenamiento, Sharpe 0.82) → Sharpe holdout -0.03, MaxDD -10.7%
- Cambios propuestos: {'estrechez': (0.08, 0.1), 'fund_min': (2, 3), 'vol_ruptura': (1.2, 1.5), 'stop_loss': (0.07, 0.06), 'dias_sin_avance': (15, 30), 'max_posiciones': (4, 6), 'venta_parcial': (0.2, 0.0), 'max_bases': (None, 3), 'piloto': (None, 0.0), 'max_distribucion': (None, 0)}
- **Decisión: se mantiene el actual**
- Peores trades del último año: SPY -5.8% (2026-11-19), SPY -5.1% (2026-03-20), RELY -15.2% (2026-11-05), PARR -7.0% (2026-09-21), LPG -7.0% (2026-09-23)

### fundamental
- Actual → Sharpe holdout -0.27, MaxDD -18.9%
- Candidato (mejor en entrenamiento, Sharpe 0.76) → Sharpe holdout -0.27, MaxDD -18.9%
- Cambios propuestos: ninguno
- **Decisión: se mantiene el actual**
- Peores trades del último año: WDC -32.7% (2026-11-27), PLTR -16.9% (2026-07-30), FTNT -20.7% (2026-11-27), MPC -18.1% (2026-11-27), NEM -14.9% (2026-06-30)

### claude
- Actual → Sharpe holdout 0.51, MaxDD -23.0%
- Candidato (mejor en entrenamiento, Sharpe 0.96) → Sharpe holdout 0.51, MaxDD -23.0%
- Cambios propuestos: ninguno
- **Decisión: se mantiene el actual**
- Peores trades del último año: FTNT -24.7% (2026-11-11), GOOGL -18.1% (2026-11-11), GEV -16.6% (2026-09-14), MPC -15.5% (2026-11-11), PANW -15.5% (2026-11-11)

## 2026-12-16 — re-optimización diaria
Entrenamiento: 2015-11-16 → 2025-12-16 · Holdout: 2025-12-16 → 2026-12-16

### minervini
- Actual → Sharpe holdout 0.69, MaxDD -13.7%
- Candidato (mejor en entrenamiento, Sharpe 0.82) → Sharpe holdout -0.01, MaxDD -10.7%
- Cambios propuestos: {'estrechez': (0.08, 0.1), 'fund_min': (2, 3), 'vol_ruptura': (1.2, 1.5), 'stop_loss': (0.07, 0.06), 'dias_sin_avance': (15, 30), 'max_posiciones': (4, 6), 'venta_parcial': (0.2, 0.0), 'max_bases': (None, 3), 'piloto': (None, 0.0), 'max_distribucion': (None, 0)}
- **Decisión: se mantiene el actual**
- Peores trades del último año: SPY -5.8% (2026-11-19), SPY -5.1% (2026-03-20), RELY -15.2% (2026-11-05), PARR -7.0% (2026-09-21), LPG -7.0% (2026-09-23)

### fundamental
- Actual → Sharpe holdout -0.03, MaxDD -18.9%
- Candidato (mejor en entrenamiento, Sharpe 0.75) → Sharpe holdout -0.03, MaxDD -18.9%
- Cambios propuestos: ninguno
- **Decisión: se mantiene el actual**
- Peores trades del último año: WDC -32.7% (2026-11-27), PLTR -16.9% (2026-07-30), FTNT -20.7% (2026-11-27), MPC -18.1% (2026-11-27), NEM -14.9% (2026-06-30)

### claude
- Actual → Sharpe holdout 0.53, MaxDD -23.0%
- Candidato (mejor en entrenamiento, Sharpe 0.96) → Sharpe holdout 0.53, MaxDD -23.0%
- Cambios propuestos: ninguno
- **Decisión: se mantiene el actual**
- Peores trades del último año: FTNT -24.7% (2026-11-11), GOOGL -18.1% (2026-11-11), GEV -16.6% (2026-09-14), MPC -15.5% (2026-11-11), PANW -15.5% (2026-11-11)

## 2026-12-27 — re-optimización diaria
Entrenamiento: 2015-11-30 → 2025-12-24 · Holdout: 2025-12-24 → 2026-12-24

### minervini
- Actual → Sharpe holdout 0.63, MaxDD -13.7%
- Candidato (mejor en entrenamiento, Sharpe 0.83) → Sharpe holdout -0.09, MaxDD -10.8%
- Cambios propuestos: {'estrechez': (0.08, 0.1), 'fund_min': (2, 3), 'vol_ruptura': (1.2, 1.5), 'stop_loss': (0.07, 0.06), 'dias_sin_avance': (15, 30), 'max_posiciones': (4, 6), 'venta_parcial': (0.2, 0.0), 'max_bases': (None, 3), 'piloto': (None, 0.0), 'max_distribucion': (None, 0)}
- **Decisión: se mantiene el actual**
- Peores trades del último año: SPY -5.8% (2026-11-19), SPY -5.1% (2026-03-20), RELY -15.2% (2026-11-05), PARR -7.0% (2026-09-21), LPG -7.0% (2026-09-23)

### fundamental
- Actual → Sharpe holdout 0.31, MaxDD -19.7%
- Candidato (mejor en entrenamiento, Sharpe 0.74) → Sharpe holdout 0.01, MaxDD -27.5%
- Cambios propuestos: {'top_n': (25, 10)}
- **Decisión: se mantiene el actual**
- Peores trades del último año: STX -37.7% (2026-11-10), FTNT -35.9% (2026-11-10), BABA -24.0% (2026-12-10), WDC -22.8% (2026-11-10), MPC -15.1% (2026-11-10)

### claude
- Actual → Sharpe holdout 0.08, MaxDD -22.1%
- Candidato (mejor en entrenamiento, Sharpe 0.86) → Sharpe holdout 0.05, MaxDD -36.5%
- Cambios propuestos: {'lookback_mom': (126, 252), 'filtro_regimen': (True, False)}
- **Decisión: se mantiene el actual**
- Peores trades del último año: STX -39.5% (2026-11-24), MU -39.1% (2026-11-24), MPC -24.3% (2026-11-24), FTNT -23.6% (2026-11-24), GOOG -19.3% (2026-11-24)

## 2026-12-27 — re-optimización diaria (walk-forward vs. SPY)
Entrenamiento: 2016-11-29 → 2024-12-20 (año por año) · Holdout: 2024-12-20 → 2026-12-24 · búsqueda Optuna 14 min por estrategia, 4 procesos

### minervini
- Combinaciones probadas: 84
- Actual → Sharpe holdout 1.00, MaxDD -13.7%, IR vs SPY holdout 0.16, exceso vs SPY +3.6%/año, puntaje entrenamiento -0.24
- Candidato (mejor en entrenamiento, puntaje 0.17) → Sharpe holdout 0.88, MaxDD -10.3%, IR vs SPY holdout -0.12, exceso vs SPY -1.2%/año, le gana al actual en 62% de los años
- Cambios propuestos: {'stop_loss': (0.07, 0.1), 'max_posiciones': (4, 7), 'objetivo': (0.0, 0.2), 'rs_min': (90, 95), 'estrechez': (0.08, 0.1), 'fund_min': (2, 1), 'vol_ruptura': (1.2, 1.3), 'max_bases': (None, 4), 'piloto': (None, 0.0), 'max_distribucion': (None, 0), 'venta_parcial': (0.2, 0.15), 'progresivo': (True, False), 'salida_ma': (50, 20)}
- **Decisión: se mantiene el actual**
- Peores trades del último año: SPY -5.8% (2026-11-19), SPY -3.8% (2025-03-10), RELY -15.2% (2026-11-05), PARR -7.0% (2026-09-21), LPG -7.0% (2026-09-23)

### fundamental
- Combinaciones probadas: 420
- Actual → Sharpe holdout 0.86, MaxDD -20.3%, IR vs SPY holdout -0.04, exceso vs SPY -0.0%/año, puntaje entrenamiento -0.35
- Candidato (mejor en entrenamiento, puntaje 0.57) → Sharpe holdout 0.79, MaxDD -23.7%, IR vs SPY holdout 0.31, exceso vs SPY +2.4%/año, le gana al actual en 75% de los años
- Cambios propuestos: {'top_n': (25, 21), 'peso_value': (0.3, 0.1), 'rebalanceo_dias': (21, 42)}
- **Decisión: ADOPTADO**
- Peores trades del último año: STX -37.7% (2026-11-10), FTNT -35.9% (2026-11-10), BABA -24.0% (2026-12-10), WDC -22.9% (2026-11-10), ABT -15.0% (2026-03-12)

### claude
- Combinaciones probadas: 156
- Actual → Sharpe holdout 0.40, MaxDD -22.3%, IR vs SPY holdout -0.32, exceso vs SPY -6.6%/año, puntaje entrenamiento 0.19
- Candidato (mejor en entrenamiento, puntaje 0.55) → Sharpe holdout 0.71, MaxDD -29.1%, IR vs SPY holdout 0.20, exceso vs SPY +2.3%/año, le gana al actual en 38% de los años
- Cambios propuestos: {'top_n': (10, 23), 'peso_mom': (0.3, 0.8), 'peso_lowvol': (0.25, 0.4), 'peso_calidad': (0.25, 0.55), 'lookback_mom': (126, 189), 'skip_mom': (21, 0), 'lookback_vol': (63, 126), 'filtro_regimen': (True, False), 'rebalanceo_dias': (21, 10)}
- **Decisión: se mantiene el actual**
- Peores trades del último año: STX -39.5% (2026-11-24), MU -39.1% (2026-11-24), ORCL -24.4% (2025-12-23), MPC -24.3% (2026-11-24), ANET -28.2% (2025-02-24)

## 2026-12-27 — re-optimización diaria (walk-forward vs. SPY)
Entrenamiento: 2016-11-29 → 2024-12-20 (año por año) · Holdout: 2024-12-20 → 2026-12-24 · búsqueda Optuna 14 min por estrategia, 4 procesos

### minervini
- Combinaciones probadas: 112 · margen exigido por número de pruebas: 0.50 (base 0.10 + 0.40)
- Actual → Sharpe holdout 1.01, MaxDD -13.7%, IR vs SPY holdout 0.17, exceso vs SPY +3.7%/año, puntaje entrenamiento -0.23
- Candidato (mejor en entrenamiento, puntaje 0.37) → Sharpe holdout 0.73, MaxDD -10.9%, IR vs SPY holdout -0.29, exceso vs SPY -4.0%/año, le gana al actual en 62% de los años
- Cambios propuestos: {'stop_loss': (0.07, 0.1), 'max_posiciones': (4, 5), 'objetivo': (0.0, 0.2), 'rs_min': (90, 95), 'estrechez': (0.08, 0.1), 'fund_min': (2, 1), 'vol_ruptura': (1.2, 1.4), 'max_bases': (None, 2), 'piloto': (None, 0.0), 'max_distribucion': (None, 0), 'venta_parcial': (0.2, 0.15), 'progresivo': (True, False), 'salida_ma': (50, 20)}
- **Decisión: se mantiene el actual**
- Peores trades del último año: SPY -5.8% (2026-11-19), SPY -3.8% (2025-03-10), RELY -15.2% (2026-11-05), PARR -7.0% (2026-09-21), LPG -7.0% (2026-09-23)

### fundamental
- Combinaciones probadas: 676 · margen exigido por número de pruebas: 0.42 (base 0.10 + 0.32)
- Actual → Sharpe holdout 0.79, MaxDD -23.7%, IR vs SPY holdout 0.31, exceso vs SPY +2.4%/año, puntaje entrenamiento 0.58
- Candidato (mejor en entrenamiento, puntaje 0.77) → Sharpe holdout 0.65, MaxDD -22.8%, IR vs SPY holdout -0.20, exceso vs SPY -2.2%/año, le gana al actual en 50% de los años
- Cambios propuestos: {'top_n': (21, 20), 'max_sector': (1.0, 0.25), 'banda': (0.0, 0.04)}
- **Decisión: se mantiene el actual**
- Peores trades del último año: MPC -21.7% (2026-12-10), WDC -19.7% (2026-12-10), ABT -18.7% (2026-04-13), UBER -17.1% (2026-06-11), ORCL -20.2% (2026-10-12)

### claude
- Combinaciones probadas: 416 · margen exigido por número de pruebas: 0.43 (base 0.10 + 0.33)
- Actual → Sharpe holdout 0.41, MaxDD -22.3%, IR vs SPY holdout -0.31, exceso vs SPY -6.5%/año, puntaje entrenamiento 0.20
- Candidato (mejor en entrenamiento, puntaje 1.38) → Sharpe holdout 0.15, MaxDD -37.9%, IR vs SPY holdout -0.42, exceso vs SPY -13.3%/año, le gana al actual en 88% de los años
- Cambios propuestos: {'top_n': (10, 9), 'peso_mom': (0.3, 0.8), 'peso_calidad': (0.25, 0.4), 'lookback_mom': (126, 252), 'lookback_vol': (63, 21), 'filtro_regimen': (True, False), 'rebalanceo_dias': (21, 42), 'max_sector': (1.0, 0.25), 'pesos_vol': (0.0, 0.5)}
- **Decisión: se mantiene el actual**
- Peores trades del último año: STX -39.5% (2026-11-24), MU -39.1% (2026-11-24), ORCL -24.4% (2025-12-23), MPC -24.3% (2026-11-24), ANET -28.2% (2025-02-24)

## 2026-12-28 — re-optimización diaria (walk-forward vs. SPY)
Entrenamiento: 2016-11-29 → 2024-12-23 (año por año) · Holdout: 2024-12-23 → 2026-12-28 · búsqueda Optuna 14 min por estrategia, 4 procesos

### minervini
- Combinaciones probadas: 84 · margen exigido por número de pruebas: 0.59 (base 0.10 + 0.49)
- Actual → Sharpe holdout 1.01, MaxDD -13.7%, IR vs SPY holdout 0.19, exceso vs SPY +4.1%/año, puntaje entrenamiento -0.23
- Candidato (mejor en entrenamiento, puntaje 0.51) → Sharpe holdout 0.65, MaxDD -10.6%, IR vs SPY holdout -0.34, exceso vs SPY -4.6%/año, le gana al actual en 62% de los años
- Cambios propuestos: {'stop_loss': (0.07, 0.1), 'max_posiciones': (4, 5), 'objetivo': (0.0, 0.2), 'rs_min': (90, 95), 'estrechez': (0.08, 0.12), 'vol_ruptura': (1.2, 1.4), 'max_bases': (None, 2), 'piloto': (None, 0.0), 'max_distribucion': (None, 0), 'venta_parcial': (0.2, 0.15), 'progresivo': (True, False), 'salida_ma': (50, 20)}
- **Decisión: se mantiene el actual**
- Peores trades del último año: SPY -5.8% (2026-11-19), SPY -3.8% (2025-03-10), RELY -15.2% (2026-11-05), PARR -7.0% (2026-09-21), LPG -7.0% (2026-09-23)

### fundamental
- Combinaciones probadas: 376 · margen exigido por número de pruebas: 0.49 (base 0.10 + 0.39)
- Actual → Sharpe holdout 0.77, MaxDD -23.7%, IR vs SPY holdout 0.31, exceso vs SPY +2.4%/año, puntaje entrenamiento 0.51
- Candidato (mejor en entrenamiento, puntaje 1.01) → Sharpe holdout 0.78, MaxDD -21.8%, IR vs SPY holdout 0.16, exceso vs SPY +1.8%/año, le gana al actual en 88% de los años
- Cambios propuestos: {'top_n': (21, 8), 'peso_value': (0.1, 0.2), 'rebalanceo_dias': (42, 21), 'pesos_vol': (0.0, 1.0), 'banda': (0.0, 0.02), 'universo': (100, 200)}
- **Decisión: se mantiene el actual**
- Peores trades del último año: MPC -21.7% (2026-12-10), WDC -19.7% (2026-12-10), ABT -18.7% (2026-04-13), UBER -17.1% (2026-06-11), ORCL -20.2% (2026-10-12)

### claude
- Combinaciones probadas: 368 · margen exigido por número de pruebas: 0.44 (base 0.10 + 0.34)
- Actual → Sharpe holdout 0.40, MaxDD -22.3%, IR vs SPY holdout -0.29, exceso vs SPY -6.1%/año, puntaje entrenamiento 0.20
- Candidato (mejor en entrenamiento, puntaje 1.43) → Sharpe holdout 0.23, MaxDD -35.3%, IR vs SPY holdout -0.31, exceso vs SPY -10.2%/año, le gana al actual en 88% de los años
- Cambios propuestos: {'top_n': (10, 9), 'peso_mom': (0.3, 0.8), 'lookback_mom': (126, 252), 'filtro_regimen': (True, False), 'rebalanceo_dias': (21, 42), 'max_sector': (1.0, 0.25), 'pesos_vol': (0.0, 1.0)}
- **Decisión: se mantiene el actual**
- Peores trades del último año: STX -39.5% (2026-11-24), MU -39.1% (2026-11-24), ORCL -24.4% (2025-12-23), MPC -24.3% (2026-11-24), ANET -28.2% (2025-02-24)

## 2026-12-29 — re-optimización diaria (walk-forward vs. SPY)
Entrenamiento: 2016-11-29 → 2024-12-24 (año por año) · Holdout: 2024-12-24 → 2026-12-29 · búsqueda Optuna 14 min por estrategia, 4 procesos

### minervini
- Combinaciones probadas: 128 · margen exigido por número de pruebas: 0.58 (base 0.10 + 0.48)
- Actual → Sharpe holdout 0.98, MaxDD -13.7%, IR vs SPY holdout 0.20, exceso vs SPY +4.4%/año, puntaje entrenamiento -0.31
- Candidato (mejor en entrenamiento, puntaje 0.41) → Sharpe holdout 0.76, MaxDD -11.5%, IR vs SPY holdout -0.08, exceso vs SPY -1.0%/año, le gana al actual en 75% de los años
- Cambios propuestos: {'stop_loss': (0.07, 0.1), 'max_posiciones': (4, 3), 'objetivo': (0.0, 0.25), 'rs_min': (90, 95), 'estrechez': (0.08, 0.09), 'vol_ruptura': (1.2, 1.4), 'dias_sin_avance': (15, 45), 'max_bases': (None, 2), 'piloto': (None, 0.0), 'max_distribucion': (None, 0), 'venta_parcial': (0.2, 0.15), 'progresivo': (True, False), 'salida_ma': (50, 20)}
- **Decisión: se mantiene el actual**
- Peores trades del último año: SPY -5.8% (2026-11-19), SPY -3.8% (2025-03-10), RELY -15.2% (2026-11-05), PARR -7.0% (2026-09-21), LPG -7.0% (2026-09-23)

### fundamental
- Combinaciones probadas: 572 · margen exigido por número de pruebas: 0.58 (base 0.10 + 0.48)
- Actual → Sharpe holdout 0.74, MaxDD -23.7%, IR vs SPY holdout 0.31, exceso vs SPY +2.4%/año, puntaje entrenamiento 0.48
- Candidato (mejor en entrenamiento, puntaje 1.01) → Sharpe holdout 0.74, MaxDD -21.8%, IR vs SPY holdout 0.15, exceso vs SPY +1.7%/año, le gana al actual en 88% de los años
- Cambios propuestos: {'top_n': (21, 8), 'peso_value': (0.1, 0.2), 'rebalanceo_dias': (42, 21), 'pesos_vol': (0.0, 1.0), 'banda': (0.0, 0.02), 'universo': (100, 200)}
- **Decisión: se mantiene el actual**
- Peores trades del último año: MPC -21.7% (2026-12-10), WDC -19.7% (2026-12-10), ABT -18.7% (2026-04-13), UBER -17.1% (2026-06-11), ORCL -20.2% (2026-10-12)

### claude
- Combinaciones probadas: 552 · margen exigido por número de pruebas: 0.47 (base 0.10 + 0.37)
- Actual → Sharpe holdout 0.38, MaxDD -22.3%, IR vs SPY holdout -0.28, exceso vs SPY -5.8%/año, puntaje entrenamiento 0.17
- Candidato (mejor en entrenamiento, puntaje 1.66) → Sharpe holdout 0.11, MaxDD -30.9%, IR vs SPY holdout -0.51, exceso vs SPY -12.4%/año, le gana al actual en 88% de los años
- Cambios propuestos: {'top_n': (10, 8), 'peso_mom': (0.3, 0.6), 'peso_calidad': (0.25, 0.2), 'lookback_mom': (126, 252), 'filtro_regimen': (True, False), 'rebalanceo_dias': (21, 42), 'max_sector': (1.0, 0.25), 'pesos_vol': (0.0, 1.0)}
- **Decisión: se mantiene el actual**
- Peores trades del último año: STX -39.5% (2026-11-24), MU -39.1% (2026-11-24), ORCL -24.4% (2025-12-23), MPC -24.3% (2026-11-24), ANET -28.2% (2025-02-24)

## 2026-12-30 — re-optimización diaria (walk-forward vs. SPY)
Entrenamiento: 2016-11-29 → 2024-12-26 (año por año) · Holdout: 2024-12-26 → 2026-12-30 · búsqueda Optuna 14 min por estrategia, 4 procesos

### minervini
- Combinaciones probadas: 80 · margen exigido por número de pruebas: 0.62 (base 0.10 + 0.52)
- Actual → Sharpe holdout 0.96, MaxDD -13.7%, IR vs SPY holdout 0.21, exceso vs SPY +4.5%/año, puntaje entrenamiento -0.25
- Candidato (mejor en entrenamiento, puntaje 0.49) → Sharpe holdout 0.89, MaxDD -11.5%, IR vs SPY holdout 0.04, exceso vs SPY +1.3%/año, le gana al actual en 75% de los años
- Cambios propuestos: {'stop_loss': (0.07, 0.1), 'max_posiciones': (4, 3), 'objetivo': (0.0, 0.25), 'rs_min': (90, 95), 'vol_ruptura': (1.2, 1.4), 'dias_sin_avance': (15, 45), 'max_bases': (None, 2), 'piloto': (None, 0.0), 'max_distribucion': (None, 0), 'venta_parcial': (0.2, 0.15), 'progresivo': (True, False), 'salida_ma': (50, 20)}
- **Decisión: se mantiene el actual**
- Peores trades del último año: SPY -5.8% (2026-11-19), SPY -3.8% (2025-03-10), RELY -15.2% (2026-11-05), PARR -7.0% (2026-09-21), LPG -7.0% (2026-09-23)

### fundamental
- Combinaciones probadas: 340 · margen exigido por número de pruebas: 0.51 (base 0.10 + 0.41)
- Actual → Sharpe holdout 0.72, MaxDD -23.7%, IR vs SPY holdout 0.32, exceso vs SPY +2.5%/año, puntaje entrenamiento 0.59
- Candidato (mejor en entrenamiento, puntaje 1.01) → Sharpe holdout 0.72, MaxDD -21.8%, IR vs SPY holdout 0.16, exceso vs SPY +1.8%/año, le gana al actual en 88% de los años
- Cambios propuestos: {'top_n': (21, 8), 'peso_value': (0.1, 0.2), 'rebalanceo_dias': (42, 21), 'pesos_vol': (0.0, 1.0), 'banda': (0.0, 0.02), 'universo': (100, 200)}
- **Decisión: se mantiene el actual**
- Peores trades del último año: MPC -21.7% (2026-12-10), WDC -19.7% (2026-12-10), ABT -18.7% (2026-04-13), UBER -17.1% (2026-06-11), ORCL -20.2% (2026-10-12)

### claude
- Combinaciones probadas: 364 · margen exigido por número de pruebas: 0.48 (base 0.10 + 0.38)
- Actual → Sharpe holdout 0.38, MaxDD -22.3%, IR vs SPY holdout -0.25, exceso vs SPY -5.4%/año, puntaje entrenamiento 0.20
- Candidato (mejor en entrenamiento, puntaje 1.70) → Sharpe holdout 0.11, MaxDD -30.9%, IR vs SPY holdout -0.50, exceso vs SPY -12.1%/año, le gana al actual en 88% de los años
- Cambios propuestos: {'top_n': (10, 8), 'peso_mom': (0.3, 0.6), 'peso_calidad': (0.25, 0.2), 'lookback_mom': (126, 252), 'filtro_regimen': (True, False), 'rebalanceo_dias': (21, 42), 'max_sector': (1.0, 0.25), 'pesos_vol': (0.0, 1.0)}
- **Decisión: se mantiene el actual**
- Peores trades del último año: STX -39.5% (2026-11-24), MU -39.1% (2026-11-24), ORCL -24.4% (2025-12-23), MPC -24.3% (2026-11-24), ANET -28.2% (2025-02-24)

## 2026-12-31 — re-optimización diaria (walk-forward vs. SPY)
Entrenamiento: 2016-11-29 → 2024-12-27 (año por año) · Holdout: 2024-12-27 → 2026-12-31 · búsqueda Optuna 14 min por estrategia, 4 procesos

### minervini
- Combinaciones probadas: 84 · margen exigido por número de pruebas: 0.56 (base 0.10 + 0.46)
- Actual → Sharpe holdout 0.98, MaxDD -13.7%, IR vs SPY holdout 0.22, exceso vs SPY +4.8%/año, puntaje entrenamiento -0.28
- Candidato (mejor en entrenamiento, puntaje 0.46) → Sharpe holdout 0.76, MaxDD -11.5%, IR vs SPY holdout -0.05, exceso vs SPY -0.5%/año, le gana al actual en 88% de los años
- Cambios propuestos: {'stop_loss': (0.07, 0.1), 'max_posiciones': (4, 3), 'objetivo': (0.0, 0.25), 'rs_min': (90, 95), 'estrechez': (0.08, 0.09), 'vol_ruptura': (1.2, 1.4), 'dias_sin_avance': (15, 45), 'max_bases': (None, 2), 'piloto': (None, 0.0), 'max_distribucion': (None, 0), 'venta_parcial': (0.2, 0.15), 'progresivo': (True, False), 'salida_ma': (50, 20)}
- **Decisión: se mantiene el actual**
- Peores trades del último año: SPY -5.8% (2026-11-19), SPY -3.8% (2025-03-10), RELY -15.2% (2026-11-05), PARR -7.0% (2026-09-21), LPG -7.0% (2026-09-23)

### fundamental
- Combinaciones probadas: 404 · margen exigido por número de pruebas: 0.50 (base 0.10 + 0.40)
- Actual → Sharpe holdout 0.71, MaxDD -23.7%, IR vs SPY holdout 0.30, exceso vs SPY +2.2%/año, puntaje entrenamiento 0.58
- Candidato (mejor en entrenamiento, puntaje 1.03) → Sharpe holdout 0.72, MaxDD -21.8%, IR vs SPY holdout 0.15, exceso vs SPY +1.6%/año, le gana al actual en 88% de los años
- Cambios propuestos: {'top_n': (21, 8), 'peso_value': (0.1, 0.2), 'rebalanceo_dias': (42, 21), 'pesos_vol': (0.0, 1.0), 'banda': (0.0, 0.02), 'universo': (100, 200)}
- **Decisión: se mantiene el actual**
- Peores trades del último año: MPC -21.7% (2026-12-10), WDC -19.7% (2026-12-10), ABT -18.7% (2026-04-13), UBER -17.1% (2026-06-11), ORCL -20.2% (2026-10-12)

### claude
- Combinaciones probadas: 344 · margen exigido por número de pruebas: 0.47 (base 0.10 + 0.37)
- Actual → Sharpe holdout 0.39, MaxDD -22.3%, IR vs SPY holdout -0.25, exceso vs SPY -5.3%/año, puntaje entrenamiento 0.18
- Candidato (mejor en entrenamiento, puntaje 1.68) → Sharpe holdout 0.12, MaxDD -30.9%, IR vs SPY holdout -0.48, exceso vs SPY -11.7%/año, le gana al actual en 88% de los años
- Cambios propuestos: {'top_n': (10, 8), 'peso_mom': (0.3, 0.6), 'peso_calidad': (0.25, 0.2), 'lookback_mom': (126, 252), 'filtro_regimen': (True, False), 'rebalanceo_dias': (21, 42), 'max_sector': (1.0, 0.25), 'pesos_vol': (0.0, 1.0)}
- **Decisión: se mantiene el actual**
- Peores trades del último año: STX -39.5% (2026-11-24), MU -39.1% (2026-11-24), ORCL -24.4% (2025-12-23), MPC -24.3% (2026-11-24), ANET -28.2% (2025-02-24)
