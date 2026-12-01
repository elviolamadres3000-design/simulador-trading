(function () {
  const T = window.TT;
  const EST = ['minervini', 'fundamental', 'claude', 'hqdb', 'canasta', 'qqq', 'benchmark'];
  const VARA = ['canasta', 'qqq', 'benchmark'];
  // ================= RESUMEN
  dash.draw('ranking', (tb) => {
    const d = dash.data('metricas');
    tb.replaceChildren();
    if (d.status !== 'ok') return;
    const rows = d.data.filter((r) => r.modo === T.modo).sort((a, b) => (T.num(b.pnl_pct) || -9) - (T.num(a.pnl_pct) || -9));
    rows.forEach((r) => {
      const tr = document.createElement('tr'); tr.dataset.key = r.modo + ',' + r.estrategia;
      const n = T.td(tr, r.nombre); n.style.color = T.COLOR[r.estrategia];
      T.signo(T.td(tr, r.pnl_pct, 'pct'), r.pnl_pct); T.signo(T.td(tr, r.cagr, 'pct'), r.cagr);
      T.td(tr, r.sharpe, 'num'); T.td(tr, r.sortino, 'num'); T.signo(T.td(tr, r.max_drawdown, 'pct'), r.max_drawdown);
      T.td(tr, r.volatilidad, 'pct0'); T.signo(T.td(tr, r.alpha, 'pct'), r.alpha); T.td(tr, r.beta, 'num');
      T.td(tr, r.win_rate, 'pct0'); T.td(tr, r.n_operaciones, 'int');
      tr.addEventListener('click', () => T.irA(r.estrategia)); tb.appendChild(tr);
    });
  });

  const serie = (rows, e, campo) => rows.filter((r) => r.estrategia === e).map((r) => ({ d: T.parse(r.fecha), v: T.num(r[campo]) })).filter((p) => p.v != null);
  dash.draw('eq-all', (el) => {
    const d = dash.data(T.modo === 'paper' ? 'equity_paper' : 'equity_backtest');
    if (!T.ready(el, d)) return;
    T.lines(el, EST.map((e) => ({ name: T.NOMBRES[e], color: T.COLOR[e], dash: VARA.includes(e), w: e === 'hqdb' ? 2.2 : 1.5, points: serie(d.data, e, 'equity') })), T.usdK);
  });
  dash.draw('dd-all', (el) => {
    const d = dash.data(T.modo === 'paper' ? 'equity_paper' : 'equity_backtest');
    if (!T.ready(el, d)) return;
    T.lines(el, EST.map((e) => ({ name: T.NOMBRES[e], color: T.COLOR[e], dash: VARA.includes(e), points: serie(d.data, e, 'drawdown') })), T.pctAx, { h: 200, zero: true });
  });
  dash.draw('corr', (el) => {
    const d = dash.data('correlacion');
    if (!T.ready(el, d)) return;
    el.replaceChildren();
    const nombres = Array.from(new Set(d.data.map((r) => r.a)));
    const t = document.createElement('table'); t.className = 'tt-t tt-corr';
    const hr = document.createElement('tr'); hr.appendChild(document.createElement('th'));
    nombres.forEach((n) => { const th = document.createElement('th'); th.textContent = n.split(' (')[0]; hr.appendChild(th); });
    const th0 = document.createElement('thead'); th0.appendChild(hr); t.appendChild(th0);
    const tb = document.createElement('tbody');
    nombres.forEach((a) => {
      const tr = document.createElement('tr'); const c0 = document.createElement('td'); c0.textContent = a.split(' (')[0]; tr.appendChild(c0);
      nombres.forEach((b) => {
        const r = d.data.find((x) => x.a === a && x.b === b); const v = r ? T.num(r.correlacion) : null;
        const td = T.td(tr, v, 'num'); td.dataset.source = 'correlacion'; td.dataset.field = 'correlacion'; td.dataset.where = 'a=' + encodeURIComponent(a) + '&b=' + encodeURIComponent(b);
        if (v != null) td.style.background = `rgba(240,165,0,${Math.max(0, v) * 0.35})`;
      });
      tb.appendChild(tr);
    });
    t.appendChild(tb); el.appendChild(t);
  });

  const filasSenales = () => {
    const d = dash.data('senales');
    if (d.status !== 'ok') return [];
    const orden = { COMPRAR: 0, VENDER: 1, MANTENER: 2 };
    return d.data.filter((r) => !T.senEst || r.estrategia === T.senEst).sort((a, b) => EST.indexOf(a.estrategia) - EST.indexOf(b.estrategia) || orden[a.accion] - orden[b.accion] || a.ticker.localeCompare(b.ticker));
  };
  dash.draw('senales', (tb) => {
    tb.replaceChildren();
    const rows = filasSenales();
    if (!rows.length) { if (dash.data('senales').status === 'ok') T.vacio(tb, 6, 'Sin señales.'); return; }
    rows.forEach((r) => {
      const tr = document.createElement('tr'); tr.dataset.key = r.estrategia + ',' + r.ticker;
      T.td(tr, T.NOMBRES[r.estrategia]);
      const a = T.td(tr, r.accion); a.className = 'tt-tag-c'; const sp = document.createElement('span'); sp.className = 'tt-tag ' + (r.accion === 'COMPRAR' ? 'up' : r.accion === 'VENDER' ? 'down' : ''); sp.textContent = r.accion; a.replaceChildren(sp);
      T.td(tr, r.ticker, 'txt', 'tk'); T.td(tr, r.acciones, 'num'); T.td(tr, r.precio, 'px'); T.td(tr, r.monto, 'num');
      tb.appendChild(tr);
    });
  });
  document.querySelectorAll('#sen-est').forEach((s) => s.addEventListener('change', () => { T.senEst = s.value; dash.draw('senales'); }));
  document.querySelectorAll('#copiar-senales').forEach((b) => b.addEventListener('click', async () => {
    const txt = filasSenales().map((r) => [T.NOMBRES[r.estrategia], r.accion, r.ticker, T.fmt(r.acciones, 'num'), 'US$ ' + T.fmt(r.monto, 'num')].join('\t')).join('\n');
    try { await navigator.clipboard.writeText(txt); b.classList.add('hecho'); setTimeout(() => b.classList.remove('hecho'), 1500); } catch (e) { b.disabled = true; }
  }));

  // ================= POR ESTRATEGIA
  dash.draw('eq-one', (el) => {
    const e = el.dataset.est;
    if (T.modo === 'paper') {
      const d = dash.data('equity_paper'); if (!T.ready(el, d)) return;
      T.lines(el, [{ name: T.NOMBRES[e], color: T.COLOR[e] === '#e6edf3' ? '#f0a500' : T.COLOR[e], w: 2, points: serie(d.data, e, 'equity') },
        ...(e === 'benchmark' ? [] : [{ name: 'SPY', color: '#e6edf3', dash: true, points: serie(d.data, e, 'spy_equity') }])], T.usdK);
    } else {
      const d = dash.data('equity_backtest'); if (!T.ready(el, d)) return;
      T.lines(el, [{ name: T.NOMBRES[e], color: T.COLOR[e] === '#e6edf3' ? '#f0a500' : T.COLOR[e], w: 2, points: serie(d.data, e, 'equity') },
        ...(e === 'benchmark' ? [] : [{ name: 'SPY', color: '#e6edf3', dash: true, points: serie(d.data, 'benchmark', 'equity') }])], T.usdK);
    }
  });
  dash.draw('dd-one', (el) => {
    const e = el.dataset.est; const d = dash.data(T.modo === 'paper' ? 'equity_paper' : 'equity_backtest');
    if (!T.ready(el, d)) return;
    T.lines(el, [{ name: 'Drawdown', color: '#f85149', points: serie(d.data, e, 'drawdown') }], T.pctAx, { h: 200, zero: true });
  });

  dash.draw('pos', (tb) => {
    const e = tb.dataset.est; const d = dash.data('posiciones');
    tb.replaceChildren();
    if (d.status !== 'ok') return;
    const rows = d.data.filter((r) => r.estrategia === e && (r.modo || 'paper') === T.modo).sort((a, b) => T.num(b.valor) - T.num(a.valor));
    if (!rows.length) { T.vacio(tb, 10, T.modo === 'paper' ? 'Sin posiciones abiertas en vivo (100% en caja o aún no arranca).' : 'Sin posiciones al cierre del backtest (100% en caja).'); return; }
    rows.forEach((r) => {
      const tr = document.createElement('tr'); tr.dataset.key = e + ',' + r.ticker;
      T.td(tr, r.ticker, 'txt', 'tk'); T.td(tr, r.sector); T.td(tr, r.acciones, 'num'); T.td(tr, r.precio_prom, 'px'); T.td(tr, r.precio, 'px');
      T.td(tr, r.valor, 'num'); T.td(tr, r.peso, 'pct0'); T.signo(T.td(tr, r.pnl, 'num'), r.pnl); T.signo(T.td(tr, r.pnl_pct, 'pct'), r.pnl_pct); T.td(tr, r.dias, 'int');
      tr.addEventListener('click', () => T.graficar(r.ticker)); tb.appendChild(tr);
    });
  });

  dash.draw('pos-titulo', (el) => { el.textContent = T.modo === 'paper' ? 'Posiciones actuales (en vivo)' : 'Posiciones al cierre del backtest'; });

  dash.draw('sec-exp', (el) => {
    const e = el.dataset.est; const d = dash.data('posiciones');
    if (!T.ready(el, d)) return;
    el.replaceChildren();
    const rows = d.data.filter((r) => r.estrategia === e && (r.modo || 'paper') === T.modo);
    if (!rows.length) { el.textContent = 'Sin posiciones.'; return; }
    const g = Array.from(d3.rollup(rows, (v) => d3.sum(v, (r) => +r.peso), (r) => r.sector), ([s, p]) => ({ s, p })).sort((a, b) => b.p - a.p);
    const max = d3.max(g, (x) => x.p) || 1;
    g.forEach((x) => {
      const row = document.createElement('div'); row.className = 'tt-bar';
      const l = document.createElement('span'); l.textContent = x.s; row.appendChild(l);
      const t = document.createElement('div'); t.className = 'tt-bar-t'; const f = document.createElement('div'); f.className = 'tt-bar-f'; f.style.width = (x.p / max * 100) + '%'; t.appendChild(f); row.appendChild(t);
      const v = document.createElement('span'); v.textContent = T.fmt(x.p, 'pct0'); row.appendChild(v);
      el.appendChild(row);
    });
  });

  dash.draw('stats', (tb) => {
    const e = tb.dataset.est; const d = dash.data('trade_stats');
    tb.replaceChildren();
    if (d.status !== 'ok') return;
    d.data.filter((r) => r.estrategia === e).forEach((r) => {
      const tr = document.createElement('tr'); tr.dataset.key = r.modo + ',' + e;
      T.td(tr, r.modo === 'paper' ? 'En vivo' : 'Backtest 10a'); T.td(tr, r.trades_cerrados, 'int'); T.td(tr, r.win_rate, 'pct0');
      T.signo(T.td(tr, r.ganancia_prom, 'num'), r.ganancia_prom); T.signo(T.td(tr, r.perdida_prom, 'num'), r.perdida_prom); T.td(tr, r.profit_factor, 'num');
      T.signo(T.td(tr, r.mejor_trade, 'num'), r.mejor_trade); T.signo(T.td(tr, r.peor_trade, 'num'), r.peor_trade); T.td(tr, r.holding_prom_dias, 'num');
      tb.appendChild(tr);
    });
  });

  dash.draw('earn', (tb) => {
    const e = tb.dataset.est; const d = dash.data('earnings');
    tb.replaceChildren();
    if (d.status !== 'ok') return;
    const rows = d.data.filter((r) => r.estrategia === e);
    if (!rows.length) { T.vacio(tb, 2, 'Sin fechas próximas.'); return; }
    rows.forEach((r) => { const tr = document.createElement('tr'); tr.dataset.key = e + ',' + r.ticker; T.td(tr, r.ticker, 'txt', 'tk'); T.td(tr, r.fecha, 'fecha'); tb.appendChild(tr); });
  });

  const opsFiltradas = (e) => {
    const d = dash.data('operaciones'); if (d.status !== 'ok') return [];
    const f = T.ops[e] || {};
    return d.data.filter((r) => r.estrategia === e && (r.modo || 'paper') === T.modo && (!f.desde || r.fecha >= f.desde) && (!f.ticker || r.ticker.includes(f.ticker)) && (!f.lado || r.lado === f.lado));
  };
  dash.draw('ops', (tb) => {
    const e = tb.dataset.est;
    tb.replaceChildren();
    if (dash.data('operaciones').status !== 'ok') return;
    const rows = opsFiltradas(e);
    if (!rows.length) { T.vacio(tb, 8, 'Sin operaciones con estos filtros.'); return; }
    rows.forEach((r) => {
      const tr = document.createElement('tr'); tr.dataset.key = [r.fecha, e, r.ticker, r.lado].join(',');
      T.td(tr, r.fecha, 'fecha'); T.td(tr, r.hora || '16:00 cierre'); const l = T.td(tr, r.lado); l.className = r.lado === 'COMPRA' ? 'up' : 'down';
      T.td(tr, r.ticker, 'txt', 'tk'); T.td(tr, r.acciones, 'num'); T.td(tr, r.precio, 'px'); T.td(tr, r.monto, 'num'); T.signo(T.td(tr, r.pnl_realizado, 'num'), r.pnl_realizado);
      tb.appendChild(tr);
    });
  });
  const setF = (e, k, v) => { T.ops[e] = Object.assign(T.ops[e] || {}, { [k]: v }); dash.draw('ops'); };
  document.querySelectorAll('.tt-f-desde').forEach((i) => i.addEventListener('change', () => setF(i.dataset.est, 'desde', i.value)));
  document.querySelectorAll('.tt-f-ticker').forEach((i) => i.addEventListener('input', () => setF(i.dataset.est, 'ticker', i.value.trim().toUpperCase())));
  document.querySelectorAll('.tt-f-lado').forEach((i) => i.addEventListener('change', () => setF(i.dataset.est, 'lado', i.value)));
  document.querySelectorAll('.tt-csv').forEach((b) => b.addEventListener('click', async () => {
    const e = b.dataset.est; const rows = opsFiltradas(e);
    const cols = ['fecha', 'hora', 'estrategia', 'lado', 'ticker', 'acciones', 'precio', 'monto', 'pnl_realizado'];
    const esc = (v) => { const s = v == null ? '' : String(v); return /[",\n]/.test(s) ? '"' + s.replace(/"/g, '""') + '"' : s; };
    const csv = [cols.join(','), ...rows.map((r) => cols.map((c) => esc(r[c])).join(','))].join('\n');
    try {
      const dl = await claude.use('downloads');
      if (!dl) { b.disabled = true; return; }
      await dl.save({ filename: 'operaciones_' + e + '.csv', data: csv });
      b.classList.add('hecho'); setTimeout(() => b.classList.remove('hecho'), 1500);
    } catch (err) { /* el lector canceló */ }
  }));

  const MESES = ['Ene', 'Feb', 'Mar', 'Abr', 'May', 'Jun', 'Jul', 'Ago', 'Sep', 'Oct', 'Nov', 'Dic'];
  dash.draw('mensual', (el) => {
    const e = el.dataset.est; const d = dash.data('mensual');
    if (!T.ready(el, d)) return;
    el.replaceChildren();
    const rows = d.data.filter((r) => r.estrategia === e && r.modo === T.modo);
    if (!rows.length) { el.textContent = 'Aún no hay meses completos.'; return; }
    const t = document.createElement('table'); t.className = 'tt-t tt-cal';
    const th = document.createElement('thead'); const hr = document.createElement('tr');
    ['Año', ...MESES, 'Año'].forEach((m) => { const c = document.createElement('th'); c.textContent = m; if (m !== 'Año') c.className = 'n'; hr.appendChild(c); });
    hr.lastChild.className = 'n'; th.appendChild(hr); t.appendChild(th);
    const tb = document.createElement('tbody');
    Array.from(d3.group(rows, (r) => r.anio)).sort((a, b) => +b[0] - +a[0]).forEach(([anio, rs]) => {
      const tr = document.createElement('tr'); T.td(tr, anio);
      let acum = 1;
      for (let m = 1; m <= 12; m++) {
        const r = rs.find((x) => +x.mes === m); const v = r ? T.num(r.retorno) : null;
        const td = T.td(tr, v, 'pct');
        if (r) { acum *= 1 + v; T.signo(td, v); Object.assign(td.dataset, { source: 'mensual', field: 'retorno', where: `modo=${T.modo}&estrategia=${e}&anio=${anio}&mes=${m}` }); }
      }
      const tot = T.td(tr, acum - 1, 'pct'); T.signo(tot, acum - 1); tot.style.fontWeight = '600';
      tb.appendChild(tr);
    });
    t.appendChild(tb); el.appendChild(t);
  });

  dash.draw('params', (tb) => {
    const e = tb.dataset.est; const d = dash.data('parametros');
    tb.replaceChildren();
    if (d.status !== 'ok') return;
    const rows = d.data.filter((r) => r.estrategia === e);
    if (!rows.length) { T.vacio(tb, 2, 'Sin parámetros (estrategia pasiva).'); return; }
    rows.forEach((r) => { const tr = document.createElement('tr'); tr.dataset.key = e + ',' + r.parametro; T.td(tr, r.parametro); const v = T.td(tr, r.valor); v.className = 'n'; tb.appendChild(tr); });
  });
  dash.draw('hist', (tb) => {
    const e = tb.dataset.est; const d = dash.data('aprendizaje');
    tb.replaceChildren();
    if (d.status !== 'ok') return;
    const rows = d.data.filter((r) => r.estrategia === e);
    if (!rows.length) { T.vacio(tb, 3, 'Sin revisiones todavía.'); return; }
    rows.forEach((r) => {
      const tr = document.createElement('tr'); tr.dataset.key = r.fecha + ',' + e;
      T.td(tr, r.fecha, 'fecha'); const dc = T.td(tr, r.decision); dc.className = /ADOPTADO/.test(r.decision || '') ? 'up' : '';
      const c = T.td(tr, r.cambios); c.className = 'wrap'; tb.appendChild(tr);
    });
  });

  // Alpaca
  dash.draw('alpaca-chart', (el) => {
    const d = dash.data('alpaca_equity'); if (!T.ready(el, d)) return;
    const pts = (c) => d.data.map((r) => ({ d: T.parse(r.fecha), v: T.num(r[c]) })).filter((p) => p.v != null);
    T.lines(el, [{ name: 'Alpaca', color: '#f0a500', w: 2, points: pts('equity_alpaca') }, { name: 'Simulado escalado', color: '#e6edf3', dash: true, points: pts('equity_sim_escalado') }], T.usdK, { vacio: 'Aún no hay historial de Alpaca.' });
  });
  dash.draw('alpaca-pos', (tb) => {
    const d = dash.data('alpaca_posiciones'); tb.replaceChildren(); if (d.status !== 'ok') return;
    if (!d.data.length) { T.vacio(tb, 7, 'Sin posiciones todavía: las órdenes se ejecutan en la apertura.'); return; }
    d.data.slice().sort((a, b) => T.num(b.valor) - T.num(a.valor)).forEach((r) => {
      const tr = document.createElement('tr'); tr.dataset.key = r.ticker;
      T.td(tr, r.ticker, 'txt', 'tk'); T.td(tr, r.acciones, 'num'); T.td(tr, r.precio_prom, 'px'); T.td(tr, r.precio, 'px'); T.td(tr, r.valor, 'num');
      T.signo(T.td(tr, r.pnl, 'num'), r.pnl); T.signo(T.td(tr, r.pnl_pct, 'pct'), r.pnl_pct); tb.appendChild(tr);
    });
  });
  dash.draw('alpaca-ord', (tb) => {
    const d = dash.data('alpaca_ordenes'); tb.replaceChildren(); if (d.status !== 'ok') return;
    if (!d.data.length) { T.vacio(tb, 4, 'Sin órdenes.'); return; }
    d.data.forEach((r) => {
      const tr = document.createElement('tr'); tr.dataset.key = r.ticker;
      const l = T.td(tr, r.lado); l.className = r.lado === 'COMPRA' ? 'up' : 'down'; T.td(tr, r.ticker, 'txt', 'tk'); T.td(tr, r.monto, 'num');
      const s = T.td(tr, r.estado); s.className = String(r.estado).trim() === 'ok' ? 'up' : 'down'; tb.appendChild(tr);
    });
  });

  // ================= APRENDIZAJE / SISTEMA
  dash.draw('aprendizaje', (tb) => {
    const d = dash.data('aprendizaje'); tb.replaceChildren(); if (d.status !== 'ok') return;
    if (!d.data.length) { T.vacio(tb, 8, 'Aún no hay revisiones.'); return; }
    d.data.forEach((r) => {
      const tr = document.createElement('tr'); tr.dataset.key = r.fecha + ',' + r.estrategia;
      T.td(tr, r.fecha, 'fecha'); T.td(tr, T.NOMBRES[r.estrategia] || r.estrategia);
      T.td(tr, r.sharpe_actual_holdout, 'num'); T.td(tr, r.sharpe_candidato_entrenamiento, 'num'); T.td(tr, r.sharpe_candidato_holdout, 'num');
      const dc = T.td(tr, r.decision); dc.className = /ADOPTADO/.test(r.decision || '') ? 'up' : '';
      T.td(tr, r.cambios).className = 'wrap'; T.td(tr, r.peores_trades).className = 'wrap';
      tb.appendChild(tr);
    });
  });
  const ETIQ = { generado_en: 'Datos generados', datos_al_cierre: 'Cierre de mercado', proxima_diaria: 'Próxima corrida diaria', proxima_semanal: 'Próxima re-optimización', tickers_sin_datos: 'Tickers sin datos', regimen_mercado: 'Régimen de mercado', spy_vs_sma200: 'SPY vs SMA200' };
  dash.draw('sistema', (tb) => {
    const d = dash.data('sistema'); tb.replaceChildren(); if (d.status !== 'ok') return;
    d.data.forEach((r) => { const tr = document.createElement('tr'); tr.dataset.key = r.clave; T.td(tr, ETIQ[r.clave] || r.clave); T.td(tr, r.valor); tb.appendChild(tr); });
  });
  dash.draw('corridas', (tb) => {
    const d = dash.data('corridas'); tb.replaceChildren(); if (d.status !== 'ok') return;
    if (!d.data.length) { T.vacio(tb, 4, 'Sin corridas registradas.'); return; }
    const fh = d3.utcFormat('%d %b %H:%M UTC');
    d.data.forEach((r) => {
      const tr = document.createElement('tr'); tr.dataset.key = r.inicio;
      T.td(tr, r.workflow); T.td(tr, r.inicio ? fh(new Date(r.inicio)) : '—');
      const s = T.td(tr, r.resultado === 'success' ? 'Éxito' : r.resultado === 'failure' ? 'Falló' : r.resultado); s.className = r.resultado === 'success' ? 'up' : r.resultado === 'failure' ? 'down' : '';
      const td = document.createElement('td');
      if (/^https:\/\//.test(r.url || '')) { const a = document.createElement('a'); a.href = r.url; a.target = '_blank'; a.rel = 'noopener'; a.textContent = 'Ver en GitHub'; td.appendChild(a); } else td.textContent = '—';
      tr.appendChild(td); tb.appendChild(tr);
    });
  });
})();
