// What a link card needs to know about someone, from the public data their page reads. Shared by the card itself
// (functions/card) and the tags that point to it (edge-functions/person.js).
const URL_ = 'https://hlwwmqttvnimvvfjofrh.supabase.co', KEY = 'sb_publishable_GdTbYMGmWCygM9LpnRC-Dg_YrrOFSJW';
export const storage = (bucket, path) => `${URL_}/storage/v1/object/public/${bucket}/${path}`;
export const okName = (s) => /^[a-z0-9._]{2,30}$/.test(s);
export async function q(path, count) {
  const r = await fetch(`${URL_}/rest/v1/${path}`, { headers: { apikey: KEY, Authorization: `Bearer ${KEY}`, ...(count ? { Prefer: 'count=exact', Range: '0-0' } : {}) } });
  if (!r.ok) throw new Error(`${r.status} ${path.split('?')[0]}`);
  return count ? Number((r.headers.get('content-range') || '/0').split('/')[1]) || 0 : r.json();
}
export async function person(name) {
  const [p] = await q(`profiles?select=id,username,display_name,is_creator,claimed_at,avatar_path,tint&username=eq.${encodeURIComponent(name)}`);
  return p || null;
}
// A creator's four shows once the page is theirs, as on the page.
export const pinsOf = async (p) => (p.is_creator && !p.claimed_at ? [] : q(`creator_pins?select=venue_id&user_id=eq.${p.id}&order=position&limit=4`));
// As their page names them: a person's first name; a creator's one-word name, or their handle.
export function firstName(p) {
  const w = (p.display_name || '').trim().split(/\s+/).filter(Boolean);
  return p.is_creator ? (w.length === 1 ? w[0] : p.username) : w[0] || p.username;
}
// Where someone's card is. ?v= changes when the card would look different, so a chat app never shows an old one.
export async function cardOf(p) {
  const [n, pins] = await Promise.all([q(`reccos?select=venue_id&user_id=eq.${p.id}`, true), pinsOf(p).catch(() => [])]);
  const s = JSON.stringify([3, pins.map((x) => x.venue_id), pins.length > 3 ? 0 : n, p.avatar_path, p.display_name]);
  const v = [...new Uint8Array(await crypto.subtle.digest('SHA-1', new TextEncoder().encode(s)))].slice(0, 5).map((b) => b.toString(16).padStart(2, '0')).join('');
  return { n, four: pins.length > 3, path: `/card/${encodeURIComponent(p.username)}.jpg?v=${v}` };
}
