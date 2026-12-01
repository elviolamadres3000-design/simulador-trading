# Simulador de trading — S&P 100

Compara 4 estrategias con US$10,000 simulados cada una:

| Estrategia | Lógica | Rebalanceo |
|---|---|---|
| Swing técnico | RSI-2 en sobreventa dentro de tendencia alcista (precio > SMA200); sale por RSI alto, stop-loss o tiempo | Diario |
| Fundamentales | Top 15 por score value (P/E, FCF yield, P/B) + quality (ROE, margen, deuda) | Mensual |
| Claude multifactor | Momentum 12-1 + baja volatilidad + calidad; baja a 30% de exposición si SPY < SMA200 | Mensual |
| Buy & hold SPY | Benchmark | — |

## Cómo corre (solo, sin intervención)
- **L–V 17:30 Lima** → `diario.yml`: baja precios y fundamentales, ejecuta el paper trading y actualiza [`reports/README.md`](reports/README.md) con las señales del día.
- **Sábados 09:00 Lima** → `semanal.yml`: re-optimiza parámetros (solo adopta cambios que mejoran en 12 meses no vistos) y rehace el backtest. Bitácora en [`reports/aprendizaje.md`](reports/aprendizaje.md).

## Archivos clave
- `reports/README.md` — señales y ranking del paper trading
- `reports/backtest.md` — backtest histórico (6 años)
- `reports/aprendizaje.md` — qué se ajustó y por qué
- `state/operaciones.csv` — todas las operaciones simuladas
- `params.json` — parámetros vigentes

## Local
```bash
pip install -r requirements.txt
python run.py backtest      # o: diario / optimizar   (--sintetico para probar sin internet)
```

> Simulación educativa. No es asesoría de inversión; las órdenes reales las decide y ejecuta el usuario.
