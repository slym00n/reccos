// Link previews, per person (Simon, 22 Dec). Chat apps don't run the page, so when one asks for getreccos.com/<username>
// the page goes out with that person's title and card. Everyone else gets the page as it is, untouched.
import { firstName, okName, person, pinsOf, q } from '../people.mjs';

const NOT_PEOPLE = new Set(['join', 'test', 'terms', 'privacy', 'guidelines', 'support', 'help', 'img', 'p', 'card']);
const esc = (s) => String(s).replace(/[&<>"]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
const short = async (s) => [...new Uint8Array(await crypto.subtle.digest('SHA-1', new TextEncoder().encode(s)))].slice(0, 5).map((b) => b.toString(16).padStart(2, '0')).join('');

export default async (req, context) => {
  const res = await context.next();
  try {
    const url = new URL(req.url), name = (url.searchParams.get('u') || url.pathname.replace(/^\/|\/$/g, '')).trim().replace(/^@/, '').toLowerCase();
    if (!okName(name) || NOT_PEOPLE.has(name) || !(res.headers.get('content-type') || '').includes('text/html')) return res;
    const p = await person(name); if (!p) return res;
    const [n, pins] = await Promise.all([q(`reccos?select=venue_id&user_id=eq.${p.id}`, true), pinsOf(p).catch(() => [])]);
    const v = await short(JSON.stringify([3, pins.map((x) => x.venue_id), pins.length > 3 ? 0 : n, p.avatar_path, p.display_name])); // a new card when it would look different
    const title = `@${p.username}’s reccos`, about = `${firstName(p)}’s ${n ? `${n} ` : ''}${n === 1 ? 'recco' : 'reccos'} in Melbourne: restaurants, cafés, bars and pubs.`;
    const img = `${url.origin}/card/${encodeURIComponent(p.username)}.jpg?v=${v}`, set = (h, prop, val) => h.replace(new RegExp(`(<meta (?:property|name)="${prop}" content=")[^"]*`), (_, a) => a + esc(val));
    if (n && context.waitUntil) context.waitUntil(fetch(img).then((x) => x.arrayBuffer()).catch(() => {})); // drawn by the time it's asked for
    let h = await res.text();
    if (n) h = [['og:image', img], ['og:image:type', 'image/jpeg'], ['og:image:alt', pins.length > 3 ? `${title}: their four` : `${title}: some of what they’ve had`]].reduce((a, [k, x]) => set(a, k, x), h);
    h = set(set(set(h, 'og:title', title), 'og:description', about), 'description', about).replace(/<title>[^<]*/, `<title>${esc(title)}`);
    const head = new Headers(res.headers); head.delete('content-length'); head.delete('etag'); head.set('cache-control', 'public, max-age=300');
    return new Response(h, { status: res.status, headers: head });
  } catch (e) { console.error(e); return context.next(); }
};
export const config = {
  path: ['/', '/:username', '/:username/'],
  header: { 'user-agent': '(facebookexternalhit|Facebot|Twitterbot|WhatsApp|TelegramBot|Slackbot|Discordbot|LinkedInBot|Applebot|Googlebot|bingbot|redditbot|Pinterest|SkypeUriPreview|Iframely|Embedly|SnapchatExternalHit|Viber|Mastodon|Bluesky|vkShare|Line/)' },
};
