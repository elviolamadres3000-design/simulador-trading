# Dashboard (artefacto "Terminal de trading — Simulador S&P 100")

- Artefacto: https://claude.ai/artifact/3A9JsNQDTK7PbnKW3icT7L (slug 1179175e-62de-4af5-9a4a-178d530a689f)
- Página: plantilla.html + estilo.css + app.js → `python build.py` genera index.html, app1-3.js (archivos del store `files/*`).
- Datos: `reports/dashboard/<id>.csv` (los genera `python run.py dashboard` en GitHub Actions).
  Cada CSV es el dataset `datasets/<id>` del dashboard. `assets.json` = URLs vigentes.
