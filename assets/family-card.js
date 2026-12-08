// Strategy Lab family factsheet: draws each family's equity line over its drawdown strip,
// sorts rows from the header, and shows a crosshair readout on hover. Filtering lives in the page's table script.
(() => {
  const box = document.querySelector('.fm'), src = document.getElementById('fm-data');
  if (!box || !src) return;
  const S = JSON.parse(src.textContent);
  const MO = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'];
  const dt = s => { const [y, m, d] = s.split('-'); return `${+d} ${MO[m - 1]} ${y}`; };
  const usd = n => (n < 0 ? '−$' : '$') + Math.abs(Math.round(n)).toLocaleString('en-US');
  const PAD = 44;
  const draw = svg => {
    const s = S[svg.parentNode.dataset.s], W = svg.clientWidth, H = svg.clientHeight;
    if (!s || !W) return;
    const n = s.length - 1, eqH = H * 0.68, top = eqH + 6, ddH = H - top - 2, w = W - PAD;
    const lo = Math.min(0, ...s.map(p => p[1])), hi = Math.max(...s.map(p => p[1]));
    const x = i => i / n * w, y = v => 4 + (hi - v) / ((hi - lo) || 1) * (eqH - 8);
    const ddMin = Math.min(...s.map(p => p[2])) || -1, yd = v => top + v / ddMin * ddH;
    const ln = s.map((p, i) => `${i ? 'L' : 'M'}${x(i).toFixed(1)},${y(p[1]).toFixed(1)}`).join('');
    const dd = `M0,${top}` + s.map((p, i) => `L${x(i).toFixed(1)},${yd(p[2]).toFixed(1)}`).join('') + `L${x(n)},${top}Z`;
    const ti = s.findIndex(p => p[2] === ddMin), id = 'fmg-' + svg.parentNode.dataset.s, e = s[n][1];
    svg.innerHTML = `<defs><linearGradient id="${id}" x1="0" x2="0" y1="0" y2="1"><stop offset="0" stop-color="var(--accent)" stop-opacity=".06"/><stop offset="1" stop-color="var(--accent)" stop-opacity="0"/></linearGradient></defs>`
      + `<line class="z" x1="0" x2="${x(n)}" y1="${y(0)}" y2="${y(0)}"/><path d="${ln}L${x(n)},${y(lo)}L0,${y(lo)}Z" fill="url(#${id})"/>`
      + `<path class="eq" d="${ln}"/><line class="sep" x1="0" x2="${x(n)}" y1="${top}" y2="${top}"/><path class="dd" d="${dd}"/>`
      + `<circle class="tr" cx="${x(ti)}" cy="${yd(ddMin)}" r="2.2"/><circle class="ring" cx="${x(n)}" cy="${y(e)}" r="6"/><circle class="end" cx="${x(n)}" cy="${y(e)}" r="2.6"/>`
      + `<text x="${x(n) + 10}" y="${y(e) + 4}">${(e / 1000).toFixed(1)}k</text><line class="xh" x1="0" x2="0" y1="0" y2="${H}"/>`;
  };
  const ro = new ResizeObserver(es => es.forEach(e => draw(e.target)));
  box.querySelectorAll('.fm-cv svg').forEach(s => ro.observe(s));

  // Sort from the header. Max drawdown and Family sort low to high first.
  const rows = box.querySelector('.fm-rows'), heads = box.querySelectorAll('.fm-head button');
  let key = 'net', dir = -1;
  heads.forEach(b => b.addEventListener('click', () => {
    const k = b.dataset.k;
    if (k === key) dir = -dir; else { key = k; dir = (k === 'dd' || k === 'name') ? 1 : -1; }
    const v = e => k === 'name' ? e.dataset.name : +e.dataset[k];
    [...rows.children].sort((a, c) => k === 'name' ? dir * v(a).localeCompare(v(c)) : dir * (v(a) - v(c))).forEach(e => rows.appendChild(e));
    heads.forEach(h => h.setAttribute('aria-sort', h.dataset.k === key ? (dir < 0 ? 'descending' : 'ascending') : 'none'));
  }));

  // Crosshair readout.
  const tip = document.createElement('div'); tip.className = 'fm-tip'; tip.hidden = true; document.body.appendChild(tip);
  let last = null;
  box.addEventListener('pointermove', ev => {
    const cv = ev.target.closest('.fm-cv');
    if (last && last !== cv) last.classList.remove('hot');
    if (!cv) { tip.hidden = true; last = null; return; }
    const svg = cv.querySelector('svg'), b = svg.getBoundingClientRect(), s = S[cv.dataset.s], n = s.length - 1, w = b.width - PAD;
    const i = Math.round(Math.max(0, Math.min(1, (ev.clientX - b.left) / w)) * n), p = s[i], xx = i / n * w;
    const l = svg.querySelector('.xh'); if (!l) return;
    l.setAttribute('x1', xx); l.setAttribute('x2', xx); cv.classList.add('hot'); last = cv;
    tip.textContent = '';
    const add = (t, cls) => { const e = document.createElement('span'); e.className = cls; e.textContent = t; tip.appendChild(e); };
    add(dt(p[0]), 'd'); add('Net ' + usd(p[1]), 'v'); add(p[2] ? 'Below high ' + usd(p[2]) : 'At a new high', 'v');
    tip.hidden = false;
    tip.style.left = Math.min(innerWidth - tip.offsetWidth - 8, b.left + xx + 14) + scrollX + 'px';
    tip.style.top = b.top + scrollY - 6 + 'px';
  });
  box.addEventListener('pointerleave', () => { tip.hidden = true; if (last) last.classList.remove('hot'); last = null; });
})();
