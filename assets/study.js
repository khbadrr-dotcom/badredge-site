/* Research study pages (/research/<id>/). Data: data/variants.json next to the page. Built by _src/studies.py. */
(() => {
  const root = document.querySelector('.st'); if (!root) return;
  const $ = (s, el = root) => el.querySelector(s), $$ = (s, el = root) => [...el.querySelectorAll(s)];
  const el = (t, c, x) => { const n = document.createElement(t); if (c) n.className = c; if (x != null) n.textContent = x; return n; };
  const NA = v => v === 'NA' || v == null;
  const usd = v => NA(v) ? 'NA' : (v < 0 ? '\u2212' : '') + '$' + Math.abs(v).toLocaleString('en-US');
  const sgn = v => (v > 0 ? '+' : '') + usd(v);
  const fx = d => v => NA(v) ? 'NA' : Number(v).toFixed(d);
  const pc = v => NA(v) ? 'NA' : Number(v).toFixed(1) + '%';
  const cap = s => s.charAt(0).toUpperCase() + s.slice(1);

  /* ---------- visit events: no personal data; off unless the build turns them on, and off for Global Privacy Control and Do Not Track ---------- */
  const quiet = !('events' in root.dataset) || navigator.globalPrivacyControl || navigator.doNotTrack === '1';
  const once = new Set();
  function track(name, params, key) {
    if (quiet || (key && once.has(key))) return; if (key) once.add(key);
    const p = Object.assign({ study: root.dataset.study }, params);
    try {
      if (typeof window.gtag === 'function') window.gtag('event', name, p);
      else if (window.zaraz && window.zaraz.track) window.zaraz.track(name, p);
    } catch (e) {}
  }
  window.beTrack = track;
  document.addEventListener('click', ev => {
    const a = ev.target.closest('[data-ev]'); if (!a) return;
    track(a.dataset.ev, a.dataset.file ? { file: a.dataset.file } : { place: (a.closest('section') || {}).id || 'page' });
  });
  if ('IntersectionObserver' in window) {
    const f = $('#forward'); if (f) new IntersectionObserver((x, o) => { if (x[0].isIntersecting) { track('tracker_view', {}, 'tv'); o.disconnect(); } }, { threshold: .15 }).observe(f);
    const links = $$('.st-nav a'), by = {}; links.forEach(a => by[a.hash.slice(1)] = a);
    const ob = new IntersectionObserver(x => x.forEach(i => { if (i.isIntersecting) { links.forEach(l => l.removeAttribute('aria-current')); const a = by[i.target.id]; if (a) { a.setAttribute('aria-current', 'true'); const w = a.parentElement; w.scrollTo({ left: a.offsetLeft - w.clientWidth / 2 + a.offsetWidth / 2 }); } } }), { rootMargin: '-35% 0px -60% 0px' });
    $$('.st-sec[id]').forEach(s => ob.observe(s));
  }

  /* ---------- tabs with arrow keys ---------- */
  function tabs(list, pick) {
    const T = $$('[role=tab]', list);
    const go = i => { T.forEach((t, k) => { t.setAttribute('aria-selected', k === i); t.tabIndex = k === i ? 0 : -1; }); pick(T[i], i); };
    T.forEach((t, i) => { t.addEventListener('click', () => go(i)); t.addEventListener('keydown', e => {
      const d = { ArrowDown: 1, ArrowRight: 1, ArrowUp: -1, ArrowLeft: -1 }[e.key]; let j = d ? (i + d + T.length) % T.length : e.key === 'Home' ? 0 : e.key === 'End' ? T.length - 1 : -1;
      if (j >= 0) { e.preventDefault(); go(j); T[j].focus(); } }); });
  }
  const fn = $('.fn-l'); if (fn) tabs(fn, (t, i) => { $$('.fn-p > div').forEach((p, k) => p.hidden = k !== i); track('explorer_use', { part: 'funnel' }, 'x-f'); });

  /* ---------- copy citation ---------- */
  $$('.cp').forEach(b => b.addEventListener('click', async () => {
    const pre = document.getElementById(b.dataset.copy); let ok = false;
    try { await navigator.clipboard.writeText(pre.textContent); ok = true; } catch (e) {
      const r = document.createRange(); r.selectNodeContents(pre); const s = getSelection(); s.removeAllRanges(); s.addRange(r); try { ok = document.execCommand('copy'); } catch (x) {} }
    b.textContent = ok ? 'Copied' : 'Text selected'; if (ok) track('citation_copy', { format: b.dataset.kind }); setTimeout(() => b.textContent = 'Copy', 1800);
  }));

  /* ---------- sign-up ---------- */
  const q = new URLSearchParams(location.search), src = {};
  ['utm_source', 'utm_medium', 'utm_campaign', 'utm_content'].forEach(k => { const v = q.get(k); if (v) src[k] = v.slice(0, 80); });
  try { if (document.referrer && new URL(document.referrer).host !== location.host) src.referrer = new URL(document.referrer).host; } catch (e) {}
  const born = Date.now();
  if (q.get('confirmed') === '1') {     // back from the confirmation page of the sign-up service
    const f = $('#forward .su'); if (f) { const p = el('p', 'su-ok', 'Your address is confirmed. The first report follows the 23 June 2027 cut-off.'); p.setAttribute('role', 'status'); f.prepend(p); }
    track('signup_confirmed', {}); history.replaceState(null, '', location.pathname + location.hash);
  }
  $$('.su-form').forEach(f => {
    const msg = $('.su-msg', f), btn = $('button[type=submit]', f), em = f.elements.email, co = f.elements.research_consent;
    const say = (t, bad) => { msg.textContent = t; msg.className = 'su-msg ' + (bad ? 'bad' : 'ok'); };
    f.addEventListener('submit', async e => {
      e.preventDefault(); em.removeAttribute('aria-invalid'); co.removeAttribute('aria-invalid');
      const v = em.value.trim();
      if (!/^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test(v)) { em.setAttribute('aria-invalid', 'true'); em.focus(); return say('Enter a complete email address, such as name@example.com.', true); }
      if (!co.checked) { co.setAttribute('aria-invalid', 'true'); co.focus(); return say('Tick the first box so we may send the updates.', true); }
      if (f.dataset.endpoint === 'preview') return say('This is a preview. The email service is not connected yet, so nothing was saved.', true);
      btn.disabled = true; btn.setAttribute('aria-busy', 'true'); say('Sending\u2026');
      let r = null, d = {};
      try {
        r = await fetch(f.dataset.endpoint, { method: 'POST', headers: { 'content-type': 'application/json' }, signal: AbortSignal.timeout ? AbortSignal.timeout(15000) : undefined,
          body: JSON.stringify({ email: v, study: f.dataset.study, place: f.dataset.place, research_consent: true, marketing_consent: f.elements.marketing_consent.checked,
            interests: $$('[name=interests]:checked', f).map(i => i.value), website: f.elements.website.value, elapsed: Date.now() - born, source: src }) });
        d = await r.json();
      } catch (x) {}
      btn.disabled = false; btn.removeAttribute('aria-busy');
      if (r && r.ok && d.recorded === true) { f.classList.add('done'); say('Check your inbox and open the link to confirm. Until then you are not on the list.'); track('signup_submit', { place: f.dataset.place, result: 'pending' }); }
      else { say(d.message || 'The address was not saved. Try again in a minute, or write to hello@badredge.com.', true); track('signup_submit', { place: f.dataset.place, result: 'error' }); }
    });
  });

  /* ---------- data ---------- */
  if (root.dataset.src) fetch(root.dataset.src).then(r => { if (!r.ok) throw 0; return r.json(); }).then(d => {
    const V = d.r.map(r => Object.fromEntries(d.c.map((c, i) => [c, r[i]])));
    V.forEach(v => { v.id = v.variant_id; v.q = (v.id + ' ' + v.id.replace('-', '') + ' ' + v.strategy + ' ' + v.market + ' ' + v.family).toLowerCase(); });
    const by = Object.fromEntries(V.map(v => [v.id, v]));
    pairs(V, by); explorer(V, by); lab(V.filter(v => v.shortlisted === 'yes'));
  }).catch(() => { $$('#pr-l, .lb-rows').forEach(n => { n.textContent = 'The data did not load. Reload the page, or use the dataset in the download centre.'; }); const t = $('#ex-t tbody td'); if (t) t.textContent = 'The data did not load. Reload the page, or use the CSV above.'; });

  function cmp(a, b) {           // original against optimized, both periods
    const w = el('div', 'st-tw'); w.tabIndex = 0; w.setAttribute('role', 'region'); w.setAttribute('aria-label', 'Original and optimized results side by side');
    const t = el('table', 'st-t cmp'); const h = t.createTHead().insertRow(); ['', 'Original ' + a.id, 'Optimized ' + b.id].forEach((x, i) => { const c = el('th', i ? 'r' : '', x); c.scope = 'col'; h.append(c); });
    const B = t.createTBody();
    [['Two years, net', 'dev_net_usd', usd], ['Two years, trades', 'dev_trades', x => x.toLocaleString('en-US')], ['Two years, win rate', 'dev_win_rate_pct', pc], ['Two years, profit factor', 'dev_profit_factor', fx(2)], ['Two years, drawdown', 'dev_max_drawdown_usd', usd],
     ['Evaluation, net', 'eval_net_usd', usd], ['Evaluation, trades', 'eval_trades', x => x], ['Evaluation, win rate', 'eval_win_rate_pct', pc], ['Evaluation, profit factor', 'eval_profit_factor', fx(2)], ['Evaluation, drawdown', 'eval_max_drawdown_usd', usd]].forEach(([l, k, f]) => {
      const r = B.insertRow(); const c = el('th', '', l); c.scope = 'row'; r.append(c); [a, b].forEach(v => r.append(el('td', 'r', f(v[k])))); });
    w.append(t); return w;
  }

  function pairs(V, by) {
    const P = V.filter(v => v.version === 'original' && !NA(v.paired_variant_id)).map(a => { const b = by[a.paired_variant_id]; return { a, b, d: b.eval_net_usd - a.eval_net_usd }; });
    const M = Math.max(...P.map(p => Math.abs(p.d))), L = $('#pr-l'), F = $('#pr-f'), K = $('#pr-m'), S = $('#pr-s'), N = $('#pr-x'); let all = false;
    function draw() {
      let q = P.filter(p => (F.value === 'all' || (F.value === 'up') === (p.d > 0)) && (!K.value || p.a.market === K.value));
      if (S.value === 'up') q = q.slice().sort((x, y) => y.d - x.d); if (S.value === 'dn') q = q.slice().sort((x, y) => x.d - y.d);
      L.textContent = ''; const up = q.filter(p => p.d > 0).length;
      $('#pr-c').textContent = q.length ? `${q.length} ${q.length === 1 ? 'pair' : 'pairs'}: ${up} better, ${q.length - up} worse` : 'No pair fits these filters.';
      const m = all ? q.length : Math.min(10, q.length); N.hidden = m >= q.length; N.textContent = `Show all ${q.length} pairs`;
      q.slice(0, m).forEach(p => {
        const x = el('details', 'pr-i'), s = el('summary');
        const n = el('span', 'pr-n'); n.append(el('b', '', p.a.strategy), el('small', '', `${p.a.market}, ${p.a.bar_minutes} min. ${p.a.id} and ${p.b.id}`));
        const v = el('span', 'pr-v'); [['Original', p.a], ['Optimized', p.b]].forEach(([l, o]) => { const z = el('span'); z.append(el('small', '', l), el('b', '', usd(o.eval_net_usd)), el('small', '', `${o.eval_trades} trades, PF ${fx(2)(o.eval_profit_factor)}`)); v.append(z); });
        const g = el('span', 'pr-b ' + (p.d > 0 ? 'up' : 'dn')); const i = el('i'); i.style.width = Math.max(1, Math.abs(p.d) / M * 50) + '%'; g.append(i);
        const D = el('b', 'pr-d', sgn(p.d)); D.setAttribute('aria-label', 'Change ' + sgn(p.d)); g.setAttribute('aria-hidden', 'true');
        s.append(n, v, g, D); x.append(s);
        x.addEventListener('toggle', () => { if (x.open && x.children.length === 1) { x.append(cmp(p.a, p.b)); track('explorer_use', { part: 'pairs' }, 'x-p'); } });
        L.append(x);
      });
    }
    N.addEventListener('click', () => { const i = L.children.length; all = true; draw(); const z = L.children[i]; if (z) z.querySelector('summary').focus({ preventScroll: true }); });
    [F, K, S].forEach(c => c.addEventListener('change', () => { draw(); track('explorer_use', { part: 'pairs' }, 'x-p'); })); draw();
  }

  function explorer(V, by) {
    const C = [['id', 'ID', 's'], ['strategy', 'Strategy', 's'], ['market', 'Market', 's'], ['bar_minutes', 'Bar', 'n', x => x + ' min'], ['version', 'Version', 's', cap], ['dev_net_usd', 'Two years, net', 'n', usd], ['dev_profit_factor', 'PF', 'n', fx(2)],
      ['eval_net_usd', 'Evaluation, net', 'n', usd], ['eval_profit_factor', 'PF', 'n', fx(2)], ['eval_trades', 'Trades', 'n', x => x], ['earlier_net_usd', '3 years before', 'n', usd], ['outcome', 'Outcome', 's', cap]];
    const T = $('#ex-t'), H = T.tHead.insertRow(), B = T.tBodies[0], cnt = $('#ex-c'), more = $('#ex-m'); let key = 'id', dir = 1, all = false;
    C.forEach(([k, l, t]) => { const c = el('th', t === 'n' ? 'r' : ''); c.scope = 'col'; const b = el('button', '', l); b.type = 'button'; if (l === 'PF') b.setAttribute('aria-label', (k[0] === 'd' ? 'Two years' : 'Evaluation') + ', profit factor');
      b.addEventListener('click', () => { if (key === k) dir = -dir; else { key = k; dir = 1; } draw(); track('explorer_use', { part: 'variants' }, 'x-v'); }); c.append(b); H.append(c); });
    const Q = $('#ex-q'), S = ['market', 'family', 'bar_minutes', 'version'].map(k => [k, $('#ex-' + k)]), G = $('#ex-stage');
    const stage = { d: v => v.profitable_dev === 'no', e: v => v.outcome === 'lost in evaluation', b: v => v.profitable_both === 'yes', s: v => v.shortlisted === 'yes', p: v => v.outcome === 'passed every applicable test', o: v => v.earlier_years_check === 'pass', f: v => !NA(v.forward_group) };
    function detail(v) {
      const w = el('div', 'ex-d'), g = el('dl', 'df2'); const add = (a, b) => { const x = el('div'); x.append(el('dt', '', a), el('dd', '', b)); g.append(x); };
      add('Family', v.family); add('Two years, trades', v.dev_trades.toLocaleString('en-US')); add('Two years, win rate', pc(v.dev_win_rate_pct)); add('First year, net', usd(v.dev_year1_net_usd)); add('Second year, net', usd(v.dev_year2_net_usd)); add('Two years, drawdown', usd(v.dev_max_drawdown_usd));
      add('Evaluation starts', new Date(v.eval_start + 'T00:00Z').toLocaleDateString('en-GB', { day: 'numeric', month: 'long', year: 'numeric', timeZone: 'UTC' })); add('Evaluation, win rate', pc(v.eval_win_rate_pct)); add('Evaluation, drawdown', usd(v.eval_max_drawdown_usd));
      if (v.eval_trades_before_start > 0) add('Removed trades before the stated start', `${v.eval_trades_before_start}, net ${usd(v.eval_net_before_start_usd)}`);
      [['2021_22', '2021 to 22'], ['2022_23', '2022 to 23'], ['2023_24', '2023 to 24']].forEach(([k, l]) => add(l + ', net', `${usd(v['earlier_' + k + '_net_usd'])}, ${v['earlier_' + k + '_trades']} trades`)); add('Check on earlier years', cap(v.earlier_years_check) + (v.earlier_years_seen === 'yes' ? ', years seen before' : ''));
      add('Earlier look by the author', cap(v.prior_exposure)); if (!NA(v.outcome_detail)) add('Reason', cap(v.outcome_detail)); if (!NA(v.forward_group)) add('Verdict', v.forward_group === 'qualified' ? 'Qualifies' : 'Does not qualify, runs for comparison');
      w.append(g);
      if (v.shortlisted === 'yes') { const p = el('p', 'ex-r'); p.append(el('b', '', 'Robustness tests'));
        [['Higher costs', v.cost_test, usd(v.net_double_slippage_usd)], ['Random entry', v.random_entry_test, 'beats ' + pc(v.random_entry_beaten_pct)], ['Nearby settings', v.neighbour_test, NA(v.neighbours_tested) ? '' : `${v.neighbours_profitable} of ${v.neighbours_tested}`], ['Monte Carlo', v.monte_carlo_test, pc(v.mc_target_first_pct) + ' reach the target'], ['Correlation', v.correlation_test, fx(2)(v.max_correlation)]].forEach(([a, r, x]) => p.append(chip(r, `${a}: ${r}${x ? ', ' + x : ''}`)));
        w.append(p); } else w.append(el('p', 'st-n', 'Not tested for robustness. Only the 54 shortlisted variants were.'));
      if (!NA(v.paired_variant_id)) { const o = by[v.paired_variant_id]; w.append(el('h4', '', 'Original against optimized'), v.version === 'original' ? cmp(v, o) : cmp(o, v)); }
      return w;
    }
    function rows() {
      const s = Q.value.trim().toLowerCase().split(/\s+/).filter(Boolean);
      const q = V.filter(v => s.every(x => v.q.includes(x)) && S.every(([k, c]) => !c.value || String(v[k]) === c.value) && (!G.value || stage[G.value](v)));
      return q.sort((a, b) => { const x = a[key], y = b[key]; if (NA(x) || NA(y)) return NA(x) - NA(y) || (a.id < b.id ? -1 : 1); return (x < y ? -1 : x > y ? 1 : 0) * dir || (a.id < b.id ? -1 : 1); });
    }
    function draw() {
      const q = rows(), n = all ? q.length : Math.min(q.length, innerWidth < 761 ? 8 : 20); B.textContent = '';
      [...H.cells].forEach((c, i) => C[i][0] === key ? c.setAttribute('aria-sort', dir > 0 ? 'ascending' : 'descending') : c.removeAttribute('aria-sort'));
      cnt.textContent = q.length === V.length ? `${V.length} variants` : q.length ? `${q.length} of ${V.length} variants` : 'No variant fits these filters.';
      more.hidden = n >= q.length; more.textContent = `Show all ${q.length}`;
      q.slice(0, n).forEach(v => {
        const r = B.insertRow(); r.className = 'ex-row';
        C.forEach(([k, l, t, f], i) => {
          const c = i ? el('td', t === 'n' ? 'r' : '') : el('th'); c.dataset.l = k === 'dev_profit_factor' || k === 'eval_profit_factor' ? 'Profit factor' : l;
          if (!i) { c.scope = 'row'; const b = el('button', 'ex-o', v.id); b.type = 'button'; b.setAttribute('aria-expanded', 'false'); b.setAttribute('aria-label', `${v.id} ${v.strategy}, details`); c.append(b); }
          else { c.textContent = f ? f(v[k]) : v[k]; if (/net_usd$/.test(k) && v[k] < 0) c.classList.add('neg'); }
          r.append(c);
        });
        r.addEventListener('click', e => { if (String(getSelection())) return; const b = $('.ex-o', r), o = b.getAttribute('aria-expanded') === 'true'; b.setAttribute('aria-expanded', !o);
          if (o) r.nextSibling.remove(); else { const x = document.createElement('tr'); x.className = 'ex-x'; const c = x.insertCell(); c.colSpan = C.length; c.append(detail(v)); r.after(x); track('explorer_use', { part: 'variants' }, 'x-v'); } });
      });
    }
    let t; Q.addEventListener('input', () => { clearTimeout(t); t = setTimeout(() => { draw(); track('explorer_use', { part: 'variants' }, 'x-v'); }, 120); });
    [...S.map(s => s[1]), G].forEach(c => c.addEventListener('change', () => { draw(); track('explorer_use', { part: 'variants' }, 'x-v'); }));
    more.addEventListener('click', () => { const i = B.rows.length; all = true; draw(); const b = B.querySelectorAll('.ex-o')[i]; if (b) b.focus({ preventScroll: true }); });
    $('#ex-r').addEventListener('click', () => { Q.value = ''; S.forEach(s => s[1].value = ''); G.value = ''; key = 'id'; dir = 1; all = false; draw(); Q.focus(); });
    draw();
  }

  function chip(r, x) { const c = el('span', 'rc ' + ({ pass: 'ok', fail: 'no', inconclusive: 'mid' }[r] || 'na')); const i = el('i'); i.setAttribute('aria-hidden', 'true'); c.append(i, x); return c; }

  function lab(V) {
    const box = $('.lb'); if (!box) return; const D = JSON.parse(box.dataset.desc), R = $('.lb-rows'), ctl = $('.lb-ctl'), P = $('.lb-p');
    const line = (v, r, val, bar, lab) => { const x = el('div', 'lr'); const n = el('span', 'lr-n'); n.append(el('b', '', v.id), ' ' + v.strategy, el('small', '', `${v.market}, ${v.bar_minutes} min`)); x.append(n, bar, el('span', 'lr-v', val), chip(r, cap(r))); if (lab) x.title = lab; return x; };
    const share = (v, k, n, mark) => { const b = el('span', 'lr-b'); b.setAttribute('aria-hidden', 'true'); const i = el('i'); i.style.width = Math.min(100, v / k * 100) + '%'; b.append(i); if (mark != null) { const m = el('u'); m.style.left = mark / k * 100 + '%'; b.append(m); } return b; };
    const S = { base: ['Standard costs', 'dev_net_usd'], dbl: ['Double slippage, fees +50%', 'net_double_slippage_usd'], tri: ['Triple slippage, fees +50%', 'net_triple_slippage_usd'] };
    const all = V.flatMap(v => Object.values(S).map(s => v[s[1]])), lo = Math.min(...all), hi = Math.max(...all);
    function costs(k) {
      const c = S[k][1], q = V.slice().sort((a, b) => b.dev_net_usd - a.dev_net_usd), pos = V.filter(v => v[c] > 0).length, sum = V.reduce((a, v) => a + v[c], 0);
      ctl.textContent = ''; const g = el('div', 'seg'); g.setAttribute('role', 'group'); g.setAttribute('aria-label', 'Cost level');
      Object.entries(S).forEach(([i, s]) => { const b = el('button', '', s[0]); b.type = 'button'; b.setAttribute('aria-pressed', i === k); b.addEventListener('click', () => { costs(i); $$('button', ctl).find(z => z.getAttribute('aria-pressed') === 'true').focus(); track('explorer_use', { part: 'lab' }, 'x-l'); }); g.append(b); });
      const o = el('p', 'lb-o'); o.setAttribute('role', 'status'); o.append(el('b', '', `${pos} of 54`), ' still in profit. All 54 added together: ' + usd(sum) + '.'); ctl.append(g, o);
      R.textContent = ''; const z = -lo / (hi - lo) * 100;
      q.forEach(v => { const b = el('span', 'lr-b dv'); b.setAttribute('aria-hidden', 'true'); const m = el('u'); m.style.left = z + '%'; const i = el('i', v[c] < 0 ? 'neg' : ''); const w = Math.abs(v[c]) / (hi - lo) * 100; i.style.left = (v[c] < 0 ? z - w : z) + '%'; i.style.width = Math.max(.4, w) + '%'; b.append(i, m); R.append(line(v, v[c] > 0 ? 'pass' : 'fail', usd(v[c]), b)); });
      R.append(el('p', 'st-n', 'Net profit over the two development years, one contract. Only these three cost levels were calculated. The pass rule uses double slippage.'));
    }
    const list = (key, val, bar, sort, foot, count) => { ctl.textContent = ''; const o = el('p', 'lb-o'); o.append(...count()); ctl.append(o); R.textContent = ''; V.slice().sort(sort).forEach(v => R.append(line(v, v[key], val(v), bar(v)))); R.append(el('p', 'st-n', foot)); };
    const n = (k, r) => V.filter(v => v[k] === r).length, B = x => el('b', '', x);
    const draw = { cost: () => costs('base'),
      rand: () => list('random_entry_test', v => pc(v.random_entry_beaten_pct), v => share(v.random_entry_beaten_pct, 100, 0, 95), (a, b) => b.random_entry_beaten_pct - a.random_entry_beaten_pct, 'Share of random simulations that each variant beat. The mark is the 95% pass level. The settings were chosen on the same two years, so this is a low bar.', () => [B(`${n('random_entry_test', 'pass')} of 36`), ' beat at least 95% of random entries.']),
      nb: () => { const s = v => NA(v.neighbours_tested) ? -1 : v.neighbours_profitable / v.neighbours_tested * 100; list('neighbour_test', v => NA(v.neighbours_tested) ? 'NA' : `${v.neighbours_profitable} of ${v.neighbours_tested}`, v => share(Math.max(0, s(v)), 100, 0, 60), (a, b) => s(b) - s(a), 'Share of nearby settings that made money. The mark is the 60% pass level.', () => [B('7 of 12 optimized'), ' variants failed, against ', B('3 of 21 originals'), '.']); },
      mc: () => list('monte_carlo_test', v => pc(v.mc_target_first_pct), v => { const b = share(v.mc_target_first_pct, 100, 0, 60); const w = el('i', 'neg2'); w.style.width = v.mc_loss_first_pct + '%'; b.append(w); return b; }, (a, b) => b.mc_target_first_pct - a.mc_target_first_pct, 'Teal: share of runs that gain $3,000 before losing $2,000. Red, from the right: share that lose $2,000 first. The space between is runs that reach neither within two years. The mark is the 60% pass level.', () => [B(`${n('monte_carlo_test', 'pass')} passed`), `, ${n('monte_carlo_test', 'inconclusive')} were inconclusive and ${n('monte_carlo_test', 'fail')} failed. Inconclusive means at least 80% of runs ended in profit, but too few reached $3,000.`]),
      corr: () => list('correlation_test', v => fx(2)(v.max_correlation), v => share(v.max_correlation, 1, 0, .5), (a, b) => b.max_correlation - a.max_correlation, 'Highest daily correlation with another shortlisted variant, days without a trade counted as zero. The mark is 0.5. All seven that failed are kernel bands on neighbouring bar sizes.', () => [B(`${n('correlation_test', 'fail')} of 36`), ' moved closely with another one.']) };
    tabs($('.lb-tabs'), t => { const k = t.dataset.lab; P.setAttribute('aria-labelledby', t.id); $('.lb-d').textContent = D[k]; draw[k](); track('explorer_use', { part: 'lab' }, 'x-l'); });
    costs('base');
  }
})();
