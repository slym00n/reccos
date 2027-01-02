"""Live data for the landing page.

Reads reccos' public Supabase API with the app's publishable key: the same public reads the web profile makes, so
nothing here is more than anyone can already see in the app. Row-level security hides suspended and hidden people.
Standard library only, so the scheduled GitHub Action needs no installs.
"""
import json
import os
import re
import time
import urllib.parse
import urllib.request
from datetime import date, datetime, timedelta
from decimal import ROUND_HALF_UP, Decimal
from zoneinfo import ZoneInfo

SUPABASE_URL = 'https://hlwwmqttvnimvvfjofrh.supabase.co'
KEY = 'sb_publishable_GdTbYMGmWCygM9LpnRC-Dg_YrrOFSJW'  # public by design: the app and web profile ship it
PAGE = 1000


def get(path, more=None):
    """Every row for a PostgREST query, a page at a time. Paths must give an order, so the pages don't overlap."""
    out, start = [], 0
    while True:
        req = urllib.request.Request(f'{SUPABASE_URL}/rest/v1/{path}', headers={
            'apikey': KEY, 'Authorization': 'Bearer ' + KEY, 'Range-Unit': 'items', 'Range': f'{start}-{start + PAGE - 1}', **(more or {})})
        for attempt in range(3):
            try:
                with urllib.request.urlopen(req, timeout=30) as r:
                    rows = json.load(r)
                break
            except Exception:
                if attempt == 2:
                    raise
                time.sleep(2 * (attempt + 1))
        out += rows
        if len(rows) < PAGE:
            return out
        start += PAGE


def ids_in(ids):
    return 'in.(%s)' % ','.join(str(i) for i in sorted(ids))


def storage(bucket, path):
    return f'{SUPABASE_URL}/storage/v1/object/public/{bucket}/{urllib.parse.quote(path)}'


def fixed1(x):
    """A score as the app shows it: JavaScript's toFixed(1), which rounds a tie up (Python's % rounds it to even)."""
    return str(Decimal(x).quantize(Decimal('0.1'), rounding=ROUND_HALF_UP))


def melbourne_today():
    return datetime.now(ZoneInfo('Australia/Melbourne')).date()


def person(p, mine):
    """A creator as the templates want them: who they are, and where they've been by kind, newest first, as their page."""
    cats = {}
    for r in mine:
        cats.setdefault(r['category'], []).append(r)
    for c in cats:
        cats[c].sort(key=lambda r: (r['created_at'] or '', r['id']), reverse=True)
    return {
        'id': p['id'], 'handle': p['username'], 'name': p['display_name'] or p['username'],
        'focus': p['creator_focus'] or '', 'followers': p['follower_label'] or '',
        'avatar': storage('avatars', p['avatar_path']) if p['avatar_path'] else None,
        'claimed': bool(p['claimed_at']), 'tint': p['tint'] if p['tint'] is not None else 0,
        'reviews': len(mine),
        'counts': {c: len(v) for c, v in cats.items()},
        'been': {c: [{'venue': r['venue_id'], 'dish': r['dish'] or '', 'at': r['created_at'] or ''} for r in v] for c, v in cats.items()},
    }


# rednote's creators are hidden unless they're asked for (app migration 166): this asks, as the invite page does.
SEEN = {'x-rednote': 'on'}


def rednote_side():
    """rednote's creators, for the page's rednote side only: kept apart from everyone else's, so nothing on the English page
    counts or shows them."""
    profiles = get('profiles?select=id,username,display_name,avatar_path,creator_focus,follower_label,tint,claimed_at'
                   '&is_creator=is.true&rednote=not.is.null&order=id', SEEN)
    ids = ','.join(p['id'] for p in profiles)
    if not ids: return None
    reccos = get('reccos?select=id,user_id,venue_id,category,dish,created_at&user_id=in.(%s)&order=id' % ids, SEEN)
    vids = get('creator_videos?select=user_id,venue_id,video_id,posted_at,preview_at&user_id=in.(%s)&order=posted_at.desc.nullslast,video_id,venue_id' % ids, SEEN)
    venues = {}
    wl = sorted({r['venue_id'] for r in reccos})
    for k in range(0, len(wl), 150):
        for v in get('venues?select=id,name,category,suburb,price_tier,cuisine,tags,status,lat,lng&id=%s&order=id' % ids_in(wl[k:k + 150])):
            v['name'] = v['name'].replace("'", '’')
            venues[v['id']] = v
    video = {}
    for v in vids:
        if v['preview_at']: video.setdefault('%s:%s' % (v['user_id'], v['venue_id']), v['video_id'])
    return {
        'creators': {p['username']: person(p, [r for r in reccos if r['user_id'] == p['id'] and r['venue_id'] in venues]) for p in profiles},
        'venues': venues, 'video': video,
        'counts': {'foodies': len(profiles), 'videos': len({v['video_id'] for v in vids}), 'places': len({v['venue_id'] for v in vids})},
    }


def load():
    profiles = get('profiles?select=id,username,display_name,avatar_path,creator_focus,follower_label,tint,claimed_at'
                   '&is_creator=is.true&order=id')
    by_id = {p['id']: p for p in profiles}
    # Creators give no scores or order, so none is read (Simon, 15 Dec 2026): where they've been, what they had, and when.
    reccos = []
    users = sorted(by_id)
    for k in range(0, len(users), 40):
        reccos += get('reccos?select=id,user_id,venue_id,category,dish,created_at&user_id=in.(%s)&order=id'
                      % ','.join(users[k:k + 40]))
    opened = get('just_opened?select=venue_id,opened_on,created_at,sort,badge,note&order=venue_id')
    locals_ = {r['venue_id']: r for r in get('venue_locals?select=venue_id,n,people_n,people_avg&order=venue_id')}
    reviews = get('creator_reviews?select=user_id,venue_id&order=user_id,venue_id')

    # Each creator's videos, newest first: the still and the loop behind a review (video-previews/<id>/).
    vids = get('creator_videos?select=user_id,venue_id,video_id,posted_at,preview_at&preview_at=not.is.null'
               '&order=posted_at.desc.nullslast,video_id')
    # Guides: creators' own and the consensus ones (no user), with their places in order.
    guides = [g for g in get('guides?select=id,user_id,kicker,title,kind,video_id,theme,sources,removed_at,position&order=id')
              if not g['removed_at']]
    gplaces = get('guide_places?select=guide_id,venue_id,position&order=guide_id,position')
    # Heading to: the big events showing on Discover now, and On this week's list for when there are none.
    try:
        heading = get('rpc/heading_to?order=starts_at')
    except Exception:
        heading = []
    try:
        whats_on = get('rpc/whats_on_list?p_days=7&order=next_at')
    except Exception:
        whats_on = []
    # Heading to, a few weeks ahead. The site is rebuilt weekly (each rebuild is a Netlify deploy), and the page shows,
    # each day, the soonest three still to come within seven days (site.js). heading_to() only gives the events showing
    # on Discover now (from two days before), with their places; for later ones, the next day of each series comes from
    # the public whats_on list, and the creators' places nearest the venue, in its sections' kinds, stand in.
    try:
        mel = ZoneInfo('Australia/Melbourne')
        today = melbourne_today()
        frm = datetime(today.year, today.month, today.day, tzinfo=mel)
        later = get('whats_on?select=id,series,name,place_label,suburb,lat,lng,starts_at,ends_at,heading'
                    '&lane=eq.heading_to&starts_at=gte.%s&starts_at=lt.%s&order=starts_at,id'
                    % (urllib.parse.quote(frm.isoformat()), urllib.parse.quote((frm + timedelta(days=22)).isoformat())))
    except Exception:
        later = []
    have = {h.get('series') or h['id'] for h in heading}
    loved = {}
    for r in reccos:
        loved[r['venue_id']] = loved.get(r['venue_id'], 0) + 1
    for w in later:
        key = w.get('series') or w['id']
        if key in have or w.get('lat') is None or w.get('lng') is None:
            continue
        have.add(key)
        cats = {c for s in (w.get('heading') or {}).get('sections') or [] for c in (s.get('cats') or [])}
        lat, lng = w['lat'], w['lng']
        try:
            near = get('venues?select=id,lat,lng,category,status&lat=gte.%f&lat=lte.%f&lng=gte.%f&lng=lte.%f&order=id'
                       % (lat - 0.012, lat + 0.012, lng - 0.016, lng + 0.016))
        except Exception:
            near = []
        def far(v):
            return ((v['lat'] - lat) * 111.0) ** 2 + ((v['lng'] - lng) * 88.0) ** 2
        pick = sorted((v for v in near if v['id'] in loved and v.get('status') == 'open'
                       and (not cats or v['category'] in cats)),
                      key=lambda v: (-loved[v['id']], far(v), v['id']))[:7]
        if len(pick) < 3:
            continue
        on = datetime.fromisoformat(w['starts_at']).astimezone(mel).date().isoformat()
        heading.append(dict(w, on_date=on, ahead=True, sections=[{'places': [{'v': v['id']} for v in pick]}]))
    heading.sort(key=lambda h: (h.get('on_date') or '', h.get('starts_at') or '', h['id']))

    want = ({r['venue_id'] for r in reccos} | {o['venue_id'] for o in opened} | {p['venue_id'] for p in gplaces}
            | {pl['v'] for h in heading for sec in h.get('sections') or [] for pl in sec.get('places') or []})
    venues = {}
    wl = sorted(want)
    for k in range(0, len(wl), 150):
        for v in get('venues?select=id,name,category,suburb,price_tier,cuisine,tags,status,lat,lng&id=%s&order=id' % ids_in(wl[k:k + 150])):
            v['name'] = v['name'].replace("'", '’')  # the database has both
            venues[v['id']] = v

    creators = {p['username']: person(p, [r for r in reccos if r['user_id'] == p['id'] and r['venue_id'] in venues]) for p in profiles}

    photos = {}
    for k in range(0, len(wl), 150):
        for ph in get('venue_photos?select=venue_id,storage_path,sort&venue_id=%s&order=venue_id,sort,id' % ids_in(wl[k:k + 150])):
            photos.setdefault(ph['venue_id'], storage('venue-photos', ph['storage_path']))

    by_cv = {}
    for v in vids:
        by_cv.setdefault((v['user_id'], v['venue_id']), v['video_id'])

    reviewers = {}
    for r in reviews:
        reviewers.setdefault(r['venue_id'], set()).add(r['user_id'])

    return {
        'red': rednote_side(), 'today': melbourne_today().isoformat(),
        'facts': {'foodies': len(profiles), 'reviews': len([r for r in reccos if r['venue_id'] in venues]),
                  'places': len({r['venue_id'] for r in reccos if r['venue_id'] in venues})},
        'creators': creators,
        'venues': venues,
        # The Locals score is people's, and shows from three of them (the app's localsShown). n counts everyone who's been.
        'locals': {k: {'n': v['n'], 'score': v['people_avg'] if (v['people_n'] or 0) >= 3 else None} for k, v in locals_.items()},
        'reviewers': {k: len(v) for k, v in reviewers.items()},
        'opened': opened,
        'photos': photos,
        'video': {'%s:%s' % k: v for k, v in by_cv.items()},
        'guides': guides,
        'guide_places': gplaces,
        'heading': heading,
        'whats_on': whats_on,
    }


def been(D, venue_id):
    """The creators who've been to a place, newest first: [(handle, what they had)]."""
    out = [(t['at'], h, t['dish']) for h, c in D['creators'].items() for ts in c['been'].values() for t in ts if t['venue'] == venue_id]
    return [(h, dish) for _, h, dish in sorted(out, reverse=True)]


def dish_photos(user_id, more=None):
    """A creator's own photos of what they had, from their videos: {venue: address}."""
    return {r['venue_id']: storage('recco-photos', r['path']) for r in get('rpc/dish_photos?p_user=%s&order=venue_id' % user_id, more)}


KINDS = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'kinds.json'), encoding='utf-8'))


def kind(v):
    """What a place serves, in one word ("Seafood", "Wine bar"), as the app's kindName says it."""
    tags = [*(v.get('tags') or []), *([v['cuisine'].lower()] if v.get('cuisine') else [])]
    known = KINDS.get(v['category']) or {}
    out = next((known[t] for t in tags if t in known), '')
    if out or not tags: return out
    # A tag with no name of its own: its places keep their capitals ("Southeast Asian", not "Southeast asian").
    return re.sub(r'\b(asian|european|african|american|islander|thai|chinese|japanese|korean|lebanese|french)\b', lambda m: m[0].title(),
                  tags[0][:1].upper() + tags[0][1:]) if len(tags[0]) > 4 else tags[0].upper()


def ago(at, today):
    """When they went, as the app's rows say it: "3d ago", "2w ago", then the month. site.js says it again on the visitor's day."""
    d, t = datetime.fromisoformat(at.replace('Z', '+00:00')).astimezone(ZoneInfo('Australia/Melbourne')).date(), date.fromisoformat(today)
    k = (t - d).days
    if k <= 0: return 'today'
    if k < 7: return '%dd ago' % k
    if k < 63: return '%dw ago' % (k // 7)
    return MON[d.month - 1] + ('' if d.year == t.year else ' %d' % d.year)


def still(video_id):
    return f'{SUPABASE_URL}/storage/v1/object/public/video-previews/{video_id}/still.jpg'


def loop(video_id):
    return f'{SUPABASE_URL}/storage/v1/object/public/video-previews/{video_id}/loop.mp4'


# ---------- Just opened: the app's rules (reccos-app src/lib/openings.ts and useOpenings.ts) ----------
RAIL_MAX, SOON_HELD = 6, 2
MON = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']


def _d(iso):
    return date.fromisoformat(iso[:10])


def is_live(o, today):
    if o['opened_on']:
        return today - timedelta(days=21) <= _d(o['opened_on']) <= today + timedelta(days=60)
    return not o['created_at'] or _d(o['created_at']) >= today - timedelta(days=42)


def is_soon(o, v, today):
    return _d(o['opened_on']) > today if o['opened_on'] else v['status'] == 'opening_soon'


def _by_opening_key(o, today):
    if not o['opened_on']:
        return (2, 0, o['sort'] or 0)
    d = _d(o['opened_on'])
    if d > today:
        return (1, d.toordinal(), o['sort'] or 0)
    return (0, -d.toordinal(), o['sort'] or 0)


def tickets(D):
    """Every live opening as a ticket, then the rail's pick of them, as Discover shows to someone with no reccos yet."""
    today = date.fromisoformat(D['today'])
    out = []
    for o in D['opened']:
        v = D['venues'].get(o['venue_id'])
        if not v or v['status'] == 'closed' or not is_live(o, today):
            continue
        reccod = D['locals'].get(v['id'], {}).get('n', 0)
        rev = D['reviewers'].get(v['id'], 0)
        soon = is_soon(o, v, today)
        dm = None
        if o['opened_on']:
            d = _d(o['opened_on'])
            dm = (str(d.day), MON[d.month - 1])
        out.append({'o': o, 'v': v, 'soon': soon, 'dm': dm, 'first': not rev and not reccod, 'talk': max(reccod, rev)})
    out.sort(key=lambda t: _by_opening_key(t['o'], today))

    opened, soon = [], []
    for t in out:
        o = t['o']
        if t['soon']:
            close = max(0.0, 1 - (_d(o['opened_on']) - today).days / 60) if o['opened_on'] else 0.0
            soon.append((close, t))
        else:
            fresh = max(0.0, 1 - (today - _d(o['opened_on'])).days / 21) if o['opened_on'] else 0.5
            opened.append((fresh + 0.5 * min(3, t['talk']), t))
    # Python's sort is stable, so equal scores keep the by-opening order, as the app's comparator does.
    opened.sort(key=lambda x: -x[0])
    soon.sort(key=lambda x: -x[0])
    n_opened = min(len(opened), RAIL_MAX - min(SOON_HELD, len(soon)))
    n_soon = min(len(soon), RAIL_MAX - n_opened)
    rail = [t for _, t in opened[:n_opened]] + [t for _, t in soon[:n_soon]]
    return rail, len(out)
