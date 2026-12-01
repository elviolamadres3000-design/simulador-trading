(function () {
  const T = (window.TT = window.TT || {
    ticker: '^GSPC', rango: '6M', tipo: 'linea', ov: { sma50: true, sma200: true, vol: true },
    modo: 'paper', sector: null, ops: {}, senEst: '', tab: 'mercado'
  });
  const NOMBRES = { minervini: 'Minervini', fundamental: 'Fundamentales', claude: 'Claude', hqdb: 'Dip Buying', canasta: 'Canasta megacaps', qqq: 'Buy & hold QQQ', benchmark: 'Buy & hold SPY' };
  const COLOR = { minervini: '#9aa7b4', fundamental: '#5d6d7e', claude: '#f0a500', hqdb: '#58a6ff', canasta: '#6e7681', qqq: '#b392f0', benchmark: '#e6edf3', spy: '#e6edf3' };
  T.NOMBRES = NOMBRES; T.COLOR = COLOR;
  const parse = d3.utcParse('%Y-%m-%d');
  T.parse = (s) => (s ? parse(String(s).slice(0, 10)) : null);
  T.num = (v) => (v === null || v === undefined || v === '' || v === 'nan' ? null : +v);
  const f2 = d3.format(',.2f'), f0 = d3.format(',.0f');
  const fFecha = d3.utcFormat('%d %b %Y');
  T.fmt = (v, f) => {
    if (f === 'txt') return v == null || v === '' ? '—' : String(v);
    if (f === 'fecha') { const d = T.parse(v); return d ? fFecha(d) : '—'; }
    const n = T.num(v);
    if (n === null || isNaN(n)) return '—';
    switch (f) {
      case 'usd': return (n < 0 ? '−US$ ' : 'US$ ') + f2(Math.abs(n));
      case 'pct': return (n > 0 ? '+' : n < 0 ? '−' : '') + f2(Math.abs(n * 100)) + '%';
      case 'pct0': return f2(n * 100) + '%';
      case 'int': return f0(n);
      case 'num': return f2(n);
      case 'px': return f2(n);
      case 'big': return d3.format('.3~s')(n).replace('G', 'B');
      default: return f2(n);
    }
  };
  T.signo = (el, v) => { const n = T.num(v); el.classList.toggle('up', n > 0); el.classList.toggle('down', n < 0); };
  T.where = (w) => (w ? w.split('&').map((p) => p.split('=').map(decodeURIComponent)) : []);
  T.find = (rows, w) => rows.find((r) => w.every(([k, v]) => String(r[k]) === v));
  // estado de carga: true si hay datos
  T.ready = (el, ...ds) => {
    if (ds.some((d) => d.status === 'loading')) { el.classList.add('dash-skeleton'); return false; }
    el.classList.remove('dash-skeleton');
    const bad = ds.find((d) => d.status !== 'ok');
    if (bad) { el.textContent = bad.status === 'error' ? 'No cargó este dato.' : '—'; return false; }
    return true;
  };
  const cache = new WeakMap();
  T.group = (rows, key) => {
    let m = cache.get(rows);
    if (!m) { m = {}; cache.set(rows, m); }
    if (!m[key]) m[key] = d3.group(rows, (r) => r[key]);
    return m[key];
  };
  T.td = (tr, v, fmt, cls) => {
    const td = document.createElement('td');
    td.textContent = T.fmt(v, fmt || 'txt');
    if (cls) td.className = cls;
    if (fmt && fmt !== 'txt' && fmt !== 'fecha') td.classList.add('n');
    tr.appendChild(td); return td;
  };
  T.vacio = (tbody, cols, txt) => {
    const tr = document.createElement('tr'); const td = document.createElement('td');
    td.colSpan = cols; td.className = 'tt-empty'; td.textContent = txt; tr.appendChild(td); tbody.appendChild(tr);
  };
  T.tip = (box) => {
    let t = box.querySelector(':scope > .tt-tip');
    if (!t) { t = document.createElement('div'); t.className = 'tt-tip'; t.hidden = true; box.appendChild(t); }
    return t;
  };
  T.placeTip = (box, tip, x, y) => {
    tip.hidden = false;
    const w = tip.offsetWidth, h = tip.offsetHeight, W = box.clientWidth;
    tip.style.left = Math.max(0, Math.min(W - w, x + 12 > W - w ? x - w - 12 : x + 12)) + 'px';
    tip.style.top = Math.max(0, y - h - 8) + 'px';
  };
  T.addTipLine = (tip, label, val, color) => {
    const row = document.createElement('div');
    if (color) { const i = document.createElement('span'); i.textContent = '■ '; i.style.color = color; row.appendChild(i); }
    row.appendChild(document.createTextNode(label + ' '));
    const b = document.createElement('b'); b.textContent = val; row.appendChild(b);
    tip.appendChild(row);
  };

  // ---------- gráfico de líneas genérico (equity, drawdown, Alpaca)
  T.lines = (el, series, yfmt, opts = {}) => {
    el.replaceChildren();
    const pts = series.flatMap((s) => s.points);
    if (!pts.length) { const p = document.createElement('p'); p.className = 'tt-empty'; p.textContent = opts.vacio || 'Aún no hay datos.'; el.appendChild(p); return; }
    const leg = document.createElement('div'); leg.className = 'tt-legend';
    series.forEach((s) => { const sp = document.createElement('span'); const i = document.createElement('i'); i.style.background = s.color; if (s.dash) i.style.background = 'repeating-linear-gradient(90deg,' + s.color + ' 0 4px,transparent 4px 7px)'; sp.appendChild(i); sp.appendChild(document.createTextNode(s.name)); leg.appendChild(sp); });
    el.appendChild(leg);
    const W = el.clientWidth || 600, H = (opts.h || 240), m = { t: 8, r: 12, b: 24, l: 10 };
    const x = d3.scaleUtc().domain(d3.extent(pts, (p) => p.d)).range([0, 1]);
    const ext = d3.extent(pts, (p) => p.v); if (opts.zero) ext[1] = Math.max(0, ext[1]);
    if (ext[0] === ext[1]) { ext[0] -= Math.abs(ext[0]) * 0.01 || 1; ext[1] += Math.abs(ext[1]) * 0.01 || 1; }
    const y = d3.scaleLinear().domain(ext).nice().range([H - m.b, m.t]);
    const svg = d3.select(el).append('svg').attr('width', W).attr('height', H).attr('role', 'img').attr('aria-label', el.getAttribute('aria-label') || 'Gráfico');
    const yAx = svg.append('g').attr('class', 'tt-axis').call(d3.axisLeft(y).ticks(5).tickFormat(yfmt));
    const lw = d3.max(yAx.selectAll('text').nodes(), (n) => n.getComputedTextLength()) || 30;
    m.l = lw + 12; yAx.attr('transform', `translate(${m.l},0)`);
    x.range([m.l, W - m.r]);
    svg.insert('g', ':first-child').attr('class', 'tt-grid').attr('transform', `translate(${m.l},0)`).call(d3.axisLeft(y).ticks(5).tickSize(-(W - m.l - m.r)).tickFormat(''));
    svg.append('g').attr('class', 'tt-axis').attr('transform', `translate(0,${H - m.b})`).call(d3.axisBottom(x).ticks(Math.max(2, Math.floor((W - m.l) / 90))).tickSizeOuter(0));
    const line = d3.line().x((p) => x(p.d)).y((p) => y(p.v));
    series.forEach((s) => svg.append('path').attr('fill', 'none').attr('stroke', s.color).attr('stroke-width', s.w || 1.6)
      .attr('stroke-dasharray', s.dash ? '4 3' : null).attr('d', line(s.points)));
    const guia = svg.append('line').attr('stroke', '#3a4756').attr('y1', m.t).attr('y2', H - m.b).style('display', 'none');
    const tip = T.tip(el);
    const fechas = Array.from(new Set(pts.map((p) => +p.d))).sort((a, b) => a - b);
    svg.append('rect').attr('x', m.l).attr('y', 0).attr('width', W - m.l - m.r).attr('height', H).attr('fill', 'transparent')
      .on('pointermove', (ev) => {
        const [mx, my] = d3.pointer(ev);
        const t = +x.invert(mx); const i = d3.bisectCenter(fechas, t); const d = fechas[i];
        guia.attr('x1', x(d)).attr('x2', x(d)).style('display', null);
        tip.replaceChildren(); const h = document.createElement('div'); h.textContent = fFecha(new Date(d)); tip.appendChild(h);
        series.forEach((s) => { const p = s.points.find((q) => +q.d === d); if (p) T.addTipLine(tip, s.name, yfmt(p.v), s.color); });
        T.placeTip(el, tip, x(d), my + leg.offsetHeight);
      })
      .on('pointerleave', () => { tip.hidden = true; guia.style('display', 'none'); });
  };
  const usdK = (v) => 'US$' + d3.format(',.0f')(v);
  const pctAx = (v) => d3.format('.0%')(v);
  T.usdK = usdK; T.pctAx = pctAx;

  // ---------- calcs
  dash.calc('concentracion', {
    inputs: ['posiciones'], title: 'Concentración por estrategia',
    description: 'Peso de las 5 posiciones más grandes y número de posiciones, por modo (en vivo o backtest) y estrategia.',
    fn: (posiciones) => Array.from(d3.group(posiciones, (r) => (r.modo || 'paper') + '|' + r.estrategia), ([k, rows]) => ({
      modo: k.split('|')[0], estrategia: k.split('|')[1],
      top5_peso: d3.sum(rows.map((r) => +r.peso).sort((a, b) => b - a).slice(0, 5)),
      n_posiciones: rows.length
    }))
  });
  dash.calc('alpaca_ultimo', {
    inputs: ['alpaca_equity'], title: 'Alpaca: último registro',
    description: 'Última fila del historial de equity de Alpaca frente al simulado.',
    fn: (alpaca_equity) => (alpaca_equity.length ? [alpaca_equity[alpaca_equity.length - 1]] : [])
  });

  // ---------- celdas genéricas
  dash.draw('cell', (el) => {
    const d = dash.data(el.dataset.source);
    if (!T.ready(el, d)) return;
    const rows = d.data || [];
    const row = el.dataset.row != null ? rows[+el.dataset.row] : T.find(rows, T.where((el.dataset.where || '').replace('{modo}', T.modo)));
    const v = row ? row[el.dataset.field] : null;
    el.textContent = T.fmt(v, el.dataset.fmt);
    if (el.dataset.signo) T.signo(el, v);
  });

  dash.draw('stale', (el) => {
    const d = dash.data('sistema');
    el.replaceChildren();
    if (d.status !== 'ok') return;
    const r = T.find(d.data, [['clave', 'datos_al_cierre']]); const f = r && T.parse(r.valor);
    if (!f) return;
    let dias = 0; const hoy = new Date(); const c = new Date(Date.UTC(hoy.getUTCFullYear(), hoy.getUTCMonth(), hoy.getUTCDate()));
    for (let x = new Date(f); x < c; x.setUTCDate(x.getUTCDate() + 1)) { const w = x.getUTCDay(); if (w > 0 && w < 6) dias++; }
    if (dias > 1) el.textContent = '⚠ datos con ' + dias + ' días hábiles de antigüedad';
  });

  dash.draw('alertas', (el) => {
    const d = dash.data('alertas');
    el.replaceChildren();
    if (d.status !== 'ok') return;
    d.data.forEach((a, i) => {
      const div = document.createElement('div'); div.className = 'tt-alerta ' + (a.nivel || '');
      div.dataset.source = 'alertas'; div.dataset.field = 'mensaje'; div.dataset.row = i;
      div.textContent = (a.nivel === 'error' ? '✖ ' : a.nivel === 'alerta' ? '▲ ' : 'ℹ ') + a.mensaje; el.appendChild(div);
    });
  });

  dash.draw('frase', (el) => {
    const m = dash.data('metricas'), mk = dash.data('mercado'), s = dash.data('sistema');
    if (!T.ready(el, m, mk, s)) return;
    el.replaceChildren();
    const paper = m.data.filter((r) => r.modo === 'paper' && r.estrategia !== 'benchmark');
    const spyR = m.data.find((r) => r.modo === 'paper' && r.estrategia === 'benchmark');
    const lider = paper.slice().sort((a, b) => T.num(b.pnl_pct) - T.num(a.pnl_pct))[0];
    const sp = mk.data.find((r) => r.ticker === '^GSPC');
    const reg = s.data.find((r) => r.clave === 'regimen_mercado');
    const mark = (txt, src, field, where, cls) => { const b = document.createElement('b'); b.textContent = txt; b.dataset.source = src; b.dataset.field = field; b.dataset.where = where; if (cls) b.className = cls; return b; };
    const t = (x) => el.appendChild(document.createTextNode(x));
    if (lider) {
      t('En vivo lidera ');
      el.appendChild(mark(NOMBRES[lider.estrategia], 'metricas', 'nombre', 'modo=paper&estrategia=' + lider.estrategia));
      t(' con ');
      el.appendChild(mark(T.fmt(lider.pnl_pct, 'pct'), 'metricas', 'pnl_pct', 'modo=paper&estrategia=' + lider.estrategia, T.num(lider.pnl_pct) >= 0 ? 'up' : 'down'));
      if (spyR) { t(' frente a '); el.appendChild(mark(T.fmt(spyR.pnl_pct, 'pct'), 'metricas', 'pnl_pct', 'modo=paper&estrategia=benchmark', T.num(spyR.pnl_pct) >= 0 ? 'up' : 'down')); t(' del SPY'); }
      t('. ');
    }
    if (sp) { t('El S&P 500 se movió '); el.appendChild(mark(T.fmt(sp.var_dia, 'pct'), 'mercado', 'var_dia', 'ticker=^GSPC', T.num(sp.var_dia) >= 0 ? 'up' : 'down')); t(' en el día'); }
    if (reg) { t(' y el mercado está en régimen '); el.appendChild(mark(reg.valor.startsWith('ALCISTA') ? 'alcista' : 'bajista', 'sistema', 'valor', 'clave=regimen_mercado', reg.valor.startsWith('ALCISTA') ? 'up' : 'down')); }
    t('.');
  });

  dash.draw('tickers', (el) => {
    const a = dash.data('acciones'), m = dash.data('mercado');
    el.replaceChildren();
    [...(m.status === 'ok' ? m.data : []), ...(a.status === 'ok' ? a.data : [])].forEach((r) => {
      const o = document.createElement('option'); o.value = r.ticker; o.label = r.nombre; el.appendChild(o);
    });
  });

  // ---------- navegación (solo escucha y cambia hidden/class)
  T.irA = (id) => {
    const secs = document.querySelectorAll('.tt-sec');
    if (!document.getElementById(id)) return;
    secs.forEach((s) => { s.hidden = s.id !== id; });
    document.querySelectorAll('.tt-tab').forEach((b) => b.classList.toggle('on', b.dataset.tab === id));
    T.tab = id; dash.setLink(id);
    // estrategia sin cartera en vivo todavía: mostrar su backtest
    const sec = document.getElementById(id); const met = dash.data('metricas');
    if (sec && sec.dataset.est && met.status === 'ok' && T.modo === 'paper' && T.setModo
        && !met.data.some((r) => r.modo === 'paper' && r.estrategia === sec.dataset.est)) T.setModo('backtest');
  };
  document.querySelectorAll('.tt-tab').forEach((b) => b.addEventListener('click', () => T.irA(b.dataset.tab)));
  const h = (location.hash || '').slice(1);
  if (h && document.getElementById(h) && document.getElementById(h).classList.contains('tt-sec')) T.irA(h);
  T.graficar = (tk) => {
    T.ticker = tk; T.irA('mercado');
    document.querySelectorAll('#sel-ticker').forEach((s) => { s.value = tk; });
    dash.draw('chart'); dash.draw('chart-title');
    const g = document.getElementById('grafico'); if (g) g.scrollIntoView({ behavior: 'smooth', block: 'start' });
  };
  document.querySelectorAll('#buscador').forEach((inp) => inp.addEventListener('keydown', (ev) => {
    if (ev.key !== 'Enter') return;
    const v = inp.value.trim().toUpperCase(); if (!v) return;
    const a = dash.data('acciones'), m = dash.data('mercado');
    const todos = [...(m.data || []), ...(a.data || [])];
    const hit = todos.find((r) => r.ticker === v) || todos.find((r) => (r.nombre || '').toUpperCase().includes(v));
    if (hit) { T.graficar(hit.ticker); inp.value = ''; } else { inp.classList.add('tt-no'); setTimeout(() => inp.classList.remove('tt-no'), 800); }
  }));
  T.setModo = (m) => {
    T.modo = m;
    document.querySelectorAll('.tt-modo').forEach((x) => x.classList.toggle('on', x.dataset.modo === T.modo));
    ['ranking', 'eq-all', 'dd-all', 'eq-one', 'dd-one', 'mensual', 'cell', 'pos', 'sec-exp', 'ops', 'pos-titulo'].forEach((n) => dash.draw(n));
  };
  document.querySelectorAll('.tt-modo').forEach((b) => b.addEventListener('click', () => T.setModo(b.dataset.modo)));
  // impresión: mostrar todas las pestañas
  window.addEventListener('beforeprint', () => document.querySelectorAll('.tt-sec').forEach((s) => { s.hidden = false; }));
  window.addEventListener('afterprint', () => T.irA(T.tab));
})();
