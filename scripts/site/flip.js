// The rednote side (Simon, 3 Jan 2027: "if the user clicks rednote or something, the site literally updates live to change
// from english to chinese"; claude/reccos-rednote-easter-egg.md). The audience is mostly Western, so it's found, not shouted:
// "TikTok" in the line under the headline rolls over to rednote now and then, and a tap on it turns the page, top down, with
// English subtitles, as the videos have them. /zh/ is the same page, turned from the start and with no subtitles: the front
// door for someone who reads Chinese. What it says is in content.json's "rednote".
// The red lantern is after React Bits' GlowCursor and GhostCursor (https://reactbits.dev), on transforms and one gradient.
Object.assign(Component.prototype, {
  redSide() {
    const r = this.root, src = this.$('.rnd'), door = this.$('.door');
    if (!src || !door) return;
    let z;
    try { z = JSON.parse(src.textContent); } catch (e) { return; }
    const s = this.zs = { z, on: false, subs: [], at: null, front: r.hasAttribute('data-zh') };
    const size = () => { const wk = r.classList.contains('wink'); s.wa = door.querySelector('.da').offsetWidth; s.wb = door.querySelector('.db').offsetWidth; door.style.setProperty('--dw', (wk ? s.wb : s.wa) + 'px'); };
    size();
    if (document.fonts && document.fonts.ready) document.fonts.ready.then(size);
    this.on(window, 'resize', size, { passive: true });
    s.wink = (on) => { if (s.on) on = false; r.classList.toggle('wink', on); door.style.setProperty('--dw', (on ? s.wb : s.wa) + 'px'); };
    this.on(door, 'click', () => this.toZh());
    this.on(door, 'pointerenter', () => { s.held = true; s.wink(true); });
    this.on(door, 'pointerleave', () => { s.held = false; s.wink(false); });
    this.on(door, 'focus', () => s.wink(true)); this.on(door, 'blur', () => s.wink(false));
    this.on(this.$('.toen'), 'click', () => { if (s.front) location.href = '/'; else this.toEn(); });
    try { if ((navigator.languages || [navigator.language]).some((l) => /^zh/i.test(l))) r.classList.add('readszh'); } catch (e) {}
    this.lantern();
    if (s.front) { r.classList.add('zfront'); this.toZh(true); return; }
    // Now and then, on its own, while it's on screen. Not with Reduce Motion: the underline is the way in.
    if (this.rm) return;
    let vis = true;
    const o = this.io((es) => es.forEach((en) => { vis = en.isIntersecting; }));
    if (o) o.observe(door);
    const go = () => {
      if (!vis || document.hidden || s.on) { this.later(go, 2000); return; }
      if (!s.held) { s.wink(true); this.later(() => { if (!s.held) s.wink(false); }, 2600); }
      this.later(go, 13600);
    };
    this.later(go, 9000);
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
    z.rest.forEach(([q, ts]) => this.$$(q).forEach((e, i) => { if (ts[i]) { e.classList.add('low'); pair(e, ts[i], {}); } }));
    this.$$('.zh .rback').forEach((b) => this.on(b, 'click', () => { if (s.front) location.href = '/'; else this.toEn(); }));
    this.redPhone();
  },

  // The phone: a rednote creator's page, in the same screen as the rest.
  redPhone() {
    const z = this.zs.z, from = this.$('.kss .ks');
    if (!from) return;
    const k = from.cloneNode(true);
    k.className = 'scr ks rnk';
    k.style.cssText = '';
    this.$$('.ktop', k).forEach((t) => t.remove());  // it opens on the list, so the top of the page isn't wanted
    this.$$('.lw', k).forEach((w) => { w.innerHTML = z.phone.name.replace(/[\u4e00-\u9fff]+/g, '<span class="cj">$&</span>') + '’s'; });
    this.$$('.ctabs', k).forEach((t) => this.$$('.ctab', t).forEach((c, i) => { const n = c.querySelector('.bd'), v = z.phone.tabs[i]; if (n) { if (v) n.textContent = v; else n.remove(); } }));
    const box = k.querySelector('.krows'), rows = this.$$('.krow', box);
    rows.forEach((w, i) => {
      const d = z.phone.rows[i];
      if (!d) { w.remove(); return; }
      w.style.setProperty('--k', i);
      w.classList.add('on');
      const im = w.querySelector('.dsh img'); if (im) im.src = z.base + d.img;
      w.querySelector('.nm').textContent = d.name;
      const h = w.querySelector('.hd1'); if (h) h.textContent = d.dish;
      w.querySelector('.m1').textContent = d.suburb;
      const a = w.querySelector('[data-ago]'); if (a) { a.setAttribute('data-ago', d.at); const n = Math.max(0, Math.floor((Date.now() - Date.parse(d.at)) / 864e5)); a.textContent = n < 7 ? Math.max(1, n) + 'd ago' : n < 63 ? Math.floor(n / 7) + 'w ago' : Math.floor(n / 30) + 'mo ago'; }
    });
    from.parentNode.appendChild(k);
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

  toZh(front) {
    const s = this.zs, r = this.root;
    if (s.on) return;
    const held = document.activeElement === this.$('.door');  // by keyboard: the word it's on is about to go
    s.wink(false);
    this.pairUp();
    void r.offsetWidth;
    s.on = true;
    r.classList.add('zhon');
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
    this.root.classList.remove('zhon');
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
    const put = () => { g.style.transform = 'translate3d(' + x.toFixed(1) + 'px,' + y.toFixed(1) + 'px,0)'; };
    put();
    if (this.rm) return;
    const t0 = performance.now();
    const tick = (n) => {
      requestAnimationFrame(tick);
      if (!s.on || document.hidden) return;
      const k = (n - t0) / 1000, q = to || [innerWidth * (.34 + .22 * Math.sin(k / 3.1)), innerHeight * (.5 + .2 * Math.cos(k / 4.3))], e = to ? .07 : .03;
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
