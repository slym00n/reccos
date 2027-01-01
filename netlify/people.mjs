// What a link card needs to know about someone, from the public data their page reads. Shared by the card itself
// (functions/card) and the tags that point to it (edge-functions/person.js).
const URL_ = 'https://hlwwmqttvnimvvfjofrh.supabase.co', KEY = 'sb_publishable_GdTbYMGmWCygM9LpnRC-Dg_YrrOFSJW';
export const storage = (bucket, path) => `${URL_}/storage/v1/object/public/${bucket}/${path}`;
export const okName = (s) => /^[a-z0-9._]{2,30}$/.test(s);
// red: one of rednote's creators may be who this is. They're hidden unless they're asked for, and someone's own link is asking
// (the page does the same: profile.html's q; app migration 166).
export async function q(path, red = false) {
  const r = await fetch(`${URL_}/rest/v1/${path}`, { headers: { apikey: KEY, Authorization: `Bearer ${KEY}`, ...(red ? { 'x-rednote': 'on' } : {}) } });
  if (!r.ok) throw new Error(`${r.status} ${path.split('?')[0]}`);
  return r.json();
}
// Everything in one trip, count and four included: a chat app waits only a moment.
export const WHO = 'id,username,display_name,rednote,is_creator,claimed_at,avatar_path,tint,reccos!reccos_user_id_fkey(count),creator_pins!creator_pins_user_id_fkey(venue_id,position)';
// A name nobody has may be one someone changed in the last 30 days: it's still theirs (username_now, 24 Dec).
async function byName(select, name, more = '') {
  const at = async (n) => (await q(`profiles?select=${select}&username=eq.${encodeURIComponent(n)}${more}`, true))[0] || null;
  const p = await at(name);
  if (p) return p;
  const now = await q(`rpc/username_now?p_username=${encodeURIComponent(name)}`, true).catch(() => null);
  return now ? at(now) : null;
}
export const person = (name) => byName(WHO, name);
// A creator's four shows once the page is theirs, as on the page.
export const pinsOf = (p) => (p.is_creator && !p.claimed_at ? [] : [...(p.creator_pins || [])].sort((a, b) => a.position - b.position).slice(0, 4));
// As their page names them: a person's first name; a creator's one-word name, or their handle.
export function firstName(p) {
  const w = (p.display_name || '').trim().split(/\s+/).filter(Boolean);
  return p.is_creator ? (w.length === 1 ? w[0] : p.username) : w[0] || p.username;
}
// A place, and what the person sharing it (from) thought of it.
const RX = { loved: 'Loved', fine: 'Alright', disliked: 'Not for me' };
export const KINDS = { restaurants: 'Restaurant', cafes: 'Café', bars: 'Bar', pubs: 'Pub' };
export async function place(id, from) {
  const [[v], s] = await Promise.all([
    q(`venues?select=id,name,category,suburb,cuisine,price_tier,splurge,price_known,venue_photos(storage_path,sort,credit,credit_required)&id=eq.${id}`),
    from ? byName('id,username,display_name,is_creator,claimed_at,reccos!reccos_user_id_fkey(score,scored,reaction)', from, `&reccos.venue_id=eq.${id}`).catch(() => null) : null,
  ]);
  if (!v) return null;
  const r = s?.reccos?.[0], photo = [...(v.venue_photos || [])].sort((a, b) => a.sort - b.sort)[0] || null;
  return { ...v, photo, by: s ? { name: firstName(s), username: s.username, score: r?.scored ? Number(r.score) : null, feel: r?.scored ? r.reaction : null } : null };
}
export const fmt = (n) => (Math.round(n * 10 + 1e-9) / 10).toFixed(1); // as the page rounds it: 9.85 is 9.9
export const placeTitle = (v) => [v.name, v.suburb].filter(Boolean).join(', ');
export function placeLine(v) {
  const what = [v.cuisine || KINDS[v.category], v.price_known === false || !v.price_tier ? '' : '$'.repeat(v.price_tier === 3 && v.splurge ? 4 : v.price_tier)].filter(Boolean).join(' · ');
  return v.by?.feel ? `${v.by.name}: ${RX[v.by.feel]}, ${fmt(v.by.score)}. ${what}` : v.by ? `${v.by.name} sent you a place. ${what}` : `Found on reccos. ${what}`;
}
const short = async (s) => [...new Uint8Array(await crypto.subtle.digest('SHA-1', new TextEncoder().encode(s)))].slice(0, 5).map((b) => b.toString(16).padStart(2, '0')).join('');
export async function placeCardOf(v) {
  const by = v.by?.feel ? v.by : null; // only a score changes the picture
  const s = await short(JSON.stringify([3, v.name, v.category, v.suburb, v.cuisine, v.price_known, v.price_tier, v.splurge, v.photo?.storage_path, v.photo?.credit_required && v.photo.credit, by && [by.name, by.score, by.feel]]));
  return `/card/p/${v.id}.jpg?${by ? `from=${encodeURIComponent(by.username)}&` : ''}v=${s}`;
}
// Where someone's card is. ?v= changes when the card would look different, so a chat app never shows an old one.
export async function cardOf(p) {
  const n = p.reccos?.[0]?.count || 0, pins = pinsOf(p);
  const s = JSON.stringify([4, pins.map((x) => x.venue_id), pins.length > 3 ? 0 : n, p.avatar_path, p.display_name]);
  const v = await short(s);
  return { n, four: pins.length > 3, path: `/card/${encodeURIComponent(p.username)}.jpg?v=${v}` };
}

// A Food fight by link (22 Dec): who started it, when, and where it landed. The days are named ("Sunday"), never "tonight":
// a chat keeps the words it first saw.
export const okCode = (s) => /^[a-z0-9]{6,12}$/.test(s);
export async function fight(code) {
  const r = await fetch(`${URL_}/rest/v1/rpc/fight_view`, { method: 'POST', headers: { apikey: KEY, Authorization: `Bearer ${KEY}`, 'Content-Type': 'application/json' }, body: JSON.stringify({ p_code: code }) });
  if (!r.ok) throw new Error(`${r.status} fight_view`);
  const f = await r.json();
  if (!f) return null;
  const p = new Intl.DateTimeFormat('en-AU', { timeZone: 'Australia/Melbourne', weekday: 'long', hour: 'numeric', minute: 'numeric', hourCycle: 'h23' }).formatToParts(new Date(f.at)), g = (k) => p.find((x) => x.type === k)?.value;
  const h = Number(g('hour')) % 24, m = Number(g('minute'));
  return { ...f, day: g('weekday'), time: `${h % 12 || 12}${m ? `:${String(m).padStart(2, '0')}` : ''}${h < 12 ? 'am' : 'pm'}` };
}
export const fightTitle = (f, done) => (done && f.result ? `${f.day}, it’s ${f.result.win.name}` : `${f.host.name} started a Food fight`);
export const fightLine = (f, done) => (done && f.result ? `${[f.result.win.suburb, f.time].filter(Boolean).join(' · ')}. ${f.host.name}’s Food fight is settled.` : `${f.day}, ${f.time}. Drop a pick, then choose between a few. Takes a minute, no app needed.`);

// A Guide someone's sharing: whose it is (or, put together from several foodies' ones, all of theirs), and its first places.
const FACE = 'id,username,display_name,is_creator,claimed_at,avatar_path,tint,accent';
export async function guide(id) {
  const [g] = await q(`guide_cards?select=id,user_id,kicker,title,kind,venue_ids,sources&id=eq.${id}&removed_at=is.null`);
  if (!g) return null;
  const ids = g.venue_ids.map(Number);
  const [vs, who, dishes] = await Promise.all([
    q(`venues?select=id,name,category,venue_photos(storage_path,sort)&id=in.(${ids.join(',') || 0})`),
    g.user_id ? q(`profiles?select=${FACE}&id=eq.${g.user_id}`)
      : q(`guide_cards?select=user_id&id=in.(${(g.sources || []).join(',') || 0})`).then((s) => (s.length ? q(`profiles?select=${FACE}&id=in.(${[...new Set(s.map((x) => x.user_id))].join(',')})&order=username`) : [])),
    g.user_id ? q(`rpc/dish_photos?p_user=${g.user_id}`).catch(() => []) : [],
  ]);
  if (g.user_id && !who[0]) return null; // whoever it was by has gone
  const had = new Map(dishes.map((d) => [d.venue_id, storage('recco-photos', d.path)]));
  const places = ids.map((x) => vs.find((v) => v.id === x)).filter(Boolean).map((v) => { const x = [...(v.venue_photos || [])].sort((a, b) => a.sort - b.sort)[0]; return { name: v.name, kind: v.category, url: had.get(v.id) || (x ? storage('venue-photos', x.storage_path) : null) }; });
  return { ...g, places, owner: g.user_id ? who[0] || null : null, makers: g.user_id ? [] : who };
}
// "Best of Melb: Vietnamese"; one reccos made reads on, "Where to go for Sandwiches", and so does a kicker that leads into its
// title: "Best of Italian", "Eating in St Albans". The page (profile.html) and the app (guideSays) have the same rule.
const RUNS_ON = /(?:\b(?:of|for|in|at|where|is|about|best|top|favourite)|’s)$/i;
// One that starts with "Of" goes last: "Burgers of Melbourne", "Best new restaurants of 2025".
export const guideTitle = ({ kicker: k, title: t, kind }) => (!k ? t : /^of /i.test(t) ? `${k} o${t.slice(1)}` : /^of /i.test(k) ? `${t} o${k.slice(1)}` : kind === 'video' && !RUNS_ON.test(k) ? `${k}: ${t}` : `${k} ${t}`);
export function guideLine(g) {
  const n = g.places.length, [a, b] = g.places, whose = g.owner ? `@${g.owner.username}’s Guide` : `By ${g.makers.length} foodies`;
  return `${whose}. ${n > 3 ? `${n} places: ${a.name}, ${b.name} and ${n - 2} more.` : `${g.places.map((v) => v.name).join(', ')}.`}`;
}
// The app works this out too (guideCardUrl in reccos-app's src/lib/shareSheet.ts), so keep the two alike.
export async function guideCardOf(g) {
  const v = await short(JSON.stringify([2, g.kicker || '', g.title, g.venue_ids.map(Number), g.owner ? [g.owner.username, g.owner.avatar_path, g.owner.accent] : (g.sources || []).map(Number)]));
  return `/card/g/${g.id}.jpg?v=${v}`;
}
