/* Kernel Regression Bands [Badr Edge], band tests. Same defaults and rules as the published v1.1 script:
   bandwidth 8, window 60, average error 60, outer band 3x, follow 8 closed bars, kept going = 1.0x average error past the touched band.
   Input: raw feed bars sorted by time, the last one still open. Output: kernel values and the list of tests. */
function kbCore(B) {
  var BW = 8, WIN = 60, ERRN = 60, M2 = 3, RET = 8, KEEP = 1, n = B.length;
  var w = [], ws = 0, i, j;
  for (j = 0; j < WIN; j++) { w.push(Math.exp(-(j * j) / (2 * BW * BW))); ws += w[j]; }
  var k = new Array(n).fill(null), err = new Array(n).fill(null), up = new Array(n).fill(null), dn = new Array(n).fill(null);
  for (i = WIN; i < n; i++) { var s = 0; for (j = 0; j < WIN; j++) s += B[i - j].c * w[j]; k[i] = s / ws; }
  var run = 0, cnt = 0;
  for (i = 0; i < n; i++) {
    var d = k[i] === null ? null : Math.abs(B[i].c - k[i]);
    if (d !== null) { run += d; cnt++; }
    if (i - ERRN >= 0 && k[i - ERRN] !== null) { run -= Math.abs(B[i - ERRN].c - k[i - ERRN]); cnt--; }
    if (cnt === ERRN) { err[i] = run / ERRN; up[i] = k[i] + M2 * err[i]; dn[i] = k[i] - M2 * err[i]; }
  }
  var tests = [], pend = [];
  for (i = 1; i < n - 1; i++) {                         /* closed bars only: the last bar is still open */
    var gap = B[i].t - B[i - 1].t > 300;
    for (var p = pend.length - 1; p >= 0; p--) {
      var t = pend[p];
      if (gap) { t.out = 'void'; pend.splice(p, 1); continue; }
      var back = B[i].l <= k[i] && B[i].h >= k[i];
      if (!back && !t.kept && ((t.side === 1 && B[i].h >= t.lvl + KEEP * t.er) || (t.side === -1 && B[i].l <= t.lvl - KEEP * t.er))) t.kept = true;
      var used = i - t.i;
      if (back || used >= RET) { t.out = back ? 'back' : (t.kept ? 'kept' : 'stalled'); t.used = used; t.endT = B[i].t + 300; pend.splice(p, 1); }
    }
    if (up[i] === null || up[i - 1] === null || gap) continue;
    var tu = B[i].h >= up[i] && B[i - 1].h < up[i - 1], td = B[i].l <= dn[i] && B[i - 1].l > dn[i - 1];
    if (tu || td) { var nt = { i: i, t: B[i].t, side: tu ? 1 : -1, lvl: tu ? up[i] : dn[i], er: err[i], kept: false, out: null }; tests.push(nt); pend.push(nt); }
  }
  var last = n - 1, open = null;
  pend.forEach(function (t) { t.used = last - t.i - 1; if (!open || t.t > open.t) open = t; });   /* closed bars since the touch */
  var done = tests.filter(function (t) { return t.out && t.out !== 'void'; });
  return { k: k, up: up, dn: dn, tests: tests, open: open, done: done, RET: RET, kLive: k[last] };
}
