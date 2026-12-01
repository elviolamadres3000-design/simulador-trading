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
