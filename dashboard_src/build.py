"""Genera index.html del dashboard (secciones por estrategia generadas en bucle)."""
from pathlib import Path

AQUI = Path(__file__).parent
EST = [("minervini", "Minervini SEPA"), ("fundamental", "Fundamentales (value + quality)"),
       ("claude", "Claude multifactor"), ("hqdb", "High Quality Dip Buying"),
       ("benchmark", "Buy & hold SPY")]


def cell(src, field, where, fmt, signo=False, tag="b", extra=""):
    w = where.replace("&", "&amp;")
    s = ' data-signo="1"' if signo else ""
    return (f'<{tag} class="dash-skeleton {extra}" data-draw="cell" data-source="{src}" data-field="{field}" '
            f'data-where="{w}" data-fmt="{fmt}"{s}>—</{tag}>')


def kpi(label, src, field, where, fmt, signo=False, sub=""):
    return (f'<div class="tt-kpi"><div class="tt-kpi-l">{label}</div>'
            f'<div class="tt-kpi-v">{cell(src, field, where, fmt, signo)}</div>{sub}</div>')


def modo_toggle():
    return ('<div class="tt-seg" role="group" aria-label="Periodo">'
            '<button type="button" class="tt-modo on" data-modo="paper">En vivo (paper)</button>'
            '<button type="button" class="tt-modo" data-modo="backtest">Backtest 10 años</button></div>')


def seccion_estrategia(e, nombre):
    w = f"modo={{modo}}&estrategia={e}"
    alpaca = ""
    if e == "claude":
        alpaca = f'''
  <div class="tt-card" id="alpaca">
    <h3>Alpaca paper vs simulado</h3>
    <p class="tt-muted">La cartera de esta estrategia se replica en tu cuenta de Alpaca Paper (escalada a su equity). La diferencia mide lo que cuesta ejecutar de verdad: apertura vs. cierre, spread y redondeos.</p>
    <div class="tt-kpis">
      {kpi("Equity Alpaca", "alpaca_ultimo", "equity_alpaca", "", "usd").replace('data-where=""', 'data-row="0"')}
      {kpi("Simulado escalado", "alpaca_ultimo", "equity_sim_escalado", "", "usd").replace('data-where=""', 'data-row="0"')}
      {kpi("Diferencia", "alpaca_ultimo", "diferencia", "", "usd", True).replace('data-where=""', 'data-row="0"')}
    </div>
    <div class="tt-chart" data-draw="alpaca-chart" data-source="alpaca_equity" role="img" aria-label="Equity de Alpaca frente al simulado"></div>
    <div class="tt-grid2">
      <div><h4>Posiciones en Alpaca</h4>
        <div class="tt-tw"><table class="tt-t" data-source="alpaca_posiciones" data-row-key="ticker">
          <thead><tr><th data-field="ticker">Ticker</th><th data-field="acciones" class="n">Acciones</th><th data-field="precio_prom" class="n">P. prom.</th><th data-field="precio" class="n">Precio</th><th data-field="valor" class="n">Valor</th><th data-field="pnl" class="n">P&amp;L</th><th data-field="pnl_pct" class="n">P&amp;L %</th></tr></thead>
          <tbody data-draw="alpaca-pos"></tbody></table></div></div>
      <div><h4>Últimas órdenes enviadas</h4>
        <div class="tt-tw"><table class="tt-t" data-source="alpaca_ordenes" data-row-key="ticker">
          <thead><tr><th data-field="lado">Lado</th><th data-field="ticker">Ticker</th><th data-field="monto" class="n">Monto US$</th><th data-field="estado">Estado</th></tr></thead>
          <tbody data-draw="alpaca-ord"></tbody></table></div></div>
    </div>
  </div>'''
    return f'''
<section id="{e}" class="tt-sec" data-est="{e}" hidden>
  <div class="tt-head2"><h2>{nombre}</h2>{modo_toggle()}</div>
  <p class="tt-desc">{cell("estrategias", "descripcion", f"estrategia={e}", "txt", tag="span")}</p>
  <div class="tt-kpis">
    {kpi("Valor", "metricas", "valor", w, "usd")}
    {kpi("P&amp;L total", "metricas", "pnl", w, "usd", True, '<div class="tt-kpi-s">' + cell("metricas", "pnl_pct", w, "pct", True, "span") + '</div>')}
    {kpi("P&amp;L del día", "metricas", "pnl_dia", w, "usd", True)}
    {kpi("Caja", "metricas", "caja", w, "usd")}
    {kpi("Exposición", "metricas", "exposicion", w, "pct0")}
    {kpi("SPY mismo periodo", "metricas", "ret_spy_mismo_periodo", w, "pct", True, '<div class="tt-kpi-s">desde ' + cell("metricas", "inicio", w, "fecha", tag="span") + '</div>')}
    {kpi("Sharpe", "metricas", "sharpe", w, "num")}
    {kpi("Máx. drawdown", "metricas", "max_drawdown", w, "pct", True)}
  </div>
  <div class="tt-grid2">
    <div class="tt-card"><h3 id="{e}-eq-t">Equity vs SPY</h3>
      <div class="tt-chart" data-draw="eq-one" data-est="{e}" data-source="equity_paper equity_backtest" role="img" aria-label="Curva de equity de {nombre} frente al SPY"></div></div>
    <div class="tt-card"><h3>Drawdown</h3>
      <div class="tt-chart tt-chart-s" data-draw="dd-one" data-est="{e}" data-source="equity_paper equity_backtest" role="img" aria-label="Drawdown de {nombre}"></div></div>
  </div>
  <div class="tt-card" id="{e}-posiciones">
    <h3 data-draw="pos-titulo" data-source="posiciones">Posiciones actuales</h3>
    <div class="tt-tw"><table class="tt-t" data-source="posiciones" data-row-key="estrategia,ticker">
      <thead><tr><th data-field="ticker">Ticker</th><th data-field="sector">Sector</th><th data-field="acciones" class="n">Acciones</th><th data-field="precio_prom" class="n">P. prom.</th><th data-field="precio" class="n">Precio</th><th data-field="valor" class="n">Valor</th><th data-field="peso" class="n">Peso</th><th data-field="pnl" class="n">P&amp;L</th><th data-field="pnl_pct" class="n">P&amp;L %</th><th data-field="dias" class="n">Días</th></tr></thead>
      <tbody data-draw="pos" data-est="{e}"></tbody></table></div>
  </div>
  <div class="tt-grid2">
    <div class="tt-card"><h3>Exposición por sector</h3>
      <p class="tt-muted">Top 5 posiciones = {cell("concentracion", "top5_peso", w, "pct0", tag="b")} de la cartera · {cell("concentracion", "n_posiciones", w, "int", tag="b")} posiciones</p>
      <div class="tt-bars" data-draw="sec-exp" data-est="{e}" data-source="posiciones" role="img" aria-label="Exposición por sector"></div></div>
    <div class="tt-card"><h3>Estadísticas de trades</h3>
      <div class="tt-tw"><table class="tt-t" data-source="trade_stats" data-row-key="modo,estrategia">
        <thead><tr><th data-field="modo">Periodo</th><th data-field="trades_cerrados" class="n">Cerrados</th><th data-field="win_rate" class="n">Win rate</th><th data-field="ganancia_prom" class="n">Gan. prom.</th><th data-field="perdida_prom" class="n">Pérd. prom.</th><th data-field="profit_factor" class="n">Profit factor</th><th data-field="mejor_trade" class="n">Mejor</th><th data-field="peor_trade" class="n">Peor</th><th data-field="holding_prom_dias" class="n">Holding (días)</th></tr></thead>
        <tbody data-draw="stats" data-est="{e}"></tbody></table></div>
      <h4>Próximos earnings en cartera</h4>
      <div class="tt-tw"><table class="tt-t" data-source="earnings" data-row-key="estrategia,ticker">
        <thead><tr><th data-field="ticker">Ticker</th><th data-field="fecha">Fecha</th></tr></thead>
        <tbody data-draw="earn" data-est="{e}"></tbody></table></div>
    </div>
  </div>
  <div class="tt-card" id="{e}-operaciones">
    <div class="tt-head2"><h3>Historial de transacciones</h3>
      <div class="tt-filtros">
        <label>Desde <input type="date" class="tt-in tt-f-desde" data-est="{e}"></label>
        <label>Ticker <input type="text" class="tt-in tt-f-ticker" data-est="{e}" placeholder="AAPL" size="6"></label>
        <label>Lado <select class="dash-select tt-f-lado" data-est="{e}"><option value="">Todos</option><option value="COMPRA">Compra</option><option value="VENTA">Venta</option></select></label>
        <button type="button" class="tt-btn tt-csv" data-est="{e}">Exportar CSV</button>
      </div></div>
    <div class="tt-tw tt-tw-alta"><table class="tt-t" data-source="operaciones" data-row-key="fecha,estrategia,ticker,lado">
      <thead><tr><th data-field="fecha">Fecha</th><th data-field="hora">Hora</th><th data-field="lado">Lado</th><th data-field="ticker">Ticker</th><th data-field="acciones" class="n">Acciones</th><th data-field="precio" class="n">Precio</th><th data-field="monto" class="n">Monto</th><th data-field="pnl_realizado" class="n">P&amp;L realizado</th></tr></thead>
      <tbody data-draw="ops" data-est="{e}"></tbody></table></div>
  </div>
  <div class="tt-card"><h3>Retorno mensual</h3>
    <div class="tt-tw" data-draw="mensual" data-est="{e}" data-source="mensual"></div></div>
  <div class="tt-grid2">
    <div class="tt-card"><h3>Parámetros vigentes</h3>
      <div class="tt-tw"><table class="tt-t" data-source="parametros" data-row-key="estrategia,parametro">
        <thead><tr><th data-field="parametro">Parámetro</th><th data-field="valor" class="n">Valor</th></tr></thead>
        <tbody data-draw="params" data-est="{e}"></tbody></table></div></div>
    <div class="tt-card"><h3>Historial de cambios</h3>
      <div class="tt-tw"><table class="tt-t" data-source="aprendizaje" data-row-key="fecha,estrategia">
        <thead><tr><th data-field="fecha">Fecha</th><th data-field="decision">Decisión</th><th data-field="cambios">Cambios propuestos</th></tr></thead>
        <tbody data-draw="hist" data-est="{e}"></tbody></table></div></div>
  </div>{alpaca}
</section>'''


def main():
    css = (AQUI / "estilo.css").read_text()
    js = (AQUI / "app.js").read_text()
    tabs = "".join(f'<button type="button" class="tt-tab" data-tab="{e}">{n.split(" (")[0]}</button>' for e, n in EST)
    secciones = "".join(seccion_estrategia(e, n) for e, n in EST)
    html = (AQUI / "plantilla.html").read_text()
    partes = [p.strip() for p in js.split("</script>\n<script>")]
    for i, p in enumerate(partes, 1):
        (AQUI / f"app{i}.js").write_text(p + "\n")
    (AQUI / "estilo.css.out").write_text(css)
    scripts = "\n".join(f'<script src="app{i}.js"></script>' for i in range(1, len(partes) + 1))
    html = (html.replace("<style>\n/*CSS*/\n</style>", '<link rel="stylesheet" href="estilo.css">')
            .replace("<script>\n//JS\n</script>", scripts).replace("<!--TABS-->", tabs)
            .replace("<!--ESTRATEGIAS-->", secciones))
    (AQUI / "index.html").write_text(html)
    for f in ["index.html", "estilo.css.out"] + [f"app{i}.js" for i in range(1, len(partes) + 1)]:
        print(f, len((AQUI / f).read_bytes()))


if __name__ == "__main__":
    main()
