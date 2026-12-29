// The cards, alive. Adapted from React Bits (credit and licence in fx.js): TiltedCard, SpotlightCard and BounceCards, in
// plain JS and set to the app's own numbers where it has them. Everything moves by transform only, and rests when off screen.
// Reduce Motion: all at rest.
Object.assign(Component.prototype, {
  cardsFx() {
    if (this.rm) return;
    this.root.classList.add('cfx');
    this.tilt();
    this.turn();
    this.deal();
    this.lean();
  },

  // TiltedCard, for the phones: on a wide window each one turns a little to face the mouse while its section is under it, and
  // springs back when the mouse leaves. It reads as a thing on the page, not a picture.
  turn() {
    let mq = null;
    try { mq = window.matchMedia('(hover:hover) and (pointer:fine) and (min-width:1001px)'); } catch (e) {}
    if (!mq) return;
    this.$$('.hero, .askw, .mine').forEach((sec) => {
      const p = sec.querySelector('.sort > .phone, .ask > .phone, .pinside .phone');
      if (!p) return;
      const s = { x: 0, y: 0, vx: 0, vy: 0, tx: 0, ty: 0, raf: 0, t: 0 };
      const tick = (now) => {
        const dt = Math.min(0.034, Math.max(0.001, (now - s.t) / 1000)), k = 90, d = 15;
        s.t = now;
        s.vx += ((s.tx - s.x) * k - s.vx * d) * dt; s.x += s.vx * dt;
        s.vy += ((s.ty - s.y) * k - s.vy * d) * dt; s.y += s.vy * dt;
        const still = Math.abs(s.tx - s.x) + Math.abs(s.ty - s.y) + Math.abs(s.vx) + Math.abs(s.vy) < 0.004;
        if (still && !s.tx && !s.ty) { s.raf = 0; p.style.transform = ''; return; }
        p.style.transform = 'perspective(1300px) rotateX(' + (-s.y * 3).toFixed(2) + 'deg) rotateY(' + (s.x * 5).toFixed(2) + 'deg)';
        s.raf = still ? 0 : requestAnimationFrame(tick);
      };
      const wake = () => { if (!s.raf) { s.t = performance.now(); s.raf = requestAnimationFrame(tick); } };
      this._offs.push(() => cancelAnimationFrame(s.raf));
      this.on(sec, 'pointermove', (e) => {
        if (!mq.matches) { if (s.tx || s.ty) { s.tx = 0; s.ty = 0; wake(); } return; }  // made narrow: the layout places the phone
        const b = p.parentElement.getBoundingClientRect(), w = p.offsetWidth;
        const cx = b.left + p.offsetLeft - (p.offsetParent === p.parentElement ? 0 : p.parentElement.offsetLeft) + w / 2, cy = b.top + b.height / 2;
        s.tx = Math.max(-1, Math.min(1, (e.clientX - cx) / 620)); s.ty = Math.max(-1, Math.min(1, (e.clientY - cy) / 420));
        wake();
      }, { passive: true });
      this.on(sec, 'pointerleave', () => { s.tx = 0; s.ty = 0; wake(); });
    });
  },

  // TiltedCard and SpotlightCard: under a mouse, a card with photos (a creator's, On this week's) turns towards the pointer,
  // and a creator card's own colour follows. Springs back upright when the mouse leaves. Not Just opened's boards: they have their
  // swing, and one card makes one move.
  tilt() {
    let fine = false;
    try { fine = window.matchMedia('(hover:hover) and (pointer:fine)').matches; } catch (e) {}
    if (!fine) return;
    const MAX = 5;
    this.$$('.cards .cc, .hrail .hcard').forEach((c) => {
      const s = { x: 0, y: 0, vx: 0, vy: 0, tx: 0, ty: 0, gx: 0, gy: 0, wx: 0, wy: 0, z: 0, over: false, late: false, raf: 0, t: 0 };
      const put = () => {
        c.style.setProperty('--rx', (-s.y * MAX).toFixed(2) + 'deg');
        c.style.setProperty('--ry', (s.x * MAX).toFixed(2) + 'deg');
        c.style.setProperty('--lz', s.z.toFixed(3));
        c.style.setProperty('--gx', s.gx.toFixed(1) + '%');
        c.style.setProperty('--gy', s.gy.toFixed(1) + '%');
      };
      const tick = (now) => {
        if (!this._el) return;
        const dt = Math.min(0.034, Math.max(0.001, (now - s.t) / 1000)), k = 170, d = 17, e = 1 - Math.exp(-dt / 0.12);
        s.t = now;
        s.vx += ((s.tx - s.x) * k - s.vx * d) * dt; s.x += s.vx * dt;
        s.vy += ((s.ty - s.y) * k - s.vy * d) * dt; s.y += s.vy * dt;
        s.gx += (s.wx - s.gx) * e; s.gy += (s.wy - s.gy) * e; s.z += ((s.over ? 1 : 0) - s.z) * e;
        put();
        const still = Math.abs(s.tx - s.x) + Math.abs(s.ty - s.y) + Math.abs(s.vx) + Math.abs(s.vy) < 0.006 && Math.abs(s.wx - s.gx) + Math.abs(s.wy - s.gy) < 0.3 && Math.abs((s.over ? 1 : 0) - s.z) < 0.01;
        if (still) { s.raf = 0; if (!s.over) c.classList.remove('tilting'); return; }
        s.raf = requestAnimationFrame(tick);
      };
      const wake = () => { if (!s.raf) { s.t = performance.now(); s.raf = requestAnimationFrame(tick); } };
      this._offs.push(() => cancelAnimationFrame(s.raf));
      // A creator card finishes arriving first, so one that comes up under a resting mouse doesn't jump into place.
      const ready = () => !c.classList.contains('cc') || c.classList.contains('landed');
      this.on(c, 'pointerenter', () => { s.late = !ready(); });
      this.on(c, 'pointermove', (e) => {
        if (e.pointerType !== 'mouse' || !ready() || c.closest('.drag')) return;
        if (!s.over) { s.over = true; if (s.late) s.z = 1; s.late = false; c.classList.add('tilting'); }  // late: hover has already lifted it
        // Measured by its place in the page rather than its turned outline, so the turn can't feed back into itself.
        const p = c.parentNode, b = p.getBoundingClientRect(), own = c.offsetParent === p;
        const left = b.left + c.offsetLeft - (own ? 0 : p.offsetLeft) - p.scrollLeft, top = b.top + c.offsetTop - (own ? 0 : p.offsetTop);
        const u = Math.min(1, Math.max(0, (e.clientX - left) / c.offsetWidth)), v = Math.min(1, Math.max(0, (e.clientY - top) / c.offsetHeight));
        s.tx = u * 2 - 1; s.ty = v * 2 - 1; s.wx = u * 100; s.wy = v * 100;
        wake();
      });
      this.on(c, 'pointerleave', () => { if (!s.over) return; s.over = false; s.tx = s.ty = s.wx = s.wy = 0; wake(); });
    });
  },

  // BounceCards: a creator's three dishes are dealt from one pile as their card arrives (on a phone, as each is swiped to),
  // and the Guide's deck fans out once it's on screen, as the deck at the end of a creator's Guide does in the app.
  deal() {
    const els = this.$$('.cards .cc, .gcon');
    const go = (e) => { if (e.classList.contains('dealt')) return; e.classList.add('dealt'); this.later(() => e.classList.add('landed'), 640); };
    const o = this.io((es) => es.forEach((en) => {
      if (!en.isIntersecting) return;
      o.unobserve(en.target);
      this.later(() => go(en.target), en.target.classList.contains('cc') ? 160 + (this.wideCards() ? (+en.target.style.getPropertyValue('--i') || 0) * 60 : 0) : 200);
    }), { threshold: 0.45 });
    if (!o) { els.forEach(go); return; }
    els.forEach((e) => o.observe(e));
  },
  wideCards() { const c = this.$('.cards'); return !!c && c.scrollWidth <= c.clientWidth + 2; },

  // The app's LeanRail: where the creator cards are a row to swipe, they lean with its speed (from the foot, not quite
  // together; 2.5 degrees for the app's 148pt card and less for a wider one, so its ends rise and fall no further) and lift 3px, then spring upright with a little overshoot when it settles.
  lean() {
    const rail = this.$('.cards');
    if (!rail) return;
    const cs = this.$$('.cc', rail), K = [1, 0.82, 1.12];
    let deg = 2.5;
    let last = rail.scrollLeft, at = 0, want = 0, v = 0, raf = 0, t = 0, moved = 0;
    const tick = (now) => {
      if (!this._el) return;
      const dt = Math.min(0.034, Math.max(0.001, (now - t) / 1000));
      t = now;
      const x = rail.scrollLeft, sp = (x - last) / (dt * 60);
      last = x;
      if (Math.abs(sp) > 0.4) { want = Math.max(-1, Math.min(1, sp / 22)); moved = now; } else if (now - moved > 60) want = 0;
      const k = want ? 280 : 190, d = want ? 24 : 13;
      v += ((want - at) * k - v * d) * dt; at += v * dt;
      cs.forEach((c, i) => { c.style.rotate = (at * deg * K[i % 3]).toFixed(3) + 'deg'; c.style.translate = '0 ' + (-3 * Math.min(1, Math.abs(at))).toFixed(2) + 'px'; });
      if (!want && Math.abs(at) < 0.004 && Math.abs(v) < 0.03) { at = v = 0; raf = 0; cs.forEach((c) => { c.style.rotate = ''; c.style.translate = ''; }); return; }
      raf = requestAnimationFrame(tick);
    };
    this._offs.push(() => cancelAnimationFrame(raf));
    this.on(rail, 'scroll', () => {
      if (raf || this.wideCards()) return;
      deg = Math.min(2.5, 2.5 * 148 / (cs[0].offsetWidth || 148));
      t = performance.now() - 16; moved = t; raf = requestAnimationFrame(tick);
    }, { passive: true });
  },
});
