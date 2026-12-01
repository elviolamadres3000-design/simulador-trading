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
</script>
<script>
(function () {
  const T = window.TT;
  // ================= MERCADO
  dash.draw('mercado-cards', (el) => {
    const d = dash.data('mercado');
    el.replaceChildren();
    if (d.status === 'loading') { for (let i = 0; i < 10; i++) { const c = document.createElement('div'); c.className = 'tt-mk dash-skeleton'; el.appendChild(c); } return; }
    if (d.status !== 'ok') { el.textContent = 'No cargaron los índices.'; return; }
    d.data.slice().sort((a, b) => +a.orden - +b.orden).forEach((r) => {
      const c = document.createElement('div'); c.className = 'tt-mk'; c.id = 'mk-' + r.ticker.replace(/[^A-Za-z0-9]/g, '');
      const w = 'ticker=' + encodeURIComponent(r.ticker).replace(/%5E/g, '^');
      const n = document.createElement('div'); n.className = 'tt-mk-n'; n.textContent = r.nombre; c.appendChild(n);
      const v = document.createElement('div'); v.className = 'tt-mk-v'; v.textContent = T.fmt(r.nivel, 'px');
      Object.assign(v.dataset, { source: 'mercado', field: 'nivel', where: w }); c.appendChild(v);
      const rr = document.createElement('div'); rr.className = 'tt-mk-r';
      [['var_dia', 'D'], ['var_semana', 'S'], ['var_ytd', 'YTD']].forEach(([f, lab]) => {
        const s = document.createElement('span'); s.appendChild(document.createTextNode(lab + ' '));
        const b = document.createElement('b'); b.textContent = T.fmt(r[f], 'pct'); T.signo(b, r[f]);
        Object.assign(b.dataset, { source: 'mercado', field: f, where: w }); s.appendChild(b); rr.appendChild(s);
      });
      c.appendChild(rr);
      c.addEventListener('click', () => T.graficar(r.ticker));
      el.appendChild(c);
    });
  });

  dash.draw('chart-ticker', (sel) => {
    const a = dash.data('acciones'), m = dash.data('mercado');
    const og1 = document.createElement('optgroup'); og1.label = 'Índices y activos';
    (m.status === 'ok' ? m.data : []).forEach((r) => og1.appendChild(new Option(r.nombre + ' (' + r.ticker + ')', r.ticker)));
    og1.appendChild(new Option('SPY (ETF S&P 500)', 'SPY'));
    const og2 = document.createElement('optgroup'); og2.label = 'S&P 100';
    (a.status === 'ok' ? a.data : []).slice().sort((x, y) => x.ticker.localeCompare(y.ticker)).forEach((r) => og2.appendChild(new Option(r.ticker + ' · ' + r.nombre, r.ticker)));
    sel.replaceChildren(og1, og2);
    sel.value = T.ticker;
    sel.onchange = () => T.graficar(sel.value);
  });

  dash.draw('chart-title', (el) => {
    const a = dash.data('acciones'), m = dash.data('mercado');
    const r = [...(m.data || []), ...(a.data || [])].find((x) => x.ticker === T.ticker);
    el.textContent = r ? r.nombre + ' · ' + T.ticker : T.ticker;
  });

  document.querySelectorAll('.tt-rango').forEach((b) => b.addEventListener('click', () => {
    T.rango = b.dataset.r; document.querySelectorAll('.tt-rango').forEach((x) => x.classList.toggle('on', x === b)); dash.draw('chart');
  }));
  document.querySelectorAll('.tt-tipo').forEach((b) => b.addEventListener('click', () => {
    T.tipo = b.dataset.t; document.querySelectorAll('.tt-tipo').forEach((x) => x.classList.toggle('on', x === b)); dash.draw('chart');
  }));
  document.querySelectorAll('.tt-ov').forEach((c) => c.addEventListener('change', () => { T.ov[c.dataset.ov] = c.checked; dash.draw('chart'); }));

  const DIAS = { '1M': 21, '3M': 63, '6M': 126, '1A': 252 };
  dash.draw('chart', (el) => {
    const largo = T.rango === '5A';
    const d = dash.data(largo ? 'precios_5a' : 'precios_1a');
    if (d.status !== 'ok') { if (d.status === 'loading') { el.classList.add('dash-skeleton'); } else { el.classList.remove('dash-skeleton'); el.textContent = 'No cargaron los precios.'; } return; }
    el.classList.remove('dash-skeleton');
    el.replaceChildren();
    let rows = (T.group(d.data, 'ticker').get(T.ticker) || []);
    if (!largo) rows = rows.slice(-DIAS[T.rango]);
    const P = rows.map((r) => ({ d: T.parse(r.fecha), o: T.num(r.open), h: T.num(r.high), l: T.num(r.low), c: T.num(r.close), v: T.num(r.volume), s50: T.num(r.sma50), s200: T.num(r.sma200) })).filter((p) => p.c != null);
    if (!P.length) { const p = document.createElement('p'); p.className = 'tt-empty'; p.textContent = 'Sin precios para ' + T.ticker + '.'; el.appendChild(p); return; }
    const velas = T.tipo === 'velas' && !largo && P[0].o != null;
    const conVol = T.ov.vol && !largo && P.some((p) => p.v);
    const W = el.clientWidth || 700, H = W < 500 ? 300 : 360, m = { t: 10, r: 12, b: 24, l: 10 };
    const hv = conVol ? 60 : 0;
    const x = d3.scaleUtc().domain(d3.extent(P, (p) => p.d));
    const vals = P.flatMap((p) => [velas ? p.h : p.c, velas ? p.l : p.c, T.ov.sma50 ? p.s50 : null, T.ov.sma200 ? p.s200 : null]).filter((v) => v != null);
    const y = d3.scaleLinear().domain(d3.extent(vals)).nice().range([H - m.b - hv - (hv ? 6 : 0), m.t]);
    const svg = d3.select(el).append('svg').attr('width', W).attr('height', H).attr('role', 'img').attr('aria-label', 'Precio de ' + T.ticker);
    const yAx = svg.append('g').attr('class', 'tt-axis').call(d3.axisLeft(y).ticks(6).tickFormat(d3.format(',.2~f')));
    m.l = (d3.max(yAx.selectAll('text').nodes(), (n) => n.getComputedTextLength()) || 30) + 12;
    yAx.attr('transform', `translate(${m.l},0)`);
    x.range([m.l, W - m.r]);
    svg.insert('g', ':first-child').attr('class', 'tt-grid').attr('transform', `translate(${m.l},0)`).call(d3.axisLeft(y).ticks(6).tickSize(-(W - m.l - m.r)).tickFormat(''));
    svg.append('g').attr('class', 'tt-axis').attr('transform', `translate(0,${H - m.b})`).call(d3.axisBottom(x).ticks(Math.max(2, Math.floor((W - m.l) / 90))).tickSizeOuter(0));
    const subio = P[P.length - 1].c >= P[0].c;
    if (conVol) {
      const yv = d3.scaleLinear().domain([0, d3.max(P, (p) => p.v) || 1]).range([H - m.b, H - m.b - hv]);
      const bw = Math.max(1, (W - m.l - m.r) / P.length * 0.7);
      svg.append('g').selectAll('rect').data(P).join('rect').attr('x', (p) => x(p.d) - bw / 2).attr('width', bw)
        .attr('y', (p) => yv(p.v || 0)).attr('height', (p) => H - m.b - yv(p.v || 0)).attr('fill', '#2a3542');
    }
    if (velas) {
      const bw = Math.max(1, (W - m.l - m.r) / P.length * 0.65);
      const g = svg.append('g').selectAll('g').data(P).join('g');
      g.append('line').attr('x1', (p) => x(p.d)).attr('x2', (p) => x(p.d)).attr('y1', (p) => y(p.h)).attr('y2', (p) => y(p.l)).attr('stroke', (p) => (p.c >= p.o ? '#3fb950' : '#f85149'));
      g.append('rect').attr('x', (p) => x(p.d) - bw / 2).attr('width', bw).attr('y', (p) => y(Math.max(p.o, p.c))).attr('height', (p) => Math.max(1, Math.abs(y(p.o) - y(p.c)))).attr('fill', (p) => (p.c >= p.o ? '#3fb950' : '#f85149'));
    } else {
      const area = d3.area().x((p) => x(p.d)).y0(y.range()[0]).y1((p) => y(p.c));
      svg.append('path').attr('d', area(P)).attr('fill', subio ? 'rgba(63,185,80,.08)' : 'rgba(248,81,73,.08)');
      svg.append('path').attr('d', d3.line().x((p) => x(p.d)).y((p) => y(p.c))(P)).attr('fill', 'none').attr('stroke', subio ? '#3fb950' : '#f85149').attr('stroke-width', 1.6);
    }
    [['sma50', 's50', '#f0a500'], ['sma200', 's200', '#8b98a5']].forEach(([k, f, col]) => {
      if (!T.ov[k]) return;
      const pts = P.filter((p) => p[f] != null);
      svg.append('path').attr('d', d3.line().x((p) => x(p.d)).y((p) => y(p[f]))(pts)).attr('fill', 'none').attr('stroke', col).attr('stroke-width', 1.1).attr('stroke-dasharray', k === 'sma200' ? '5 3' : null);
    });
    const guia = svg.append('line').attr('stroke', '#3a4756').attr('y1', m.t).attr('y2', H - m.b).style('display', 'none');
    const tip = T.tip(el);
    svg.append('rect').attr('x', m.l).attr('y', 0).attr('width', W - m.l - m.r).attr('height', H).attr('fill', 'transparent')
      .on('pointermove', (ev) => {
        const [mx, my] = d3.pointer(ev);
        const i = d3.bisectCenter(P.map((p) => +p.d), +x.invert(mx)); const p = P[i];
        guia.attr('x1', x(p.d)).attr('x2', x(p.d)).style('display', null);
        tip.replaceChildren(); const hd = document.createElement('div'); hd.textContent = d3.utcFormat('%d %b %Y')(p.d); tip.appendChild(hd);
        if (p.o != null && !largo) { T.addTipLine(tip, 'Ap.', T.fmt(p.o, 'px')); T.addTipLine(tip, 'Máx.', T.fmt(p.h, 'px')); T.addTipLine(tip, 'Mín.', T.fmt(p.l, 'px')); }
        T.addTipLine(tip, 'Cierre', T.fmt(p.c, 'px'));
        if (T.ov.sma50 && p.s50 != null) T.addTipLine(tip, 'SMA50', T.fmt(p.s50, 'px'), '#f0a500');
        if (T.ov.sma200 && p.s200 != null) T.addTipLine(tip, 'SMA200', T.fmt(p.s200, 'px'), '#8b98a5');
        if (conVol && p.v) T.addTipLine(tip, 'Vol.', d3.format('.3~s')(p.v));
        T.placeTip(el, tip, x(p.d), my);
      })
      .on('pointerleave', () => { tip.hidden = true; guia.style('display', 'none'); });
  });

  dash.draw('heatmap', (el) => {
    const d = dash.data('acciones');
    if (!T.ready(el, d)) return;
    el.replaceChildren();
    const W = el.clientWidth || 800, H = W < 500 ? 380 : 440;
    const raiz = d3.hierarchy({ children: Array.from(d3.group(d.data, (r) => r.sector), ([k, v]) => ({ name: k, children: v })) })
      .sum((r) => Math.max(T.num(r.market_cap) || 0, 0)).sort((a, b) => b.value - a.value);
    d3.treemap().size([W, H]).paddingOuter(1).paddingTop(14).paddingInner(1).round(true)(raiz);
    const col = d3.scaleLinear().domain([-0.03, 0, 0.03]).range(['#b3261e', '#1b232d', '#1f8a3a']).clamp(true);
    const svg = d3.select(el).append('svg').attr('width', W).attr('height', H).attr('role', 'img').attr('aria-label', 'Mapa del S&P 100: tamaño por capitalización, color por variación del día');
    svg.selectAll('text.sec-lbl').data(raiz.children || []).join('text').attr('class', 'sec-lbl').attr('x', (s) => s.x0 + 3).attr('y', (s) => s.y0 + 10)
      .text((s) => (s.x1 - s.x0 > 60 ? s.data.name : ''));
    const tip = T.tip(el);
    const g = svg.selectAll('g.leaf').data(raiz.leaves()).join('g').attr('transform', (l) => `translate(${l.x0},${l.y0})`);
    g.append('rect').attr('width', (l) => l.x1 - l.x0).attr('height', (l) => l.y1 - l.y0).attr('fill', (l) => col(T.num(l.data.var_dia) || 0))
      .on('pointermove', (ev, l) => {
        const [mx, my] = d3.pointer(ev, el);
        tip.replaceChildren(); const hd = document.createElement('div'); hd.textContent = l.data.ticker + ' · ' + l.data.nombre; tip.appendChild(hd);
        T.addTipLine(tip, 'Precio', T.fmt(l.data.precio, 'px')); T.addTipLine(tip, 'Día', T.fmt(l.data.var_dia, 'pct'));
        T.addTipLine(tip, 'YTD', T.fmt(l.data.var_ytd, 'pct')); T.addTipLine(tip, 'Mkt cap', 'US$' + T.fmt(l.data.market_cap, 'big'));
        T.placeTip(el, tip, mx, my);
      })
      .on('pointerleave', () => { tip.hidden = true; })
      .on('click', (ev, l) => T.graficar(l.data.ticker));
    // tamaño de letra según la caja: todos los tickers que quepan (mín. 7px)
    const fs = (l) => Math.max(7, Math.min(11, (l.x1 - l.x0 - 4) / (l.data.ticker.length * 0.62), (l.y1 - l.y0 - 3) * 0.8));
    g.filter((l) => l.x1 - l.x0 >= 14 && l.y1 - l.y0 >= 9).append('text').attr('x', 2).attr('y', (l) => fs(l) + 1)
      .attr('fill', '#e6edf3').attr('font-size', fs).attr('font-weight', 600).style('pointer-events', 'none').text((l) => l.data.ticker);
    g.filter((l) => l.x1 - l.x0 > 40 && l.y1 - l.y0 >= 2 * fs(l) + 6).append('text').attr('x', 2).attr('y', (l) => 2 * fs(l) + 3)
      .attr('fill', '#c9d1d9').attr('font-size', (l) => Math.min(9, fs(l) - 1)).style('pointer-events', 'none').text((l) => T.fmt(l.data.var_dia, 'pct'));
    // quita textos que no caben en su recuadro o franja de sector
    g.selectAll('text').each(function (l) { if (this.getComputedTextLength() > l.x1 - l.x0 - 3) this.remove(); });
    svg.selectAll('text.sec-lbl').each(function (s) { if (this.getComputedTextLength() > s.x1 - s.x0 - 6) this.remove(); });
  });

  dash.draw('top', (tb) => {
    const d = dash.data('acciones');
    tb.replaceChildren();
    if (d.status !== 'ok') return;
    const up = tb.dataset.dir === 'up';
    const rows = d.data.filter((r) => T.num(r.var_dia) != null).sort((a, b) => (up ? 1 : -1) * (T.num(b.var_dia) - T.num(a.var_dia))).slice(0, 5);
    rows.forEach((r) => {
      const tr = document.createElement('tr'); tr.dataset.key = r.ticker;
      T.td(tr, r.ticker, 'txt', 'tk'); T.td(tr, r.nombre); T.td(tr, r.precio, 'px'); T.signo(T.td(tr, r.var_dia, 'pct'), r.var_dia);
      tr.addEventListener('click', () => T.graficar(r.ticker)); tb.appendChild(tr);
    });
  });

  dash.draw('sectores', (tb) => {
    const d = dash.data('sectores');
    tb.replaceChildren();
    if (d.status !== 'ok') return;
    d.data.forEach((r) => {
      const tr = document.createElement('tr'); tr.dataset.key = r.sector; if (T.sector === r.sector) tr.className = 'sel';
      T.td(tr, r.sector); T.td(tr, r.n_acciones, 'int');
      ['var_dia', 'var_semana', 'var_mes', 'var_ytd'].forEach((f) => T.signo(T.td(tr, r[f], 'pct'), r[f]));
      tr.addEventListener('click', () => { T.sector = T.sector === r.sector ? null : r.sector; dash.draw('sectores'); dash.draw('acciones-tabla'); dash.draw('sector-sel'); });
      tb.appendChild(tr);
    });
  });
  dash.draw('sector-sel', (el) => { el.textContent = T.sector || 'Todos los sectores'; });

  dash.draw('acciones-tabla', (tb) => {
    const d = dash.data('acciones');
    tb.replaceChildren();
    if (d.status !== 'ok') return;
    d.data.filter((r) => !T.sector || r.sector === T.sector).sort((a, b) => (T.num(b.market_cap) || 0) - (T.num(a.market_cap) || 0)).forEach((r) => {
      const tr = document.createElement('tr'); tr.dataset.key = r.ticker;
      T.td(tr, r.ticker, 'txt', 'tk'); T.td(tr, r.nombre); T.td(tr, r.sector); T.td(tr, r.precio, 'px');
      ['var_dia', 'var_mes', 'var_ytd'].forEach((f) => T.signo(T.td(tr, r[f], 'pct'), r[f]));
      T.td(tr, r.pe, 'num'); T.td(tr, r.roe, 'pct0'); T.signo(T.td(tr, r.dist_sma200, 'pct'), r.dist_sma200);
      const rsi = T.td(tr, r.rsi14, 'num'); const rv = T.num(r.rsi14); rsi.classList.toggle('down', rv > 70); rsi.classList.toggle('up', rv != null && rv < 30);
      T.td(tr, r.earnings, 'fecha');
      tr.addEventListener('click', () => T.graficar(r.ticker)); tb.appendChild(tr);
    });
  });
})();
</script>
<script>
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
