// The logo's eyes look around (Simon, 29 Dec: "i love how the eyes move with the mouse/scroll"): towards the mouse, or on a
// phone the way you're scrolling, then back to the logo as drawn. The same function is on every page: here for the home page
// and the four document pages, and pasted into site/profile.html and site/join/index.html. Change one, change all.
// find: the logos on the page now. cut: the openings that move inside each eye.
function lookAround(find, cut) {
  const mq = (q) => { try { return window.matchMedia(q).matches; } catch (e) { return false; } };
  if (mq('(prefers-reduced-motion: reduce)')) return;
  const kept = new WeakMap();
  const eyes = () => Array.from(find()).map((s) => {
    if (!kept.has(s)) kept.set(s, { s, x: 0, y: 0, tx: 0, ty: 0, cuts: Array.from(s.querySelectorAll(cut)).map((r) => ({ r, at: r.getAttribute('transform') })) });
    return kept.get(s);
  });
  let raf = 0, back = 0, lastY = window.scrollY;
  const tick = () => {
    raf = 0;
    let on = false;
    eyes().forEach((e) => {
      if (e.x === e.tx && e.y === e.ty) return;
      e.x += (e.tx - e.x) * 0.16; e.y += (e.ty - e.y) * 0.16;
      if (Math.abs(e.tx - e.x) + Math.abs(e.ty - e.y) > 0.4) on = true; else { e.x = e.tx; e.y = e.ty; }
      e.cuts.forEach((c) => c.r.setAttribute('transform', 'translate(' + e.x.toFixed(1) + ' ' + e.y.toFixed(1) + ') ' + c.at));
    });
    if (on) raf = requestAnimationFrame(tick);
  };
  const wake = () => { if (!raf) raf = requestAnimationFrame(tick); };
  const rest = () => { eyes().forEach((e) => { e.tx = 0; e.ty = 0; }); wake(); };
  if (mq('(hover:hover) and (pointer:fine)')) {
    window.addEventListener('pointermove', (p) => {
      eyes().forEach((e) => {
        const b = e.s.getBoundingClientRect();
        if (!b.width || b.bottom < 0 || b.top > window.innerHeight) return;
        const dx = p.clientX - (b.left + b.width * 0.48), dy = p.clientY - (b.top + b.height / 2), d = Math.hypot(dx, dy) || 1, k = Math.min(1, d / 160);
        e.tx = dx / d * k * 26; e.ty = dy / d * k * 40;
      });
      wake();
      clearTimeout(back); back = setTimeout(rest, 1400);
    }, { passive: true });
    document.documentElement.addEventListener('pointerleave', rest);
  } else {
    window.addEventListener('scroll', () => {
      const y = window.scrollY, go = y - lastY;
      lastY = y;
      if (Math.abs(go) < 2) return;
      eyes().forEach((e) => { e.ty = go > 0 ? 40 : -40; });
      wake();
      clearTimeout(back); back = setTimeout(rest, 260);
    }, { passive: true });
  }
}
