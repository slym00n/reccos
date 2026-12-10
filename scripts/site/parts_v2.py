# The redesign's sections (11 Dec 2026): the app as it is now. Imported into build.py, which owns the shared parts.
# Each function returns HTML; build.py's body() puts them in order.
import math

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


SHUF = ('<svg viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke-linecap="round" stroke-linejoin="round">'
        '<path d="M3.6 7h2.2C9.4 7 13.6 17 17.2 17H20.2" stroke="currentColor" stroke-width="2"/>'
        '<path d="M3.6 17h2.2C9.4 17 13.6 7 17.2 7H20.2" stroke="var(--n950,#0B0C1E)" stroke-width="5.2"/>'
        '<path d="M3.6 17h2.2C9.4 17 13.6 7 17.2 7H20.2" stroke="currentColor" stroke-width="2"/>'
        '<path d="M18 4.2 20.8 7 18 9.8M18 14.2 20.8 17 18 19.8" stroke="currentColor" stroke-width="2"/></svg>')
MORE = ('<svg viewBox="0 0 24 24" aria-hidden="true" fill="#ECEBFF"><circle cx="5" cy="12" r="2"/><circle cx="12" cy="12" r="2"/>'
        '<circle cx="19" cy="12" r="2"/></svg>')
ONWARD = ('<svg class="ow" viewBox="0 0 24 24" aria-hidden="true"><path d="M5 12h13M12.5 6.5 18 12l-5.5 5.5" fill="none" '
          'stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/></svg>')
MAPI = ('<svg viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="2" stroke-linejoin="round">'
        '<path d="M9 4 3.5 6v14L9 18l6 2 5.5-2V4L15 6 9 4zM9 4v14M15 6v14"/></svg>')
DIR = ('<svg viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="2" stroke-linejoin="round">'
       '<path d="M12 3 21 12 12 21 3 12z"/><path d="M9.5 13.5V11h5M12.5 8.5 15 11l-2.5 2.5" stroke-linecap="round"/></svg>')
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


def peek(cls='peek'):
    """The Peek mark: the cc eyes sneaking a look (a lid cut across, the opening narrowed under it)."""
    out = '<svg class="%s" viewBox="-235 -165 470 330" aria-hidden="true">' % cls
    for i, cx in enumerate((-112.5, 112.5)):
        out += ('<g><ellipse cx="%s" rx="108" ry="150" fill="currentColor"/>'
                '<rect class="lid" x="%s" y="-70" width="420" height="24" rx="12" fill="var(--bgp,#0B0C1E)" transform="skewX(-10)"/>'
                '<rect class="op" x="%s" y="-60" width="200" height="76" rx="30" fill="var(--bgp,#0B0C1E)" transform="skewX(-10)"/></g>'
                ) % (cx, cx - 200 + 26, cx + 12 + 26)
    return out + '</svg>'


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
            sc = [t['score'] for hh in makers for t in cr[hh]['top'].get(V[v]['category'], []) if t['venue'] == v]
            loved = [hh for hh in makers for t in cr[hh]['top'].get(V[v]['category'], []) if t['venue'] == v and t['score'] >= 8]
            n_all = sum(1 for hh, cc in cr.items() for t in cc['top'].get(V[v]['category'], []) if t['venue'] == v and t['score'] >= 8)
            ps.append({'v': V[v], 'rank': k + 1, 'avg': (sum(sc) / len(sc)) if sc else None, 'loved': loved, 'n': n_all,
                       'photo': cover_place(D, v, loved)})
        G['consensus'] = {'title': con['title'], 'makers': makers, 'covers': [cover(s) for s in src][:3], 'places': ps}
    # Creators' Guides beside it.
    G['picks'] = [card(gs[i]) for i in want.get('creators', []) if i in gs and len(places.get(i, [])) >= 4]

    # Heading to: the moments Discover shows now, each with three place photos.
    G['heading'] = []
    for m in D['heading'][:3]:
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

    # Or just ask: each place's lead video (the best-scoring creator with one), and what the creators ordered.
    a = B.CONTENT['ask']
    ids = [a['pick']['venue']] + [o['venue'] for o in a['others']]
    rail = []
    for k, vid in enumerate(ids):
        if vid not in V: continue
        revs = sorted(((t['score'], h) for h, c in cr.items() for t in c['top'].get(V[vid]['category'], []) if t['venue'] == vid),
                      key=lambda x: (-x[0], x[1]))
        lead = next(((s, h) for s, h in revs if D['video'].get('%s:%s' % (cr[h]['id'], vid))), None)
        if not lead: continue
        s, h = lead
        loc = (D['locals'].get(vid) or {}).get('score')
        drive = a['pick']['drive'] if k == 0 else next((o['drive'] for o in a['others'] if o['venue'] == vid), '')
        rail.append({'v': V[vid], 'h': h, 'still': B.live.still(D['video']['%s:%s' % (cr[h]['id'], vid)]),
                     'score': loc if loc is not None else s, 'loved': sum(1 for x, _ in revs if x >= 8), 'drive': drive,
                     'tint': cr[h]['tint'] % 6})
    G['rail'] = rail
    G['dishes'] = B.live.dishes(ids[:1]) if rail else {}


def cover_place(D, v, loved):
    for h in loved:
        c = D['creators'][h]
        vid = D['video'].get('%s:%s' % (c['id'], v))
        if vid: return B.live.still(vid)
    return D['photos'].get(v)


# ---------- hero: someone else's reccos, as the app draws it now ----------
def profile_screen(h, name, fl, focus, tabs, rows, i_on):
    c = B.D['creators'][h]
    guides = G['mine'].get(h, [])[:3]
    gc = ''.join(
        '<div class="gcard"><span class="gth">%s%s</span><span class="gtx"><span class="k">%s</span><span class="t">%s</span>'
        '<span class="n">%d places</span></span></div>' % (
            ('<img src="%s" alt="">' % img(g['cover'])) if g['cover'] else '',
            '<i class="gpl">%s</i>' % B.PLAY if g['video'] and g['cover'] else '', E(g['kicker'] or ''), E(g['title']), g['n'])
        for g in guides)
    band = ('<div class="gband"><div class="gb-h"><b>%s’s Guides</b><span>%d</span></div><div class="gb-r">%s</div></div>'
            % (E(h), len(G['mine'].get(h, [])), gc)) if guides else ''
    on = tabs[4]
    ct = B.ctabs([('restaurants', 'Restaurants', tabs[0], on == 'restaurants'), ('cafes', 'Cafés', tabs[1], on == 'cafes'),
                  ('bars', 'Bars', tabs[2], False), ('pubs', 'Pubs', tabs[3], False)])
    rr = ''.join('<div class="prow krow"><span class="rk">%d</span><div class="tx"><div class="nm">%s</div><div class="cap">%s · %s</div></div>'
                 '<span class="sc %s">%s</span></div>' % (i + 1, E(n), E(sub), B.price(t), B.band(s), B.f1(s))
                 for i, (n, sub, t, s) in enumerate(rows))
    return ('<div class="scr ks%s">%s<div class="tbar pbar">%s<span class="pr"><span class="fpill">Follow</span><i class="more">%s</i></span></div>'
            '<div class="plock"><div class="lock" role="img" aria-label="%s’s reccos"><span class="lw" aria-hidden="true">%s’s</span><wbr>%s</div></div>'
            '<div class="pid"><img src="%s" alt=""><div><div class="ph">@%s %s</div><div class="pfo">%s</div></div></div>'
            '<div class="pnums"><div><b>%d</b><span>reccos</span></div><div><b>%s</b><span>on TikTok</span></div></div>'
            '%s%s<div class="krows">%s</div><div class="home"></div></div>') % (
        ' on' if i_on else '', B.SBAR, B.BACK, MORE, E(h), E(h), B.wm(label='', live=False), B.avatar(h), h, B.VER(), focus,
        c['reviews'], fl, band, ct, rr)


# ---------- Discover: Guides ----------
def guides_block():
    con = G.get('consensus')
    if not con: return ''
    stack = ''.join('<span class="cv c%d"><img src="%s" alt=""></span>' % (i, img(u)) for i, u in enumerate(con['covers']) if u)
    faces = ''.join(face(h) for h in con['makers'][:5])
    reel = ''.join('<li><span class="rk">%d</span><span class="n">%s</span></li>' % (p['rank'], E(p['v']['name'])) for p in con['places'])
    land = []
    for p in con['places'][:4]:
        sc = ('<span class="s lov">%s</span><span class="avg">avg</span>' % B.f1(p['avg'])) if p['avg'] is not None else ''
        land.append('<div class="land" data-i="%d"><span class="lph">%s</span><span class="lt"><span class="ln">%s</span>'
                    '<span class="lm">%s · %s · #%d in the Guide</span><span class="lb">%s%d creators loved it</span></span>%s</div>' % (
                        p['rank'] - 1, ('<img src="%s" alt="">' % img(p['photo'])) if p['photo'] else '', E(p['v']['name']),
                        E(p['v']['suburb'] or ''), B.price(p['v']['price_tier'] or 1), p['rank'],
                        '<span class="fs">%s</span>' % ''.join(face(h, 'f s') for h in p['loved'][:3]), max(p['n'], len(p['loved'])), sc))
    picks = ''
    for g in G['picks'][:3]:
        picks += ('<a class="gpick" href="#get"><span class="gp-c">%s%s</span><span class="gp-t"><span class="k">%s</span><span class="t">%s</span>'
                  '<span class="by">%s<span>@%s · %d places</span></span></span>%s</a>') % (
            ('<img src="%s" alt="">' % img(g['cover'])) if g['cover'] else '', '<i class="gpl">%s</i>' % B.PLAY if g['video'] and g['cover'] else '',
            E(g['kicker'] or 'Guide'), E(g['title']), face(g['handle'], 'f s'), E(g['handle'] or ''), g['n'], B.CHEV)
    return ('<div class="guides">'
            '<div class="gd-h rv"><div class="sh">%s<h3 class="h3">Guides</h3></div>'
            '<p class="sh-l">The foodies’ Top 10s, and Melbourne’s own, put together from theirs.</p></div>'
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
def ask_block():
    rail = G.get('rail') or []
    if len(rail) < 2: return ''
    a = B.CONTENT['ask']
    P = rail[0]
    tiles = ''
    for k, r in enumerate(rail):
        tiles += ('<div class="vtl%s"><img src="%s" alt=""><span class="vt-s"><span class="m">%s</span>%s</span>%s'
                  '<span class="vt-b"><span class="n">%s</span><span class="mt">%s · %s</span><span class="vh" style="color:%s">@%s</span></span></div>') % (
            ' first' if k == 0 else '', img(r['still']), B.mk('rx-loved') if r['score'] >= 8 else '', B.f1(r['score']),
            face(r['h'], 'f b'), E(r['v']['name']), E(r['drive'] or r['v']['suburb'] or ''), B.price(r['v']['price_tier'] or 1),
            B.ACC[r['tint']], r['h'])
    names = ['<u>%s</u>' % E(r['v']['name']) for r in rail]
    loved = P['loved']
    first = ('%s is the one: %s creators loved it, and it’s %s away. %s close behind.' % (
        names[0], B.NUM[loved] if loved < len(B.NUM) else loved, E(P['drive'] or 'not far'),
        (' and '.join(names[1:3]) + (' are' if len(names) > 2 else ' is'))))
    ds = (G.get('dishes') or {}).get(P['v']['id'], [])
    if len(ds) >= 2:
        (h1, d1, _), (h2, d2, s2) = ds[0], ds[1]
        second = 'Go for the %s, @%s’s pick, or the %s @%s gave %s.' % (E(d1), h1, E(d2), h2, B.f1(s2))
    elif ds:
        second = 'Go for the %s, @%s’s pick.' % (E(ds[0][1]), ds[0][0])
    else:
        second = ''
    follow = 'What to order at %s' % P['v']['name']
    q = E(a['query'])
    chips = ('<span class="qc go">+ %s</span><span class="qc">+ Cheaper</span><span class="qc">+ Open late</span>' % E(follow))
    pv = P['v']
    row = ('<div class="arow2"><span class="mk1">%s</span><span class="tx"><span class="nm">%s</span><span class="cap">%s · %s · %s</span></span>'
           '<span class="sc %s">%s</span></div><div class="apills"><span class="pill">%sWant to try</span><span class="pill">%sDirections</span></div>') % (
        B.mk('lm-restaurants', '', 'color:var(--herb)'), E(pv['name']), E(pv['suburb'] or ''), B.price(pv['price_tier'] or 1), E(P['drive'] or ''),
        B.band(P['score']), B.f1(P['score']), B.mk('lm-want', '', 'color:var(--fnt)'), DIR)
    vp = ask_player(P)
    screen = ('<div class="scr ascr2"><div class="frost"></div>%s<div class="th-top"><span class="shr">%s</span></div>'
              '<div class="thread2"><div class="turn t1"><div class="qb">%s</div>'
              '<div class="aa"><span class="cce">%s</span><p>%s</p></div>'
              '<div class="vrail">%s</div>'
              '<div class="seeall"><span class="sa">See all %d places%s</span><span class="mapp"><i class="ring"></i>%sMap</span></div>'
              '<div class="chips">%s</div></div>'
              '<div class="turn t2"><div class="qb">%s</div><div class="aa"><span class="cce">%s</span><p>%s</p></div>%s</div></div>'
              '<div class="cbox"><span class="ph">Search places, or just ask</span><span class="ty" data-q="%s"></span><span class="cx">%s</span></div>'
              '%s</div>') % (
        B.SBAR, SHARE_R,
        q, EYES, first, tiles, len(rail), ONWARD, MAPI, chips, E(follow), EYES, second, row, q, B.CLOSE, vp)
    return ('<div class="ask">'
            '<div class="ask-t rv"><h2 class="h2">Or just ask.</h2>'
            '<p class="lede">Type it the way you’d text a friend. reccos answers with the places that fit, and every foodie’s video of them, a swipe apart.</p>'
            '<div class="prompt">%s<span>%s</span></div>'
            '<ul class="ask-n"><li>%s<span>Ask a follow-up: what to order, somewhere cheaper, open later.</span></li>'
            '<li>%s<span>Knows what’s open, how far it is and what it costs. See it all on a map.</span></li>'
            '<li>%s<span>Ask about your own lists and friends too: “what did Julie love?”</span></li></ul></div>'
            '%s</div>') % (B.ASKI % ('#C4C6E3', '#C4C6E3', '#C4C6E3'), q, B.PLAYC, B.CLOCK, B.mk('rx-loved', '', 'color:#C4C6E3'), B.phone(screen))


def ask_player(P):
    """The in-app player: every foodie's video of the pick, one swipe apart."""
    D = B.D
    cr = D['creators']
    revs = sorted(((t['score'], h) for h, c in cr.items() for t in c['top'].get(P['v']['category'], []) if t['venue'] == P['v']['id']),
                  key=lambda x: (-x[0], x[1]))
    vids = [(s, h, D['video'].get('%s:%s' % (cr[h]['id'], P['v']['id']))) for s, h in revs]
    vids = [(s, h, v) for s, h, v in vids if v][:4]
    if len(vids) < 2: return ''
    cards = ''.join('<div class="vc%s"><img src="%s" alt=""><span class="pr"><i></i></span></div>' % (' live' if i == 0 else '', img(B.live.still(v)))
                    for i, (s, h, v) in enumerate(vids))
    metas = ''.join(('<div class="vm%s"><div class="r1"><img src="%s" alt=""><div class="t"><div class="hn">@%s %s</div><div class="cap">%s on TikTok</div></div>'
                     '<span class="gb">%s</span><span class="gb">%s</span></div>'
                     '<div class="r2">%s<span class="chipS">%s</span></div></div>') % (
        ' on' if i == 0 else '', B.avatar(h), h, B.VER(), B.fl_short(cr[h]['followers']), B.MUTE, B.OUT_ICON, B.mk('rx-loved'), B.f1(s))
        for i, (s, h, v) in enumerate(vids))
    dots = ''.join('<i%s></i>' % (' class="on"' if i == 0 else '') for i in range(len(vids)))
    return ('<div class="vp" aria-hidden="true"><div class="vp-bg"></div>%s<div class="vp-top"><div class="t"><div class="l">%s</div>'
            '<div class="cap">%d videos on TikTok</div></div><span class="gb">%s</span></div>'
            '<div class="vr">%s</div><div class="vi"><div class="vd">%s</div><div class="vms">%s</div></div></div>') % (
        B.SBAR, E(P['v']['name']), len(vids), B.CLOSE, cards, dots, metas)


# ---------- Just opened: ticket T2, and Heading to ----------
def ticket(n, c, cu, sub, t, d, mo, note, first, soon):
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
        act = '<span class="tk-a">%s%s</span>' % ('Give it the first recco' if first else 'Give it a recco', ONWARD)
        corner = '<span class="tk-w" aria-label="Want to try">%s</span>' % B.mk('lm-want', '', 'color:#C4C6E3')
    return ('<a class="tk%s" href="#get"><div class="tk-b" style="background:%s"><div class="tk-m"><div class="tk-h"><span class="mw">%s</span>'
            '<div class="t"><div class="tk-n">%s</div><div class="cap">%s · %s</div></div>%s</div>%s%s</div>%s</div></a>') % (
        ' soon' if soon else '', ground, B.mk('lm-' + c, '', 'color:%s' % hue), E(n), E(' · '.join(x for x in (cu, sub) if x)), B.price(t),
        corner, ('<p class="tk-note">%s</p>' % E(note)) if note else '', act, stub)


KIND = {'music': 'ev-music', 'sport': 'ev-sport', 'party': 'ev-party', 'stage': 'ev-stage'}
DAYS = ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun']


def heading_block():
    hs = G.get('heading') or []
    if not hs: return ''
    from datetime import date
    cards = ''
    for m in hs:
        dd = date.fromisoformat(m['on'])
        when = '%s %d %s' % (DAYS[dd.weekday()], dd.day, B.live.MON[dd.month - 1])
        title = 'Heading to %s<span class="hlw">%s</span>?' % ('the ' if m['the'] else '', E(m['short']))
        pics = ''.join('<img src="%s" alt="">' % img(u) for u in m['pics'])
        cards += ('<a class="hcard" href="#get"><span class="hp">%s</span><span class="hx" aria-hidden="true">%s</span>'
                  '<span class="ht">%s</span><span class="hc">%s%s · eat and drink near %s</span></a>') % (
            pics, B.CLOSE, title, B.mk(KIND.get(m['kind'], 'lm-on')), when, E(m['near']))
    return ('<div class="hto"><div class="ht-h"><div class="sh">%s<h3 class="h3">On this week</h3></div>'
            '<p class="sh-l">Heading to a big game or a gig? Where the foodies eat nearby, and you can decide together.</p></div>'
            '<div class="hrail">%s</div></div>') % (B.mk('lm-on'), cards)


# ---------- My reccos: the recco stack ----------
def stack_screens():
    tori = B.blob('ph-tori')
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
          '<div class="ties"><span>%sToo close<br>to call</span><span>%sToo different<br>to compare</span></div></div></div><div class="home"></div></div>') % (
        B.SBAR, page, card.replace('@CHIP@', chip), UNDO, tori, B.price(1), B.mk('rx-fine'), B.blob('ph-ikkoryu'), B.price(1), B.mk('rx-close'), B.mk('rx-different'))
    rows = ''.join('<div class="prow%s"><span class="rk">%d</span><div class="tx"><div class="nm">%s</div><div class="cap">%s · %s</div></div><span class="sc %s%s"%s>%s</span></div>' % (
        ' new' if new else '', i + 1, E(n), E(sub), B.price(t), B.band(s), ' cu' if new else '', (' data-to="%s" data-at="900"' % B.f1(s)) if new else '', B.f1(s))
        for i, (n, sub, t, s, new) in enumerate(B.SAM))
    guess = ''.join('<div class="gs"><span class="mw">%s</span><span class="tx"><b>%s</b><i>%s</i></span><span class="g3">%s%s%s</span></div>' % (
        B.mk('lm-' + c, '', 'color:%s' % B.CAT[c][0]), E(n), E(m), B.mk('rx-loved'), B.mk('rx-fine-s'), B.mk('rx-disliked'))
        for c, n, m in [('restaurants', 'Supernormal', 'CBD · $$ · Saved 2 weeks ago'), ('cafes', 'Hector’s Deli', 'Richmond · $ · @brosonbites loved it'),
                        ('bars', 'Bar Liberty', 'Fitzroy · $$ · Popular near you')])
    s3 = ('<div class="scr st3">%s<div class="ml-h"><div class="lock" role="img" aria-label="my reccos"><span class="lw" aria-hidden="true">my</span><wbr>%s</div></div>%s'
          '<div class="mlrows">%s</div>'
          '<div class="lcard"><div class="lc-top"><span class="lm">%s</span><span class="ls cu" data-to="9.6" data-at="700">9.6</span><span class="lw2"><b>Heart eyes all round.</b>'
          '<i>Loved · #1 of 6 restaurants · <u>See it</u></i></span><span class="cx">%s</span></div>'
          '<div class="lnote">Add what to order, or a note</div><div class="lg"><div class="lgh">Been to any of these?</div>%s</div></div>'
          '<div class="home"></div></div>') % (
        B.SBAR, B.wm(label='', live=False), B.ctabs([('restaurants', 'Restaurants', (5, 6), True), ('cafes', 'Cafés', 3, False), ('bars', 'Bars', 2, False), ('pubs', 'Pubs', 0, False)]),
        rows, B.mk('rx-loved'), B.CLOSE, guess)
    return s1, s2, s3


# ---------- Where to? ----------
def whereto_block():
    if len(G.get('rail') or []) < 3: return ''
    r1, r2 = G['rail'][1], G['rail'][2]
    J = '<span class="pf" style="background:#3A2D5E;color:#B39BFF">J</span>'
    S = '<span class="pf" style="background:#4A2232;color:#FF8BA7">S</span>'
    poster = ('<div class="scr wt1"><div class="pbg"></div>%s<div class="wtbar">%s<span>%s</span></div>'
              '<div class="pp"><div class="k">Pass the phone to</div><div class="nm">Julie</div><div class="hidn">%s<span>Simon’s picks stay hidden</span></div>'
              '<div class="bigf"><span>J</span></div><div class="ptap">Tap your face to start</div>'
              '<div class="part">Your part: up to 2 picks, then quick calls<br>then %s Simon</div></div><div class="home"></div></div>') % (
        B.SBAR, B.CHL, B.CLOSE, peek(), S)
    duel = ('<div class="scr wt2">%s<div class="turnh">%s<b>Julie’s turn</b><span class="pips"><i class="d"></i><i class="d"></i><i></i></span></div>'
            '<div class="wtq">Which tonight?</div><div class="wtc">Call 2 of 3. Go with your gut.</div>'
            '<div class="wdc a"><img src="%s" alt=""><span class="n">%s</span><span class="m">%s · %s</span></div>'
            '<div class="wde">%s</div>'
            '<div class="wdc b"><img src="%s" alt=""><span class="n">%s</span><span class="m">%s · %s</span></div>'
            '<div class="ties"><span>%sToo close<br>to call</span><span>%sToo different<br>to compare</span></div><div class="home"></div></div>') % (
        B.SBAR, J, img(r1['still']), E(r1['v']['name']), E(r1['v']['suburb'] or ''), B.price(r1['v']['price_tier'] or 1), EYES,
        img(r2['still']), E(r2['v']['name']), E(r2['v']['suburb'] or ''), B.price(r2['v']['price_tier'] or 1), B.mk('rx-close'), B.mk('rx-different'))
    rv = G['rail'][0] if G.get('rail') else None
    reveal = ('<div class="scr wt3">%s<div class="rph"><img src="%s" alt=""></div><div class="rb"><div class="faces2">%s%s</div>'
              '<div class="k">Tonight, it’s</div><div class="nm">%s</div><div class="m">%s · %s · %s</div>'
              '<div class="whose"><span class="wq">%s<b>Whose pick was it?</b></span><span class="wa">%s<b>Julie’s pick!</b></span></div>'
              '<div class="lets">Let’s go</div><div class="again">Plan another</div></div><div class="home"></div></div>') % (
        B.SBAR, B.blob('ph-naples'), S, J, E(rv['v']['name']) if rv else 'Straight Outta Naples', E(rv['v']['suburb']) if rv else 'Maidstone',
        B.price(rv['v']['price_tier'] if rv else 2), E(rv['drive']) if rv else '9 min drive', peek('peek s'), peek('peek s'))
    return ('<div class="wt" data-io><div class="wt-t rv">'
            '<span class="wt-face">%s</span>'
            '<h2 class="h2">Out together and can’t decide?</h2>'
            '<p class="lede">Start a Where to? and pass one phone round. Everyone drops a pick or two in secret, makes a few quick calls, and reccos settles it.</p>'
            '<ul class="ask-n"><li>%s<span>Two to six of you, on one phone.</span></li><li>%s<span>Picks stay hidden. Nobody can tell whose is whose.</span></li>'
            '<li>%s<span>Nobody’s last beats somebody’s first.</span></li></ul></div>'
            '<div class="wt-p" data-loop>%s</div></div>') % (
        crowd(), B.CLOCK, peek('peek li'), B.mk('rx-loved', '', 'color:#C4C6E3'), B.phone('<div class="wss">%s%s%s</div>' % (poster, duel, reveal)))


def crowd():
    """Where to?'s face: three pairs of the cc eyes in a navy circle, each its own size and tilt (they pop in, look, pop out)."""
    pairs = [(-26, -24, .105, -10), (30, -4, .085, 9), (-6, 32, .12, -4)]
    eye = ('<ellipse cx="-112.5" rx="108" ry="150"/><ellipse cx="112.5" rx="108" ry="150"/>'
           '<g class="pu" fill="#1D2040"><rect x="-100" y="-30" width="210" height="60" rx="30" transform="skewX(-10)"/>'
           '<rect x="125" y="-30" width="210" height="60" rx="30" transform="skewX(-10)"/></g>')
    g = ''.join('<g transform="translate(%d %d) rotate(%d) scale(%s)"><g class="pr p%d">%s</g></g>' % (x, y, r, sc, i, eye)
                for i, (x, y, sc, r) in enumerate(pairs))
    return '<svg class="crowd" viewBox="-80 -80 160 160" aria-hidden="true"><circle r="80" fill="#1D2040"/><g fill="#ECEBFF">%s</g></svg>' % g
