// The rednote side (Simon, 3 Jan 2027: "if the user clicks rednote or something, the site literally updates live to change
// from english to chinese"; claude/reccos-rednote-easter-egg.md). The audience is mostly Western, so it's found, not shouted:
// "TikTok" in the line under the headline rolls over to rednote now and then, and a tap on it turns the page, top down, with
// English subtitles, as the videos have them. /zh/ is the same page, turned from the start and with no subtitles: the front
// door for someone who reads Chinese. What it says is in content.json's "rednote".
// The red lantern is after React Bits' GlowCursor and GhostCursor (https://reactbits.dev), on transforms and one gradient.
Object.assign(Component.prototype, {
  redSide(d) {
    const r = this.root, src = this.$('.rnd'), door = this.$('.door');
    if (!src || !door) return;
    let z;
    try { z = JSON.parse(src.textContent); } catch (e) { return; }
    const s = this.zs = { z, on: false, subs: [], at: null, front: r.hasAttribute('data-zh') };
    const size = () => { const wk = r.classList.contains('wink'); s.wa = door.querySelector('.da').offsetWidth; s.wb = door.querySelector('.db').offsetWidth; door.style.setProperty('--dw', (wk ? s.wb : s.wa) + 'px'); };
    size();
    if (document.fonts && document.fonts.ready) document.fonts.ready.then(size);
    this.on(window, 'resize', size, { passive: true });
    s.wink = (on, say) => { if (s.on) on = false; if (on) this.redLoad(); this.psst(on && say); r.classList.toggle('wink', on); door.style.setProperty('--dw', (on ? s.wb : s.wa) + 'px'); };
    this.on(door, 'click', () => this.toZh());
    this.on(door, 'pointerenter', (e) => { s.held = true; s.wink(true, e.pointerType !== 'touch'); });
    this.on(door, 'pointerleave', () => { s.held = false; s.wink(false); });
    this.on(door, 'focus', () => s.wink(true, true)); this.on(door, 'blur', () => s.wink(false));
    this.on(this.$('.toen'), 'click', () => { if (s.front) location.href = '/'; else this.toEn(); });
    try { if ((navigator.languages || [navigator.language]).some((l) => /^zh/i.test(l))) r.classList.add('readszh'); } catch (e) {}
    this.lantern();
    if (s.front) { r.classList.add('zfront'); this.toZh(true, d || 0); return; }
    // Now and then, on its own, while it's on screen. Not with Reduce Motion: the underline is the way in.
    if (this.rm) return;
    let vis = true;
    const o = this.io((es) => es.forEach((en) => { vis = en.isIntersecting; }));
    if (o) o.observe(door);
    const go = () => {
      if (!vis || document.hidden || s.on) { this.later(go, 2000); return; }
      // The first two times it says what it's for. After that it only rolls over: a joke told twice is enough.
      const say = (s.told = (s.told || 0) + 1) <= 2;
      if (!s.held) { s.wink(true, say); this.later(() => { if (!s.held) s.wink(false); }, say ? 3800 : 2600); }
      this.later(go, say ? 11000 : 15000);
    };
    this.later(go, (d || 0) + 7000);
  },

  // "点我", a message from the word itself, with its English under it: what a tap will do, before you tap. It sits wherever
  // it covers nothing: the headline's last line changes ("near you.", "open late.", "cheap.") and the page is any width, so the
  // place is worked out each time it's shown, clear of the longest of those words. Above the word if it can be, to the right
  // if the headline is in the way, then below; its tail is always on the word.
  psst(on) {
    const r = this.root, s = this.zs, b = this.$('.psst'), door = this.$('.door');
    if (!b) return;
    if (!on || s.on) { r.classList.remove('psst-on'); return; }
    if (r.classList.contains('psst-on')) return;
    let fine = false;
    try { fine = window.matchMedia('(hover:hover) and (pointer:fine)').matches; } catch (e) {}
    b.querySelector('.pe').textContent = fine ? 'click me' : 'tap me';
    // Measured as it'll be with the longer word in, which can move the line it's on.
    const was = door.style.getPropertyValue('--dw');
    door.style.transition = 'none'; door.style.setProperty('--dw', s.wb + 'px');
    const o = door.getBoundingClientRect(), W = s.wb, w = b.offsetWidth, h = b.offsetHeight, P = 8, edge = document.documentElement.clientWidth;
    const block = [];
    const lines = (e, skip) => {  // where its words are, line by line, without what's skipped
      const t = document.createTreeWalker(e, NodeFilter.SHOW_TEXT);
      for (let n = t.nextNode(); n; n = t.nextNode()) {
        if (!n.data.trim() || (skip && skip.contains(n)) || n.parentElement.closest('.srx,.zh')) continue;
        const g = document.createRange(); g.selectNodeContents(n);
        Array.from(g.getClientRects()).forEach((q) => { const k = q.height * .14; block.push([q.left, q.top + k, q.right, q.bottom - k]); });
      }
    };
    const h1 = this.$('.h1'), rw = this.$('.h1 .rw');
    lines(h1, rw);
    if (rw) {  // its widest word, whichever is showing
      const q = rw.getBoundingClientRect(), m = document.createElement('span');
      m.style.cssText = 'position:absolute;visibility:hidden;white-space:nowrap';
      rw.parentNode.appendChild(m);
      const far = Math.max(...(rw.getAttribute('data-words') || '').split('|').concat('to eat.').map((t) => { m.textContent = t; return m.offsetWidth; }));
      m.remove();
      block.push([q.left, q.top + q.height * .12, q.left + far, q.bottom - q.height * .06]);
    }
    lines(this.$('.lede'), door);
    this.$$('.hero .get a, .hero .get button, .hero .qr, .hero .gbig, .hero .sort, .hero .hdish').forEach((e) => { const q = e.getBoundingClientRect(); if (q.width) block.push([q.left, q.top, q.right, q.bottom]); });
    let best = null;
    for (const under of [0, 1]) for (const left of [0, 1]) {  // left: it hangs to the left, tail at its right
      for (let x = -4; x <= W - 18; x += 4) {
        const l = o.left + (left ? x + 22 - w : x), t = under ? o.bottom + P : o.top - P - h;
        if (l < 10 || l + w > edge - 10) continue;
        let hit = 0;
        block.forEach(([a, c, d, e]) => { hit += Math.max(0, Math.min(l + w + 9, d) - Math.max(l - 9, a)) * Math.max(0, Math.min(t + h, e) - Math.max(t, c)); });
        const cost = hit * 10 + under * 60 + left * 30 + x * .2;
        if (!best || cost < best.cost) best = { cost, hit, l: l - o.left, t: t - o.top, under, left };
      }
    }
    door.style.setProperty('--dw', was); void door.offsetWidth; door.style.transition = '';
    if (!best || best.hit > w * h * .12) return;  // nowhere it wouldn't be on top of something: the word rolls over without it
    b.style.left = best.l.toFixed(1) + 'px'; b.style.top = best.t.toFixed(1) + 'px';
    b.classList.toggle('und', !!best.under); b.classList.toggle('lft', !!best.left);
    void b.offsetWidth;
    r.classList.add('psst-on');
  },

  // Both languages side by side in each thing that turns. Made once, as it first turns; what was there is moved, not copied,
  // so the headline's words and the counts carry on.
  pairUp() {
    const s = this.zs, z = s.z;
    if (s.paired) return;
    s.paired = true;
    const pair = (e, t, o) => {
      if (!e) return;
      const en = document.createElement('span'), zh = document.createElement('span');
      en.className = 'en'; zh.className = 'zh'; zh.lang = 'zh-Hans'; zh.innerHTML = t;
      (o.nodes || Array.from(e.childNodes)).forEach((n) => en.appendChild(n));
      let host = e;
      if (o.nodes) { host = document.createElement('span'); e.appendChild(host); }
      host.append(en, zh);
      host.classList.add('pair'); if (o.fit) host.classList.add('fit');
      if (o.d) host.style.setProperty('--fd', o.d + 'ms');
      this.$$('.inked', zh).forEach((w) => { const sw = this.$('.lede .sw'); if (sw) w.appendChild(sw.cloneNode(true)); });  // the page's own swipe under it
      // Its English, while you point at it; a tap keeps it up long enough to read.
      const sub = o.sub || en.textContent.replace(/\s+/g, ' ').trim();
      this.on(e, 'pointerenter', () => { clearTimeout(s.hush); this.subz(sub); });
      this.on(e, 'pointerleave', (ev) => { clearTimeout(s.hush); s.hush = this.later(() => this.subz(''), ev.pointerType === 'touch' ? 3000 : 0); });
    };
    // The button's words, after its eyes.
    const tail = (e) => (e ? [e.lastChild] : []);
    z.hero.forEach(([q, t, o]) => { const e = this.$('.hero ' + q); if (e) pair(e, t, { ...o, nodes: o.tail ? tail(e) : null }); });
    const na = this.$('.nav .nw'); if (na) pair(na, z.nav, { fit: true, d: 40, sub: 'Make food videos too?' });
    z.rest.forEach(([q, ts]) => this.$$(q).forEach((e, i) => { if (ts[i]) { e.classList.add('low'); const [t, sub] = [].concat(ts[i]); pair(e, t, { sub }); } }));
    this.$$('.rcards .cc').forEach((c) => {
      this.on(c, 'pointerenter', () => { clearTimeout(s.hush); this.subz(c.dataset.sub); });
      this.on(c, 'pointerleave', () => { clearTimeout(s.hush); s.hush = this.later(() => this.subz(''), 0); });
    });
    this.$$('.zh .rback').forEach((b) => this.on(b, 'click', () => { if (s.front) location.href = '/'; else this.toEn(); }));
    this.redLoad();
  },

  // The phone: rednote's creators, through the same sort as everyone else's (site.js). Their pictures are fetched once it
  // looks likely they'll be seen: the word rolling over, or a pointer on it.
  redLoad() {
    const s = this.zs;
    if (s.got) return;
    s.got = true;
    this.$$('.sort [data-src]').forEach((i) => { i.src = i.dataset.src; i.removeAttribute('data-src'); });
  },

  // The phone hero's three prints turn over to rednote's, and back.
  redPrints(on) {
    const s = this.zs, box = this.$('.hdish');
    if (!box || !box.firstChild) return;
    const as = this.$$('a', box).slice(0, 3);
    if (!s.prints) s.prints = as.map((a) => ({ href: a.getAttribute('href'), img: a.querySelector('.d').src, face: a.querySelector('.hdp img').src, name: a.querySelector('.hdp span').textContent, label: a.getAttribute('aria-label') }));
    const put = () => as.forEach((a, i) => {
      const d = on ? s.z.prints[i] : s.prints[i];
      if (!d) return;
      a.querySelector('.d').src = on ? s.z.base + d.img : d.img;
      a.querySelector('.hdp img').src = on ? s.z.base + s.z.phone.face : d.face;
      a.querySelector('.hdp span').textContent = d.name;
      a.setAttribute('href', on ? '/p/' + d.id : d.href);
      a.setAttribute('aria-label', on ? d.name + ', reviewed on rednote' : d.label);
    });
    box.classList.add('turn');
    this.later(() => { put(); this.later(() => box.classList.remove('turn'), 60); }, 200);
  },

  subz(t) {
    const s = this.zs;
    if (!s.on || s.front) return;
    let e = this.$('.subz');
    if (!e) { e = document.createElement('div'); e.className = 'subz'; e.setAttribute('aria-live', 'polite'); e.innerHTML = '<span></span>'; this.root.appendChild(e); }
    if (t) { s.subs.forEach(clearTimeout); s.subs = []; e.firstChild.textContent = t; }
    e.classList.toggle('on', !!t);
  },

  toZh(front, d) {
    const s = this.zs, r = this.root;
    if (s.on) return;
    const held = document.activeElement === this.$('.door');  // by keyboard: the word it's on is about to go
    s.wink(false);
    this.pairUp();
    void r.offsetWidth;
    s.on = true;
    r.classList.add('zhon');
    if (this.recount) this.recount();  // rednote's are on the cards now, so everyone on TikTok is in the crowd
    this.sort(front ? d + 1500 : 1500, true);
    const h1 = this.$('.h1'); if (h1) { s.h1 = s.h1 || h1.getAttribute('aria-label'); h1.setAttribute('aria-label', s.z.h1); h1.setAttribute('lang', 'zh-Hans'); }
    if (front) { const go = () => { if (this.$('.hdish a')) this.redPrints(true); }; this.later(go, 900); return; }
    this.drop();
    if (held) this.$('.toen').focus({ preventScroll: true });
    this.redPrints(true);
    s.subs.forEach(clearTimeout);
    // On a phone the first screen has no chat, so its two lines aren't read out; and there's no pointing, so it says tap.
    const m0 = this.$('.hero .m0'), chat = m0 && m0.offsetHeight, touch = window.matchMedia('(hover: none)').matches;
    s.subs = (chat ? s.z.subs : s.z.subs.slice(2).map(([ms, t]) => [ms - 3200, t])).map(([ms, t]) => setTimeout(() => {
      const keep = s.subs; s.subs = []; this.subz(touch ? t.replace('Point at', 'Tap') : t); s.subs = keep;
    }, ms));
  },

  toEn() {
    const s = this.zs;
    if (!s.on) return;
    this.subz('');
    s.subs.forEach(clearTimeout); s.subs = [];
    s.on = false;
    this._red = (this._red || 0) + 1;  // the phone's rednote run stops
    this.root.classList.remove('zhon');
    if (this.recount) this.recount();
    const h1 = this.$('.h1'); if (h1) { h1.setAttribute('aria-label', s.h1); h1.removeAttribute('lang'); }
    this.redPrints(false);
    const d = this.$('.door'); if (d && document.activeElement && document.activeElement.closest('.toen,.rback')) { d.focus({ preventScroll: true }); s.wink(false); }
  },

  // The red light trails the pointer by a beat, as a hung lantern would, and wanders by itself where there's no mouse.
  lantern() {
    const s = this.zs, r = this.root, t = document.createElement('div');
    t.className = 'tint'; t.setAttribute('aria-hidden', 'true');
    t.innerHTML = '<div class="wash"></div><div class="glow"></div><div class="blot"></div>';
    r.insertBefore(t, r.firstChild);
    const g = t.children[1];
    let to = null, x = innerWidth * .3, y = innerHeight * .5;
    this.on(window, 'pointermove', (e) => { if (e.pointerType !== 'touch') { to = [e.clientX, e.clientY]; s.at = to; } }, { passive: true });
    this.on(document.documentElement, 'pointerleave', () => { to = null; });
    // One light for the whole page: where it falls on rednote's creators, their cards catch it.
    const row = this.$('.rcards'), lit = this.$$('.rcards .beam');
    const put = () => {
      g.style.transform = 'translate3d(' + x.toFixed(1) + 'px,' + y.toFixed(1) + 'px,0)';
      if (!s.on || !lit.length || this.rm) return;  // still, it's the stylesheet's
      const b = row.getBoundingClientRect();
      if (b.bottom < -200 || b.top > innerHeight + 200) return;
      lit.forEach((e) => { const c = e.parentNode.getBoundingClientRect(); e.style.transform = 'translate3d(' + (x - c.left).toFixed(1) + 'px,' + (y - c.top).toFixed(1) + 'px,0)'; });
    };
    // With no mouse it hangs behind them while they're on screen, and stays put.
    const rest = () => { if (!row) return null; const b = row.getBoundingClientRect(); return b.height && b.top < innerHeight * .75 && b.bottom > innerHeight * .25 ? [innerWidth / 2, b.top + b.height * .55] : null; };
    put();
    if (this.rm) return;
    const t0 = performance.now();
    const tick = (n) => {
      requestAnimationFrame(tick);
      if (!s.on || document.hidden) return;
      const k = (n - t0) / 1000, q = to || rest() || [innerWidth * (.34 + .22 * Math.sin(k / 3.1)), innerHeight * (.5 + .2 * Math.cos(k / 4.3))], e = to ? .07 : .03;
      x += (q[0] - x) * e; y += (q[1] - y) * e;
      put();
    };
    requestAnimationFrame(tick);
  },

  drop() {
    const b = this.$('.tint .blot'), d = this.$('.door').getBoundingClientRect();
    if (this.rm || !b || !b.animate || (this.root.getAttribute('data-tint') || 'drop') !== 'drop') return;
    const x = d.left + d.width / 2, y = d.top + d.height / 2;
    const far = Math.hypot(Math.max(x, innerWidth - x), Math.max(y, innerHeight - y)) / 92, put = (z) => 'translate(' + x + 'px,' + y + 'px) scale(' + z + ')';
    b.animate([{ transform: put(.05), opacity: .8 }, { transform: put(far * .8), opacity: .46, offset: .5 }, { transform: put(far * 1.1), opacity: 0 }], { duration: 1500, easing: 'cubic-bezier(.16,.84,.3,1)' });
  },
});
