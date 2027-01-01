// getreccos.com/card/<username>.jpg: the picture chat apps show for someone's link (Simon, 22 Dec). Their four as
// pinned prints; without a four, four photos of what they've had. 1200 x 630, drawn when it's first asked for and kept
// by the CDN; the address carries ?v=, which changes when the card would.
import { readFileSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import { dirname, join } from 'node:path';
import opentype from 'opentype.js';
import sharp from 'sharp';
import { MARKS, WM_L, WM_R } from './brand.mjs';
import { KINDS, fight, firstName, fmt, guide, okCode, okName, person, pinsOf, place, q, storage } from '../../people.mjs';

const INK = '#ECEBFF', NAVY = '#0B0C1E', RED = '#F5303F';
const KIND = { restaurants: ['#9CCE62', '#242C34'], cafes: ['#DEA678', '#2C2737'], bars: ['#AA8CFF', '#262447'], pubs: ['#54C4D6', '#1C2B42'] };
const TINTS = ['#4A2232', '#22305A', '#24402F', '#4A3A1F', '#352C5C', '#1F4048'], ACCENTS = ['#FF8BA7', '#7DA2FF', '#74D394', '#F2BE6B', '#B39BFF', '#5FD0DC'];
const TILT = [-2.6, 1.8, -1.4, 2.4], LEAN = [9, -7, 6, -10];

// ——— Words, drawn as shapes so no server font is needed ———
const here = typeof __dirname === 'string' ? __dirname : dirname(fileURLToPath(import.meta.url));
const font = (n) => { for (const d of [here, join(process.cwd(), 'netlify/functions/card')]) { try { const b = readFileSync(join(d, `Inter-${n}.otf`)); return opentype.parse(b.buffer.slice(b.byteOffset, b.byteOffset + b.byteLength)); } catch { /* the next place */ } } throw new Error(`font ${n}`); };
let fonts = null;
const get = (n) => { fonts = fonts || {}; return (fonts[n] = fonts[n] || font(n)); };
const has = (f, s) => [...s.normalize('NFC')].filter((c) => c === ' ' || f.charToGlyphIndex(c) > 0).join('').replace(/\s+/g, ' ').trim(); // an emoji or a script we don't carry is left out
const wide = (f, s, z) => f.getAdvanceWidth(s, z);
const words = (f, s, x, y, z, fill, track = 0) => `<path fill="${fill}" d="${f.getPath(s, x, y, z, { letterSpacing: track }).toPathData(2)}"/>`;
// Someone's name as we can draw it; if letters would be lost, or it has none, their handle.
const letters = (s) => (s.normalize('NFC').match(/[\p{L}\p{N}]/gu) || []).join('');
const nameOf = (f, p) => { const n = firstName(p).toLowerCase(), s = has(f, n); return letters(s) && letters(s) === letters(n) ? s : p.username; };
// A name in the room it has: smaller first, then cut short.
function fit(f, s, room, z, least) {
  s = has(f, s); while (z > least && wide(f, s, z) > room) z -= .5;
  if (wide(f, s, z) > room) { while (s.length > 1 && wide(f, `${s}…`, z) > room) s = s.slice(0, -1).trimEnd(); s += '…'; }
  return [s, z];
}

// ——— Pictures ———
const small = async (url, w, h, quality = 90) => { try { const r = await fetch(url, { signal: AbortSignal.timeout(6000) }); if (!r.ok) return null; return `data:image/jpeg;base64,${(await sharp(Buffer.from(await r.arrayBuffer())).rotate().resize(w, h, { fit: 'cover' }).jpeg({ quality }).toBuffer()).toString('base64')}`; } catch { return null; } };

// On a light ground the c's openings are an eighth shorter: dark on light looks thinner, so the same opening reads wider.
const eye = (cx, id, ink = INK, bg = NAVY) => `<clipPath id="${id}"><ellipse cx="${cx}" cy="150" rx="111" ry="153"/></clipPath><ellipse cx="${cx}" cy="150" rx="108" ry="150" fill="${ink}"/><g clip-path="url(#${id})"><rect fill="${bg}" x="${cx - 44}" y="${ink === INK ? 70 : 80}" width="344" height="${ink === INK ? 160 : 140}" rx="60" transform="translate(${cx} 150) skewX(-10) translate(${-cx} -150)"/></g>`;
const wordmark = (x, y, h, ink = INK, bg = NAVY) => `<g transform="translate(${x} ${y}) scale(${h / 304}) translate(0 2)"><path fill="${ink}" fill-rule="evenodd" d="${WM_L}"/><path fill="${ink}" fill-rule="evenodd" d="${WM_R}"/>${eye(428.6, 'wa', ink, bg)}${eye(653.6, 'wb', ink, bg)}</g>`;
const mark = (kind, x, y, s, id, color, h = s) => `<svg x="${x}" y="${y}" width="${s}" height="${h}" color="${color || KIND[kind][0]}" fill="currentColor"${MARKS[kind].replaceAll('__U__', id).replace(/^<svg xmlns="[^"]*"/, '')}`;
const HEAD = 'M11 2h26q3.5 0 3.5 3.5T37 9h-.5l.7 15.5Q43.5 27 44 33H4Q4.5 27 10.8 24.5L11.5 9H11Q7.5 9 7.5 5.5T11 2z';
const pinEye = (x, id) => `<clipPath id="${id}"><ellipse cx="${x}" cy="17.5" rx="5.8" ry="8.06"/></clipPath><ellipse cx="${x}" cy="17.5" rx="4.46" ry="6.2" fill="${NAVY}"/><g clip-path="url(#${id})"><rect x="${x - 1.8}" y="15.02" width="10.27" height="4.96" rx="1.88" fill="${RED}" transform="translate(${x} 17.5) skewX(-10) translate(${-x} -17.5)"/></g>`;
const pin = (x, y, s, lean, k) => `<g transform="translate(${x} ${y}) scale(${s / 48})"><g transform="rotate(${lean} 24 46)"><path d="${HEAD}M22 32h4l-1 14h-2z" fill="${NAVY}" stroke="${NAVY}" stroke-width="6" stroke-linejoin="round"/><path d="M22.4 32h3.2L24.8 46h-1.6z" fill="${INK}"/><path d="${HEAD}" fill="${RED}"/>${pinEye(18.6, `p${k}a`)}${pinEye(29.4, `p${k}b`)}</g></g>`;

// Four places: their four, else what they've had, newest first for a creator and best first for anyone else. A four not
// finished yet leads, unpinned; places with no photo come last, as their category mark.
async function places(p) {
  const V = 'venue:venues(id,name,category,venue_photos(storage_path,sort))';
  const [pins, reccos, dishes] = await Promise.all([
    pinsOf(p),
    q(`reccos?select=venue_id,created_at,${V}&user_id=eq.${p.id}&order=${p.is_creator ? 'created_at.desc' : 'score.desc'}&limit=1000`, !!p.rednote),
    p.is_creator ? q(`rpc/dish_photos?p_user=${p.id}`, !!p.rednote).catch(() => []) : [],
  ]);
  const had = new Map(dishes.map((d) => [d.venue_id, storage('recco-photos', d.path)]));
  const at = (v) => { const x = [...(v.venue_photos || [])].sort((a, b) => a.sort - b.sort)[0]; return had.get(v.id) || (x ? storage('venue-photos', x.storage_path) : null); };
  const all = reccos.filter((r) => r.venue).map((r) => ({ name: r.venue.name, kind: r.venue.category, url: at(r.venue), id: r.venue.id, own: had.has(r.venue.id) }));
  const four = pins.map((x) => all.find((r) => r.id === x.venue_id)).filter(Boolean);
  if (four.length === 4) return { four, pinned: true };
  const rank = (r) => (!r.url ? 3 : four.includes(r) ? 0 : p.is_creator && !r.own ? 2 : 1), shown = [...four, ...all.filter((r) => !four.includes(r))].sort((a, b) => rank(a) - rank(b));
  return { four: [...new Map(shown.map((r) => [r.url || r.id, r])).values()].slice(0, 4), pinned: false };
}

export async function draw(p) {
  const thin = get('Thin'), mid = get('Medium'), { four, pinned } = await places(p);
  if (!four.length) return null;
  const COL = 249, GAP = 28, W = pinned ? COL - 12 : COL, H = Math.round(COL * 1.04) - (pinned ? 12 : 0);
  const [face, ...pics] = await Promise.all([p.avatar_path ? small(storage('avatars', p.avatar_path), 200, 200) : null, ...four.map((r) => (r.url ? small(r.url, W * 2, H * 2) : null))]);
  // The lockup: their name in Thin, then the wordmark, as big as fits beside their face.
  let name = nameOf(thin, p), who = `${name}’s`, z = 90; const span = () => wide(thin, who, z) - who.length * .02 * z + .17 * z + z * 1.045 * 1117.64 / 304;
  while (z > 40 && span() > 924) z -= 1;
  while (name.length > 1 && span() > 924) { name = name.slice(0, -1); who = `${name}…’s`; }
  const base = 112 + z * .36, nameW = wide(thin, who, z) - who.length * .02 * z, wm = z * 1.045;
  const size = Math.min(...four.map((r) => fit(mid, r.name, COL + 8, 31, 28)[1])); // the four names share one size
  const top = 240, cells = four.map((r, i) => {
    const x = 60 + i * (COL + GAP), [ink, ground] = KIND[r.kind] || KIND.restaurants, bh = Math.round(COL * 1.04), [s] = fit(mid, r.name, COL + 8, size, size);
    const inner = (ix, iy, iw, ih, rx) => `<clipPath id="c${i}"><rect x="${ix}" y="${iy}" width="${iw}" height="${ih}" rx="${rx}"/></clipPath><rect x="${ix}" y="${iy}" width="${iw}" height="${ih}" rx="${rx}" fill="${ground}"/>${pics[i] ? `<image clip-path="url(#c${i})" x="${ix}" y="${iy}" width="${iw}" height="${ih}" preserveAspectRatio="xMidYMid slice" href="${pics[i]}"/>` : mark(r.kind, ix + iw / 2 - 55, iy + ih / 2 - 55, 110, `m${i}`)}`;
    const tile = pinned ? `<g transform="rotate(${TILT[i]} ${x + COL / 2} ${top + bh / 2})"><rect x="${x}" y="${top}" width="${COL}" height="${bh}" rx="8" fill="${INK}"/>${inner(x + 6, top + 6, COL - 12, bh - 12, 3)}${pin(x + COL / 2 - 31, top - 32, 62, LEAN[i], i)}</g>` : inner(x, top, COL, bh, 32);
    return tile + words(mid, s, x, top + bh + 50, size, INK);
  }).join('');
  const T = TINTS[(p.tint || 0) % 6], A = ACCENTS[(p.tint || 0) % 6], first = letters(name).slice(0, 1).toUpperCase() || 'R';
  const av = `<clipPath id="av"><rect x="1040" y="62" width="100" height="100" rx="28"/></clipPath><rect x="1040" y="62" width="100" height="100" rx="28" fill="${T}"/>${face ? `<image clip-path="url(#av)" x="1040" y="62" width="100" height="100" href="${face}"/>` : words(mid, first, 1090 - wide(mid, first, 46) / 2, 129, 46, A)}`;
  const svg = `<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="630" viewBox="0 0 1200 630"><rect width="1200" height="630" fill="${NAVY}"/>${words(thin, who, 58, base, z, INK, -.02)}${wordmark(58 + nameW + .17 * z, base - wm * .872, wm)}${av}${cells}</svg>`;
  return sharp(Buffer.from(svg)).flatten({ background: NAVY }).jpeg({ quality: 84, mozjpeg: true }).toBuffer();
}

// A place someone's sharing: its photo edge to edge, going down into the navy under its name, with the sharer's score on
// it in the page's own chip. No photo: its kind's mark, big, on its ground (and not again beside the name).
const WM = 50 * 1117.64 / 304; // the wordmark's width on a place's card
const MUTED = '#A6A8C8', TIGHT = -.02; // ink-muted; a big name tracks in, as titles do
const FEEL = { loved: RED, fine: '#FFC247', disliked: '#8E91B8' };
export async function drawPlace(v) {
  const bold = get('Bold'), mid = get('Medium'), [ink, ground] = KIND[v.category] || KIND.restaurants;
  const pic = v.photo ? await small(storage('venue-photos', v.photo.storage_path), 1200, 630, 86) : null;
  // The name on one line, or a long one on two, broken where they come out most even; never cut unless two won't hold it.
  const x = pic ? 168 : 54, room = 1148 - x, parts = has(bold, v.name).split(' '), one = fit(bold, v.name, room * 1.02, 84, 54);
  const two = one[0].endsWith('…') && parts.length > 1 ? parts.slice(1).map((_, i) => [parts.slice(0, i + 1).join(' '), parts.slice(i + 1).join(' ')]).sort((a, b) => Math.max(...a.map((s) => wide(bold, s, 60))) - Math.max(...b.map((s) => wide(bold, s, 60))))[0] : null;
  const z = two ? Math.min(...two.map((s) => fit(bold, s, room, 60, 48)[1])) : one[1], lines = two ? two.map((s) => fit(bold, s, room, z, z)[0]) : [one[0]];
  const name = lines.map((s, i) => words(bold, s, x, 503 - (lines.length - 1 - i) * z * 1.08, z, INK, TIGHT)).join('');
  const tier = v.price_known === false || !v.price_tier ? 0 : v.price_tier === 3 && v.splurge ? 4 : v.price_tier;
  const [meta] = fit(mid, [v.cuisine || KINDS[v.category], v.suburb].filter(Boolean).join(' · '), 760, 38, 38), mw = wide(mid, meta, 38);
  const signs = tier ? words(mid, ' · ', x + 3 + mw, 562, 38, MUTED) + [...'$$$$'].slice(0, Math.max(3, tier)).map((c, i) => `<g opacity="${i < tier ? 1 : i === tier ? .4 : .2}">${words(mid, c, x + 3 + mw + wide(mid, ' · ', 38) + i * wide(mid, '$', 38), 562, 38, MUTED)}</g>`).join('') : '';
  const scrim = pic ? `<linearGradient id="s" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="${NAVY}" stop-opacity=".5"/><stop offset=".2" stop-color="${NAVY}" stop-opacity="0"/><stop offset="${two ? .3 : .42}" stop-color="${NAVY}" stop-opacity=".05"/><stop offset="${two ? .6 : .72}" stop-color="${NAVY}" stop-opacity=".82"/><stop offset="1" stop-color="${NAVY}" stop-opacity=".97"/></linearGradient><rect width="1200" height="630" fill="url(#s)"/>` : '';
  let chip = '';
  if (v.by?.feel) {
    const drawn = letters(has(mid, v.by.name)) === letters(v.by.name) ? v.by.name : v.by.username, [who] = fit(mid, drawn, 300, 34, 34), num = fmt(v.by.score), nw = wide(bold, num, 42), w = 28 + 62 + 16 + nw + 14 + wide(mid, who, 34) + 30;
    chip = `<rect x="52" y="48" width="${w}" height="82" rx="26" fill="${NAVY}" fill-opacity=".78"/><g>${mark(v.by.feel, 80, 62, 62, 'f', FEEL[v.by.feel], 54)}</g>${words(bold, num, 158, 104, 42, INK)}${words(mid, who, 158 + nw + 14, 104, 34, INK)}`;
  }
  const credit = pic && v.photo.credit && v.photo.credit_required ? (() => { const [c] = fit(mid, `Photo: ${v.photo.credit}`, 420, 20, 20), w = wide(mid, c, 20), y = x + 3 + mw + (tier ? wide(mid, ' · ' + '$'.repeat(Math.max(3, tier)), 38) : 0) + 24 > 1128 - w ? 589 : 562; return `<rect x="${1148 - w - 20}" y="${y - 23}" width="${w + 20}" height="32" rx="11" fill="${NAVY}" fill-opacity=".72"/>${words(mid, c, 1148 - w - 10, y, 20, INK)}`; })() : '';
  const svg = `<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="630" viewBox="0 0 1200 630"><rect width="1200" height="630" fill="${pic ? NAVY : ground}"/>${pic ? `<image width="1200" height="630" href="${pic}"/>` : mark(v.category, two ? 455 : 435, two ? 76 : 84, two ? 290 : 330, 'big')}${scrim}${chip}${pic ? `<rect x="${1148 - WM - 52}" y="48" width="${WM + 52}" height="82" rx="26" fill="${NAVY}" fill-opacity=".78"/>` : ''}${wordmark(1148 - WM - (pic ? 26 : 0), 64, 50)}${pic ? mark(v.category, 52, 474, 96, 'k') : ''}${name}${words(mid, meta, x + 3, 562, 38, MUTED)}${signs}${credit}</svg>`;
  return sharp(Buffer.from(svg)).flatten({ background: NAVY }).jpeg({ quality: 82, mozjpeg: true }).toBuffer();
}

// A Guide: on its foodie's own colour, as its card for Stories is, with their face slapped on and four of its places. One put
// together from several foodies' is on ink, with all their faces.
const SOFT = '#0B0C1ECC';
export async function drawGuide(g) {
  const bold = get('Bold'), mid = get('Medium'), o = g.owner, bg = o ? ACCENTS[(o.accent || 0) % 6] : INK, four = [...g.places].sort((a, b) => !a.url - !b.url).slice(0, 4);
  if (!four.length) return null;
  const S = 236, faces = o ? [o] : g.makers.slice(0, 5);
  const [pics, avs] = await Promise.all([Promise.all(four.map((r) => (r.url ? small(r.url, S * 2, S * 2) : null))), Promise.all(faces.map((f) => (f.avatar_path ? small(storage('avatars', f.avatar_path), 200, 200) : null)))]);
  const face = (f, i, x, y, s, ring) => { const T = TINTS[(f.tint || 0) % 6], A = ACCENTS[(f.tint || 0) % 6], L = letters(f.display_name || f.username).slice(0, 1).toUpperCase() || 'R', r = s * .28;
    return `<rect x="${x - ring}" y="${y - ring}" width="${s + 2 * ring}" height="${s + 2 * ring}" rx="${r + ring}" fill="${o ? INK : bg}"/><clipPath id="f${i}"><rect x="${x}" y="${y}" width="${s}" height="${s}" rx="${r}"/></clipPath><rect x="${x}" y="${y}" width="${s}" height="${s}" rx="${r}" fill="${T}"/>${avs[i] ? `<image clip-path="url(#f${i})" x="${x}" y="${y}" width="${s}" height="${s}" href="${avs[i]}"/>` : words(mid, L, x + s / 2 - wide(mid, L, s * .46) / 2, y + s * .66, s * .46, A)}`; };
  // Whose, at the top; the kicker and title under it, as big as fits on one line or two.
  const whose = o ? `<g transform="rotate(-6 104 104)">${face(o, 0, 62, 62, 84, 6)}</g>${words(bold, fit(bold, `@${o.username}`, 400, 34, 24)[0], 172, 116, fit(bold, `@${o.username}`, 400, 34, 24)[1], NAVY)}`
    : faces.map((f, i) => face(f, i, 60 + i * 58, 66, 72, 5)).join('');
  const kick = o ? g.kicker || 'Guide' : `By ${g.makers.length} foodies`, room = 540, parts = has(bold, g.title).split(' '), one = fit(bold, g.title, room * 1.02, 104, 64);
  const two = one[0].endsWith('…') && parts.length > 1 ? parts.slice(1).map((_, i) => [parts.slice(0, i + 1).join(' '), parts.slice(i + 1).join(' ')]).sort((a, b) => Math.max(...a.map((s) => wide(bold, s, 60))) - Math.max(...b.map((s) => wide(bold, s, 60))))[0] : null;
  const z = two ? Math.min(...two.map((s) => fit(bold, s, room, 82, 44)[1])) : one[1], lines = two ? two.map((s) => fit(bold, s, room, z, z)[0]) : [one[0]], foot = 440, top = foot - (lines.length - 1) * z * 1.04;
  const title = lines.map((s, i) => words(bold, s, 57, top + i * z * 1.04, z, NAVY, TIGHT)).join('');
  const n = g.places.length, cells = four.map((r, i) => { const x = 660 + (i % 2) * (S + 16), y = 71 + (i >> 1) * (S + 16), [ink, ground] = KIND[r.kind] || KIND.restaurants;
    return `<g transform="rotate(${[-2.2, 1.6, 1.4, -2][i]} ${x + S / 2} ${y + S / 2})"><rect x="${x}" y="${y}" width="${S}" height="${S}" rx="30" fill="${o ? INK : NAVY}"/><clipPath id="c${i}"><rect x="${x + 7}" y="${y + 7}" width="${S - 14}" height="${S - 14}" rx="24"/></clipPath><rect x="${x + 7}" y="${y + 7}" width="${S - 14}" height="${S - 14}" rx="24" fill="${ground}"/>${pics[i] ? `<image clip-path="url(#c${i})" x="${x + 7}" y="${y + 7}" width="${S - 14}" height="${S - 14}" preserveAspectRatio="xMidYMid slice" href="${pics[i]}"/>` : mark(r.kind, x + S / 2 - 55, y + S / 2 - 55, 110, `m${i}`, ink)}</g>`; }).join('');
  const svg = `<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="630" viewBox="0 0 1200 630"><rect width="1200" height="630" fill="${bg}"/>${whose}${words(mid, fit(mid, kick, room, 36, 30)[0], 60, top - z * .86 - 14, 36, SOFT)}${title}${wordmark(60, 508, 58, NAVY, bg)}${words(mid, `${n} ${n === 1 ? 'place' : 'places'}`, 60 + 58 * 1117.64 / 304 + 24, 551, 32, SOFT)}${cells}</svg>`;
  return sharp(Buffer.from(svg)).flatten({ background: bg }).jpeg({ quality: 84, mozjpeg: true }).toBuffer();
}

// A Food fight by link: the starter's own colours, as the page opens on, with the crowd of eyes. No places: they'd give away
// whose picks are whose. Once it's settled, its result has a card of its own: the place.
const crowdEye = (cx, id, ink, bg) => `<clipPath id="${id}"><ellipse cx="${cx}" cy="0" rx="111" ry="153"/></clipPath><ellipse cx="${cx}" cy="0" rx="108" ry="150" fill="${ink}"/><g clip-path="url(#${id})"><rect fill="${bg}" x="${cx - 44}" y="-80" width="344" height="160" rx="60" transform="translate(${cx} 0) skewX(-10) translate(${-cx} 0)"/></g>`;
const crowd = (x, y, s) => `<circle cx="${x + s / 2}" cy="${y + s / 2}" r="${s / 2}" fill="${NAVY}"/>` + [[14.5, 17.564, -10, .02766, '#A6A8C8'], [33, 16.617, 7, .03404, INK], [22.5, 31.67, -4, .04043, INK]]
  .map(([a, b, r, k, ink], i) => `<g transform="translate(${x + (a / 48) * s} ${y + (b / 48) * s}) rotate(${r}) scale(${(k / 48) * s})">${crowdEye(-112.5, `q${i}a`, ink, NAVY)}${crowdEye(112.5, `q${i}b`, ink, NAVY)}</g>`).join('');
export async function drawFight(f, done) {
  const bold = get('Bold'), mid = get('Medium');
  if (done && f.result) {
    const w = f.result.win, [ink, ground] = KIND[w.category] || KIND.restaurants, pic = w.photo ? await small(storage('venue-photos', w.photo), 1200, 630, 86) : null;
    const [name, z] = fit(bold, w.name, 1080, 112, 60);
    const scrim = `<linearGradient id="s" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="${NAVY}" stop-opacity=".45"/><stop offset=".25" stop-color="${NAVY}" stop-opacity=".1"/><stop offset=".45" stop-color="${NAVY}" stop-opacity=".35"/><stop offset=".8" stop-color="${NAVY}" stop-opacity=".94"/><stop offset="1" stop-color="${NAVY}"/></linearGradient>`;
    const svg = `<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="630" viewBox="0 0 1200 630"><defs>${scrim}</defs><rect width="1200" height="630" fill="${pic ? NAVY : ground}"/>${pic ? `<image width="1200" height="630" href="${pic}"/><rect width="1200" height="630" fill="url(#s)"/>` : mark(w.category, 760, 60, 360, 'k', ink)}`
      + `<rect x="${1152 - WM - 52}" y="44" width="${WM + 52}" height="86" rx="43" fill="${NAVY}" fill-opacity=".78"/>${wordmark(1152 - WM - 26, 62, 50)}`
      + `${words(mid, `${f.day}, it’s`, 60, 478 - z * .74, 46, INK)}${words(bold, name, 57, 566 - 62, z, INK, TIGHT)}${words(mid, fit(mid, [f.time, w.suburb].filter(Boolean).join(' · '), 1000, 40, 40)[0], 60, 566, 40, MUTED)}`
      + `${pic && w.credit ? words(mid, fit(mid, `Photo: ${w.credit}`, 400, 20, 20)[0], 60, 606, 20, MUTED) : ''}</svg>`;
    return sharp(Buffer.from(svg)).flatten({ background: NAVY }).jpeg({ quality: 82, mozjpeg: true }).toBuffer();
  }
  const T = TINTS[(f.host.tint || 0) % 6], A = ACCENTS[(f.host.tint || 0) % 6], face = f.host.avatar_path ? await small(storage('avatars', f.host.avatar_path), 200, 200) : null, first = letters(f.host.name).slice(0, 1).toUpperCase() || 'R';
  const av = `<clipPath id="av"><rect x="60" y="56" width="84" height="84" rx="24"/></clipPath><rect x="60" y="56" width="84" height="84" rx="24" fill="${A}"/>${face ? `<image clip-path="url(#av)" x="60" y="56" width="84" height="84" href="${face}"/>` : words(bold, first, 102 - wide(bold, first, 44) / 2, 114, 44, T)}`;
  const who = letters(has(mid, f.host.name)) === letters(f.host.name) ? f.host.name : f.host.username;
  const svg = `<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="630" viewBox="0 0 1200 630"><rect width="1200" height="630" fill="${T}"/>${av}${words(mid, fit(mid, `${who} started a`, 480, 44, 30)[0], 166, 113, fit(mid, `${who} started a`, 480, 44, 30)[1], INK)}`
    + `${words(bold, 'Food', 53, 286, 136, A, -.035)}${words(bold, 'fight', 53, 408, 136, A, -.035)}${words(mid, `${f.day}, ${f.time}`, 60, 494, 46, INK)}${wordmark(60, 532, 46, INK, T)}${crowd(652, 65, 500)}</svg>`;
  return sharp(Buffer.from(svg)).flatten({ background: T }).jpeg({ quality: 84, mozjpeg: true }).toBuffer();
}

export default async (req) => {
  const url = new URL(req.url), of = url.pathname.startsWith('/card/p/') ? 'p' : url.pathname.startsWith('/card/g/') ? 'g' : url.pathname.startsWith('/card/f/') ? 'f' : '', name = decodeURIComponent(url.pathname.split('/').pop() || '').replace(/\.jpg$/, '').toLowerCase();
  const from = (url.searchParams.get('from') || '').toLowerCase();
  const plain = () => Response.redirect('https://getreccos.com/og.png', 302);
  if (of === 'f') {
    const done = name.endsWith('-done'), code = name.replace(/-done$/, '');
    if (!okCode(code)) return plain();
    try {
      const f = await fight(code), jpg = f && await drawFight(f, done);
      if (!jpg) return plain();
      // Kept a day: a result asked for before it's settled is the invite's card, and mustn't stick.
      const keep = done && !f.result ? 60 : 86400;
      return new Response(jpg, { headers: { 'Content-Type': 'image/jpeg', 'Cache-Control': `public, max-age=${keep}`, 'Netlify-CDN-Cache-Control': `public, durable, max-age=${keep}` } });
    } catch (e) { console.error(name, e); return plain(); }
  }
  if (of ? !/^\d{1,9}$/.test(name) : !okName(name)) return plain();
  try {
    const p = await (of === 'p' ? place(name, okName(from) ? from : null) : of ? guide(name) : person(name)), jpg = p && await (of === 'p' ? drawPlace(p) : of ? drawGuide(p) : draw(p));
    if (!jpg) return plain();
    return new Response(jpg, { headers: { 'Content-Type': 'image/jpeg', 'Cache-Control': 'public, max-age=86400', 'Netlify-CDN-Cache-Control': 'public, durable, max-age=604800, stale-while-revalidate=604800', 'Netlify-Vary': 'query=v|from' } });
  } catch (e) { console.error(name, e); return plain(); }
};
export const config = { path: ['/card/:name', '/card/p/:id', '/card/g/:id', '/card/f/:code'] };
