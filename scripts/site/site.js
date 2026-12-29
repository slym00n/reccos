// reccos website, hi-fi. The page is static HTML; this class only adds motion and the few interactions.
// Everything is imperative and class-based, so nothing re-renders under the animations.
class Component extends DCLogic {
  constructor(props) {
    super(props);
    this._offs = [];
    this._t = [];
    this.rootRef = (el) => {
      if (el === this._el) return;
      this.down();
      this._el = el || null;
      if (el) {
        el.classList.add('js');
        setTimeout(() => { if (this._el === el) { try { this.up(el); } catch (e) { el.classList.add('rm'); } } }, 0);
      }
    };
  }

  renderVals() { return { rootRef: this.rootRef }; }

  componentWillUnmount() { this.down(); }

  later(fn, ms) {
    const id = setTimeout(() => { this._t = this._t.filter((x) => x !== id); if (this._el) fn(); }, ms);
    this._t.push(id);
    return id;
  }

  on(t, ev, fn, o) { if (!t) return; t.addEventListener(ev, fn, o); this._offs.push(() => t.removeEventListener(ev, fn, o)); }

  down() {
    this._t.forEach((id) => clearTimeout(id));
    this._t = [];
    this._offs.forEach((f) => { try { f(); } catch (e) {} });
    this._offs = [];
    if (this._raf) cancelAnimationFrame(this._raf);
    this._raf = 0;
  }

  $(s, r) { return (r || this.root).querySelector(s); }
  $$(s, r) { return Array.from((r || this.root).querySelectorAll(s)); }
  io(cb, opts) {
    if (typeof IntersectionObserver === 'undefined') return null;
    const o = new IntersectionObserver(cb, opts);
    this._offs.push(() => o.disconnect());
    return o;
  }

  // The page is rebuilt weekly (each rebuild is a Netlify deploy), so its dated parts keep themselves right in between,
  // on Melbourne's day: On this week shows the soonest three Heading to events from today to six days on (none: the
  // block steps out), and an Opens board whose day has come steps out until the next build shows it opened.
  dated() {
    let today = '';
    try {
      today = new Intl.DateTimeFormat('en-CA', { timeZone: 'Australia/Melbourne', year: 'numeric', month: '2-digit', day: '2-digit' }).format(new Date());
    } catch (e) { return; }
    if (!/^\d{4}-\d{2}-\d{2}$/.test(today)) return;
    const t = new Date(today + 'T00:00:00Z');
    t.setUTCDate(t.getUTCDate() + 6);
    const last = t.toISOString().slice(0, 10);
    const hto = this.$('.hto');
    if (hto) {
      let n = 0;
      const seen = new Set();  // one card an event: a Test's later days don't each take a place
      this.$$('.hcard[data-on]', hto).forEach((c) => {
        const on = c.dataset.on;
        const nm = this.$('.hlw', c), k = nm ? nm.textContent : on;
        const show = on >= today && on <= last && n < 3 && !seen.has(k);
        if (show) seen.add(k);
        c.classList.toggle('hc-off', !show);
        if (show) n++;
      });
      hto.classList.toggle('hto-off', !n);
    }
    this.$$('.ob[data-on]').forEach((k) => k.classList.toggle('ob-off', k.dataset.on <= today));
    // When a creator went, on the visitor's day (data.py's ago).
    const M = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'];
    this.$$('[data-ago]').forEach((n) => {
      const at = n.dataset.ago, k = Math.round((new Date(today + 'T00:00:00Z') - new Date(at + 'T00:00:00Z')) / 864e5);
      n.textContent = k <= 0 ? 'today' : k < 7 ? k + 'd ago' : k < 63 ? Math.floor(k / 7) + 'w ago' : M[+at.slice(5, 7) - 1] + (at.slice(0, 4) === today.slice(0, 4) ? '' : ' ' + at.slice(0, 4));
    });
  }

  up(root) {
    this.root = root;
    let rm = false;
    try { rm = window.matchMedia('(prefers-reduced-motion: reduce)').matches; } catch (e) {}
    this.rm = rm;
    if (rm) root.classList.add('rm');
    // On the canvas the board is drawn at full height, so nothing scrolls: loops run on timers instead.
    const se = document.scrollingElement || document.documentElement;
    this.cv = se.scrollHeight <= window.innerHeight + 60 || window.innerHeight > 2400;
    root.classList.toggle('cv', this.cv);
    try { if (/Android/i.test(navigator.userAgent)) root.classList.add('android'); } catch (e) {}
    this.dated();
    this.dealFoodies();
    this.reveal();
    this.header();
    this.blink();
    this.glance();
    const d = this.launch();
    if (this.fx) this.fx(d);  // fx.js: the headline's words, the counts and the ticket
    if (this.cardsFx) this.cardsFx();  // fxcards.js: the cards
    this.hero(d);
    this.sort(d + 1500);
    this.ask2();
    this.cheek();
    this.creators();
    this.steps();
    this.whereto();
    this.spin();
    this.thread();
    this.strip();
    this.rail();
    this.faq();
    this.film();
  }

  // A wide window shows three of the foodies, so each visit deals a different order.
  dealFoodies() {
    const box = this.$('.cards');
    if (!box) return;
    const cs = this.$$('.cc', box);
    for (let i = cs.length - 1; i > 0; i--) { const k = Math.floor(Math.random() * (i + 1)); [cs[i], cs[k]] = [cs[k], cs[i]]; }
    cs.forEach((c, i) => { c.style.setProperty('--i', i); box.appendChild(c); });
  }

  reveal() {
    const els = this.$$('.rv,[data-io]');
    if (this.rm) { els.forEach((e) => e.classList.add('in')); return; }
    const once = this.io((es) => es.forEach((en) => { if (en.isIntersecting) { en.target.classList.add('in'); once.unobserve(en.target); } }), { rootMargin: '0px 0px -12% 0px', threshold: 0.01 });
    if (!once) { els.forEach((e) => e.classList.add('in')); return; }
    els.forEach((e) => once.observe(e));
    // Loops stop when they're off screen.
    const vis = this.io((es) => es.forEach((en) => en.target.classList.toggle('paused', !en.isIntersecting)), { rootMargin: '160px 0px' });
    if (vis) this.$$('[data-loop]').forEach((e) => vis.observe(e));
  }

  header() {
    const root = this.root;
    const f = () => root.classList.toggle('scrolled', (window.scrollY || 0) > 8);
    f();
    this.on(window, 'scroll', f, { passive: true });
    this.$$('a[href^="#"]').forEach((a) => this.on(a, 'click', (e) => {
      const id = a.getAttribute('href').slice(1);
      const t = id && root.querySelector('#' + id);
      if (!t) return;
      e.preventDefault();
      t.scrollIntoView({ behavior: this.rm ? 'auto' : 'smooth', block: 'start' });
    }));
    if (this.cv) return;
    // Arriving at a part of the page (/#creators): the steps' row and the photos move it after the browser has jumped, so go
    // again once everything is in, unless they've already moved the page themselves.
    let t0 = null, moved = false;
    try { t0 = window.location.hash.length > 1 && root.querySelector(window.location.hash); } catch (e) {}
    if (t0) {
      ['wheel', 'touchstart', 'keydown', 'pointerdown'].forEach((n) => this.on(window, n, () => { moved = true; }, { passive: true }));
      const land = () => { if (!moved) t0.scrollIntoView({ behavior: 'instant', block: 'start' }); };
      this.later(land, 60);
      if (document.readyState !== 'complete') this.on(window, 'load', () => this.later(land, 60));
      this.later(land, 900);
    }
    // One Get the app on screen at a time (Web profile: "there's only ever one"): the header's pill steps out while the
    // hero's own is in view (once that has landed) and while the closing ticket is, and comes back in between.
    const pill = this.$('.hd .gta'), big = this.$('.hero .gbig'), tix = this.$('.end .tix');
    if (pill && (big || tix)) {
      let landed = !big, vBig = false, vTix = false;
      const set = () => pill.classList.toggle('away', (landed && vBig) || vTix);
      const gw = () => { const w = pill.offsetWidth; if (w) pill.parentElement.style.setProperty('--gw', w + 'px'); };
      gw(); this.on(window, 'load', gw);
      this.heroGet = () => { landed = true; set(); };
      const po = this.io((es) => es.forEach((en) => {
        if (en.target === big) vBig = en.isIntersecting; else vTix = en.isIntersecting;
        set();
      }), { rootMargin: '-72px 0px 0px 0px' });
      if (po) { if (big) po.observe(big); if (tix) po.observe(tix); }
    }
    const links = this.$$('.nav a');
    const map = new Map();
    links.forEach((a) => { const h = a.getAttribute('href'), s = h[0] === '#' && root.querySelector(h); if (s) map.set(s, a); });
    const top = this.$('.hero');
    if (top) map.set(top, null);
    const spy = this.io((es) => es.forEach((en) => {
      if (!en.isIntersecting) return;
      const a = map.get(en.target);
      links.forEach((l) => l.classList.toggle('on', l === a));
    }), { rootMargin: '-45% 0px -50% 0px' });
    if (spy) map.forEach((a, s) => spy.observe(s));
  }

  // The wordmark blinks now and then, as in the app: shut for 120ms, sometimes twice.
  blink() {
    if (this.rm) return;
    this.$$('svg.wm.live').forEach((s, i) => {
      const shut = (ms) => { s.classList.add('blink'); this.later(() => s.classList.remove('blink'), ms); };
      const loop = (first) => this.later(() => {
        shut(240);
        if (Math.random() < 0.25) this.later(() => shut(200), 420);
        loop(false);
      }, (first ? 2600 + i * 1100 : 7500) + Math.random() * 3000);
      loop(true);
    });
  }

  // The wordmark's eyes look, as the app's marks do: towards the mouse, or on a phone the way you're scrolling, then back.
  glance() {
    if (this.rm || this.cv) return;
    const eyes = this.$$('svg.wm.live').map((s) => ({ s, x: 0, y: 0, tx: 0, ty: 0, cuts: Array.from(s.querySelectorAll('.open')).map((r) => ({ r, at: r.getAttribute('transform') })) }));
    let raf = 0, back = 0, lastY = window.scrollY;
    const tick = () => {
      raf = 0;
      let on = false;
      eyes.forEach((e) => {
        e.x += (e.tx - e.x) * 0.16; e.y += (e.ty - e.y) * 0.16;
        if (Math.abs(e.tx - e.x) + Math.abs(e.ty - e.y) > 0.4) on = true; else { e.x = e.tx; e.y = e.ty; }
        e.cuts.forEach((c) => c.r.setAttribute('transform', 'translate(' + e.x.toFixed(1) + ' ' + e.y.toFixed(1) + ') ' + c.at));
      });
      if (on) raf = requestAnimationFrame(tick);
    };
    const wake = () => { if (!raf) raf = requestAnimationFrame(tick); };
    const rest = () => { eyes.forEach((e) => { e.tx = 0; e.ty = 0; }); wake(); };
    let fine = false;
    try { fine = window.matchMedia('(hover:hover) and (pointer:fine)').matches; } catch (e) {}
    if (fine) {
      this.on(window, 'pointermove', (p) => {
        eyes.forEach((e) => {
          const b = e.s.getBoundingClientRect();
          if (b.bottom < 0 || b.top > window.innerHeight) return;
          const dx = p.clientX - (b.left + b.width * 0.48), dy = p.clientY - (b.top + b.height / 2), d = Math.hypot(dx, dy) || 1, k = Math.min(1, d / 160);
          e.tx = dx / d * k * 26; e.ty = dy / d * k * 40;
        });
        wake();
        clearTimeout(back); back = setTimeout(rest, 1400);  // the mouse stops: back to the logo as drawn
      }, { passive: true });
      this.on(document.documentElement, 'pointerleave', rest);
    } else {
      this.on(window, 'scroll', () => {
        const y = window.scrollY, go = y - lastY;
        lastY = y;
        if (Math.abs(go) < 2) return;
        eyes.forEach((e) => { e.ty = go > 0 ? 40 : -40; });
        wake();
        clearTimeout(back); back = setTimeout(rest, 260);
      }, { passive: true });
    }
  }

  // First visit only: the app's launch (eyes, then the letters slide out from behind them).
  launch() {
    if (this.rm) return 0;
    let seen = false;
    try { seen = window.localStorage.getItem('reccos.web.launch') === '1'; window.localStorage.setItem('reccos.web.launch', '1'); } catch (e) {}
    if (seen && !this.cv) return 0;
    const L = this.$('.launch');
    if (!L) return 0;
    this.root.classList.add('launching');
    this.later(() => L.classList.add('out'), 1300);
    this.later(() => { this.root.classList.remove('launching'); L.classList.remove('out'); }, 1700);
    return 1250;
  }

  // The group chat asks, then the headline lands as the answer.
  hero(d) {
    const h = this.$('.hero');
    if (!h) return;
    const seq = [['.m0', 0], ['.st1', 420], ['.m1', 600], ['.h1', 900], ['.lede', 1010], ['.get', 1120], ['.facts', 1230]];
    // On a phone three dishes are dealt in where the chat would be, and the words follow them sooner.
    const phone = this.dealDishes(h, d + 120);
    seq.forEach(([s, t0]) => {
      const t = phone && t0 >= 900 ? t0 - 560 : t0;
      const e = h.querySelector(s);
      if (!e) return;
      const land = () => { e.classList.add('on'); if (s === '.get' && this.heroGet) this.heroGet(); if (s === '.facts' && this.heroFacts) this.heroFacts(); };
      if (this.rm) land(); else this.later(land, d + 180 + t);
    });
    if (this.rm) return;
    // The group chat repeats: it holds, fades out, then asks again, bubble by bubble.
    const chat = h.querySelector('.chat');
    const parts = [['.m0', 0], ['.st1', 420], ['.m1', 600]].map(([s, t]) => [h.querySelector(s), t]).filter(([e]) => e);
    const HOLD = 6000, OUT = 400, GAP = 700;
    const again = () => {
      if (chat.classList.contains('paused') || document.hidden) { this.later(again, 800); return; }
      parts.forEach(([e]) => e.classList.add('out'));
      this.later(() => {
        parts.forEach(([e]) => e.classList.remove('on', 'out'));
        parts.forEach(([e, t]) => this.later(() => e.classList.add('on'), GAP + t));
        this.later(again, GAP + 600 + HOLD);
      }, OUT);
    };
    this.later(again, d + 180 + 600 + HOLD);
  }

  // The phone hero's three prints: a different three each visit from the pool the build leaves on the page, never two of the
  // same creator's or the same kind of food. Each lands once its photo is in (or after a second). Only phones fetch them.
  dealDishes(h, wait) {
    const box = h.querySelector('.hdish'), src = h.querySelector('.hpool');
    if (!box || !src) return false;
    if (this.root.clientWidth > 700) {
      // Turned or narrowed into a phone's width later: dealt then.
      const late = () => { if (this.root.clientWidth <= 700 && !box.firstChild) this.dealDishes(h, 0); };
      this.on(window, 'resize', late, { passive: true });
      return false;
    }
    let pool = [];
    try { pool = JSON.parse(src.textContent); } catch (e) { return false; }
    for (let i = pool.length - 1; i > 0; i--) { const j = Math.floor(Math.random() * (i + 1)); [pool[i], pool[j]] = [pool[j], pool[i]]; }
    const pick = [];
    // At most one long name, dealt to the middle: the outer prints' chips have less room.
    const long = (x) => x.n.length > 10;
    pool.forEach((x) => { if (pick.length < 3 && !(long(x) && pick.some(long)) && !pick.some((y) => y.k === x.k || y.id === x.id || y.h === x.h)) pick.push(x); });
    if (pick.length < 3) return false;
    const l = pick.findIndex(long);
    if (l >= 0) [pick[1], pick[l]] = [pick[l], pick[1]];
    pick.forEach((x, i) => {
      const a = document.createElement('a'), im = new Image(), t = document.createElement('span'), f = new Image(), n = document.createElement('span');
      a.href = '/p/' + x.id; a.setAttribute('aria-label', x.n + ', reviewed by @' + x.h);
      im.className = 'd'; im.alt = ''; im.src = x.p; f.alt = ''; f.src = x.f; t.className = 'hdp'; n.textContent = x.n;
      t.append(f, n); a.append(im, t); box.append(a);
      const land = () => a.classList.add('on');
      if (this.rm) { land(); return; }
      const seen = im.decode ? im.decode().catch(() => {}) : Promise.resolve();
      this.later(() => Promise.race([seen, new Promise((r) => setTimeout(r, 1000))]).then(land), wait + i * 80);
    });
    h.classList.add('dished');
    return true;
  }

  // The sort: one creator at a time (content.json's sort). Their video tiles fly into the phone and land on the photos of
  // what they had (a round-up video lands as several rows), the list holds, then the next creator's page comes in.
  sort(d) {
    const st = this.$('.sort');
    if (!st) return;
    const groups = this.$$('.tg', st).map((g) => this.$$('.tile', g));
    const screens = this.$$('.ks', st);
    if (this.rm) { if (screens[0]) this.$$('.krow', screens[0]).forEach((r) => r.classList.add('on')); return; }
    // Each creator's page opens at the top (who they are), scrolls to their list, and their newest videos land on it.
    const GAP = 340, HOLD = 4600, SWAP = 520, SCROLL = 640;
    const toTop = (scr) => { if (!scr) return; scr.classList.add('now', 'top'); void scr.offsetWidth; scr.classList.remove('now', 'bye'); };
    screens.forEach(toTop);
    let g = 0;
    const fly = (t, rows) => {
      const r0 = rows[0];
      if (!r0) return;
      // Onto the photo of what they had: the row it lands on is where that video went. Worked out from the phone's own
      // layout (a 390pt screen, the list resting at 252), so the page can still be settling as the first one leaves, and
      // browsers that measure inside a zoomed screen differently agree. The tile's drift shrinks with it, so it's taken out.
      const mid = (n) => { const b = n.getBoundingClientRect(); return [b.left + b.width / 2, b.top + b.height / 2]; };
      const clip = r0.closest('.clip'), c = clip.getBoundingClientRect(), z = clip.clientWidth / 390, p = r0.querySelector('.dsh');
      const fs = (p.offsetWidth * z) / t.offsetWidth, [ax, ay] = mid(t), [ix, iy] = mid(t.firstElementChild);
      t.style.setProperty('--fx', (c.left + (p.offsetLeft + p.offsetWidth / 2) * z - ax - (ix - ax) * fs).toFixed(1) + 'px');
      t.style.setProperty('--fy', (c.top + (252 + p.offsetTop + p.offsetHeight / 2) * z - ay - (iy - ay) * fs).toFixed(1) + 'px');
      t.style.setProperty('--fs', fs.toFixed(3));
      t.classList.add('fly');
      rows.forEach((r, i) => this.later(() => r.classList.add('on'), 430 + i * 130));
    };
    const cycle = () => {
      if (st.classList.contains('paused') || document.hidden) { this.later(cycle, 700); return; }
      const tiles = groups[g] || [], scr = screens[g];
      const rows = scr ? this.$$('.krow', scr) : [];
      if (scr) scr.classList.remove('top');
      tiles.forEach((t, k) => {
        const idx = (t.getAttribute('data-rows') || String(k)).split(',').map(Number);
        this.later(() => fly(t, idx.map((i) => rows[i]).filter(Boolean)), SCROLL + k * GAP);
      });
      const extra = rows.length - tiles.length;
      const end = SCROLL + (tiles.length - 1) * GAP + 640 + Math.max(0, extra) * 130 + HOLD;
      this.later(() => scr && scr.classList.add('bye'), end);
      this.later(() => {
        rows.forEach((r) => r.classList.remove('on'));
        tiles.forEach((t) => { t.classList.add('hid'); t.classList.remove('fly'); });
        g = (g + 1) % groups.length;
        if (screens[g]) screens[g].classList.add('bye');
        screens.forEach((s, i) => s.classList.toggle('on', i === g));
        toTop(screens[g]);
        const next = groups[g] || [];
        next.forEach((t) => { t.classList.add('hid'); t.classList.remove('fly'); });
        void st.offsetWidth;
        next.forEach((t, i) => this.later(() => t.classList.remove('hid'), SWAP + i * 70));
        this.later(cycle, SWAP + next.length * 70 + 1100);
      }, end + 300);
    };
    this.later(cycle, d);
  }

  // Ask reccos: the request types itself, the results bounce up, then the pick's video opens in the in-app player
  // and swipes through every foodie's video of the place.
  ask() {
    const s = this.$('.ascr');
    if (!s) return;
    const q = s.querySelector('.q');
    const full = q.getAttribute('data-q') || q.textContent;
    if (this.rm) { q.textContent = full; s.classList.add('done'); return; }
    const vp = s.querySelector('.vp'), chip = s.querySelector('.gchip');
    const rail = vp && vp.querySelector('.vr');
    const cards = vp ? this.$$('.vc', vp) : [], metas = vp ? this.$$('.vm', vp) : [], dots = vp ? this.$$('.vd i', vp) : [];
    const STEP = 2600;
    const show = (i, now) => {
      if (!rail) return;
      if (now) rail.classList.add('nt');
      rail.style.translate = (-i * 314) + 'px 0';
      cards.forEach((c, k) => { c.classList.remove('live'); if (k === i) { void c.offsetWidth; c.classList.add('live'); } });
      metas.forEach((m, k) => m.classList.toggle('on', k === i));
      dots.forEach((d, k) => d.classList.toggle('on', k === i));
      if (now) { void rail.offsetWidth; rail.classList.remove('nt'); }
    };
    let busy = false;
    const play = (after) => {
      if (!vp || !chip) { after(); return; }
      this.later(() => chip.classList.add('tap'), 1500);
      this.later(() => { chip.classList.remove('tap'); show(0, true); vp.classList.add('open'); }, 1700);
      for (let i = 1; i < cards.length; i++) this.later(() => show(i), 1700 + STEP * i);
      this.later(() => vp.classList.remove('open'), 1700 + STEP * cards.length);
      this.later(after, 1700 + STEP * cards.length + 400);
    };
    const run = (next) => {
      if (busy) return;
      busy = true;
      s.classList.remove('done');
      if (vp) vp.classList.remove('open');
      q.textContent = '';
      let i = 0;
      const type = () => {
        if (i <= full.length) { q.textContent = full.slice(0, i); i += 1; this.later(type, 34 + Math.random() * 46); }
        else this.later(() => { s.classList.add('done'); play(() => { busy = false; next(); }); }, 320);
      };
      this.later(type, 450);
    };
    // The whole demo loops: once the player closes, the results rest for a beat, then the request types again.
    // It only plays while it's on screen; off screen it waits and picks up when it comes back.
    let vis = this.cv, started = false;
    const loop = () => {
      if (!vis || document.hidden) { this.later(loop, 800); return; }
      run(() => this.later(loop, 2400));
    };
    const host = this.$('.ask');
    const o = this.cv ? null : this.io((es) => es.forEach((en) => {
      vis = en.isIntersecting;
      if (vis && !started) { started = true; loop(); }
    }), { threshold: 0.35 });
    if (o && host) o.observe(host); else { vis = true; started = true; loop(); }
  }

  // Plays a loop only while its section is on screen (always, on the canvas). run(next) plays once and calls next.
  onview(host, run, gap) {
    if (!host) return;
    let vis = this.cv, started = false, busy = false;
    const loop = () => {
      if (!vis || document.hidden) { this.later(loop, 800); return; }
      busy = true;
      run(() => { busy = false; this.later(loop, gap); });
    };
    const o = this.cv ? null : this.io((es) => es.forEach((en) => {
      vis = en.isIntersecting;
      if (vis && !started) { started = true; loop(); }
    }), { threshold: 0.35 });
    if (o) o.observe(host); else { vis = true; started = true; loop(); }
  }

  // Or just ask, as the app does it now: the request types into the box, the question rises, the answer and a rail
  // of the foodies' videos follow; a follow-up chip asks what to order; then the first video opens in the player.
  ask2() {
    const s = this.$('.ascr2');
    if (!s) return;
    const ty = s.querySelector('.cbox .ty'), ph = s.querySelector('.cbox .ph'), box = s.querySelector('.cbox');
    const full = ty.getAttribute('data-q') || '';
    const all = ['b1', 'b2', 'b3', 'b4', 'b5'];
    // Reduce Motion: the first answer at rest, with its videos and the follow-ups under it.
    if (this.rm) { ['b1', 'b2', 'b3'].forEach((c) => s.classList.add(c)); ph.textContent = 'Ask a follow-up'; return; }
    // The page's box beside the phone is where it's typed: each letter lands in both at once, and sending empties it
    // towards the phone, where the question comes up.
    const pr = this.$('.askw .prompt'), pt = pr && pr.querySelector('.pt');
    const say = (t, how) => { if (!pt || this.cheeky) return; pt.textContent = t; pr.classList.toggle('typing', how === 'type'); pr.classList.toggle('idle', how === 'idle'); };
    const send = () => { if (!pr || this.cheeky) return; pr.classList.remove('typing'); pr.classList.add('sent'); this.later(() => { pr.classList.remove('sent'); say('Ask a follow-up', 'idle'); }, 300); };
    const t1 = s.querySelector('.t1'), chip = s.querySelector('.qc.go'), first = s.querySelector('.vtl.first');
    // Map, alive (MapPill): on the latest answer it beats 0.7s and 2.9s after the answer lands (then every 9s, which
    // the demo never reaches); an answer further up the thread rests.
    const mp = s.querySelector('.mapp');
    const beat = () => { if (!mp) return; mp.classList.remove('beat'); void mp.offsetWidth; mp.classList.add('beat'); };
    const vp = s.querySelector('.vp');
    const rail = vp && vp.querySelector('.vr');
    const cards = vp ? this.$$('.vc', vp) : [], metas = vp ? this.$$('.vm', vp) : [], dots = vp ? this.$$('.vd i', vp) : [];
    const show = (i, now) => {
      if (!rail) return;
      if (now) rail.classList.add('nt');
      rail.style.translate = (-i * 314) + 'px 0';
      cards.forEach((c, k) => { c.classList.remove('live'); if (k === i) { void c.offsetWidth; c.classList.add('live'); } });
      metas.forEach((m, k) => m.classList.toggle('on', k === i));
      dots.forEach((d, k) => d.classList.toggle('on', k === i));
      if (now) { void rail.offsetWidth; rail.classList.remove('nt'); }
    };
    // The keyboard: each key lights as its letter goes in; Shift starts on and goes off after the first letter.
    const kb = s.querySelector('.kb');
    // One key down at a time: the next letter lifts the last one, so a quick run never leaves several keys lit.
    let down = null;
    const press = (k) => {
      const el = kb && kb.querySelector('[data-k="' + (k === ' ' ? ' ' : k.toLowerCase()) + '"]');
      if (down && down !== el) down.classList.remove('kdn');
      if (!el) return;
      down = el;
      el.classList.add('kdn');
      this.later(() => { el.classList.remove('kdn'); if (down === el) down = null; }, 90);
    };
    const type = (text, done) => {
      let i = 0;
      ph.style.opacity = '0';
      const step = () => {
        if (i <= text.length) {
          ty.textContent = text.slice(0, i);
          say(text.slice(0, i), 'type');
          if (i > 0) { press(text[i - 1]); s.classList.add('typed'); if (kb) kb.classList.toggle('caps', false); }
          i += 1; this.later(step, 34 + Math.random() * 46);
        } else this.later(done, 360);
      };
      step();
    };
    const run = (next) => {
      all.forEach((c) => s.classList.remove(c));
      s.classList.remove('mapon', 'msel', 'kbon', 'typed');
      if (vp) vp.classList.remove('open');
      if (mp) mp.classList.remove('beat');
      ty.textContent = '';
      ph.textContent = 'Search places, or just ask';
      ph.style.opacity = '';
      say('Search places, or just ask', 'idle');
      // The box is tapped: the keyboard rises (Shift on), the question goes in, search sends it and the keyboard drops.
      if (kb) { kb.classList.add('caps'); s.classList.add('kbon'); }
      this.later(() => type(full, () => {
        press('ret');
        s.classList.remove('kbon', 'typed');
        ty.textContent = '';
        ph.textContent = 'Ask a follow-up';
        ph.style.opacity = '';
        s.classList.add('b1');
        send();
        this.later(() => s.classList.add('b2'), 500);
        this.later(() => s.classList.add('b3'), 1150);
        this.later(beat, 2200);
        // Map mode (AskMapMode): the Map pill is tapped and the answer's places open on the map, on the first place;
        // a swipe of the cards moves the face to the next; then back to the thread. Without a map, straight on.
        const M = s.querySelector('.amap') ? 5600 : 0;
        if (M) {
          this.later(() => { if (mp) mp.classList.add('press'); }, 3700);
          this.later(() => { if (mp) mp.classList.remove('press', 'beat'); s.classList.add('mapon'); }, 4000);
          this.later(() => s.classList.add('msel'), 6500);
          // Back is tapped (as the pill and the chips are), so the return to the thread has a cause, not a cut.
          const bk = s.querySelector('.am-bk');
          this.later(() => { if (bk) bk.classList.add('press'); }, 8700);
          this.later(() => { if (bk) bk.classList.remove('press'); s.classList.remove('mapon'); }, 9000);
          this.later(() => s.classList.remove('msel'), 9400);
        } else this.later(beat, 4400);
        // The follow-up: its chip is tapped, the first turn moves up and steps back, the new answer lands.
        this.later(() => { if (chip) { chip.classList.add('press'); say(chip.textContent.trim()); } }, M + 4600);
        this.later(() => {
          if (chip) chip.classList.remove('press');
          const h = t1 ? t1.offsetHeight : 460;
          s.style.setProperty('--up', Math.max(0, h - 40) + 'px');
          s.classList.add('b4');
          send();
        }, M + 4900);
        this.later(() => s.classList.add('b5'), M + 5300);
        // Back down to the rail, and the first video opens in the player, swiping through every foodie's video.
        this.later(() => { s.classList.remove('b4', 'b5'); }, M + 9300);
        this.later(() => { if (first) first.classList.add('press'); }, M + 10100);
        this.later(() => { if (first) first.classList.remove('press'); if (vp) { show(0, true); vp.classList.add('open'); } }, M + 10400);
        const STEP = 2400;
        for (let i = 1; i < cards.length; i++) this.later(() => show(i), M + 10400 + STEP * i);
        const end = M + 10400 + STEP * Math.max(1, cards.length);
        this.later(() => { if (vp) vp.classList.remove('open'); }, end);
        this.later(next, end + 1600);
      }), 500);
    };
    this.onview(this.$('.ask'), run, 1200);
  }

  // The box on the page looks like one you can type in, so it owns up: click it and it answers back, with Get the app beside
  // it. Click again and it goes there. Left alone, it's back to the demo.
  cheek() {
    const pr = this.$('.askw .prompt'), pt = pr && pr.querySelector('.pt'), live = this.$('.askw .vh');
    if (!pr || !pt) return;
    const LINES = ['Nice try. I’m just the website.', 'Still just the website.', 'OK, you really want the app.'];
    let n = 0, timer = 0, off = 0, at = 0;
    this.cheeky = false;
    const back = () => {
      clearTimeout(timer);
      pr.classList.remove('cheeky', 'said');
      this.cheeky = false;
      pt.textContent = 'Ask a follow-up'; pr.classList.add('idle');
    };
    this.on(pr, 'click', (e) => {
      if (e.metaKey || e.ctrlKey || e.shiftKey || e.button) return;
      // a double click is one question, not two: it mustn't leave before the answer
      if (this.cheeky) { if (Date.now() - at < 700) e.preventDefault(); return; }
      e.preventDefault();
      at = Date.now();
      this.cheeky = true;
      const line = LINES[Math.min(n, LINES.length - 1)]; n += 1;
      if (live) live.textContent = line + ' Press again to get the app.';
      pr.classList.remove('idle', 'sent'); pr.classList.add('cheeky', 'typing');
      let i = 0;
      const step = () => {
        if (!this.cheeky) return;
        i = this.rm ? line.length : i + 1;
        pt.textContent = line.slice(0, i);
        if (i < line.length) { timer = this.later(step, line[i - 1] === '.' ? 340 : 26 + Math.random() * 34); return; }
        timer = this.later(() => { pr.classList.remove('typing'); pr.classList.add('said'); }, this.rm ? 0 : 160);
      };
      pt.textContent = '';
      timer = this.later(step, this.rm ? 0 : 280);
      clearTimeout(off); off = this.later(back, 12000);
    });
  }

  // For creators: type your handle and the card says whether your page is here. The list is on the page already, so nothing
  // is sent. Theirs opens it; anyone else's says hi.
  creators() {
    const box = this.$('#creators'), f = box && box.querySelector('.crq-f');
    if (!f) return;
    let who = {};
    try { who = JSON.parse(box.querySelector('.crq-d').textContent); } catch (e) {}
    const input = f.querySelector('input'), go = f.querySelector('button'), a = f.querySelector('a'), say = box.querySelector('.crq-s');
    const first = say.innerHTML;
    let asked = false;
    const show = (h, p, pic) => {
      say.textContent = '';
      if (pic) { const m = document.createElement('img'); m.src = pic; m.alt = ''; m.className = 'crq-a'; say.appendChild(m); }
      const t = document.createElement('h2'); t.className = 'h3'; t.textContent = h;
      const s = document.createElement('p'); s.textContent = p;
      say.appendChild(t); say.appendChild(s);
      say.classList.remove('pop'); void say.offsetWidth; say.classList.add('pop');
    };
    const link = (href, label) => { a.href = href; a.textContent = label; a.hidden = false; go.hidden = true; };
    // "@Name", "name " and "https://www.tiktok.com/@name?lang=en" are all the same handle.
    const clean = (v) => { const t = v.trim().toLowerCase(), m = t.match(/tiktok\.com\/@?([a-z0-9._]+)/) || t.match(/^@?\s*([a-z0-9._]+)/); return m ? m[1].replace(/\.+$/, '').slice(0, 24) : ''; };
    this.on(f, 'submit', (e) => {
      e.preventDefault();
      const h = clean(input.value);
      if (!h) { input.focus(); return; }
      input.value = h;
      asked = true;
      if (Object.prototype.hasOwnProperty.call(who, h)) {
        show('There you are.', who[h][0] + (who[h][0] === 1 ? ' place' : ' places') + ', ready to go.', who[h][1]);
        link('/' + h, 'See yours');
      } else {
        show('@' + h + ' isn’t on here.\u00a0Yet.', 'Say hi and we’ll take a\u00a0look.');
        link('mailto:hi@getreccos.com?subject=' + encodeURIComponent('I make food TikToks: @' + h), 'Say hi');
      }
      a.focus({ preventScroll: true });
    });
    this.on(input, 'input', () => { if (!asked) return; asked = false; say.innerHTML = first; a.hidden = true; go.hidden = false; });
    // From the header: the card takes a bow, and with a mouse the cursor's already in the box (on a phone that would throw the
    // keyboard up over it).
    let fine = false;
    try { fine = window.matchMedia('(hover:hover) and (pointer:fine)').matches; } catch (e) {}
    this.$$('[data-creators]').forEach((l) => this.on(l, 'click', () => { if (fine) this.later(() => input.focus({ preventScroll: true }), this.rm ? 0 : 700); }));
  }

  // Where to?: the phone is passed to Julie, she makes a blind call, then the reveal says whose pick it was.
  whereto() {
    const w = this.$('.wt');
    if (!w) return;
    const scrs = this.$$('.wss .scr', w);
    if (!scrs.length) return;
    if (this.rm) { scrs[scrs.length - 1].classList.add('on'); return; }
    const run = (next) => {
      const show = (i) => scrs.forEach((s, k) => s.classList.toggle('on', k === i));
      show(0);
      this.later(() => show(1), 3600);
      this.later(() => show(2), 7600);
      this.later(next, 12600);
    };
    this.onview(w, run, 0);
  }

  // A Guide's Pick one for me: the reel spins through its places and lands on one, as Spin it does.
  spin() {
    const g = this.$('[data-spin]');
    if (!g) return;
    const box = g.querySelector('.spin'), ol = g.querySelector('.reel ol'), lands = this.$$('.land', g), btn = g.querySelector('.spinb');
    if (!box || !ol || !lands.length) return;
    const items = this.$$('li', ol);
    // The Guide's #1 rests landed until the first spin, which moves on to the next (so a spin always changes the pick).
    let at = lands.findIndex((l) => l.classList.contains('on')), busy = false;
    const land = (i) => { lands.forEach((l, k) => l.classList.toggle('on', k === i)); };
    if (this.rm) { land(0); return; }
    const go = () => {
      if (busy) return;
      busy = true;
      const pick = (at + 1) % lands.length;
      const target = parseInt(lands[pick].getAttribute('data-i'), 10) || 0;
      lands.forEach((l) => l.classList.remove('on'));
      box.classList.add('spinning');
      // Two times round the reel, then on to the pick: fast, slowing into place.
      const n = items.length, rows = n * 2 + target;
      const clone = () => { while (ol.children.length < n * 3) items.forEach((li) => ol.appendChild(li.cloneNode(true))); };
      clone();
      ol.style.transition = 'none';
      ol.style.transform = 'translateY(0)';
      void ol.offsetWidth;
      // 1.5s, as Spin it's reel; the photos flick past and slow into place.
      ol.style.transition = 'transform 1500ms cubic-bezier(.12,.62,.18,1)';
      ol.style.transform = 'translateY(' + (-rows * 96) + 'px)';
      this.later(() => { box.classList.remove('spinning'); at = pick; land(pick); busy = false; }, 1540);
    };
    this.on(btn, 'click', go);
    let seen = false;
    const o = this.cv ? null : this.io((es) => es.forEach((en) => { if (en.isIntersecting && !seen) { seen = true; this.later(go, 400); } }), { threshold: 0.5 });
    if (o) o.observe(g); else this.later(go, 800);
    // On the canvas it spins again every few seconds.
    if (this.cv) { const again = () => { go(); this.later(again, 5200); }; this.later(again, 5200); }
  }

  // My reccos: three steps, played through once when they come into view, then still. Wide windows play them in one phone
  // beside the words, which are buttons. Narrow ones lay the three out as a row of phones to swipe. The canvas keeps playing.
  steps() {
    const sec = this.$('.mine');
    if (!sec) return;
    const chs = this.$$('.ch', sec), scrs = this.$$('.ss .scr', sec), bars = this.$$('.bars button', sec);
    const pin = sec.querySelector('.pin'), side = sec.querySelector('.pinside'), list = sec.querySelector('.chs');
    const DUR = 5600;
    sec.style.setProperty('--dur', DUR + 'ms');
    let cur = -1, timer = 0, vis = this.cv, row = null, slides = [], hand = false, down = false;
    const play = (s) => { if (!s.classList.contains('wait')) return; s.classList.remove('wait'); s.querySelectorAll('.cu').forEach((n) => this.count(n)); };
    const go = (k) => {
      if (k === cur) return;
      cur = k;
      chs.forEach((c, i) => { c.classList.toggle('now', i === k); c.classList.toggle('done', i < k); c.setAttribute('aria-current', i === k ? 'step' : 'false'); });
      bars.forEach((b) => b.classList.remove('now'));
      void sec.offsetWidth;
      bars.forEach((b, i) => { b.classList.toggle('now', i === k); b.classList.toggle('done', i < k); });
      if (row) { if (vis) play(scrs[k]); return; }
      scrs.forEach((s, i) => { s.classList.toggle('on', i === k); s.classList.remove('play'); });
      const s = scrs[k];
      if (s && !this.rm) { void s.offsetWidth; s.classList.add('play'); }
      if (s) s.querySelectorAll('.cu').forEach((n) => this.count(n));
    };
    const wide = () => { const pg = this.$('.pg'); return !!pg && pg.clientWidth > 1000; };
    const still = () => { hand = true; if (timer) clearTimeout(timer); timer = 0; pin.classList.add('still'); };
    const slide = (i, how) => row.scrollTo({ left: slides[i].offsetLeft - (row.clientWidth - slides[i].offsetWidth) / 2, behavior: this.rm ? 'auto' : how || 'smooth' });
    const tick = () => {
      if (timer) clearTimeout(timer);
      timer = 0;
      if (this.rm || hand) return;
      timer = this.later(() => {
        if (!vis) return;
        if (this.cv) { go((cur + 1) % chs.length); tick(); return; }
        if (cur >= chs.length - 1) still(); else if (row) slide(cur + 1); else { go(cur + 1); tick(); }  // the scroll moves the step on, and sets the next tick
      }, DUR);
    };
    // The row: each step's screen in a phone of its own, its words under it. The first phone is the real one; the others are
    // its frame again. All of it goes back in place when the window is wide.
    const lay = () => {
      const on = !this.cv && !wide();
      if (on === !!row) { if (row) row.style.setProperty('--pw', slides[0].firstChild.offsetWidth + 'px'); return; }
      const ph = side.querySelector('.phone'), ss = ph.querySelector('.ss');
      cur = -1;
      if (on) {
        row = document.createElement('div'); row.className = 'srail';
        slides = scrs.map((s, i) => {
          const d = document.createElement('div'); d.className = 'sl';
          let f = ph;
          if (i) {
            f = ph.cloneNode(false); f.removeAttribute('role'); f.removeAttribute('aria-label'); f.setAttribute('aria-hidden', 'true');
            const c = ph.querySelector('.clip').cloneNode(false), h = ss.cloneNode(false);
            h.appendChild(s); c.appendChild(h); f.appendChild(c);
          }
          s.classList.add('on'); s.classList.toggle('play', !this.rm); s.classList.toggle('wait', !this.rm);
          d.appendChild(f); d.appendChild(chs[i]); row.appendChild(d);
          return d;
        });
        side.appendChild(row); pin.classList.add('sw'); pin.classList.toggle('still', !!this.rm);
        row.style.setProperty('--pw', ph.offsetWidth + 'px');
        let q = 0;
        row.addEventListener('touchstart', () => { down = true; }, { passive: true });
        ['touchend', 'touchcancel'].forEach((t) => row.addEventListener(t, () => { down = false; }, { passive: true }));
        row.addEventListener('wheel', (e) => { if (Math.abs(e.deltaX) > Math.abs(e.deltaY)) still(); }, { passive: true });
        row.addEventListener('scroll', () => {
          if (down && !hand) still();
          if (!q) q = requestAnimationFrame(() => {
            q = 0;
            if (!row) return;
            const mid = row.scrollLeft + row.clientWidth / 2;
            let k = 0, best = Infinity;
            slides.forEach((d, i) => { const g = Math.abs(d.offsetLeft + d.offsetWidth / 2 - mid); if (g < best) { best = g; k = i; } });
            if (k !== cur) { go(k); tick(); }
          });
        }, { passive: true });
        row.addEventListener('click', (e) => { const k = slides.indexOf(e.target.closest('.sl')); if (k >= 0 && k !== cur) { still(); slide(k); } });
        row.scrollLeft = 0;
      } else {
        scrs.forEach((s) => { s.classList.remove('wait', 'play', 'on'); ss.appendChild(s); });
        side.appendChild(ph); chs.forEach((c) => list.appendChild(c));
        row.remove(); row = null; slides = []; hand = false; pin.classList.remove('sw', 'still');
      }
    };
    // On a short laptop screen the phone shrinks to fit under the header (at most the design's 0.8).
    const fit = () => {
      if (this.cv) { sec.style.removeProperty('--pz'); return; }
      sec.style.setProperty('--pz', Math.max(0.6, Math.min(0.8, (window.innerHeight - 178) / 844)).toFixed(3));
    };
    fit();
    const jump = (i) => { if (!row) { still(); cur = -1; go(i); } };  // the row takes its own taps
    chs.forEach((c, i) => this.on(c, 'click', () => jump(i)));
    bars.forEach((b, i) => this.on(b, 'click', () => { if (row) { still(); slide(i); } else { go(i); tick(); } }));
    // People tap phones: this one goes on to the next step (the steps beside it are the buttons).
    this.on(side, 'click', () => jump((cur + 1) % chs.length));
    lay();
    go(0);
    const seen = this.io((es) => es.forEach((en) => {
      const was = vis;
      vis = en.isIntersecting || this.cv;
      if (!vis || was) return;
      if (row) { play(scrs[cur]); const k = cur; if (!hand) { cur = -1; go(k); } tick(); }  // on from where it was
      else if (!hand) { cur = -1; go(0); tick(); }
    }), { threshold: 0.3 });
    if (seen && side) seen.observe(side); else vis = true;  // the phone: on wide windows .pin has no box of its own
    tick();
    let rt = 0;
    this.on(window, 'resize', () => { clearTimeout(rt); rt = setTimeout(() => { const was = !!row, k = Math.max(0, cur); fit(); lay(); if (row) { if (!was) go(0); else slide(k, 'auto'); } else go(k); tick(); }, 200); });
  }

  // The payoff thread picks up where the hero's chat left off.
  // The group chat (payoff) plays like the hero's: message by message, with the typing bubbles, as a text thread does;
  // then it holds, fades and asks again (Simon, 11 Dec). It starts once it's 45% in view; off screen it waits, empty;
  // Reduce Motion shows it whole.
  thread() {
    const t = this.$('.thread');
    if (!t) return;
    const items = this.$$('[data-t]', t);
    if (this.rm) { items.forEach((e) => { if (!e.classList.contains('typing')) e.classList.add('on'); }); return; }
    const reset = () => {
      t.classList.add('still');
      items.forEach((e) => e.classList.remove('on'));
      void t.offsetHeight;
      t.classList.remove('still');
    };
    const play = () => {
      let last = 0;
      items.forEach((e) => {
        const at = +e.getAttribute('data-t'), un = e.getAttribute('data-u');
        last = Math.max(last, at, un ? +un : 0);
        this.later(() => e.classList.add('on'), at);
        if (un) this.later(() => e.classList.remove('on'), +un);
      });
      return last;
    };
    const HOLD = 6000, OUT = 400, GAP = 700, START = 0.45;
    // seen: how much of it is on screen (0 when none); running: a round is playing, holding or fading into the next.
    let seen = this.cv ? 1 : 0, running = false;
    const round = () => { running = true; const last = play(); this.later(next, last + 600 + HOLD); };
    const next = () => {
      if (!this.cv && document.hidden) { this.later(next, 800); return; }
      // Scrolled right away: it empties out of sight and waits, so coming back, it starts again from the top
      // rather than showing the end and fading as you arrive.
      if (!this.cv && !seen) { reset(); running = false; return; }
      t.classList.add('fade');
      this.later(() => { reset(); t.classList.remove('fade'); this.later(round, GAP); }, OUT);
    };
    // Until it's in view the chat is empty, so the first thing anyone sees is it starting.
    reset();
    if (this.cv) { round(); return; }
    const o = this.io((es) => es.forEach((en) => {
      seen = en.isIntersecting ? en.intersectionRatio : 0;
      if (seen >= START - 0.01 && !running) round();
    }), { threshold: [0, START] });
    if (o) o.observe(t); else { seen = 1; round(); }
  }

  // The creators' film strip: each still gets its place's name slapped on as it passes the middle.
  strip() {
    const s = this.$('.strip');
    if (!s || this.rm) return;
    const sts = this.$$('.st', s);
    const loop = () => {
      this._raf = requestAnimationFrame(loop);
      if (s.classList.contains('paused') || document.hidden) return;
      const r = s.getBoundingClientRect();
      const mid = r.left + r.width * 0.5;
      sts.forEach((st) => {
        const k = st.querySelector('.stk');
        if (!k) return;
        const b = st.getBoundingClientRect();
        const c = b.left + b.width / 2;
        const on = k.classList.contains('on');
        if (!on && c <= mid && c > mid - 90) { k.classList.remove('off'); k.classList.add('on'); }
        else if (on && (b.right < r.left + 10 || c > mid + 40)) { k.classList.remove('on'); k.classList.add('off'); }
      });
    };
    loop();
  }

  // Just opened: arrows page through the boards, and a mouse can drag the rail. Touch and trackpads scroll it natively.
  rail() {
    const r = this.$('.jo .rail');
    if (!r) return;
    const prev = this.$('.jo .rn.prev'), next = this.$('.jo .rn.next');
    const step = () => { const t = r.querySelector('.ob'); return (t ? t.offsetWidth : 320) + (parseFloat(getComputedStyle(r).columnGap) || 14); };
    const sync = () => {
      const max = r.scrollWidth - r.clientWidth;
      if (prev) prev.disabled = r.scrollLeft <= 4;
      if (next) next.disabled = r.scrollLeft >= max - 4;
    };
    const page = (dir) => {
      const s = step(), pad = parseFloat(getComputedStyle(r).paddingLeft) || 0;
      const n = Math.max(1, Math.floor((r.clientWidth - pad) / s));
      const at = Math.round(r.scrollLeft / s);
      r.scrollTo({ left: Math.max(0, (at + dir * n) * s), behavior: this.rm ? 'auto' : 'smooth' });
    };
    this.on(prev, 'click', () => page(-1));
    this.on(next, 'click', () => page(1));
    this.on(r, 'scroll', sync, { passive: true });
    this.on(window, 'resize', sync);
    sync();
    // Mouse drag, then settle on the nearest board in the direction of the drag.
    let d = null;
    const kill = (e) => { e.preventDefault(); e.stopImmediatePropagation(); };
    this.on(r, 'dragstart', (e) => e.preventDefault());
    this.on(r, 'pointerdown', (e) => {
      if (e.pointerType !== 'mouse' || e.button !== 0) return;
      const b = r.getBoundingClientRect();
      d = { x: e.clientX, s: r.scrollLeft, k: (b.width / r.offsetWidth) || 1, id: e.pointerId, moved: false };
    });
    this.on(r, 'pointermove', (e) => {
      if (!d || e.pointerId !== d.id) return;
      const dx = (e.clientX - d.x) / d.k;
      if (!d.moved && Math.abs(dx) > 6) { d.moved = true; r.classList.add('drag'); try { r.setPointerCapture(d.id); } catch (er) {} }
      if (d.moved) r.scrollLeft = d.s - dx;
    });
    const end = (e) => {
      if (!d || e.pointerId !== d.id) return;
      const was = d; d = null;
      if (!was.moved) return;
      r.addEventListener('click', kill, true);
      this.later(() => r.removeEventListener('click', kill, true), 60);
      const s = step(), f = r.scrollLeft / s;
      const fwd = r.scrollLeft > was.s;
      const i = fwd ? Math.ceil(f - 0.25) : Math.floor(f + 0.25);
      r.scrollTo({ left: Math.max(0, i * s), behavior: this.rm ? 'auto' : 'smooth' });
      this.later(() => r.classList.remove('drag'), this.rm ? 0 : 480);
    };
    this.on(r, 'pointerup', end);
    this.on(r, 'pointercancel', end);
  }

  // A new score counts up over 600ms, as in the app.
  count(n) {
    const to = parseFloat(n.getAttribute('data-to'));
    const at = +(n.getAttribute('data-at') || 0);
    if (this.rm || !(to > 0)) { n.textContent = to.toFixed(1); return; }
    n.textContent = '0.0';
    this.later(() => {
      const t0 = performance.now();
      const step = (t) => {
        if (!this._el) return;
        const p = Math.min(1, (t - t0) / 600);
        n.textContent = (to * (1 - Math.pow(1 - p, 3))).toFixed(1);
        if (p < 1) requestAnimationFrame(step);
      };
      requestAnimationFrame(step);
    }, at);
  }

  faq() {
    this.$$('.qa').forEach((q) => {
      const b = q.querySelector('button');
      this.on(b, 'click', () => {
        const o = !q.classList.contains('open');
        q.classList.toggle('open', o);
        b.setAttribute('aria-expanded', o ? 'true' : 'false');
      });
    });
  }

  // Watch the film: the player grows out of the button, and shrinks back into it.
  film() {
    const f = this.$('.film'), p = this.$('.film-p');
    if (!f || !p) return;
    let from = null;
    const fromRect = () => {
      const a = from.getBoundingClientRect(), b = p.getBoundingClientRect();
      const s = Math.max(0.04, Math.min(a.width / b.width, a.height / b.height));
      return 'translate(' + Math.round(a.left + a.width / 2 - (b.left + b.width / 2)) + 'px,' + Math.round(a.top + a.height / 2 - (b.top + b.height / 2)) + 'px) scale(' + s.toFixed(3) + ')';
    };
    const open = (e) => {
      e.preventDefault();
      from = e.currentTarget.querySelector('.pl') || e.currentTarget;
      f.classList.add('open');
      if (!this.rm) {
        p.style.transition = 'none';
        p.style.transform = fromRect();
        p.style.opacity = '0';
        void p.offsetWidth;
        p.style.transition = 'transform 560ms var(--glide), opacity 160ms linear';
        p.style.transform = 'none';
        p.style.opacity = '1';
      }
      requestAnimationFrame(() => f.classList.add('show'));
      const x = f.querySelector('.film-x');
      if (x) x.focus({ preventScroll: true });
    };
    const close = () => {
      if (!f.classList.contains('open')) return;
      f.classList.remove('show');
      const v = f.querySelector('video');
      if (v) v.pause();
      const back = () => { f.classList.remove('open'); p.style.transform = ''; p.style.opacity = ''; p.style.transition = ''; };
      if (this.rm || !from) back();
      else {
        p.style.transition = 'transform 380ms var(--glide), opacity 200ms linear 160ms';
        p.style.transform = fromRect();
        p.style.opacity = '0';
        this.later(back, 400);
      }
      if (from) { const b = from.closest('button') || from; b.focus({ preventScroll: true }); }
    };
    this.$$('[data-film]').forEach((b) => this.on(b, 'click', open));
    this.on(f.querySelector('.film-x'), 'click', close);
    this.on(f.querySelector('.film-bg'), 'click', close);
    this.on(document, 'keydown', (e) => { if (e.key === 'Escape') close(); });
  }
}
