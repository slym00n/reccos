"""The reccos landing page, generated from live data.

    python3 scripts/site/build.py            writes site/index.html and site/data.json

Templates, styles and behaviour live next to this file; the live numbers come from data.py; who and what is featured
is in content.json. The GitHub Action in .github/workflows/landing-data.yml runs this every hour and commits only when
the page changed. Standard library only, but for Pillow, which makes the small copies of live photos (without it the page
uses the photos as they are).
"""
import hashlib, html, io, json, os, re, sys, urllib.request
from datetime import datetime
from zoneinfo import ZoneInfo

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import data as live  # noqa: E402
import parts_v2 as V2  # noqa: E402

def rd(name): return open(os.path.join(HERE, name), encoding='utf-8').read()

LET = json.loads(rd('wm.json'))['letters']
DEFS = rd('defs.svgfrag')
CSS = rd('site.css')
FX = rd('fx.css') + rd('fxcards.css') + rd('flip.css')  # the landing page's effects only (docs.py takes CSS for the four pages)
JS = rd('eyes.js') + '\n' + rd('site.js') + '\n' + rd('fx.js') + '\n' + rd('fxcards.js') + '\n' + rd('flip.js')
# The files share one object, so a function named twice silently replaces the first (28 Dec: the cards' deal() took
# the phone hero's, and its dishes vanished). The build stops instead.
_fns = re.findall(r'^  (?:async )?([\w$]+)\([^)\n]*\) \{', JS, re.M)
_twice = sorted({f for f in _fns if _fns.count(f) > 1})
if _twice: raise SystemExit('Named twice across site.js, fx.js, fxcards.js and flip.js: %s' % ', '.join(_twice))
QR = rd('qr.svg')
CONTENT = json.loads(rd('content.json'))
SUB = [p + 'Z' for p in LET.split('Z') if p.strip()]
RE, OS = ''.join(SUB[:3]), ''.join(SUB[3:])

# Where Get the app goes (Simon, 11 Dec): reccos isn't on the App Store yet, so every way into the app goes to the invite
# page, which walks people through installing it with Apple's TestFlight. The hero's QR code encodes the same address
# (qr.svg: segno, error correction H, so the eyes over its middle don't stop it scanning).
JOIN = 'https://getreccos.com/join/'
# The one-minute walkthrough "See how it works" opens: none yet, so the button and its player stay off the page (a button
# that opens a placeholder is a dead end). Set content.json's "film" to its address to bring them back.
FILM = CONTENT.get('film')

# Where an image is served from. The site uses its own img/ folder; a design-canvas build swaps these.
OUT = {'asset': None, 'avatar': None, 'thumb': None}
def blob(k): return OUT['asset'](k)
def who(h):
    """A creator, TikTok's or rednote's."""
    return (D['creators'].get(h) or ((D['red'] or {}).get('creators') or {}).get(h)) if D else None
def avatar(h):
    if OUT['avatar']:
        a = OUT['avatar'](h)
        if a: return a
    c = who(h)
    return (c and c['avatar']) or ''
def thumb(url, w, h):
    """A live photo at the size the page shows it (see build_site); the photo as it is where there's no small copy."""
    return (OUT['thumb'](url, w, h) if OUT.get('thumb') else None) or V2.img(url)
def e(s): return html.escape(s, quote=True)

ACC = ['#FF8BA7', '#7DA2FF', '#74D394', '#F2BE6B', '#B39BFF', '#5FD0DC']
TINT = ['#4A2232', '#22305A', '#24402F', '#4A3A1F', '#352C5C', '#1F4048']
CAT = {'restaurants': ('#9CCE62', '#242C34'), 'cafes': ('#DEA678', '#2C2737'), 'bars': ('#AA8CFF', '#262447'), 'pubs': ('#54C4D6', '#1C2B42')}

# ---------- small parts ----------
_wm = [0]
def wm(cls='', label='reccos', live=True, color='currentColor'):
    _wm[0] += 1
    i = 'w%d' % _wm[0]
    eyes = ''
    masks = ''
    for k, cx in enumerate((428.6, 653.6)):
        masks += ('<mask id="%s%d" maskUnits="userSpaceOnUse" x="%.1f" y="-6" width="236" height="312">'
                  '<rect x="%.1f" y="-6" width="236" height="312" fill="#fff"/>'
                  '<rect class="open" x="%.1f" y="70" width="344" height="160" rx="60" fill="#000" transform="translate(%.1f 150) skewX(-10) translate(%.1f -150)"/>'
                  '<rect class="shut" x="%.1f" y="143" width="344" height="22" rx="11" fill="#000" transform="translate(%.1f 154) skewX(-10) translate(%.1f -154)"/>'
                  '</mask>') % (i, k, cx - 118, cx - 118, cx - 44, cx, -cx, cx - 34, cx, -cx)
        eyes += '<ellipse cx="%.1f" cy="150" rx="108" ry="150" mask="url(#%s%d)"/>' % (cx, i, k)
    a11y = ('role="img" aria-label="%s"' % e(label)) if label else 'aria-hidden="true" focusable="false"'
    return ('<svg class="wm%s%s" viewBox="0 -2 1117.64 304" %s><defs>%s</defs>'
            '<g fill="%s"><path d="%s" fill-rule="evenodd"/>%s</g></svg>') % (' live' if live else '', (' ' + cls) if cls else '', a11y, masks, color, LET, eyes)

def mk(sym, cls='', style=''):
    st = (' style="%s"' % style) if style else ''
    return '<svg class="mk %s"%s aria-hidden="true" focusable="false"><use href="#%s" width="100%%" height="100%%"/></svg>' % (cls, st, sym)

def price(t):
    out = '$' * t
    if t < 3: out += '<span class="g4">$</span>'
    if t < 2: out += '<span class="g2">$</span>'
    return out

def band(s):
    return 'lov' if s >= 8 else 'fin' if s >= 5 else 'dis'

def f1(s): return live.fixed1(s)

PLAY = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M7 4.5v15a1 1 0 0 0 1.5.86l12.5-7.5a1 1 0 0 0 0-1.72L8.5 3.64A1 1 0 0 0 7 4.5Z" fill="#ECEBFF"/></svg>'
CHEV = '<svg class="chev" viewBox="0 0 24 24" aria-hidden="true"><path d="M9 6l6 6-6 6" fill="none" stroke="#7C7FA6" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/></svg>'
BACK = '<svg width="24" height="24" viewBox="0 0 24 24" aria-hidden="true"><path d="M15 5l-7 7 7 7" fill="none" stroke="#ECEBFF" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/></svg>'
ASKI = ('<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M14.2 4.6A7 7 0 1 0 17.4 11.2" stroke="%s" stroke-width="2.1" stroke-linecap="round" fill="none"/>'
        '<path d="M15.4 15.9L20 20.5" stroke="%s" stroke-width="2.1" stroke-linecap="round"/><path d="M18.6 1.6c.38 2.08.92 2.62 3 3-2.08.38-2.62.92-3 3-.38-2.08-.92-2.62-3-3 2.08-.38 2.62-.92 3-3z" fill="%s"/></svg>')
ARROW = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M5 12h14M13 6l6 6-6 6" fill="none" stroke="#ECEBFF" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/></svg>'
CLOSE = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M6 6l12 12M18 6L6 18" fill="none" stroke="#ECEBFF" stroke-width="2.2" stroke-linecap="round"/></svg>'
SBAR = ('<div class="sbar"><span>9:41</span><span class="ic">'
        '<svg width="18" height="12" viewBox="0 0 18 12" fill="#ECEBFF"><rect x="0" y="7.5" width="3" height="4.5" rx="1"/><rect x="5" y="5" width="3" height="7" rx="1"/><rect x="10" y="2.5" width="3" height="9.5" rx="1"/><rect x="15" y="0" width="3" height="12" rx="1"/></svg>'
        '<svg width="16" height="12" viewBox="0 0 16 12" fill="#ECEBFF"><path d="M8 11.6l2.4-2.5a3.4 3.4 0 0 0-4.8 0z"/><path d="M8 5.3c1.8 0 3.4.7 4.6 1.9l1.2-1.2A8.1 8.1 0 0 0 8 3.6 8.1 8.1 0 0 0 2.2 6l1.2 1.2A6.4 6.4 0 0 1 8 5.3z"/><path d="M8 1.7c2.8 0 5.3 1.1 7.2 2.9L16.4 3.4A11.8 11.8 0 0 0 8 0 11.8 11.8 0 0 0-.4 3.4l1.2 1.2A10.1 10.1 0 0 1 8 1.7z"/></svg>'
        '<svg width="27" height="13" viewBox="0 0 27 13" fill="#ECEBFF"><rect x=".5" y=".5" width="23" height="12" rx="3.8" fill="none" stroke="#ECEBFF" stroke-opacity=".35"/><rect x="2" y="2" width="20" height="9" rx="2.4"/><path d="M25 4.4v4.2c.8-.3 1.4-1.1 1.4-2.1s-.6-1.8-1.4-2.1z" fill-opacity=".4"/></svg>'
        '</span></div>')
# The tick is a creator's once they've claimed their page (the app: profiles.claimed_at), never on one we put together.
VER = lambda h: mk('lm-verified', 'vt', 'color:#5B8CFF') if D['creators'].get(h, {}).get('claimed') else ''
MUTE = '<svg viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="#ECEBFF" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M11 5L6 9H3v6h3l5 4z" fill="#ECEBFF"/><path d="M16 9.5l5 5M21 9.5l-5 5"/></svg>'
OUT_ICON = '<svg viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="#ECEBFF" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M14 4h6v6M20 4l-9 9M18 14v5a1 1 0 0 1-1 1H5a1 1 0 0 1-1-1V7a1 1 0 0 1 1-1h5"/></svg>'

def phone(inner, cls='', label=None):
    # A phone that shows a demo is one picture to a screen reader, named by what it shows; its mock screens aren't read.
    a = (' role="img" aria-label="%s"' % e(label)) if label else ''
    return '<div class="phone %s"%s><div class="clip">%s</div></div>' % (cls, a, inner)

def qr_svg(): return QR

# ---------- data: live from Supabase (see prepare) ----------
D = None
CREW, REDS, CREATORS, TICKETS, STRIP, FACTS = [], [], [], [], [], {}
TOTAL_OPEN = 0
NUM = ['no', 'one', 'two', 'three', 'four', 'five', 'six', 'seven', 'eight', 'nine', 'ten']

def fl_short(label):
    """'35.9k on TikTok' as the templates want it ('35.9k'); they add 'on TikTok' themselves."""
    return re.sub(r'\s*on (?:TikTok|rednote)\s*$', '', label or '')

def prepare(data):
    """Turn the live data into the shapes the templates use."""
    global D, CREW, REDS, RCARDS, CREATORS, TICKETS, STRIP, FACTS, TOTAL_OPEN
    D = data
    V = D['venues']
    cr = D['creators']
    FACTS = D['facts']

    # Creators give no scores, and nothing here ranks their places (Simon, 15 Dec 2026): their pages are led by what they
    # had, newest first, as the app draws them.
    photos = {}
    def had(c, v):
        """What they had there: their own photo of it, else the place's (the app's DishPhoto)."""
        if c['id'] not in photos: photos[c['id']] = live.dish_photos(c['id'])
        return photos[c['id']].get(v) or D['photos'].get(v)

    # The hero: each featured creator's newest in one category, with the stills of the videos they came from.
    def crew(picks, people, venues, video, seen=None):
        out = []
        for s in picks:
            c = people.get(s['handle'])
            if not c: continue
            if c['id'] not in photos: photos[c['id']] = live.dish_photos(c['id'], seen)
            # (The app falls back to a still of their video where there's no photo of the food; here those wait their turn.)
            new = [t for t in c['been'].get(s['category'], []) if t['venue'] in venues and had(c, t['venue'])][:6]
            if not new: continue
            rows = []
            for t in new:
                v = venues[t['venue']]
                rows.append({'name': v['name'], 'dish': t['dish'], 'kind': live.kind(v), 'suburb': v['suburb'] or '', 'at': t['at'],
                             'photo': thumb(had(c, t['venue']), 130, 173), 'cat': v['category']})
            by_vid = {}
            for i, t in enumerate(new):
                vid = video.get('%s:%s' % (c['id'], t['venue']))
                if vid: by_vid.setdefault(vid, []).append(i)
            tiles = [(live.still(vid), rws) for vid, rws in by_vid.items()]
            n = c['counts']
            tabs = (n.get('restaurants', 0), n.get('cafes', 0), n.get('bars', 0), n.get('pubs', 0), s['category'])
            out.append((c['handle'], c['name'], fl_short(c['followers']), e(c['focus']), tabs, rows, tiles))
        return out
    CREW = crew(CONTENT['sort'], cr, V, D['video'])
    # The rednote side's (flip.js), by the same rules.
    red = D['red'] or {'creators': {}, 'venues': {}, 'video': {}}
    REDS = crew(CONTENT['rednote']['sort'], red['creators'], red['venues'], red['video'], live.SEEN)

    # Discover's cards: how many places, followers, and the last three things they had, from their own videos.
    CREATORS = []
    for h in CONTENT['cards']:
        c = cr.get(h)
        if not c or not c['been']: continue
        had(c, 0)
        new = sorted((t for ts in c['been'].values() for t in ts if t['venue'] in V and t['venue'] in photos[c['id']]), key=lambda t: t['at'], reverse=True)[:3]
        if len(new) < 3: continue
        CREATORS.append((h, c['tint'] % 6, c['reviews'], fl_short(c['followers']), [(V[t['venue']]['name'], thumb(photos[c['id']][t['venue']], 220, 293)) for t in new]))

    # The same for the rednote side: rednote's creators in their place, the ones in content.json first.
    RCARDS, first = [], [x['handle'] for x in CONTENT['rednote']['cards']]
    seals = {x['handle']: x.get('seal') for x in CONTENT['rednote']['cards']}
    for h in first + [h for h in red['creators'] if h not in first]:
        c = red['creators'].get(h)
        if not c or not c['been'] or not c['avatar'] or len(RCARDS) == 6: continue
        if c['id'] not in photos: photos[c['id']] = live.dish_photos(c['id'], live.SEEN)
        new = sorted((t for ts in c['been'].values() for t in ts if t['venue'] in red['venues'] and t['venue'] in photos[c['id']]), key=lambda t: t['at'], reverse=True)[:3]
        if len(new) < 3: continue
        RCARDS.append((h, c['name'], c['reviews'], fl_short(c['followers']), [(red['venues'][t['venue']]['name'], thumb(photos[c['id']][t['venue']], 220, 293)) for t in new], seals.get(h)))

    # Just opened: the rail Discover shows today, by the app's rules.
    rail, TOTAL_OPEN = live.tickets(D)
    TICKETS = []
    for t in rail:
        v, o = t['v'], t['o']
        d, mo = t['dm'] if t['dm'] else ('', '')
        TICKETS.append((v['name'], v['category'], v['cuisine'] or '', v['suburb'] or '', v['price_tier'] or 1, d, mo, o['note'] or '', t['first'], t['soon'], o['opened_on'] or '', v['id']))

    # The creators strip: each still with the place it's of (the claim's pitch names them the same way).
    STRIP = []
    for h, vid, still in CONTENT['strip']:
        c = cr.get(h)
        if c and vid in V and any(t['venue'] == vid for ts in c['been'].values() for t in ts): STRIP.append((h, still, V[vid]['name']))

    V2.prepare(D)

TILES = [('0%', '5%', '-9deg', '1%', '3%'), ('21%', '0%', '6deg', '73%', '10%'), ('6%', '32%', '4deg', '6%', '27%'), ('27%', '27%', '-5deg', '71%', '37%'), ('1%', '61%', '-3deg', '0%', '51%'), ('22%', '64%', '8deg', '74%', '64%'), ('38%', '47%', '-6deg', '8%', '75%')]
SAM = [('Tori no Keiji', 'CBD', 1, 9.6, True), ('Ikkoryu Fukuoka Ramen', 'CBD', 1, 9.4, False), ('Sara Ramen & Yakitori', 'CBD', 2, 9.1, False),
       ('Ginza Kagari', 'CBD', 1, 8.8, False), ('Supernormal', 'CBD', 2, 8.4, False), ('Meetbowl Collins', 'CBD', 1, 7.6, False)]
FAQ = [
    ('Is reccos free?', 'Yes. reccos is free to download and free to use.'),
    ('Is it only Melbourne?', 'For now, yes. reccos is starting with Melbourne and the people who review its food.'),
    ('Is there an Android app?', 'Not yet. reccos is iPhone only for now.'),
]

def header():
    return ('<header class="hd"><div class="w">'
            '<a class="brand" href="#top" aria-label="reccos, back to the top">%s</a>'
            # The rednote side (flip.js): back from it, and the way in for a browser that reads Chinese. Both hidden until then.
            '<button class="toen" type="button" lang="en">Back to English</button><a class="tocn" href="/zh/" lang="zh-Hans" hreflang="zh-Hans">中文</a>'
            '<nav class="nav" aria-label="For creators"><a href="#creators" data-creators>%s<span class="nw"><span class="na">Make food TikToks?</span><span class="nb" aria-hidden="true">Make food rednotes?</span></span></a></nav>'
            '<a class="gta" href="%s"><span class="chip" aria-hidden="true">%s%s</span>Get the app</a>'
            '</div></header>') % (wm(label='reccos'), mk('lm-verified'), JOIN, mk('rx-fine-s', 'eo'), mk('rx-loved', 'eh'))

# The highlighter from the invite page (site/join/index.html, SWIPE and PASS): one thick swipe behind the word with rough
# ends, and a second, lighter pass over it. Fainter here, since the word on it is red too (Simon, 29 Dec).
SWIPE = ('<svg class="sw" viewBox="0 0 100 20" preserveAspectRatio="none" aria-hidden="true" focusable="false">'
         '<path class="s1" d="M4 7.6 C24 6.8 48 5.2 70 3.9 C80 3.3 89 2.8 97 2.4 L100 5.4 L97.4 8.6 L99.6 12.4 C88 13.2 74 14.2 60 15.1 C40 16.5 22 17.7 2 18.6 L0 15.2 L2.6 11.8 L0.8 9.4 Z"/>'
         '<path class="s2" d="M8 12.6 C34 11.4 64 9.4 95 7.8 L95.8 10.4 C64 12.2 34 14.4 8.6 15.6 Z"/></svg>')

# The word that's a door (flip.js): TikTok, which rolls over to rednote now and then. A tap turns the page.
DOOR = ('<button class="door" type="button" aria-label="TikTok, and rednote. See the rednote side"><span class="ul" aria-hidden="true"></span>'
        '<span class="dw" aria-hidden="true"><span class="da">TikTok</span><span class="db"><img class="rni" src="img/rn/rednote.svg" alt="">rednote</span></span>'
        '<span class="psst" aria-hidden="true"><span class="pz" lang="zh-Hans">点我</span><span class="pe">tap me</span></span></button>')

def red_side():
    """What the page says and shows once it turns (content.json's rednote), for flip.js."""
    z = dict(CONTENT['rednote'])
    z.pop('_about', None)
    n = D['red']['counts']
    z['hero'] = [[q, t.replace('{foodies}', str(n['foodies'])).replace('{videos}', str(n['videos'])).replace('{places}', str(n['places'])).replace('{rn}', 'img/rn/rednote.svg'), o] for q, t, o in z['hero']]
    for _, _, o in z['hero']:
        if o.get('sub'): o['sub'] = o['sub'].replace('{foodies}', str(n['foodies'])).replace('{videos}', str(n['videos'])).replace('{places}', str(n['places']))
    z.pop('sort')
    return '<script type="application/json" class="rnd">%s</script>' % json.dumps(z, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/')

def crew_label():
    hs = ['@' + c[0] for c in CREW]
    return ', then '.join(hs)

def hero():
    groups, screens = '', ''
    pref = [0, 1, 2, 4, 5, 3, 6]  # where the first n tiles sit, so a short set still spreads out
    for red, people in ((False, CREW), (True, REDS)):
        for g, (h, name, fl, focus, tabs, rows, tl) in enumerate(people):
            tiles = ''
            for k, (still, rws) in enumerate(tl):
                x, y, r, x2, y2 = TILES[sorted(pref[:len(tl)])[k]]
                tiles += ('<div class="tile%s" data-rows="%s" style="--x:%s;--y:%s;--x2:%s;--y2:%s;--r:%s;--dd:-%.1fs" aria-hidden="true"><div class="tile-in"><img src="%s" alt="" decoding="async">'
                          '<span class="tc"><img src="%s" alt="">%s</span></div></div>') % (' hid' if g or red else '', ','.join(map(str, rws)), x, y, x2, y2, r, k * 1.3, V2.img(still), avatar(h), PLAY)
            part = '<div class="tg%s">%s</div>' % (' rtg' if red else '', tiles)
            scr = V2.profile_screen(h, name, fl, focus, tabs, rows, not g and not red, red)
            # The rednote side's pictures wait until it's about to be seen (flip.js), so the page is no heavier without it.
            if red: part, scr = (re.sub(r' src="([^"]+)"', r' data-src="\1"', t) for t in (part, scr))
            groups += part
            screens += scr
    tiles, screen = groups, '<div class="kss">%s</div>' % screens
    av = '<span class="av" style="background:%s;color:%s">J</span>' % (TINT[0], ACC[0])
    dishes = V2.hero_dishes()
    return ('<section class="hero w" id="top">'
            '<div class="hcopy">%s'
            '<div class="chat" data-loop role="img" aria-label="A group chat: where should we eat tonight? Sixteen minutes later: anyone?">'
            '<div class="msg m0"><span class="av ghost"></span><div class="mcol"><span class="who"><b>Julie</b> · 6:42 pm</span><span class="bub t1">where should we eat tonight?</span></div></div>'
            '<div class="stamp st1">6:58 pm</div>'
            '<div class="msg m1">%s<span class="bub t2">anyone?</span></div>'
            '</div>'
            '<h1 class="h1" aria-label="Stop scrolling for somewhere to eat.">Stop scrolling for somewhere <span class="rw" data-words="near you.|open late.|cheap.|new.">to eat.</span></h1>'
            '<p class="lede">reccos puts Melbourne’s ' + DOOR + ' <br class="pbr">food reviews <span class="hl inked">in\u00a0one\u00a0place' + SWIPE + '</span>.</p>'
            '<div class="get" id="get">'
            # Get the app: the page's one job, so the hero's way in is the header's red pill at full size (the App Store
            # badge can't be used before reccos is on the App Store), with one honest line on how it installs today.
            '<div class="get-l"><a class="gta gbig" href="%s"><span class="chip" aria-hidden="true">%s%s</span>Get the app</a>'
            '<p class="jnote">Free on iPhone, through Apple’s TestFlight app.</p>'
            '<p class="ionly">reccos is iPhone only for now.</p>%s</div>'
            '<div class="qr" data-loop><div class="qr-code">%s<span class="qr-mid">%s%s</span></div><div class="qr-t"><b>Scan to get reccos on\u00a0your\u00a0iPhone</b></div></div>'
            '</div>'
            '<ul class="facts"><li><span><b class="tab">%s</b> foodies</span></li><li><span><b class="tab">%s</b> reviews</span></li><li><span><b class="tab">%s</b> places</span></li></ul>'
            '</div>'
            '<div class="sort" data-loop role="img" aria-label="Food creators’ TikTok reviews landing on their reccos pages, newest first: %s">%s%s</div>'
            '%s</section>') % (dishes, av, JOIN, mk('rx-fine-s', 'eo'), mk('rx-loved', 'eh'),
                             ('<button class="filmbtn" type="button" data-film><span class="pl">%s</span><b>See how it works</b><i>1 min</i></button>' % PLAY) if FILM else '',
                             qr_svg(), mk('rx-fine-s', 'eo'), mk('rx-loved', 'eh'), '{:,}'.format(FACTS['foodies']), '{:,}'.format(FACTS['reviews']), '{:,}'.format(FACTS['places']), crew_label(), tiles, phone(screen), red_side())

def ctabs(items, labels=None):
    """The kinds of place (CategoryTabs). labels: None, the name under the one that's on (My reccos' small header); True,
    under all of them, and False, under none (a creator's page, at its top and once its bar is held)."""
    out = '<div class="ctabs%s" role="presentation">' % ('' if labels is None else ' ct-all' if labels else ' ct-none')
    for c, label, n, on in items:
        hue = CAT[c][0]
        col = hue if on or labels is not None else '#3B4070'
        badge = ''
        if n:
            badge = '<span class="bd%s" style="background:%s">%s</span>' % ('' if on or labels is None else ' off', hue if on or labels is None else 'var(--n800)', n if not isinstance(n, tuple) else '<span class="b0">%d</span><span class="b1">%d</span>' % n)
        out += ('<div class="ctab%s"><div class="mw">%s%s</div>%s%s</div>') % (
            ' on' if on else '', mk('lm-' + c, '', 'color:%s%s' % (col, '' if on or labels is None else ';opacity:.5')), badge,
            ('<span class="lb" style="color:%s">%s</span>' % (hue if labels is None else 'var(--ink)' if on else 'var(--mut)', label)) if labels or (labels is None and on) else '',
            ('<span class="ul" style="background:%s"></span>' % hue) if on else '')
    return out + '</div>'

def discover():
    cards = ''
    for i, (h, a, n, fl, new) in enumerate(CREATORS):
        tilt = ['-6deg', '4deg', '-3deg', '5deg', '-4deg', '3deg'][i % 6]
        pics = ''.join('<span class="cc-d"><img src="%s" alt="" loading="lazy" decoding="async"><span>%s</span></span>' % (ph, e(p)) for p, ph in new)
        cards += ('<a class="cc" href="/%s" style="--ac:%s;--i:%d;--t:%s" aria-label="@%s, %d places, %s followers on TikTok. Lately: %s. Open their reccos">'
                  '<div class="cc-in"><div class="cc-h"><img src="%s" alt=""><div class="t"><div class="hn">@%s %s</div><div class="fl">%d places · %s on TikTok</div></div>%s</div>'
                  '<div class="cc-p" aria-hidden="true">%s</div></div></a>') % (h, ACC[a], i, tilt, h, n, fl, e(', '.join(p for p, _ in new)), avatar(h), h, VER(h), n, fl, CHEV, pics)
    return ('<section class="act w" id="discover">'
            '<div class="ahead rv"><h2 class="h2">Follow the foodies you trust.</h2>'
            '</div>'
            '<div class="cards" data-io>%s</div>%s%s'
            '</section>') % (cards, rcards(), crowd())

def wan(n):
    """'35.9k' as it's said in Chinese: 3.6万."""
    m = re.match(r'([\d.]+)\s*([kKmM]?)', n or '')
    if not m: return ''
    v = float(m.group(1)) * {'': 1, 'k': 1e3, 'm': 1e6}[m.group(2).lower()]
    return ('%.1f' % (v / 1e4)).replace('.0', '') + '万' if v >= 1e4 else '%d' % v

def rcards():
    """Discover's cards once the page has turned (flip.js): rednote's creators, before everyone on TikTok. One lantern lights the
    row, and while there are only a few each card is signed with its creator's own seal."""
    if not RCARDS: return ''
    signed = len(RCARDS) <= 3 and all(x[5] for x in RCARDS)
    out = ''
    for i, (h, name, n, fl, new, seal) in enumerate(RCARDS):
        pics = ''.join('<span class="cc-d"><img src="%s" alt="" loading="lazy" decoding="async"><span>%s</span></span>' % (ph, e(p)) for p, ph in new)
        out += ('<a class="cc" href="/%s" style="--i:%d" data-sub="@%s. %d places, %s followers on rednote." aria-label="%s，%d 家店，小红书 %s 粉丝">'
                '<span class="beam" aria-hidden="true"></span><div class="cc-in"><div class="cc-h"><img src="%s" alt="" loading="lazy"><div class="t"><div class="hn"><span class="nm">%s</span></div>'
                '<div class="fl"><img class="rni" src="img/rn/rednote.svg" alt="">%d 家店 · %s粉丝</div></div>%s</div><div class="cc-p" aria-hidden="true">%s</div></div>%s</a>'
                % (h, i, h, n, fl, e(name), n, wan(fl), avatar(h), e(name), n, wan(fl), '' if signed else CHEV, pics,
                   '<img class="seal" src="img/rn/%s" alt="" loading="lazy">' % seal if signed else ''))
    return '<div class="cards rcards%s" data-io lang="zh-Hans">%s</div>' % (' signed' if signed else '', out)

def crowd():
    """Everyone who isn't on a card, in two rows of faces, each a way to their page, and last a place for whoever's reading
    (Simon, 30 Dec: "a clever way to indicate to the user there are many more?"). Newest review first, so nobody's ranked. The
    cards are dealt afresh each visit, and how many show depends on the width: crowd() in fxcards.js takes out the faces that
    are on a card and counts the rest. Without it, the first three."""
    c, on = D['creators'], [x[0] for x in CREATORS][:3]
    last = lambda h: max((t['at'] for ts in c[h]['been'].values() for t in ts), default='')
    hs = sorted((h for h in c if c[h]['reviews'] and avatar(h)), key=last, reverse=True)
    n = len([h for h in hs if h not in on])
    if n < 12: return ''
    faces = ''.join('<a href="/%s" class="fc" data-h="%s"%s aria-label="@%s, %d places"><span class="fi"><img src="%s" alt="" loading="lazy" decoding="async"></span><b aria-hidden="true">@%s<i>%d places</i></b></a>'
                    % (h, h, ' hidden' if h in on else '', h, c[h]['reviews'], thumb(avatar(h), 160, 160), h, c[h]['reviews']) for h in hs)
    return ('<div class="crowd" data-io style="--c2:%d;--c3:%d"><p class="cr-n">And <span data-n>%d</span> more.</p><div class="cr-f">%s'
            '<a href="#creators" class="fc you" data-creators aria-label="Make food TikToks? See if you\u2019re on reccos"><span class="fi">You?</span></a></div></div>'
            % (-(-(n + 1) // 2), -(-(n + 1) // 3), n, faces))

def mine():
    import math
    hearts = ''.join('<i style="--dx:%dpx;--dy:%dpx;--rt:%ddeg">%s</i>' % (round(math.cos(math.radians(a)) * d), round(math.sin(math.radians(a)) * d), r, mk('rx-loved'))
                     for a, d, r in [(-90, 96, 0), (-125, 88, -18), (-55, 90, 16), (-155, 70, -24), (-25, 74, 22), (-108, 120, -8), (-72, 118, 10), (-140, 106, -14), (-40, 108, 14), (-90, 140, 4)])
    conf = ''.join('<b style="--dx:%dpx;--dy:%dpx;--rt:%ddeg;background:%s"></b>' % (round(math.cos(math.radians(a)) * d), round(math.sin(math.radians(a)) * d), r, c)
                   for a, d, r, c in [(-100, 80, 160, '#FFC247'), (-60, 84, -140, '#ECEBFF'), (-130, 92, 200, '#F5303F'), (-20, 66, -120, '#FFC247'), (-165, 64, 150, '#ECEBFF'), (-80, 130, -180, '#F5303F'), (-115, 126, 120, '#FFC247'), (-45, 124, -160, '#ECEBFF')])
    burst = '<span class="ring"></span>' + hearts + conf
    s1, s2, s3 = V2.stack_screens()
    chs = [('Give it a recco.', 'Say how it was, in one\u00a0tap.'),
           ('A couple of quick head\u2011to\u2011heads.', 'Three at most, and your score’s\u00a0done.'),
           ('Your list sorts itself.', 'Best place at the\u00a0top.')]
    ch = ''.join(('<button class="ch" type="button"><span class="tl" aria-hidden="true"><i></i></span><span class="se" aria-hidden="true">'
                  '<svg class="a" viewBox="-224.5 -154 449 308"><ellipse cx="-112.5" cy="0" rx="108" ry="150" fill="currentColor"/><ellipse cx="112.5" cy="0" rx="108" ry="150" fill="currentColor"/></svg>'
                  '%s%s</span><span class="ct"><span class="h3">%s</span><span class="p">%s</span></span></button>') % (mk('rx-fine', 'n'), mk('rx-loved', 'd'), t, d) for t, d in chs)
    return ('<section class="act w mine" id="mine">'
            '<div class="ahead rv"><div class="lock" role="img" aria-label="my reccos"><span class="lw" aria-hidden="true">my</span><wbr>%s</div>'
            '<h2 class="h2">Your places, in your order.</h2>'
            '</div>'
            '<div class="pin"><div class="chs">%s</div>'
            '<div class="pinside" data-loop>%s</div></div></section>') % (wm(label=''), ch, phone('<div class="ss">%s%s%s</div>' % (s1, s2, s3), label='The recco stack over Tori no Keiji’s page: How was it? Loved it. A quick head-to-head with Ikkoryu Fukuoka Ramen. Then Tori no Keiji lands at number 1 of Simon’s 6 restaurants, at 9.6.'))

def closing():
    """The end: the hero's unanswered group chat, answered, and the one thing to do about it."""
    av = lambda c, t: '<span class="av" style="background:%s;color:%s">%s</span>' % (TINT[c], ACC[c], t)
    share = ''.join('<li><span class="r">%d</span><span class="n">%s</span><span class="s">%s</span></li>' % (i + 1, e(n), f1(s)) for i, (n, _, _, s, _) in enumerate(SAM[:5]))
    # The thread plays as a text thread does, the same beats as the hero's chat (anyone? 600ms after the question):
    # Simon types and sends his link, someone hearts it while the eye is still on it, then Julie and Shayla type and
    # answer, one at a time, so nothing lands in two places at once (site.js thread()).
    return ('<section class="finale w" data-io><div class="pay">'
            '<div class="pay-t"><span class="pay-k">So next time the group chat asks,</span>'
            '<span class="pay-h">check my <span class="hl inked">reccos' + SWIPE + '</span>.</span>'
            '<p class="lede">Make your own list, then share one\u00a0link.</p>'
            '<div class="end end-go"><a class="tix" href="%s" data-loop aria-label="Get the app, free on iPhone"><span class="tix-in"><span class="tix-k">Free on iPhone</span><span class="tix-r"><span class="tix-h">Get the app</span><span class="tix-go">%s</span></span></span></a>'
            '<div class="qr end-qr" data-loop><div class="qr-code">%s<span class="qr-mid">%s%s</span></div><div class="qr-t"><b>Scan to get reccos on\u00a0your\u00a0iPhone</b></div></div></div></div>'
            '<div class="thread" role="img" aria-label="The group chat again. Simon sends a link to simon’s reccos and says check my reccos. Julie: ok Tori no Keiji it is. Shayla: booked for 7:30.">'
            '<div class="msg q on" data-t="0"><span class="av ghost"></span><div class="mcol"><span class="who"><b>Julie</b> · 6:42 pm</span><span class="bub t1">where should we eat tonight?</span></div></div>'
            '<div class="msg q on" data-t="600">%s<span class="bub t2">anyone?</span></div>'
            '<div class="typing me" data-t="1000" data-u="1750"><span class="dots"><i></i><i></i><i></i></span></div>'
            '<div class="me"><div class="lwrap"><div class="link q" data-t="1750"><div class="sharec"><div class="hh">Simon’s top 5</div><div class="ss2">restaurants in Melbourne</div><ol>%s</ol>%s</div>'
            '<div class="link-f"><b>simon’s reccos</b><span>getreccos.com/simon</span></div></div><span class="tap q" data-t="2700">%s</span></div>'
            '<span class="bub mine m2 q" data-t="2150">check my reccos</span></div>'
            '<div class="typing" data-t="3050" data-u="3800"><span class="dots"><i></i><i></i><i></i></span></div>'
            '<div class="msg q" data-t="3800">%s<div class="mcol"><span class="who"><b>Julie</b></span><span class="bub t1">ok Tori no Keiji it is</span></div></div>'
            '<div class="typing" data-t="4300" data-u="5000"><span class="dots"><i></i><i></i><i></i></span></div>'
            '<div class="msg q" data-t="5000">%s<div class="mcol"><span class="who"><b>Shayla</b></span><span class="bub t1">booked for 7:30</span></div></div>'
            '</div></div></section>'
            '<footer class="ft"><div class="w"><span class="ft-l"><a href="support/">Help</a> · <a href="terms/">Terms</a> · <a href="privacy/">Privacy</a> · <a href="guidelines/">Guidelines</a></span></div></footer>') % (
                JOIN, ARROW, qr_svg(), mk('rx-fine-s', 'eo'), mk('rx-loved', 'eh'), av(0, 'J'), share, mk('lm-restaurants', 'wm2'), mk('rx-loved'), av(0, 'J'), av(1, 'S'))

def questions():
    """The two asides, side by side: what people ask before they get an app, and a door for the people whose reviews these are."""
    qs = ''.join('<div class="qa"><button type="button" aria-expanded="false"><span>%s</span><span class="x" aria-hidden="true"></span></button>'
                 '<div class="ans"><div><p>%s</p></div></div></div>' % (e(q), a) for q, a in FAQ)
    # The creators' card answers its own question: every foodie's page is public already, so the list rides along and the
    # check happens on the page (nothing typed is sent anywhere). Theirs opens at /handle, which has its own "Is this you?".
    who = {h: [c['reviews'], avatar(h)] for h, c in D['creators'].items() if c['reviews']}
    return ('<section class="faq w" id="faq"><div class="faq-g"><div class="faq-c"><h2 class="h3">Q&amp;A</h2>%s<a class="faq-m" href="support/#how">More in Help%s</a></div>'
            '<div class="crq" id="creators"><span class="eyebrow">%sFor creators</span><div class="crq-s" aria-live="polite"><h2 class="h3">You might already be on\u00a0reccos.</h2><p>Pop your TikTok handle in and\u00a0see.</p></div>'
            '<form class="crq-f" novalidate><label><i aria-hidden="true">@</i><input type="text" name="handle" placeholder="yourhandle" aria-label="Your TikTok handle" autocomplete="off" autocapitalize="none" autocorrect="off" spellcheck="false" enterkeyhint="go" maxlength="80"></label>'
            '<button class="light" type="submit">Check</button><a class="light" hidden href="mailto:hi@getreccos.com">Say hi</a></form>'
            '<a class="light crq-no" href="mailto:hi@getreccos.com">Get in touch</a>'
            '<script type="application/json" class="crq-d">%s</script></div></div></section>') % (qs, V2.ONWARD, mk('lm-verified'), json.dumps(who, separators=(',', ':'), ensure_ascii=False).replace('<', '\\u003c'))

def overlays():
    eyes = ''
    masks = ''
    for k, cx in enumerate((428.6, 653.6)):
        masks += ('<mask id="lch%d" maskUnits="userSpaceOnUse" x="%.1f" y="-6" width="236" height="312"><rect x="%.1f" y="-6" width="236" height="312" fill="#fff"/>'
                  '<rect x="%.1f" y="70" width="344" height="160" rx="60" fill="#000" transform="translate(%.1f 150) skewX(-10) translate(%.1f -150)"/></mask>') % (k, cx - 118, cx - 118, cx - 44, cx, -cx)
        eyes += '<ellipse cx="%.1f" cy="150" rx="108" ry="150" mask="url(#lch%d)"/>' % (cx, k)
    launch = ('<div class="launch" aria-hidden="true"><svg viewBox="0 -2 1117.64 304"><defs>%s</defs><g fill="#ECEBFF">'
              '<path class="lre" d="%s" fill-rule="evenodd"/><path class="los" d="%s" fill-rule="evenodd"/><g class="eyes">%s</g></g></svg></div>') % (masks, RE, OS, eyes)
    # The walkthrough's player, only once there's a film to play (FILM): it plays in the player's own frame, with sound.
    film = ('<div class="film" role="dialog" aria-modal="true" aria-label="How reccos works"><div class="film-bg"></div>'
            '<div class="film-p"><div class="pv"><video src="%s" controls playsinline preload="none" style="width:100%%;height:100%%;object-fit:contain;background:#0B0C1E"></video></div>'
            '<button class="film-x" type="button" aria-label="Close the walkthrough">%s</button></div></div>') % (e(FILM), CLOSE) if FILM else ''
    return launch + film

def css():
    return CSS.replace('@img:stroke', blob('stroke')).replace('@img:grain', blob('grain'))

def body(site=False, zh=False):
    # On the site, a one-line script marks the page as scripted before anything paints, so nothing flashes in and
    # back out. Without JavaScript the page simply shows everything at rest.
    start = '<div class="rc"' + (' data-zh' if zh else '') + '><script>document.currentScript.parentNode.classList.add("js")</script>' if site else '<div class="rc" ref="{{ rootRef }}">'
    return ('%s<div class="defs" aria-hidden="true"><svg width="0" height="0">%s</svg></div>'
            '<div class="pg">%s<main>%s%s%s%s%s</main></div>%s</div>') % (
        start, DEFS, header(), hero() + V2.ask_block(), discover(), mine(), questions(), closing(), overlays())

TITLE = 'reccos: Melbourne’s food creators’ reviews, in one place'
DESC = 'reccos puts Melbourne’s TikTok food reviews in one place. Ask for what you feel like, or follow the foodies you trust. Free on iPhone.'

# /zh/: the same page, turned Chinese from the start (flip.js), for someone who reads it: a link, a poster, a QR code.
ZH_TITLE = 'reccos：墨尔本的探店视频，都在这儿'
ZH_DESC = '墨尔本的小红书和 TikTok 探店视频，按店整理好。想吃什么直接问。iPhone 免费下载。'

def site_page(zh=False):
    """The real page, at the root of getreccos.com (since 11 Dec: Simon put it live and open to search before the App Store
    launch; until then its Get the app goes to the invite page, /join/)."""
    return ('<!doctype html>\n<html lang="%s">\n<head>\n<meta charset="utf-8">\n'
            '<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">\n'
            '<title>%s</title>\n<meta name="description" content="%s">\n<link rel="canonical" href="https://getreccos.com/%s">\n'
            '<link rel="alternate" hreflang="en-AU" href="https://getreccos.com/">\n<link rel="alternate" hreflang="zh-Hans" href="https://getreccos.com/zh/">\n'
            '<meta name="theme-color" content="#0B0C1E">\n<meta name="color-scheme" content="dark">\n'
            '<link rel="icon" href="favicon.svg" type="image/svg+xml">\n<link rel="icon" href="favicon-32.png" sizes="32x32" type="image/png">\n'
            '<link rel="apple-touch-icon" href="apple-touch-icon.png">\n'
            '<meta property="og:type" content="website">\n<meta property="og:title" content="reccos">\n<meta property="og:description" content="%s">\n'
            '<meta property="og:url" content="https://getreccos.com/%s">\n<meta property="og:image" content="https://getreccos.com/og.png">\n<meta name="twitter:card" content="summary_large_image">\n'
            '<style>\nhtml,body{margin:0;padding:0;background:#0B0C1E}\n%s\n</style>\n</head>\n<body>\n%s\n'
            '<script>\nclass DCLogic { constructor(props) { this.props = props || {}; } }\n%s\nnew Component({}).rootRef(document.querySelector(\'.rc\'));\n</script>\n'
            '</body>\n</html>\n') % (
                'zh-Hans' if zh else 'en-AU', e(ZH_TITLE if zh else TITLE), e(ZH_DESC if zh else DESC), 'zh/' if zh else '', e(ZH_DESC if zh else DESC), 'zh/' if zh else '', css() + FX, body(site=True, zh=zh), JS)

def rooted(page):
    """The page one folder down: its own files by their address from the root."""
    page = re.sub(r'((?:data-src|src|href)=")(img/|support/|favicon|apple-touch-icon)', r'\1/\2', page)
    return page.replace('"p":"img/', '"p":"/img/').replace('"base":"img/', '"base":"/img/').replace('src=\\"img/', 'src=\\"/img/').replace('url(img/', 'url(/img/').replace("url('img/", "url('/img/")

ROOT = os.path.dirname(os.path.dirname(HERE))

def shown():
    """What the page shows, in plain JSON next to it: handy to check a build, and the diff says what changed."""
    return {
        'facts': FACTS,
        'sort': [{'creator': h, 'followers': fl, 'newest': [[r['name'], r['dish'], r['at'][:10]] for r in rows]} for h, _, fl, _, _, rows, _ in CREW],
        'phone_hero_pool': [{'creator': d['h'], 'place': d['n'], 'kind': d['k']} for d in V2.G.get('pool') or []],
        'cards': [{'creator': h, 'places': n, 'followers': fl, 'lately': [p for p, _ in new]} for h, _, n, fl, new in CREATORS],
        'ask': [{'place': r['v']['name'], 'locals': f1(r['score']) if r['score'] is not None else None, 'creators': r['been'], 'video': r['h']} for r in V2.G.get('rail') or []],
        'just_opened': {'total': TOTAL_OPEN, 'rail': [{'name': t[0], 'opens': not not t[9], 'date': ('%s %s' % (t[5], t[6])).strip(), 'first_recco': t[8]} for t in TICKETS]},
        'strip': [[h, place] for h, _, place in STRIP],
    }

def build_site():
    folder = os.path.join(ROOT, 'site', 'img')
    small, used = os.path.join(folder, 't'), set()

    def make(url, w, h):
        """A small copy of a live photo, cropped to fill w x h, in site/img/t (named by its address and size, so an
        unchanged photo isn't fetched or committed again). Dish photos are about 100KB and drawn 40 to 100px wide, so the
        page would be 3MB heavier without these. No Pillow, or a failed fetch: the photo as it is."""
        name = hashlib.sha256(('%s %dx%d' % (url, w, h)).encode()).hexdigest()[:16] + '.webp'
        f = os.path.join(small, name)
        if not os.path.exists(f):
            try:
                from PIL import Image, ImageOps
                with urllib.request.urlopen(url, timeout=30) as r:
                    im = ImageOps.exif_transpose(Image.open(io.BytesIO(r.read()))).convert('RGB')
                os.makedirs(small, exist_ok=True)
                ImageOps.fit(im, (w, h), Image.LANCZOS).save(f, 'WEBP', quality=78, method=6)
            except Exception as ex:
                print('No small copy of %s (%s)' % (url, ex), file=sys.stderr)
                return None
        used.add(name)
        return 'img/t/' + name
    OUT['thumb'] = make
    prepare(live.load())
    imgs = {os.path.splitext(f)[0]: f for f in os.listdir(folder) if f != 't'}
    def asset(k):
        if k not in imgs:
            raise SystemExit('Missing image: site/img/%s.*' % k)
        return 'img/' + imgs[k]
    OUT['asset'], OUT['avatar'] = asset, None
    # Don't publish a page that lost its data: a failed or empty read keeps the last good page (the run fails instead).
    if FACTS['foodies'] < 5 or len(CREATORS) < 3 or not CREW or not REDS:
        raise SystemExit('The live data looks wrong (%r); keeping the current page.' % FACTS)
    _wm[0] = 0
    page = site_page()
    assert 'data:' not in page.replace('data-', ''), 'data URI found'
    with open(os.path.join(ROOT, 'site', 'index.html'), 'w', encoding='utf-8') as f:
        f.write(page)
    _wm[0] = 0
    os.makedirs(os.path.join(ROOT, 'site', 'zh'), exist_ok=True)
    with open(os.path.join(ROOT, 'site', 'zh', 'index.html'), 'w', encoding='utf-8') as f:
        f.write(rooted(site_page(zh=True)))
    with open(os.path.join(ROOT, 'site', 'data.json'), 'w', encoding='utf-8') as f:
        json.dump(shown(), f, ensure_ascii=False, indent=1, sort_keys=True)
        f.write('\n')
    for f in os.listdir(small) if os.path.isdir(small) else []:
        if f not in used: os.remove(os.path.join(small, f))
    import docs, shutil
    # Their header's Get the app goes where the landing page's does: straight to the invite page.
    updated = docs.build_all(sys.modules[__name__], ROOT, get=JOIN)
    # The site carries its own icons, so it works the same here and at the root of its own domain.
    for f in ('favicon.svg', 'favicon-32.png', 'apple-touch-icon.png'):
        shutil.copyfile(os.path.join(ROOT, f), os.path.join(ROOT, 'site', f))
    print('Terms, Privacy, Guidelines and Help: %s' % updated)
    os.makedirs(os.path.join(ROOT, 'site', 'js'), exist_ok=True)
    with open(os.path.join(ROOT, 'site', 'js', 'ticket.js'), 'w', encoding='utf-8') as f:
        f.write(ticket_js())
    print('site/index.html: %d bytes; %d foodies, %d reviews, %d places; Just opened %d of %d'
          % (len(page), FACTS['foodies'], FACTS['reviews'], FACTS['places'], len(TICKETS), TOTAL_OPEN))

V2.init(sys.modules[__name__])

# The ticket that tears, for the pages that aren't built here (site/profile.html): the same function, on its own.
def ticket_js():
    s = rd('fx.js'); i = s.index('  tear() {'); body = s[i + 2:s.rindex('\n});')].rstrip().rstrip(',')
    return ("// Built from scripts/site/fx.js by build.py. TearTicket adapted from React Bits (https://reactbits.dev, (c) 2026 David Haz, MIT + Commons Clause).\n"
            "window.tearTicket = (root) => ({ _el: root, _offs: [], rm: matchMedia('(prefers-reduced-motion: reduce)').matches, $: (q) => root.querySelector(q),\n"
            "  on: (el, ev, fn, o) => el.addEventListener(ev, fn, o), later: (fn, ms) => setTimeout(fn, ms),\n  " + body + "\n}).tear();\n")

if __name__ == '__main__':
    build_site()
