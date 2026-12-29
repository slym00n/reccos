// Three effects adapted from React Bits (https://reactbits.dev, (c) 2026 David Haz, MIT + Commons Clause: fine to use as
// part of a site, not to resell or repackage as components): RotatingText, CountUp and TearTicket. Theirs are React
// components on the motion library; these are the same ideas in plain JS, on reccos' own curves, so the page needs neither.
// Reduce Motion: the words, counts and ticket all rest.
Object.assign(Component.prototype, {
  fx(d) {
    this.words(d);
    this.rolls();
    this.tear();
  },

  // RotatingText: the headline's last line tries a few answers, a letter at a time, once, and rests on "to eat." again.
  words(d) {
    const w = this.$('.h1 .rw');
    if (!w || this.rm) return;
    const list = (w.getAttribute('data-words') || '').split('|').filter(Boolean), rest = w.textContent;
    if (!list.length) return;
    list.push(rest);
    const chars = (t) => {
      const line = document.createElement('span');
      line.className = 'rw-l';
      Array.from(t).forEach((c, i) => {
        const s = document.createElement('span');
        s.textContent = c === ' ' ? '\u00a0' : c;
        s.style.setProperty('--i', i);
        line.appendChild(s);
      });
      return line;
    };
    let vis = true, k = 0;
    const o = this.io((es) => es.forEach((en) => { vis = en.isIntersecting; }));
    if (o) o.observe(w);
    const HOLD = 1900;
    const next = () => {
      if (!vis || document.hidden) { this.later(next, 600); return; }
      const now = chars(w.textContent.replace(/\u00a0/g, ' ')), then = chars(list[k]);
      w.textContent = '';
      w.appendChild(now);
      void w.offsetWidth;
      now.classList.add('go');
      const gone = 220 + (now.children.length - 1) * 18;
      this.later(() => {
        then.classList.add('come');
        w.textContent = '';
        w.appendChild(then);
      }, gone);
      k += 1;
      if (k < list.length) this.later(next, gone + HOLD);
      else this.later(() => { w.textContent = rest; }, gone + 900);
    };
    this.later(next, d + 3000);
  },

  // CountUp: the hero's counts roll up like an odometer as they land, the ones column furthest, then turn back into text.
  rolls() {
    const f = this.$('.hero .facts');
    if (!f || this.rm) return;
    const bs = this.$$('b', f).map((b) => [b, b.textContent]);
    bs.forEach(([b, t]) => {
      const n = t.replace(/\D/g, '').length;
      let c = 0;
      b.innerHTML = '<span class="srx"></span><span class="od" aria-hidden="true"></span>';
      b.firstChild.textContent = t;
      Array.from(t).forEach((ch) => {
        const s = document.createElement('span');
        if (/\d/.test(ch)) {
          const turns = Math.max(0, 2 - (n - 1 - c)), end = turns * 10 + Number(ch);
          s.className = 'od-c';
          s.style.setProperty('--n', end);
          s.style.setProperty('--c', c);
          s.innerHTML = '<i>' + Array.from({ length: end + 1 }, (_, i) => '<u>' + (i % 10) + '</u>').join('') + '</i>';
          c += 1;
        } else s.textContent = ch;
        b.lastChild.appendChild(s);
      });
    });
    this.heroFacts = () => {
      this.later(() => f.classList.add('roll'), 120);
      this.later(() => { f.classList.remove('roll'); bs.forEach(([b, t]) => { b.textContent = t; }); }, 1400);
    };
  },

  // TearTicket: the closing ticket's stub tears off along its perforation, by dragging it or with a tap, and tearing it is
  // what gets the app. The link underneath stays a plain link: a new-tab click, the keyboard and Reduce Motion just follow it.
  tear() {
    const a = this.$('.end .tix'), src = a && a.querySelector('.tix-in');
    if (!src) return;
    const S = 88, R = 18, NOTCH = 10, HOLE = 6, SLIT = 1.5, HOLES = 7, LIMIT = 24 * Math.PI / 180, STRETCH = 13, DRAG = 0.4;
    const clamp = (v, lo, hi) => Math.min(hi, Math.max(lo, v)), f = (n) => n.toFixed(2);
    const NS = 'http://www.w3.org/2000/svg';
    const body = document.createElement('span'), stub = document.createElement('span'), fib = document.createElementNS(NS, 'svg');
    body.className = 'tt-p'; stub.className = 'tt-p tt-s'; fib.setAttribute('class', 'tt-f'); fib.setAttribute('aria-hidden', 'true');
    const twin = src.cloneNode(true);
    // Each half has a glow of its own, under both, that goes where its half goes: it shows through the punched notches and tears,
    // where one glow round the whole ticket left them black.
    const gb = document.createElement('span'), gs = document.createElement('span');
    gb.className = gs.className = 'tt-g'; a.appendChild(gb); a.appendChild(gs);
    a.appendChild(body); body.appendChild(src); a.appendChild(fib); a.appendChild(stub); stub.appendChild(twin);
    a.classList.add('tt');
    a.setAttribute('draggable', 'false');
    let W = 0, H = 0, X = 0, br = [];
    const shape = () => {
      const w = src.offsetWidth, h = src.offsetHeight;
      if (!w || (w === W && h === H)) return;
      W = w; H = h; X = W - S;
      const bridge = (H - 2 * NOTCH - HOLES * HOLE) / (HOLES + 1), r = SLIT, n = 'A' + NOTCH + ',' + NOTCH + ' 0 0 0 ', q = 'A' + r + ',' + r + ' 0 0 0 ';
      br = [];
      for (let i = 0; i <= HOLES; i++) { const y = NOTCH + i * (bridge + HOLE); br.push({ y0: y, y1: y + bridge, y: y + bridge / 2 }); }
      // The body's bridges run a hair under the stub, or the page shows through where the two edges meet.
      let b = 'M' + R + ',0L' + (X - NOTCH) + ',0' + n + X + ',' + NOTCH, s = '';
      br.forEach((p, i) => { b += 'H' + f(X + 0.7) + 'V' + f(p.y1) + 'H' + X; if (i < HOLES) b += q + f(X - r) + ',' + f(p.y1 + r) + 'V' + f(p.y1 + HOLE - r) + q + X + ',' + f(p.y1 + HOLE); });
      b += n + (X - NOTCH) + ',' + H + 'L' + R + ',' + H + 'A18,18 0 0 1 0,' + (H - R) + 'L0,' + R + 'A18,18 0 0 1 ' + R + ',0Z';
      s = 'M' + (X + NOTCH) + ',0L' + (W - R) + ',0A18,18 0 0 1 ' + W + ',' + R + 'L' + W + ',' + (H - R) + 'A18,18 0 0 1 ' + (W - R) + ',' + H + 'L' + (X + NOTCH) + ',' + H + n + X + ',' + (H - NOTCH);
      for (let i = HOLES; i >= 0; i--) { s += 'L' + X + ',' + f(br[i].y0); if (i > 0) s += q + f(X + r) + ',' + f(br[i].y0 - r) + 'V' + f(br[i].y0 - HOLE + r) + q + X + ',' + f(br[i].y0 - HOLE); }
      s += n + (X + NOTCH) + ',0Z';
      src.style.clipPath = "path('" + b + "')";
      twin.style.clipPath = "path('" + s + "')";
      gb.style.width = X + 'px'; gs.style.left = X + 'px'; gs.style.width = S + 'px';
      fib.textContent = '';
      br.forEach((p) => { p.el = document.createElementNS(NS, 'path'); fib.appendChild(p.el); });
    };
    shape();
    if (typeof ResizeObserver !== 'undefined') { const ro = new ResizeObserver(shape); ro.observe(a); this._offs.push(() => ro.disconnect()); }
    if (this.rm) return;

    // The stub turns about the far end of the perforation from where it's held. idle | peek | held | free | auto | drop | back
    const s = {};
    const zero = () => { Object.assign(s, { ph: 'idle', th: 0, tv: 0, x: 0, y: 0, vx: 0, vy: 0, spin: 0, fade: 1, age: 0, bx: 0, bv: 0, sign: 1, hy: H - NOTCH, id: null, moved: false, out: br.map(() => false), raf: 0 }); };
    zero();
    const paint = () => {
      stub.style.transformOrigin = X + 'px ' + s.hy + 'px';
      stub.style.transform = 'translate(' + f(s.x) + 'px,' + f(s.y) + 'px) rotate(' + f(s.th * s.sign * 180 / Math.PI) + 'deg)';
      stub.style.opacity = s.fade;
      gs.style.transformOrigin = '0px ' + s.hy + 'px'; gs.style.transform = stub.style.transform; gs.style.opacity = s.fade;
      gb.style.transform = body.style.transform = 'translateX(' + f(s.bx) + 'px)';
      const c = Math.cos(s.th * s.sign), n = Math.sin(s.th * s.sign);
      br.forEach((p, i) => {
        const dy = p.y - s.hy, tx = X - dy * n + s.x, ty = s.hy + dy * c + s.y, g = Math.hypot(tx - X - s.bx, ty - p.y);
        const on = !s.out[i] && g > 0.35 && s.ph !== 'idle';
        p.el.style.opacity = on ? 1 : 0;
        if (on) { p.el.setAttribute('d', 'M' + f(X + s.bx) + ',' + f(p.y) + 'Q' + f((X + s.bx + tx) / 2) + ',' + f((p.y + ty) / 2 + g * 0.16) + ' ' + f(tx) + ',' + f(ty)); p.el.style.strokeWidth = f(3.4 - 2.2 * clamp(g / STRETCH, 0, 1)); }
      });
    };
    const snap = () => {
      const slack = Math.hypot(s.x, s.y);
      let left = 0;
      br.forEach((p, i) => {
        if (s.out[i]) return;
        if (2 * Math.abs(p.y - s.hy) * Math.sin(s.th / 2) + slack > STRETCH || s.th >= LIMIT) { s.out[i] = true; s.bv -= 60; } else left += 1;
      });
      return !left;
    };
    let open = false;
    // It goes the moment it's off: the stub falls while the next page loads, so the fall never makes anyone wait.
    const go = () => { if (open) return; open = true; window.location.href = a.href; this.later(() => { open = false; zero(); paint(); a.classList.remove('held', 'torn'); }, 2600); };
    const drop = () => { s.ph = 'drop'; s.age = 0; a.classList.add('torn'); go(); };
    let last = 0;
    const tick = (now) => {
      if (!this._el) return;
      const dt = clamp((now - last) / 1000, 0.001, 0.034), ease = (t) => 1 - Math.exp(-dt / t);
      last = now;
      if (s.ph === 'peek') s.th += (0.085 - s.th) * ease(0.07);
      else if (s.ph === 'held') {
        const at = Math.atan2(s.py - s.hy, s.px - X) - s.a0, want = Math.atan2(Math.sin(at), Math.cos(at)) * s.sign;
        const hold = s.out.filter((o) => !o).length / s.out.length;
        const pull = clamp((s.px - s.sx - 12) / 34, 0, 1) * (LIMIT + 0.05);  // straight out, away from the ticket: all a sideways swipe on a phone can do
        s.th += (clamp(Math.max(want, 0) * (1 - DRAG * hold) + pull, 0, LIMIT + 0.1) - s.th) * ease(0.035);
        s.x += (clamp((s.px - s.sx) * 0.05, -1, 4) - s.x) * ease(0.05);
        if (snap()) { s.ph = 'free'; s.bv -= 90; }
      } else if (s.ph === 'auto') {
        s.tv += 150 * dt; s.th += s.tv * dt * 0.35;
        if (snap()) { s.vx = 170; s.vy = -190; s.spin = 2.6; s.bv -= 90; drop(); }
      } else if (s.ph === 'free') {
        const c = Math.cos(s.th * s.sign), n = Math.sin(s.th * s.sign), gx = s.gx - X, gy = s.gy - s.hy;
        s.x += (s.px - X - (gx * c - gy * n) - s.x) * ease(0.045);
        s.y += (s.py - s.hy - (gx * n + gy * c) - s.y) * ease(0.045);
        s.th += (LIMIT * 0.55 - s.th) * ease(0.12);
      } else if (s.ph === 'drop') {
        s.age += dt; s.vy += 2000 * dt; s.x += s.vx * dt; s.y += s.vy * dt; s.th += s.spin * dt;
        if (s.age > 0.16) s.fade = clamp(1 - (s.age - 0.16) / 0.36, 0, 1);
        if (!s.fade) s.ph = 'gone';
      } else if (s.ph === 'back') {
        s.tv += (-300 * s.th - 20 * s.tv) * dt; s.th += s.tv * dt; s.x += -s.x * ease(0.07); s.y += -s.y * ease(0.07);
        if (Math.abs(s.th) < 0.001 && Math.abs(s.tv) < 0.02) { zero(); a.classList.remove('held'); paint(); return; }
      }
      s.bv += (-520 * s.bx - 30 * s.bv) * dt; s.bx += s.bv * dt;
      paint();
      if (s.ph === 'gone' && Math.abs(s.bx) < 0.05) { s.raf = 0; return; }
      s.raf = requestAnimationFrame(tick);
    };
    const run = () => { if (s.raf) return; last = performance.now(); s.raf = requestAnimationFrame(tick); };
    this._offs.push(() => cancelAnimationFrame(s.raf));
    const local = (e) => { const r = a.getBoundingClientRect(); return [e.clientX - r.left - r.width / 2 + W / 2, e.clientY - r.top - r.height / 2 + H / 2]; };
    // Under a mouse the ticket has already straightened (tixJelly): held, it stays straight rather than jumping back to its tilt.
    let mouse = false;
    const hold = () => { a.classList.add('held'); if (mouse) a.classList.add('flat'); };
    const busy = () => ['held', 'free', 'auto', 'drop', 'gone'].includes(s.ph);

    // It shows it tears: the stub lifts under a mouse, and once each time the ticket hops. Not on a phone, where two moves
    // at once looked jerky: there the ticket hops whole.
    const peek = () => { if (!busy()) { s.ph = 'peek'; run(); } };
    const rest = () => { if (s.ph === 'peek') { s.ph = 'back'; run(); } };
    this.on(a, 'pointerenter', (e) => { if (e.pointerType === 'mouse') peek(); });
    this.on(a, 'pointerleave', () => { a.classList.remove('flat'); rest(); });
    const touch = window.matchMedia('(hover: none)').matches;
    const hop = () => touch || this.later(() => { peek(); this.later(() => { if (!a.matches(':hover')) rest(); }, 420); }, 3000);
    this.on(a, 'animationstart', (e) => { if (e.target === a && /^tixBounce/.test(e.animationName)) this.later(hop, 1); });
    this.on(a, 'animationiteration', (e) => { if (e.target === a && /^tixBounce/.test(e.animationName)) hop(); });

    this.on(a, 'dragstart', (e) => e.preventDefault());
    this.on(a, 'pointerdown', (e) => {
      if (e.button || busy()) return;
      s.moved = false; mouse = e.pointerType === 'mouse';
      const [x, y] = local(e);
      if (x < X - 6) return;
      try { a.setPointerCapture(e.pointerId); } catch (err) {}
      const keep = s.raf; zero(); s.raf = keep;
      hold();
      Object.assign(s, { id: e.pointerId, ph: 'held', px: x, py: y, sx: x, sy: y, gx: x, gy: y, pvx: 0, pvy: 0, pt: performance.now() });
      const top = y < H / 2;
      s.sign = top ? 1 : -1; s.hy = top ? H - NOTCH : NOTCH;
      s.a0 = Math.atan2(y - s.hy, x - X);
      run();
    });
    this.on(a, 'pointermove', (e) => {
      if (s.id !== e.pointerId) return;
      const [x, y] = local(e), now = performance.now(), dt = Math.max(0.004, (now - s.pt) / 1000);
      s.pvx += ((x - s.px) / dt - s.pvx) * 0.35; s.pvy += ((y - s.py) / dt - s.pvy) * 0.35;
      s.pt = now; s.px = x; s.py = y;
      if (Math.hypot(x - s.sx, y - s.sy) > 6) s.moved = true;
    });
    const up = (e) => {
      if (s.id !== e.pointerId) return;
      s.id = null;
      if (s.ph === 'free' && e.type === 'pointerup') {
        s.vx = clamp(s.pvx, -900, 900); s.vy = clamp(s.pvy, -900, 700); s.spin = clamp(s.vx * 0.004, -5, 5) + 1.2 * s.sign;
        drop();
      } else if (s.ph === 'held' || s.ph === 'free') s.ph = 'back';
      run();
    };
    this.on(a, 'pointerup', up);
    this.on(a, 'pointercancel', up);
    // A tap or click anywhere on it tears it, then goes. After a drag, the drag has already decided.
    this.on(a, 'click', (e) => {
      if (e.metaKey || e.ctrlKey || e.shiftKey || e.altKey || !e.detail) return;
      e.preventDefault();
      if (s.moved) { s.moved = false; return; }
      if (busy()) return;
      const keep = s.raf; zero(); s.raf = keep;
      hold();
      s.ph = 'auto'; run();
    });
    // Back from the invite page: a whole ticket again.
    this.on(window, 'pageshow', (e) => { if (e.persisted) { cancelAnimationFrame(s.raf); open = false; zero(); a.classList.remove('held', 'torn'); paint(); } });
  },
});
