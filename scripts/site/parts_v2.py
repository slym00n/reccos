# The redesign's sections (11 Dec 2026): the app as it is now. Imported into build.py, which owns the shared parts.
# Each function returns HTML; build.py's body() puts them in order.
import math, sys

B = None  # build.py, set by build.py before use


def init(b):
    global B
    B = b


def E(s):
    return B.e(s)


def img(url):
    """A live picture (a video's still, a venue photo): straight from storage on the site, uploaded on the canvas."""
    f = B.OUT.get('remote')
    return f(url) if f else url


# The shuffle (Marks › Shuffle, the app's ShuffleIcon): the path passing under, and its head, in the icon's colour with a
# gap where they cross; the one crossing over, and its head, in red-text. Red marks the pick.
SHUF = ('<svg viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke-linecap="round" stroke-linejoin="round">'
        '<path d="M3.6 7h2.2C9.4 7 13.6 17 17.2 17H20.2M17.6 14l3 3-3 3" stroke="currentColor" stroke-width="2"/>'
        '<path d="M3.6 17h2.2C9.4 17 13.6 7 17.2 7H20.2" stroke="var(--n950,#0B0C1E)" stroke-width="5.2"/>'
        '<path d="M3.6 17h2.2C9.4 17 13.6 7 17.2 7H20.2M17.6 4l3 3-3 3" stroke="#FF5A66" stroke-width="2"/></svg>')
# The app's house line icons used by the new sections (Icons.tsx): list, plus, send.
LISTI = ('<svg viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round">'
         '<path d="M9 6h11M9 12h11M9 18h11"/><circle cx="4.5" cy="6" r="1.2" fill="currentColor" stroke="none"/>'
         '<circle cx="4.5" cy="12" r="1.2" fill="currentColor" stroke="none"/><circle cx="4.5" cy="18" r="1.2" fill="currentColor" stroke="none"/></svg>')
PLUS = ('<svg viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="3" stroke-linecap="round">'
        '<path d="M12 5v14M5 12h14"/></svg>')
SEND = ('<svg viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="#0B0C1E" stroke-width="2.4" stroke-linecap="round" '
        'stroke-linejoin="round"><path d="M12 19V6M6.5 11.5 12 6l5.5 5.5"/></svg>')
# A list bullet for "ask a follow-up", drawn as PLAYC and CLOCK are (a 2pt ring, its glyph inside).
PLUSC = ('<svg viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="#C4C6E3" stroke-width="2" stroke-linecap="round">'
         '<circle cx="12" cy="12" r="9"/><path d="M12 8v8M8 12h8"/></svg>')


_shm = [0]


def share_mark():
    """The share mark (Marks › Share; the app's ShareMark): a tray with the cc eyes cut out and an arrow rising out of
    it, in red. Header items are marks, so the thread's share is this, not a line glyph. The eyes are true cut-outs
    (a mask), so they show whatever is behind the mark."""
    _shm[0] += 1
    i = 'shm%d' % _shm[0]
    # Each eye: an oval cut out of the tray, less the band that makes it a c (the band is drawn back in).
    cuts = ''.join('<ellipse cx="%d" cy="213" rx="19.5" ry="27" fill="#000"/>'
                   '<rect x="%d" y="202.5" width="56" height="21" rx="9" fill="#fff" transform="translate(%d 213) skewX(-10) translate(%d -213)"/>'
                   % (cx, cx - 9, cx, -cx) for cx in (122, 178))
    return ('<svg class="shm" viewBox="0 0 300 300" aria-hidden="true"><defs><mask id="%s" maskUnits="userSpaceOnUse" x="0" y="0" width="300" height="300">'
            '<rect width="300" height="300" fill="#fff"/>%s</mask></defs>'
            '<path d="M150 24 212 86H88Z" fill="#F5303F" stroke="#F5303F" stroke-width="22" stroke-linejoin="round"/>'
            '<rect x="133" y="80" width="34" height="56" rx="10" fill="#F5303F"/>'
            '<rect x="44" y="152" width="212" height="122" rx="46" fill="#F5303F" mask="url(#%s)"/></svg>') % (i, cuts, i)
MORE = ('<svg viewBox="0 0 24 24" aria-hidden="true" fill="#ECEBFF"><circle cx="5" cy="12" r="2"/><circle cx="12" cy="12" r="2"/>'
        '<circle cx="19" cy="12" r="2"/></svg>')
ONWARD = ('<svg class="ow" viewBox="0 0 24 24" aria-hidden="true"><path d="M5 12h13M12.5 6.5 18 12l-5.5 5.5" fill="none" '
          'stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/></svg>')
MAPI = ('<svg viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="2" stroke-linejoin="round">'
        '<path d="M9 4 3.5 6v14L9 18l6 2 5.5-2V4L15 6 9 4zM9 4v14M15 6v14"/></svg>')
# A link out of the app ends in the drawn arrow up and to the right (Small patterns › Links out of the app).
OUTA = ('<svg viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" '
        'stroke-linejoin="round"><path d="M7 17 17 7M9 7h8v8"/></svg>')
TICK = ('<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M5 12.5 10 17.5 19 7" fill="none" stroke="currentColor" '
        'stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/></svg>')
UNDO = ('<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M14.5 6l-6 6 6 6" fill="none" stroke="currentColor" '
        'stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/></svg>')
PEN = ('<svg viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" '
       'stroke-linejoin="round"><path d="M4 20h4L19 9l-4-4L4 16z"/></svg>')
SHARE_R = ('<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 15V4M8 8l4-4 4 4M5 13v5a2 2 0 0 0 2 2h10a2 2 0 0 0 2-2v-5" '
           'fill="none" stroke="#FF5A66" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/></svg>')
EYES = ('<svg class="eyes" viewBox="-224.5 -154 449 308" aria-hidden="true"><ellipse cx="-112.5" rx="108" ry="150" '
        'fill="currentColor"/><ellipse cx="112.5" rx="108" ry="150" fill="currentColor"/>'
        '<rect x="-100" y="-30" width="210" height="60" rx="30" fill="var(--n950,#0B0C1E)" transform="skewX(-10)"/>'
        '<rect x="125" y="-30" width="210" height="60" rx="30" fill="var(--n950,#0B0C1E)" transform="skewX(-10)"/></svg>')


_UD = [0]


def udeyes():
    """The head-to-head's eyes between the two places (LiveMark, Alright, look 'ud', cut): the Alright mark's openings
    look from one place to the other, up then down, every 2.8s (ease-in-out, held a beat at each end), with a double
    blink every 9s; at rest they look up. Each opening is the mark's own (344 x 160, corners 60, skewed -10 about the
    eyes' middle line), cut out of its own eye by a mask and moved inside it, so what's behind shows through and no
    hairline is left where an opening leaves its eye."""
    _UD[0] += 1
    n = _UD[0]

    def cut(s, x):
        return ('<mask id="ud%s%d" maskUnits="userSpaceOnUse" x="-224.5" y="-154" width="449" height="308">'
                '<rect x="-224.5" y="-154" width="449" height="308" fill="#fff"/><g transform="skewX(-10)"><g class="ude-y">'
                '<g class="ude-b"><rect x="%s" y="-80" width="344" height="160" rx="60" fill="#000"/></g></g></g></mask>') % (s, n, x)
    return ('<svg class="ude" viewBox="-224.5 -154 449 308" aria-hidden="true"><defs>%s%s</defs>'
            '<ellipse cx="-112.5" rx="108" ry="150" fill="currentColor" mask="url(#udL%d)"/>'
            '<ellipse cx="112.5" rx="108" ry="150" fill="currentColor" mask="url(#udR%d)"/></svg>') % (
        cut('L', -156.5), cut('R', 68.5), n, n)


_PK = [0]


def peek(cls='peek'):
    """The Peek mark (WhereToEyes.tsx PeekEyes, at rest): the cc eyes sneaking a look. Two full ovals, each clipped to
    itself, with a lid line cut across the top and the logo's opening, narrowed, under it; the cuts are painted in the
    colour behind the mark (--bgp), skewed as the logo's are."""
    _PK[0] += 1
    k = 'pk%d' % _PK[0]
    out = '<svg class="%s" viewBox="-235 -165 470 330" aria-hidden="true"><defs>' % cls
    out += ''.join('<clipPath id="%s%d"><ellipse cx="%s" rx="108" ry="150"/></clipPath>' % (k, i, cx) for i, cx in enumerate((-112.5, 112.5)))
    out += '</defs>'
    for i, cx in enumerate((-112.5, 112.5)):
        out += ('<g clip-path="url(#%s%d)"><ellipse cx="%s" rx="108" ry="150" fill="currentColor"/>'
                '<rect class="lid" x="%s" y="-70" width="420" height="24" rx="12" fill="var(--bgp,#0B0C1E)" transform="skewX(-10)"/>'
                '<rect class="op" x="%s" y="-60" width="344" height="76" rx="30" fill="var(--bgp,#0B0C1E)" transform="skewX(-10)"/></g>'
                ) % (k, i, cx, cx - 200, cx + 12)
    return out + '</svg>'


# The people in the page's story keep one colour each, as in the hero's chat and the payoff thread: Julie pink, Simon
# lavender (TINT/ACC in build.py).
PEOPLE = {'J': (0, 'Julie'), 'S': (4, 'Simon')}


def pf(k, cls='pf'):
    c = PEOPLE[k][0]
    return '<span class="%s" style="background:%s;color:%s">%s</span>' % (cls, B.TINT[c], B.ACC[c], k)


def pfaces(ks):
    """Small faces (rounded squares) as a list's bullet: people, where the line is about people."""
    return '<span class="pfs" aria-hidden="true">%s</span>' % ''.join(pf(k) for k in ks)


def face(h, size_cls='f'):
    a = B.avatar(h)
    return '<img class="%s" src="%s" alt="">' % (size_cls, a) if a else '<span class="%s"></span>' % size_cls


# ---------- the data the new sections need ----------
G = {}


def prepare(D):
    """Guides, Heading to and the Ask demo, from the live data."""
    V, cr = D['venues'], D['creators']
    by_uid = {c['id']: h for h, c in cr.items()}
    places = {}
    for p in D['guide_places']:
        if p['venue_id'] in V:
            places.setdefault(p['guide_id'], []).append(p['venue_id'])
    gs = {g['id']: g for g in D['guides']}

    def cover(g):
        if g.get('kind') == 'video' and g.get('video_id'):
            return B.live.still(g['video_id'])
        for v in places.get(g['id'], []):
            u = by_uid.get(g.get('user_id'))
            vid = D['video'].get('%s:%s' % (g.get('user_id'), v)) if u else None
            if vid: return B.live.still(vid)
            if D['photos'].get(v): return D['photos'][v]
        return None

    def card(g):
        h = by_uid.get(g.get('user_id'))
        kicker = g.get('kicker') or ('' if g.get('kind') == 'video' else 'Made by reccos')
        return {'id': g['id'], 'title': g['title'], 'kicker': kicker, 'handle': h, 'n': len(places.get(g['id'], [])),
                'cover': cover(g), 'video': g.get('kind') == 'video' and bool(g.get('video_id'))}

    # Each featured creator's own Guides, in their order (for the hero's profile band).
    G['mine'] = {}
    for h, c in cr.items():
        own = sorted((g for g in D['guides'] if g.get('user_id') == c['id'] and len(places.get(g['id'], [])) >= 4),
                     key=lambda g: (g.get('position') if g.get('position') is not None else 999, g['id']))
        G['mine'][h] = [card(g) for g in own]

    # The consensus Guide featured in Discover, with the creators' Guides it was made from and its places in order.
    want = B.CONTENT.get('guides', {})
    con = gs.get(want.get('consensus'))
    G['consensus'] = None
    if con and len(places.get(con['id'], [])) >= 4:
        src = [gs[i] for i in (con.get('sources') or []) if i in gs]
        makers = [by_uid[s['user_id']] for s in src if s.get('user_id') in by_uid]
        ps = []
        for k, v in enumerate(places[con['id']][:10]):
            # Every creator on reccos who's been (the app's ConsensusLine): the Guide's makers first, then the rest.
            went = [hh for hh, _ in B.live.been(D, v)]
            went = [hh for hh in went if hh in makers] + [hh for hh in went if hh not in makers]
            ps.append({'v': V[v], 'rank': k + 1, 'been': went, 'photo': D['photos'].get(v) or cover_place(D, v, went)})
        G['consensus'] = {'title': con['title'], 'makers': makers, 'covers': [cover(s) for s in src][:3], 'places': ps}
    # Creators' Guides beside it.
    G['picks'] = [card(gs[i]) for i in want.get('creators', []) if i in gs and len(places.get(i, [])) >= 4]

    # Heading to: the moments Discover shows now and the next few weeks' (the site is rebuilt weekly), each with three
    # place photos. The page shows the soonest three from today to six days on; site.js keeps that right between builds.
    G['heading'] = []
    for m in D['heading']:
        if len(G['heading']) >= 8: break
        hd = m.get('heading') or {}
        pics = []
        for sec in m.get('sections') or []:
            for pl in sec.get('places') or []:
                ph = D['photos'].get(pl['v'])
                if ph and ph not in pics: pics.append(ph)
        if len(pics) < 3: continue
        G['heading'].append({'name': m['name'], 'the': hd.get('the'), 'short': hd.get('short') or m['name'],
                             'near': hd.get('near') or m.get('place_label') or '', 'kind': hd.get('kind'),
                             'on': m.get('on_date') or (m.get('starts_at') or '')[:10], 'pics': pics[:3]})

    # Or just ask: each place with its newest creator's video, how many have been, and its Locals score if it has one.
    a = B.CONTENT['ask']
    ids = [a['pick']['venue']] + [o['venue'] for o in a['others']]
    rail = []
    for k, vid in enumerate(ids):
        if vid not in V: continue
        went = B.live.been(D, vid)
        h = next((h for h, _ in went if D['video'].get('%s:%s' % (cr[h]['id'], vid))), None)
        if not h: continue
        drive = a['pick']['drive'] if k == 0 else next((o['drive'] for o in a['others'] if o['venue'] == vid), '')
        rail.append({'v': V[vid], 'h': h, 'still': B.live.still(D['video']['%s:%s' % (cr[h]['id'], vid)]),
                     'score': (D['locals'].get(vid) or {}).get('score'), 'been': len(went), 'drive': drive, 'tint': cr[h]['tint'] % 6})
    G['rail'] = rail


def cover_place(D, v, went):
    for h in went:
        c = D['creators'][h]
        vid = D['video'].get('%s:%s' % (c['id'], v))
        if vid: return B.live.still(vid)
    return D['photos'].get(v)


# ---------- hero: a creator's reccos, as the app draws them ----------
def owner(h, name):
    """Whose page it is, inside a sentence: their name when it's one word, else their handle (the app's ownerName)."""
    return name if len((name or '').split()) == 1 else h


PLAY9 = '<i class="dpl"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M7 4.2v15.6a1.4 1.4 0 0 0 2.1 1.2l13-7.8a1.4 1.4 0 0 0 0-2.4l-13-7.8A1.4 1.4 0 0 0 7 4.2z" fill="#ECEBFF"/></svg></i>'
DOWN = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M6 9l6 6 6-6" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/></svg>'


def creator_row(r):
    """CreatorRow.tsx: led by what they had (their photo of it, which plays their video), then the place, the dish, and
    what it is, where and when. No number: creators don't give those. On the right, your bookmark."""
    hue, ground = B.CAT[r['cat']]
    pic = '<img src="%s" alt="">' % r['photo'] if r['photo'] else B.mk('lm-' + r['cat'], '', 'color:%s' % hue)
    meta = E(' · '.join(x for x in (r['kind'], r['suburb']) if x))
    return ('<div class="krow crw"><span class="dsh" style="background:%s">%s%s</span><div class="tx"><div class="nm">%s</div>%s'
            '<div class="mt"><span class="m1">%s</span><span class="m2">\u00a0· <i data-ago="%s">%s</i></span></div></div>%s</div>') % (
        ground, pic, PLAY9, E(r['name']), ('<div class="hd1">%s</div>' % E(r['dish'])) if r['dish'] else '', meta, r['at'][:10],
        B.live.ago(r['at'], B.D['today']), B.mk('lm-want', 'bk'))


def glide_at(p):
    """How far through its time the page's glide (site.css --glide) has covered p of its way."""
    lo, hi = 0.0, 1.0
    for _ in range(30):
        t = (lo + hi) / 2
        if 3 * (1 - t) ** 2 * t * .9 + 3 * (1 - t) * t * t + t ** 3 < p: lo = t
        else: hi = t
    return 3 * (1 - t) ** 2 * t * .25 + 3 * (1 - t) * t * t * .3 + t ** 3


def profile_screen(h, name, fl, focus, tabs, rows, i_on):
    """Their page from the top, scrolling to their list (site.js: .top is the top of the page; at rest it's on the list,
    with the app's small title, List and Map and the kinds of place held under the bar)."""
    c = B.D['creators'][h]
    guides = G['mine'].get(h, [])[:3]
    gc = ''.join(
        '<div class="gcard"><span class="gth">%s%s</span><span class="gtx"><span class="k">%s</span><span class="t">%s</span>'
        '<span class="n">%d places</span></span></div>' % (
            ('<img src="%s" alt="">' % img(g['cover'])) if g['cover'] else '',
            '<i class="gpl">%s</i>' % B.PLAY if g['video'] and g['cover'] else '', E(g['kicker'] or ''), E(g['title']), g['n'])
        for g in guides)
    who = owner(h, name)
    band = ('<div class="gband"><div class="gb-h"><b>%s’s Guides</b><span>%d</span></div><div class="gb-r">%s</div></div>'
            % (E(who), len(G['mine'].get(h, [])), gc)) if guides else ''
    on = tabs[4]
    tb = [('restaurants', 'Restaurants', tabs[0], on == 'restaurants'), ('cafes', 'Cafés', tabs[1], on == 'cafes'),
          ('bars', 'Bars', tabs[2], on == 'bars'), ('pubs', 'Pubs', tabs[3], on == 'pubs')]
    # The view switch (List · Map), as the app's pushed profile has it: a light thumb on List.
    seg = '<div class="vseg"><span class="on">%sList</span><span>%sMap</span></div>' % (LISTI, MAPI)
    lock = lambda label: '<div class="plock"><div class="lock"%s><span class="lw" aria-hidden="true">%s’s</span><wbr>%s</div></div>' % (
        (' role="img" aria-label="%s’s reccos"' % E(h)) if label else ' aria-hidden="true"', E(h), B.wm(label='', live=False))
    chips = ''.join('<span>%s%s</span>' % (t, DOWN) for t in (('Cuisine' if on == 'restaurants' else 'Type'), 'Where', 'Price')) + '<span class="so">Newest%s</span>' % DOWN
    said = '' if c['claimed'] else '<div class="kput">Put together by reccos from %s’s TikToks. <b>Is this you?</b></div>' % E(who)
    top = ('<div class="ktop">%s<div class="pid"><img src="%s" alt=""><div><div class="ph">@%s %s</div><div class="pfo">%s</div></div></div>%s'
           '<div class="pnums"><div><b>%d</b><span>reccos</span></div><div><b>%s</b><span>on TikTok</span></div></div>'
           '%s%s%s<div class="kchips">%s</div></div>') % (lock(True), B.avatar(h), h, B.VER(h), focus, said, c['reviews'], fl, band, seg, B.ctabs(tb, True), chips)
    # How far the list sits below where it rests, at the top of the page: the blocks above it, at their set heights.
    drop = 376 + (48 if said else 0) + (136 if band else 0) - 154
    # When List and Map reach the held bar, 68 short of the end: the bar takes over right then.
    held = round(900 * glide_at(1 - 68 / drop))
    return ('<div class="scr ks%s" style="--drop:%dpx;--held:%dms">%s<div class="krows">%s</div><div class="khd">%s<div class="khs">%s%s</div></div>'
            '<div class="kbar">%s<div class="tbar pbar">%s<span class="pr"><span class="fpill">Follow</span><i class="more">%s</i></span></div></div><div class="home"></div></div>') % (
        ' on' if i_on else '', drop, held, top, ''.join(creator_row(r) for r in rows), lock(False), seg, B.ctabs(tb, False), B.SBAR, B.BACK, MORE)


# ---------- Discover: Guides ----------
def guides_block():
    con = G.get('consensus')
    if not con: return ''
    stack = ''.join('<span class="cv c%d"><img src="%s" alt="" loading="lazy" decoding="async"></span>' % (i, img(u)) for i, u in enumerate(con['covers']) if u)
    faces = ''.join(face(h) for h in con['makers'][:5])
    def thumb(p):
        if p['photo']: return '<span class="lph"><img src="%s" alt="" loading="lazy"></span>' % img(p['photo'])
        hue, ground = B.CAT[p['v']['category']]
        return '<span class="lph none" style="background:%s">%s</span>' % (ground, B.mk('lm-' + p['v']['category'], '', 'color:%s' % hue))
    reel = ''.join('<li>%s<span class="n">%s</span></li>' % (thumb(p), E(p['v']['name'])) for p in con['places'])
    land = []
    for p in con['places'][:4]:
        # Who's been, as the Guide's rows say it (ConsensusLine). No average: creators don't give scores.
        n = len(p['been'])
        who = ('<span class="lb"><span class="fs">%s</span><span><b>%d creator%s</b> ha%s been</span></span>' % (
            ''.join(face(h, 'f s') for h in p['been'][:4]), n, '' if n == 1 else 's', 's' if n == 1 else 've')) if n else ''
        hue, ground = B.CAT[p['v']['category']]
        # No photo: its category colour with the mark large in the corner (Small patterns › Loading details).
        ph = ('<span class="lph"><img src="%s" alt="" loading="lazy" decoding="async"></span>' % img(p['photo'])) if p['photo'] else \
            '<span class="lph none" style="background:%s">%s</span>' % (ground, B.mk('lm-' + p['v']['category'], '', 'color:%s' % hue))
        # The first place rests landed, so the card is whole before it spins (and without JavaScript).
        land.append('<div class="land%s" data-i="%d">%s<span class="lt"><span class="ln">%s</span>'
                    '<span class="lm">%s · %s · #%d\u00a0in\u00a0the\u00a0Guide</span>%s</span></div>' % (
                        ' on' if p['rank'] == 1 else '', p['rank'] - 1, ph, E(p['v']['name']),
                        E(p['v']['suburb'] or ''), B.price(p['v']['price_tier'] or 1), p['rank'], who))
    picks = ''
    for g in G['picks'][:3]:
        picks += ('<a class="gpick" href="/g/%s"><span class="gp-c">%s%s</span><span class="gp-t"><span class="k">%s</span><span class="t">%s</span>'
                  '<span class="by">%s<span>@%s · %d places</span></span></span>%s</a>') % (
            g['id'], ('<img src="%s" alt="" loading="lazy" decoding="async">' % img(g['cover'])) if g['cover'] else '', '<i class="gpl">%s</i>' % B.PLAY if g['video'] and g['cover'] else '',
            E(g['kicker'] or 'Guide'), E(g['title']), face(g['handle'], 'f s'), E(g['handle'] or ''), g['n'], B.CHEV)
    return ('<div class="guides">'
            '<div class="gd-h rv"><div class="sh">%s<h3 class="h3">Guides</h3></div>'
            '<p class="sh-l">Lists from the foodies’ videos, and Melbourne’s own, put together from theirs.</p></div>'
            '<div class="gd-g">'
            '<div class="gcon" data-spin>'
            '<div class="gc-top"><span class="gstack" aria-hidden="true">%s</span><div class="gc-t"><span class="k">By %d creators</span>'
            '<span class="t">%s</span><span class="by"><span class="fs">%s</span>%d places</span></div></div>'
            '<div class="spin" aria-live="polite"><div class="reel" aria-hidden="true"><ol>%s</ol></div>%s</div>'
            '<button class="spinb" type="button"><span class="ic">%s</span>Pick one for me</button>'
            '</div>'
            '<div class="gpicks">%s</div>'
            '</div></div>') % (B.mk('lm-want'), stack, len(con['makers']), E(con['title']), faces, len(con['places']), reel,
                              ''.join(land), SHUF, picks)


# ---------- Or just ask: a conversation ----------
def locals_said(s):
    """A place's Locals score beside words, as the app says it ("Locals 8.8"); nothing until it has one."""
    return '' if s is None else '<span class="sc %s"><i class="lo">Locals </i>%s</span>' % (B.band(s), B.f1(s))


def ask_block():
    rail = G.get('rail') or []
    if len(rail) < 2: return ''
    a = B.CONTENT['ask']
    P = rail[0]
    tiles = ''
    for k, r in enumerate(rail):
        # The app's rail tile (chat.tsx OptionTile): the Locals score in ink top left if it has one, the creator's face in a 2pt ring of their
        # colour top right, then the name, how far and what it costs, and their @handle in their colour.
        tiles += ('<div class="vtl%s"><img src="%s" alt=""><span class="vt-s">%s</span><span class="vt-f" style="--ac:%s">%s</span>'
                  '<span class="vt-b"><span class="n">%s</span><span class="mt">%s · %s</span><span class="vh" style="color:%s">@%s</span></span></div>') % (
            ' first' if k == 0 else '', img(r['still']), ('<b>%s</b><i>Locals</i>' % B.f1(r['score'])) if r['score'] is not None else '', B.ACC[r['tint']],
            face(r['h'], 'f b'), E(r['v']['name']), E(r['drive'] or r['v']['suburb'] or ''), B.price(r['v']['price_tier'] or 1),
            B.ACC[r['tint']], r['h'])
    names = ['<u>%s</u>' % E(r['v']['name']) for r in rail]
    n = P['been']
    # Why it's the pick is what was asked for (content.json), never how many creators have been: others can have more.
    first = ('%s is the one: %s, and %s creator%s been. %s too.' % (
        names[0], ', '.join(x for x in (E(a['pick'].get('why') or ''), ('a %s' % E(P['drive'])) if P['drive'] else '') if x) or 'not far',
        B.NUM[n] if n < len(B.NUM) else n, ' has' if n == 1 else 's have', ' and '.join(names[1:3]) + (' fit' if len(names) > 2 else ' fits')))
    # What they had, by different people: the newest two dishes that aren't the same.
    ds = []
    for h, d in B.live.been(B.D, P['v']['id']):
        if d and not any(d.split()[0] == x.split()[0] for _, x in ds): ds.append((h, d))
    if len(ds) >= 2:
        second = 'Go for the %s @%s had, or the %s @%s had.' % (E(ds[0][1]), ds[0][0], E(ds[1][1]), ds[1][0])
    elif ds:
        second = 'Go for the %s, as @%s did.' % (E(ds[0][1]), ds[0][0])
    else:
        second = ''
    follow = 'What to order at %s' % P['v']['name']
    q = E(a['query'])
    # Follow-ups (AddChip): a drawn +, never a typed one.
    chips = ''.join('<span class="qc%s">%s%s</span>' % (' go' if i == 0 else '', PLUS, E(t)) for i, t in enumerate((follow, 'Cheaper', 'Open late')))
    pv = P['v']
    # A question about one place answers with its row, then Save and Directions as text actions (chat.tsx PlaceLine).
    row = ('<div class="arow2"><span class="mk1">%s</span><span class="tx"><span class="nm">%s</span><span class="cap">%s · %s · %s</span></span>'
           '%s</div><div class="apills"><span class="ta">%sSave</span><span class="ta">Directions%s</span></div>') % (
        B.mk('lm-' + pv['category'], '', 'color:%s' % B.CAT[pv['category']][0]), E(pv['name']), E(pv['suburb'] or ''), B.price(pv['price_tier'] or 1), E(P['drive'] or ''),
        locals_said(P['score']), B.mk('lm-want', '', 'color:var(--redt)'), OUTA)
    vp = ask_player(P)
    screen = ('<div class="scr ascr2"><div class="frost"></div>%s<div class="th-top"><span class="shr">%s</span></div>'
              '<div class="thread2"><div class="turn t1"><div class="qb">%s</div>'
              '<div class="aa"><span class="cce">%s</span><p>%s</p></div>'
              '<div class="vrail">%s</div>'
              '<div class="seeall"><span class="sa">See all %d places%s</span><span class="mapp"><i class="ring"></i>%sMap</span></div>'
              '<div class="chips">%s</div></div>'
              '<div class="turn t2"><div class="qb">%s</div><div class="aa"><span class="cce">%s</span><p>%s</p></div>%s%s</div></div>'
              '%s' + keyboard() + '<div class="cbox"><span class="ph">Search places, or just ask</span><span class="ty" data-q="%s"></span>'
              '<span class="cx"><i class="cxx">%s</i><i class="cxs">%s</i></span></div>'
              '%s</div>') % (
        B.SBAR, share_mark(),
        q, EYES, first, tiles, len(rail), ONWARD, MAPI, chips, E(follow), EYES, second, place_videos(P).replace('class="rvr"', 'class="rvr pv1"'), row, ask_map(rail, chips.replace(' go', '')), q, B.CLOSE, SEND, vp)
    return ('<section class="w askw" id="ask"><div class="ask">'
            '<div class="ask-t rv"><h2 class="h2">Just ask.</h2>'
            '<p class="lede">Type it the way you’d text a friend. reccos answers with the places that fit, and every foodie’s video of them, a swipe apart.</p>'
            '<div class="prompt">%s<span>%s</span></div>'
            '<ul class="ask-n"><li>%s<span>Ask a follow-up: what to order, somewhere cheaper, open later.</span></li>'
            '<li>%s<span>Knows what’s open, how far it is and what it costs. See it all on a map.</span></li>'
            '<li>%s<span>Ask about your own lists and friends too: “what did Julie love?”</span></li></ul></div>'
            '%s</div></section>') % (B.ASKI % ('#C4C6E3', '#C4C6E3', '#C4C6E3'), q, PLUSC, B.CLOCK, pfaces('J'), B.phone(screen, label=(
        'reccos answering “%s”: %s is the one, with %s too, each with a foodie’s video; then the places on a map, '
        'and a follow-up on what to order.') % (a['query'], P['v']['name'], ' and '.join(r['v']['name'] for r in rail[1:3]))))


# ---------- Ask's Map mode (AskMapMode / AskMap): the answer's places on the app's own map ----------
import math as _m
FACE_REACH, FACE_PX = 40, 54   # a place this near the chosen face shows as +N on it; the face with its ring and navy edge


def _merc(lng, lat, z):
    ws = 512 * 2 ** z
    sn = _m.sin(_m.radians(lat))
    return (lng + 180) / 360 * ws, (0.5 - _m.log((1 + sn) / (1 - sn)) / (4 * _m.pi)) * ws


def ask_map(rail, chips):
    """Map mode over the thread: the map edge to edge (fading into navy under the header and behind the cards), each place
    a dot (in its verdict's colour with its score where people have scored it), the chosen one its creator's face; a row of boxless cards at the foot.
    Two states: open on the first place, then a swipe to the second. Empty if any place would fall off the map's frame."""
    m = B.CONTENT['ask'].get('map')
    if not m or len(rail) < 2: return ''
    cx, cy = _merc(m['center'][0], m['center'][1], m['zoom'])
    pts = []
    for r in rail:
        v = r['v']
        if v.get('lat') is None or v.get('lng') is None: return ''
        x, y = _merc(v['lng'], v['lat'], m['zoom'])
        x, y = round(x - cx + 195, 1), round(y - cy + 422, 1)
        if not (22 <= x <= 368 and 140 <= y <= 500): return ''
        pts.append((x, y))
    # A place with no Locals score has no verdict, so no verdict's colour and no number (AskMap): ink.
    hue = lambda s: 'var(--ink)' if s is None else 'var(--red)' if s >= 8 else 'var(--gold)' if s >= 5 else 'var(--slate)'

    def side(x, y, reach, others):
        # AskMap's sideOf: the right, unless a neighbour or the screen's edge (16pt clear) is there and the left is clear.
        hit = lambda d: any(4 < (ox - x) * d < reach + 14 and abs(oy - y) < 22 for ox, oy in others)
        off = lambda d: x + reach + 16 > 390 if d > 0 else x - reach - 16 < 0
        if not hit(1) and not off(1): return 1
        return 1 if off(-1) else -1 if off(1) or not hit(-1) else 1

    def label(x, y, gap, reach, s, others, cls=''):
        # The score beside its pin: 15pt by a dot (2pt past its 16pt navy disc), 19pt by the face (6pt past its 54pt edge).
        if s is None: return ''
        d = side(x, y, reach, others)
        return '<span class="am-sc %s%s" style="left:%spx;top:%spx">%s</span>' % (
            B.band(s), cls + (' l' if d < 0 else ''), round(x + d * gap, 1), y, B.f1(s))

    states = ''
    for i in (0, 1):
        c = rail[i]
        fx, fy = pts[i]
        under = [j for j in range(len(rail)) if j != i and _m.hypot(pts[j][0] - fx, pts[j][1] - fy) < FACE_REACH]
        dots = [j for j in range(len(rail)) if j != i and j not in under]
        # Places closer than 38pt merge into a counted bubble in the app; the demo draws none, so it stays out instead.
        if any(_m.hypot(pts[a][0] - pts[b][0], pts[a][1] - pts[b][1]) < 38 for a in dots for b in dots if a < b):
            print('ask_map: two pins would merge at this zoom; the map beat is left out', file=sys.stderr)
            return ''
        out = ''
        for j in dots:
            x, y = pts[j]
            others = [pts[k] for k in dots if k != j] + [(fx, fy)]
            # Landing best first, 30ms apart (AskMap's landAt); on the swipe, the dot of the face just left pops back at 120ms.
            was = ' was' if i == 1 and j == 0 else ''
            out += '<span class="am-dot%s" style="left:%spx;top:%spx;--hu:%s;--d:%dms"></span>' % (was, x, y, hue(rail[j]['score']), min(j, 12) * 30)
            out += label(x, y, 10, 36, rail[j]['score'], others, was).replace('style="', 'style="--d:%dms;' % (min(j, 12) * 30), 1)
        more = '<b class="am-more">+%d</b>' % len(under) if under else ''
        out += '<span class="am-face" style="left:%spx;top:%spx;--hu:%s">%s%s</span>' % (fx, fy - 4, hue(c['score']), face(c['h'], 'f'), more)
        out += label(fx, fy - 4, FACE_PX / 2 + 6, 22 + 6 + 34 + 6, c['score'], [pts[k] for k in dots], ' big')
        states += '<div class="am-pins am-s%d">%s</div>' % (i, out)
    cards = ''
    for k, r in enumerate(rail):
        v = r['v']
        mins = (r['drive'] or '').replace(' drive', '')
        meta = ' · '.join(x for x in (E(mins) if mins else E(v['suburb'] or ''), B.price(v['price_tier'] or 1)) if x)
        cards += ('<div class="am-card c%d"><div class="am-top"><span class="am-st"><img src="%s" alt=""><i>%s</i></span>'
                  '<span class="am-tx"><span class="am-nm"><b>%s</b>%s</span><span class="am-mt">%s</span>'
                  '<span class="am-by">%s<span style="color:%s">@%s</span></span></span></div>'
                  '<div class="am-bt"><span class="am-w">%sWant to try</span><span class="am-r">Give it a recco</span></div></div>') % (
            k, img(r['still']), B.PLAY, E(v['name']), locals_said(r['score']), meta, face(r['h'], 'f'), B.ACC[r['tint']], r['h'],
            B.mk('lm-want', '', 'color:var(--fnt)'))
    # The header is the + search's (embedded): back, the title and the count, clear of the thread's share mark, which
    # stays top right over the map. The back chevron is the app's own BackIcon.
    back = ('<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M15 5l-7 7 7 7" fill="none" stroke="currentColor" stroke-width="2.2" '
            'stroke-linecap="round" stroke-linejoin="round"/></svg>')
    return ('<div class="amap" aria-hidden="true"><img class="am-img" src="%s" alt="">'
            '<div class="am-shade"></div><span class="am-attr">© OpenMapTiles © OpenStreetMap</span>%s'
            '%s<div class="am-head"><span class="am-bk">%s</span><span class="am-t">%s</span><span class="am-n">%d places</span></div>'
            '<div class="am-cards"><div class="am-rail">%s</div></div><div class="am-chips">%s</div></div>') % (
        B.blob(m['image']), states, B.SBAR, back, E(m['title']), len(rail), cards, chips)


def keyboard():
    """iOS's dark keyboard (Ask's box is keyboardAppearance dark), up while the question is typed: each key lights as
    its letter goes in, Shift starts on (sentence case), and the return key reads search, in iOS's blue (returnKeyType
    search, and the app doesn't set enablesReturnKeyAutomatically, so it's blue even before there's text)."""
    key = lambda k, cls='': '<b class="%s" data-k="%s">%s</b>' % (('k ' + cls).strip(), k, k)
    r1 = ''.join(key(c) for c in 'qwertyuiop')
    r2 = ''.join(key(c) for c in 'asdfghjkl')
    r3 = ''.join(key(c) for c in 'zxcvbnm')
    shift = ('<b class="k fn shf" data-k="shift"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 4 4 12.5h4.5V20h7v-7.5H20z" '
             'fill="currentColor"/></svg></b>')
    dele = ('<b class="k fn dl" data-k="del"><svg viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.8" '
            'stroke-linejoin="round" stroke-linecap="round"><path d="M8.5 5H20a1 1 0 0 1 1 1v12a1 1 0 0 1-1 1H8.5L2.5 12z"/><path d="m11 9 6 6m0-6-6 6"/></svg></b>')
    globe = ('<svg viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.6"><circle cx="12" cy="12" r="9"/>'
             '<path d="M3 12h18M12 3c2.6 2.6 3.8 5.6 3.8 9s-1.2 6.4-3.8 9c-2.6-2.6-3.8-5.6-3.8-9S9.4 5.6 12 3z"/></svg>')
    mic = ('<svg viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round">'
           '<rect x="9" y="3" width="6" height="11" rx="3"/><path d="M5.5 11a6.5 6.5 0 0 0 13 0M12 17.5V21"/></svg>')
    return ('<div class="kb" aria-hidden="true"><div class="kb-r">%s</div><div class="kb-r r2">%s</div><div class="kb-r r3">%s%s%s</div>'
            '<div class="kb-r r4"><b class="k fn n">123</b><b class="k sp" data-k=" ">space</b><b class="k fn rt" data-k="ret">search</b></div>'
            '<div class="kb-f"><span>%s</span><span>%s</span></div></div>') % (r1, r2, shift, r3, dele, globe, mic)


def pick_videos(P, n=4):
    """The creators' videos of a place, newest first: [(handle, what they had, video id)]."""
    D = B.D
    vids = [(h, d, D['video'].get('%s:%s' % (D['creators'][h]['id'], P['v']['id']))) for h, d in B.live.been(D, P['v']['id'])]
    return [(h, d, v) for h, d, v in vids if v][:n]


def ask_player(P):
    """The in-app player: every foodie's video of the pick, one swipe apart."""
    D = B.D
    cr = D['creators']
    vids = pick_videos(P)
    if len(vids) < 2: return ''
    cards = ''.join('<div class="vc%s"><img src="%s" alt=""><span class="pr"><i></i></span></div>' % (' live' if i == 0 else '', img(B.live.still(v)))
                    for i, (h, d, v) in enumerate(vids))
    metas = ''.join(('<div class="vm%s"><div class="r1"><img src="%s" alt=""><div class="t"><div class="hn">@%s %s</div><div class="cap">%s on TikTok</div></div>'
                     '<span class="gb">%s</span><span class="gb">%s</span></div>'
                     '<div class="r2">%s</div></div>') % (
        ' on' if i == 0 else '', B.avatar(h), h, B.VER(h), B.fl_short(cr[h]['followers']), B.MUTE, B.OUT_ICON, ('Order this: <b>%s</b>' % E(d)) if d else '')
        for i, (h, d, v) in enumerate(vids))
    dots = ''.join('<i%s></i>' % (' class="on"' if i == 0 else '') for i in range(len(vids)))
    return ('<div class="vp" aria-hidden="true"><div class="vp-bg"></div>%s<div class="vp-top"><div class="t"><div class="l">%s</div>'
            '<div class="cap">%d videos on TikTok</div></div><span class="gb">%s</span></div>'
            '<div class="vr">%s</div><div class="vi"><div class="vd">%s</div><div class="vms">%s</div></div></div>') % (
        B.SBAR, E(P['v']['name']), len(vids), B.CLOSE, cards, dots, metas)


# ---------- Just opened: ticket T2, and Heading to ----------
def ticket(n, c, cu, sub, t, d, mo, note, first, soon, on='', vid=None):
    hue, ground = B.CAT[c]
    if soon and d:
        stub = '<div class="tk-s" aria-label="Opens %s %s"><span class="k">Opens</span><span class="d">%s</span><span class="mo">%s</span></div>' % (d, mo, d, mo)
        act = '<span class="tk-a wt-a">%sWant to try</span>' % B.mk('lm-want', '', 'color:#ECEBFF')
        corner = ''
    elif soon:
        stub = '<div class="tk-s" aria-label="Opens soon"><span class="k">Opens</span>%s<span class="mo">soon</span></div>' % B.mk('rx-fine', 'fine', 'color:#C4C6E3')
        act = '<span class="tk-a wt-a">%sWant to try</span>' % B.mk('lm-want', '', 'color:#ECEBFF')
        corner = ''
    else:
        stub = ('<div class="tk-s" style="background:%s" aria-label="Opened %s %s"><span class="k">Opened</span><span class="d">%s</span>'
                '<span class="mo">%s</span>%s</div>') % (hue, d, mo, d, mo, B.SPARK)
        act = '<span class="tk-a">%s%s</span>' % ('See the place', ONWARD)
        # Save, on the body's top corner level with the name (T2): the app's WantToggle, 20pt in ink, a 44pt target.
        corner = '<span class="tk-w" aria-hidden="true">%s</span>' % B.mk('lm-want', '', 'color:#ECEBFF')
    # A dated Opens ticket carries its day, so the page drops it once the place has opened (site.js), between builds.
    return ('<a class="tk%s" href="/p/%s"%s><div class="tk-b" style="background:%s"><div class="tk-m"><div class="tk-h"><span class="mw">%s</span>'
            '<div class="t"><div class="tk-n">%s</div><div class="cap">%s · %s</div></div>%s</div>%s%s</div>%s</div></a>') % (
        ' soon' if soon else '', vid, (' data-on="%s"' % on) if soon and d and on else '', ground, B.mk('lm-' + c, '', 'color:%s' % hue), E(n), E(' · '.join(x for x in (cu, sub) if x)), B.price(t),
        corner, ('<p class="tk-note">%s</p>' % E(note)) if note else '', act, stub)


KIND = {'music': 'ev-music', 'sport': 'ev-sport', 'party': 'ev-party', 'stage': 'ev-stage'}
DAYS = ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun']


def heading_block():
    hs = G.get('heading') or []
    if not hs: return ''
    from datetime import date, timedelta
    # As built: the soonest three from the build's day to six days on (site.js redoes this on the visitor's day).
    today = date.fromisoformat(B.D['today'])
    show = [m for m in hs if today <= date.fromisoformat(m['on']) <= today + timedelta(days=6)][:3]
    cards = ''
    for m in hs:
        dd = date.fromisoformat(m['on'])
        when = '%s %d %s' % (DAYS[dd.weekday()], dd.day, B.live.MON[dd.month - 1])
        # A phrase never breaks inside "Heading to" (Small patterns › Highlight word, second use); the CSS balances
        # two lines so no word sits alone.
        title = 'Heading to %s<span class="hlw">%s</span>?' % ('the ' if m['the'] else '', E(m['short']))
        pics = ''.join('<img src="%s" alt="" loading="lazy" decoding="async">' % img(u) for u in m['pics'])
        # No X: it's Not for me, which needs an account ("not shown signed out", Events › Heading to).
        cards += ('<a class="hcard%s" href="/join/" data-on="%s"><span class="hp">%s</span>'
                  '<span class="ht">%s</span><span class="hc k-%s">%s<span>%s · eat and drink near %s</span></span></a>') % (
            '' if m in show else ' hc-off', m['on'], pics, title, m['kind'] if m['kind'] in KIND else 'on',
            B.mk(KIND.get(m['kind'], 'lm-on')), when, E(m['near']))
    return ('<div class="hto%s"><div class="ht-h"><div class="sh">%s<h3 class="h3">On this week</h3></div>'
            '<p class="sh-l">Heading to a big game or a gig? See where the foodies eat nearby, then decide together.</p></div>'
            '<div class="hrail" data-io>%s</div></div>') % ('' if show else ' hto-off', B.mk('lm-on'), cards)


# ---------- My reccos: the recco stack ----------
# The score's pencil (PencilIcon): tap the score to change it.
LPEN = ('<span class="lpen"><svg viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="#A6A8C8" stroke-width="2.2" stroke-linecap="round" '
        'stroke-linejoin="round"><path d="M16.5 3.5a2.1 2.1 0 0 1 3 3L7 19l-4 1 1-4Z"/></svg></span>')
# The guesses' See more (ChevronDown).
CHEV = ('<svg viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="#ECEBFF" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">'
        '<path d="M6 9l6 6 6-6"/></svg>')
CAMERA = ('<svg viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="#ECEBFF" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">'
          '<path d="M4 8h3l2-3h6l2 3h3v11H4z"/><circle cx="12" cy="13" r="3.5"/></svg>')

def stack_screens():
    tori = B.blob('ph-tori')
    # The Locals line (vsLocals): Tori no Keiji's Locals score beside your 9.6.
    lo = (B.D.get('locals') or {}).get(35, {}).get('score')
    if lo is None:
        LOCALS = '<div class="lloc">You’re one of the first locals to give it a recco.</div>'
    else:
        gap = 9.6 - lo
        LOCALS = '<div class="lloc">Locals %s · %s</div>' % (B.f1(lo), 'You’re in step with the locals.' if abs(gap) < 0.3 else 'You’re keener than the locals.' if gap > 0 else 'You’re tougher than the locals.')
    page = ('<div class="pgb"><div class="pgph"><img src="%s" alt=""></div><div class="pgt">%s<span><b>Tori no Keiji</b><i>Ramen · CBD · %s</i></span></div>'
            '<div class="pgbtn"><span class="wy">%sWant to try</span><span class="r">Been? Give it a recco</span></div>'
            '<div class="pgl"><i></i><i></i><i></i></div></div>') % (tori, B.mk('lm-restaurants', '', 'color:var(--herb)'), B.price(1), B.mk('lm-want', '', 'color:#ECEBFF'))
    card = ('<div class="pc"><span class="mw">%s</span><span class="tx"><b>Tori no Keiji</b><i>CBD · %s</i></span>@CHIP@<span class="cx">%s</span></div>') % (
        B.mk('lm-restaurants', '', 'color:var(--herb)'), B.price(1), B.CLOSE)
    hearts = ''.join('<i style="--dx:%dpx;--dy:%dpx;--rt:%ddeg">%s</i>' % (round(math.cos(math.radians(a)) * d), round(math.sin(math.radians(a)) * d), r, B.mk('rx-loved'))
                     for a, d, r in [(-90, 96, 0), (-125, 88, -18), (-55, 90, 16), (-155, 70, -24), (-25, 74, 22), (-108, 120, -8), (-72, 118, 10), (-140, 106, -14), (-40, 108, 14), (-90, 140, 4)])
    conf = ''.join('<b style="--dx:%dpx;--dy:%dpx;--rt:%ddeg;background:%s"></b>' % (round(math.cos(math.radians(a)) * d), round(math.sin(math.radians(a)) * d), r, c)
                   for a, d, r, c in [(-100, 80, 160, '#FFC247'), (-60, 84, -140, '#ECEBFF'), (-130, 92, 200, '#F5303F'), (-20, 66, -120, '#FFC247'), (-165, 64, 150, '#ECEBFF'), (-80, 130, -180, '#F5303F'), (-115, 126, 120, '#FFC247'), (-45, 124, -160, '#ECEBFF')])
    burst = '<span class="ring"></span>' + hearts + conf
    s1 = ('<div class="scr st1">%s<div class="back">%s</div><div class="stak">%s'
          '<div class="hwc"><div class="q">How was it?</div><div class="picks">'
          '<div class="pk lv"><div class="mm">%s<span class="burst">%s</span></div><span class="l">Loved it</span></div>'
          '<div class="pk fn"><div class="mm">%s</div><span class="l">It was alright</span></div>'
          '<div class="pk ds"><div class="mm">%s</div><span class="l">Not for me</span></div></div>'
          '<div class="hint">Then up to 3 quick head‑to‑heads.</div></div></div><div class="home"></div></div>') % (
        B.SBAR, page, card.replace('@CHIP@', ''), B.mk('rx-loved'), burst, B.mk('rx-fine'), B.mk('rx-disliked'))
    chip = '<span class="chipL">%sLoved</span>' % B.mk('rx-loved')
    s2 = ('<div class="scr st2">%s<div class="back">%s</div><div class="stak">%s'
          '<div class="duc"><div class="dtop"><span class="undo">%sUndo</span><span class="of">1 of 3 at most</span></div>'
          '<div class="dq">Which did you prefer?</div><div class="dcx">Placing it among your Loved restaurants</div>'
          '<div class="dc nw"><div class="in"><div class="ph"><img src="%s" alt=""></div><span class="lb">Just added</span><span class="n">Tori no Keiji</span><span class="m">CBD · %s</span></div></div>'
          '<div class="du-d"><i></i>%s<i></i></div>'
          '<div class="dc ol"><div class="in"><div class="ph"><img src="%s" alt=""></div><span class="lb">On your list</span><span class="n">Ikkoryu Fukuoka Ramen</span><span class="m">CBD · %s · 9.4</span></div></div>'
          '<div class="ties"><span>%s<b>Too close<br>to call</b></span><span>%s<b>Too different<br>to compare</b></span></div></div></div><div class="home"></div></div>') % (
        B.SBAR, page, card.replace('@CHIP@', chip), UNDO, tori, B.price(1), udeyes(), B.blob('ph-ikkoryu'), B.price(1), B.mk('rx-close'), B.mk('rx-different'))
    rows = ''.join('<div class="prow%s"><span class="rk">%d</span><div class="tx"><div class="nm">%s</div><div class="cap">%s · %s</div></div><span class="sc %s%s"%s>%s</span></div>' % (
        ' new' if new else '', i + 1, E(n), E(sub), B.price(t), B.band(s), ' cu' if new else '', (' data-to="%s" data-at="900"' % B.f1(s)) if new else '', B.f1(s))
        for i, (n, sub, t, s, new) in enumerate(B.SAM))
    # Recco another's guesses (the app's GuessRow): the mark, the name, "suburb · why it's here" (the price only when
    # there's no reason), the three faces, then Want to try's bookmark.
    guess = ''.join('<div class="gs"><span class="mw">%s</span><span class="tx"><b>%s</b><i>%s</i></span><span class="g3">%s%s%s</span><span class="gw">%s</span></div>' % (
        B.mk('lm-' + c, '', 'color:%s' % B.CAT[c][0]), E(n), E(m), B.mk('rx-loved'), B.mk('rx-fine-s'), B.mk('rx-disliked'), B.mk('lm-want', '', 'color:var(--fnt)'))
        for c, n, m in [('restaurants', 'Supernormal', 'CBD · Saved 2 weeks ago'), ('cafes', 'Hector’s Deli', 'Richmond · Reccoed by @brosonbites'),
                        ('bars', 'Bar Liberty', 'Fitzroy · Popular near you')])
    # My reccos' header marks (Simon, 6 Dec: header items are marks): the streak, share and your avatar.
    marks = ('<span class="hmarks"><span class="stk2">%s<b>4</b></span>%s%s</span>' % (
        B.mk('lm-streak', '', 'color:#FF9F1C'), share_mark(), pf('S', 'pf pfme'))).replace('%', '%%')
    s3 = ('<div class="scr st3">%s<div class="ml-h"><div class="lock" role="img" aria-label="my reccos"><span class="lw" aria-hidden="true">my</span><wbr>%s</div>' + marks + '</div>%s'
          '<div class="mlrows">%s</div>'
          '<div class="lcard"><div class="lc-top"><span class="lmk">%s</span><span class="ls cu" data-to="9.6" data-at="1600">9.6</span>' + LPEN + '<span class="lw2"><b>Tori no Keiji</b><i>Heart eyes all round.</i></span>'
          '<span class="cx">%s</span></div><div class="lrk"><span class="lov">Loved</span> · #1 of 6 restaurants · <u>See it</u></div>' + LOCALS +
          '<div class="lpa"><span class="lpa-c">' + CAMERA + '</span><span>Add photos</span></div>'
          '<div class="lnote">Add what to order, or a note</div><div class="lg"><div class="lgh">Been to any of these?</div>%s'
          '<div class="lgb"><span class="lgm">See more' + CHEV + '</span><span class="lgs">Share</span></div></div></div>'
          '<div class="home"></div></div>') % (
        B.SBAR, B.wm(label='', live=False), B.ctabs([('restaurants', 'Restaurants', (5, 6), True), ('cafes', 'Cafés', 3, False), ('bars', 'Bars', 2, False), ('pubs', 'Pubs', 0, False)]),
        rows, B.mk('rx-loved'), B.CLOSE, guess)
    return s1, s2, s3


# ---------- Where to? ----------
def whereto_block():
    if len(G.get('rail') or []) < 3: return ''
    r1, r2 = G['rail'][1], G['rail'][2]
    J, S = pf('J'), pf('S')
    jt, ja = B.TINT[PEOPLE['J'][0]], B.ACC[PEOPLE['J'][0]]
    # The poster (WhereTo.tsx PassPoster): Julie's colours over the whole screen, her name 72pt, the Peek eyes by whose
    # picks stay hidden; her face is the button, two rings breathing out of it; then her part and who's next.
    poster = ('<div class="scr wt1" style="--jt:%s;--ja:%s"><div class="pbg"></div>%s<div class="wtbar">%s<span>%s</span></div>'
              '<div class="pp"><div class="k">Pass the phone to</div><div class="nm">Julie</div><div class="hidn">%s<span>Simon’s picks stay hidden</span></div></div>'
              '<div class="bigf"><i class="rg"></i><i class="rg r2"></i><span>J</span></div>'
              '<div class="pp2"><div class="ptap">Tap your face to start</div><div class="part">Your part: up to 2 picks, then quick choices</div>'
              '<div class="then">then %s Simon</div></div><div class="home"></div></div>') % (
        jt, ja, B.SBAR, B.CHL, B.CLOSE, peek(), S)
    # A blind call on the app's head-to-head (DuelPair): Julie's turn at the top, centred; each place with who's been,
    # its name and where; the eyes between them on a hairline, looking from one to the other as the app's do; then the
    # app's one way out of a call, Too close to call (TieButton: the tie mark beside the words, no box). Where to? has no
    # Too different to compare: the app is right (Simon, 11 Dec, 11pm).
    def card(cls, r):
        return ('<div class="dc %s"><div class="in"><div class="ph"><img src="%s" alt=""></div><span class="lb">Reccoed by @%s</span>'
                '<span class="n">%s</span><span class="m">%s · %s</span></div></div>') % (
            cls, img(r['still']), r['h'], E(r['v']['name']), E(r['v']['suburb'] or ''), B.price(r['v']['price_tier'] or 1))
    duel = ('<div class="scr wt2" style="--ja:%s">%s<div class="turnh"><span class="tf">%s</span><b>Julie’s turn</b>'
            '<span class="pips"><i class="d"></i><i class="d"></i><i class="now"></i></span></div>'
            '<div class="wtq">Which tonight?</div><div class="wtc">2 of 3. Go with your gut.</div>'
            '<div class="wduo">%s<div class="du-d"><i></i>%s<i></i></div>%s</div>'
            '<div class="wtie">%s<b>Too close to call</b></div>'
            '<div class="home"></div></div>') % (
        ja, B.SBAR, pf('J', 'pf tfj'), card('nw', r1), udeyes(), card('ol', r2), B.mk('rx-close'))
    rv = G['rail'][0] if G.get('rail') else None
    # The reveal: everyone's faces meet over "Tonight, it’s", the name lands with a bounce, then where and how far;
    # Whose pick was it? rolls through the wrong guesses and lands on Julie's. Let's go and Plan another sit in the foot.
    reveal = ('<div class="scr wt3">%s<div class="rph"><img src="%s" alt=""></div><div class="rb"><div class="faces2">%s%s</div>'
              '<div class="k">Tonight, it’s</div><div class="nm">%s</div><div class="m">%s · %s<br>%s</div>'
              '<div class="whose"><span class="wq">%s<b>Whose pick was it?</b></span><span class="wr w1">%s<b>Simon’s?</b></span>'
              '<span class="wr w2">%s<b>The wildcard?</b></span><span class="wa">%s<b>Julie’s pick!</b></span></div></div>%s'
              '<div class="wfoot"><div class="lets">Let’s go</div><div class="again">Plan another</div></div><div class="home"></div></div>') % (
        B.SBAR, B.blob('ph-naples'), J, S, E(rv['v']['name']) if rv else 'Straight Outta Naples', E(rv['v']['suburb']) if rv else 'Maidstone',
        B.price(rv['v']['price_tier'] if rv else 2), E(rv['drive']) if rv else '9 min drive', peek('peek s'),
        B.mk('rx-fine-s', 'wo'), B.mk('rx-fine-s', 'wo'), B.mk('rx-fine-s', 'wo'), watch_before(rv) if rv else '')
    return ('<div class="wt" data-io><div class="wt-t rv">'
            '<div class="wt-hd"><span class="wt-face" data-loop>%s</span>'
            '<h2 class="h2">Out together and can’t decide?</h2></div>'
            '<p class="lede">Start a Food fight and pass one phone round. Everyone drops a pick or two in secret, makes a few quick choices, and reccos settles it.</p>'
            '<ul class="ask-n"><li>%s<span>On one phone, or up to 10 of you each on your own.</span></li><li>%s<span>Picks stay hidden. Nobody can tell whose is whose.</span></li>'
            '<li>%s<span>Nobody’s last beats somebody’s first.</span></li></ul></div>'
            '<div class="wt-p" data-loop>%s</div></div>') % (
        crowd(), pfaces('JS'), peek('peek li'), B.mk('rx-loved', '', 'color:var(--red)'), B.phone('<div class="wss">%s%s%s</div>' % (poster, duel, reveal), label=(
        'Food fight on one phone: it’s passed to Julie, who makes a blind choice between %s and %s; then the reveal: tonight it’s %s, '
        'Julie’s pick.') % (r1['v']['name'], r2['v']['name'], rv['v']['name'] if rv else 'Straight Outta Naples')))


def place_videos(P):
    """A place's creators' videos (PlaceVideos), as the place page's tiles (VideoFace): their face in a ring of their
    colour top right, play in the middle, what they ordered and their @handle at the foot. No verdict: they give none."""
    cr = B.D['creators']
    tiles = ''
    for h, d, v in pick_videos(P, 3):
        ac = B.ACC[cr[h]['tint'] % 6]
        tiles += ('<div class="rvt"><img src="%s" alt=""><span class="rvf" style="--ac:%s">%s</span>'
                  '<i class="rvp">%s</i><span class="rvd">%s<span style="color:%s">@%s</span></span></div>') % (
            img(B.live.still(v)), ac, face(h, 'f'), B.PLAY, ('<b>%s</b>' % E(d)) if d else '', ac, h)
    return ('<div class="rvr">%s</div>' % tiles) if tiles else ''


def watch_before(P):
    """The reveal's Watch before you go: the place's videos under a headline, running on under the foot."""
    row = place_videos(P)
    return ('<div class="rvid"><div class="rvh">Watch before you go</div>%s</div>' % row) if row else ''


def crowd():
    """Where to?'s face (WhereToEyes.tsx CrowdEyes): three pairs of eyes in a navy circle, each a different size and tilt,
    with the logo's opening cut into each eye; they pop in one by one, chatter, all look the same way, then pop out, on an
    8s loop. The pairs and their keyframes are the app's, at 72px (its 48pt units x 1.5)."""
    return '<span class="crowd" aria-hidden="true">' + CROWD + '</span>'


CROWD = '<span class="cp cp0"><svg viewBox="-235 -165 470 330" aria-hidden="true"><clipPath id="crc00"><ellipse cx="-112.5" rx="108" ry="150"/></clipPath><g clip-path="url(#crc00)"><ellipse cx="-112.5" rx="108" ry="150" fill="#A6A8C8"/><g class="cl"><rect x="-156.5" y="-80" width="344" height="160" rx="60" fill="#1D2040" transform="translate(-112.5 0) skewX(-10) translate(112.5 0)"/></g></g><clipPath id="crc01"><ellipse cx="112.5" rx="108" ry="150"/></clipPath><g clip-path="url(#crc01)"><ellipse cx="112.5" rx="108" ry="150" fill="#A6A8C8"/><g class="cl"><rect x="68.5" y="-80" width="344" height="160" rx="60" fill="#1D2040" transform="translate(112.5 0) skewX(-10) translate(-112.5 0)"/></g></g></svg></span><span class="cp cp1"><svg viewBox="-235 -165 470 330" aria-hidden="true"><clipPath id="crc10"><ellipse cx="-112.5" rx="108" ry="150"/></clipPath><g clip-path="url(#crc10)"><ellipse cx="-112.5" rx="108" ry="150" fill="#ECEBFF"/><g class="cl"><rect x="-156.5" y="-80" width="344" height="160" rx="60" fill="#1D2040" transform="translate(-112.5 0) skewX(-10) translate(112.5 0)"/></g></g><clipPath id="crc11"><ellipse cx="112.5" rx="108" ry="150"/></clipPath><g clip-path="url(#crc11)"><ellipse cx="112.5" rx="108" ry="150" fill="#ECEBFF"/><g class="cl"><rect x="68.5" y="-80" width="344" height="160" rx="60" fill="#1D2040" transform="translate(112.5 0) skewX(-10) translate(-112.5 0)"/></g></g></svg></span><span class="cp cp2"><svg viewBox="-235 -165 470 330" aria-hidden="true"><clipPath id="crc20"><ellipse cx="-112.5" rx="108" ry="150"/></clipPath><g clip-path="url(#crc20)"><ellipse cx="-112.5" rx="108" ry="150" fill="#ECEBFF"/><g class="cl"><rect x="-156.5" y="-80" width="344" height="160" rx="60" fill="#1D2040" transform="translate(-112.5 0) skewX(-10) translate(112.5 0)"/></g></g><clipPath id="crc21"><ellipse cx="112.5" rx="108" ry="150"/></clipPath><g clip-path="url(#crc21)"><ellipse cx="112.5" rx="108" ry="150" fill="#ECEBFF"/><g class="cl"><rect x="68.5" y="-80" width="344" height="160" rx="60" fill="#1D2040" transform="translate(112.5 0) skewX(-10) translate(-112.5 0)"/></g></g></svg></span>'


# ---------- Discover: every place on one map ----------
MW, MH, MZ, MC = 1176, 560, 10.4, (145.01, -37.832)   # the frame, its zoom and its centre
MS = 0.6   # the smallest the frame is drawn at (a 740px window): names and photos keep their size, so they take more of it
LABELS = [('CBD', 144.963, -37.8136), ('Essendon', 144.917, -37.748), ('Footscray', 144.899, -37.8), ('Sunshine', 144.832, -37.782),
          ('St Kilda', 144.981, -37.866), ('Box Hill', 145.122, -37.819), ('Glen Waverley', 145.165, -37.879),
          ('Werribee', 144.66, -37.9), ('Dandenong', 145.215, -37.987), ('Preston', 145.0, -37.74), ('Oakleigh', 145.09, -37.9)]


def city_map():
    """Every place the foodies have been, as dots in the app's category colours, on the app's own map colours. The logo
    tabs (Tabs, starting with All as a map's do) show one kind at a time."""
    import json, os
    D = B.D
    ids = {t['venue'] for c in D['creators'].values() for ts in c['been'].values() for t in ts}
    cx, cy = _merc(MC[0], MC[1], MZ)

    def at(lng, lat):
        x, y = _merc(lng, lat, MZ)
        return round(x - cx + MW / 2, 1), round(y - cy + MH / 2, 1)
    # Dealt into eight layers, each dot ringed in the land's colour, so the CBD stays dots and no kind buries another.
    layers, n = [{} for _ in range(8)], {}
    for i in sorted(ids):
        v = D['venues'].get(i)
        if not v: continue
        n[v['category']] = n.get(v['category'], 0) + 1
        if v.get('lat') is None or v.get('lng') is None: continue
        x, y = at(v['lng'], v['lat'])
        if -20 < x < MW + 20 and -20 < y < MH + 20: layers[i * 7919 % 8].setdefault(v['category'], []).append('M%g %gh0' % (x, y))
    order = ['restaurants', 'cafes', 'bars', 'pubs']
    defs = dots = ''
    for k, g in enumerate(layers):
        have = [c for c in order if g.get(c)]
        defs += ''.join('<path id="cm%d%s" d="%s"/>' % (k, c, ''.join(g[c])) for c in have)
        dots += ''.join('<use class="cm-r" data-c="%s" href="#cm%d%s"/>' % (c, k, c) for c in have)
        dots += ''.join('<use class="cm-d" data-c="%s" href="#cm%d%s" stroke="%s"/>' % (c, k, c, B.CAT[c][0]) for c in have)
    # Port Phillip as one [lng, lat] ring, its corners rounded off. The coast is OpenStreetMap's: west of Williamstown
    # traced from the app's own map (ask-map.webp), the rest from geo-maps' lands and the places on the beach.
    pts = [at(*q) for q in json.load(open(os.path.join(B.HERE, 'coast.json'), encoding='utf-8'))]
    mid = lambda a, b: '%g %g' % (round((a[0] + b[0]) / 2, 1), round((a[1] + b[1]) / 2, 1))
    bay = 'M' + mid(pts[-1], pts[0]) + ''.join('Q%g %g %s' % (p[0], p[1], mid(p, pts[(k + 1) % len(pts)])) for k, p in enumerate(pts)) + 'Z'
    # A few of what the foodies had, each over its own place and clear of the CBD, where most of the dots are.
    kx, ky = at(144.963, -37.8136)
    pins, used = '', []
    for h, a, _, _, new in B.CREATORS:
        c = D['creators'][h]
        for name, ph in new:
            v = next((D['venues'][t['venue']] for ts in c['been'].values() for t in ts if t['venue'] in D['venues'] and D['venues'][t['venue']]['name'] == name), None)
            if not v or v.get('lat') is None: continue
            x, y = at(v['lng'], v['lat'])
            if not (90 < x < MW - 90 and 130 < y < MH - 40) or any(abs(x - q) < 112 and abs(y - r) < 134 for q, r in used): continue
            if abs(x - kx) < 92 and ky - 44 < y < ky + 160: continue
            used.append((x, y))
            # On a phone the frame shows the middle only (284 to 751): a pin it would cut steps out.
            pins += ('<a class="cm-p%s" href="/p/%s" data-c="%s" style="left:%.2f%%;top:%.2f%%" aria-label="%s, reviewed by @%s"><img class="d" src="%s" alt="" loading="lazy">'
                     '<img class="f" src="%s" alt="" loading="lazy"></a>') % ('' if 326 < x < 700 else ' far', v['id'], v['category'], x / MW * 100, y / MH * 100, E(name), h, ph, B.avatar(h))
            break
    # Suburb names, less any a photo would cover.
    labs = ''
    for t, lng, lat in LABELS:
        x, y = at(lng, lat)
        w = (len(t) * 3.7 + 6) / MS
        if not (w < x < MW - w and 40 < y < MH - 16) or any(abs(x - q) < 46 + w and -14 < r - y + 12 < 146 for q, r in used): continue
        labs += '<span%s style="left:%.2f%%;top:%.2f%%">%s</span>' % ('' if 294 + w < x < 741 - w else ' class="far"', x / MW * 100, y / MH * 100, t)
    x, y = at(144.9, -37.915)
    labs += '<span class="sea" style="left:%.2f%%;top:%.2f%%">Port Phillip</span>' % (x / MW * 100, y / MH * 100)
    total = '{:,}'.format(sum(n.values()))
    tab = ('<button type="button" role="tab" class="cm-k{on}" id="cmt-{k}" aria-controls="cm-map" aria-selected="{sel}" tabindex="{ti}" data-c="{c}" style="--c:{hue}" aria-label="{t}, {n}">'
           '<span class="mw">{mark}<i class="bd">{n}</i></span><span class="kn">{t}</span></button>')
    tabs = tab.format(on=' on', k='all', sel='true', ti=0, c='', hue='var(--ink)', t='All', n=total, mark=B.mk('rx-fine-s'))
    for c, t in zip(order, ('Restaurants', 'Cafés', 'Bars', 'Pubs')):
        tabs += tab.format(on='', k=c, sel='false', ti=-1, c=c, hue=B.CAT[c][0], t=t, n='{:,}'.format(n.get(c, 0)), mark=B.mk('lm-' + c))
    return ('<div class="cm rv"><div class="cm-h"><h3 class="h2">{total} places, one\u00a0map.</h3>'
            '<p class="lede">Every place the foodies have filmed, so you can start with what’s close.</p></div>'
            '<div class="cm-f" role="tablist" aria-label="Kinds of place">{tabs}</div>'
            '<div class="cm-m" id="cm-map" role="tabpanel" aria-labelledby="cmt-all"><div class="cm-in"><svg viewBox="0 0 {w} {h}" aria-hidden="true"><defs>{defs}</defs><path class="cm-w" d="{bay}"/>{dots}</svg>'
            '<div class="cm-t" aria-hidden="true">{labs}</div>{pins}</div>'
            '<a class="cm-o" href="https://www.openstreetmap.org/copyright">© OpenStreetMap</a></div></div>').format(
        total=total, tabs=tabs, w=MW, h=MH, defs=defs, bay=bay, dots=dots, labs=labs, pins=pins)
