// Link previews, per person (Simon, 22 Dec). Chat apps don't run the page, so when one asks for getreccos.com/<username>
// someone's invite (/join/?from=<username>), a place (/p/<id>, maybe with from) or a Guide (/g/<id>), the page goes out with its own title and card. Everyone else gets
// the page as it is, untouched.
import { cardOf, fight, fightLine, fightTitle, firstName, guide, guideCardOf, guideLine, guideTitle, okCode, okName, person, place, placeCardOf, placeLine, placeTitle } from '../people.mjs';

const NOT_PEOPLE = new Set(['join', 'test', 'terms', 'privacy', 'guidelines', 'support', 'help', 'img', 'p', 'g', 'fight', 'card']);
const esc = (s) => String(s).replace(/[&<>"]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
const set = (h, prop, val) => h.replace(new RegExp(`(<meta (?:property|name)="${prop}" content=")[^"]*`), (_, a) => a + esc(val));

export default async (req, context) => {
  const page = context.next();
  try {
    const url = new URL(req.url), path = url.pathname.replace(/^\/|\/$/g, ''), invite = path === 'join';
    const name = ((invite ? url.searchParams.get('from') : url.searchParams.get('u') || path) || '').trim().replace(/^@/, '').toLowerCase();
    // A place someone's sharing.
    const pid = (path.match(/^p\/(\d{1,9})$/) || [])[1] || (!path && /^\d{1,9}$/.test(url.searchParams.get('p') || '') && url.searchParams.get('p'));
    if (pid) {
      const from = (url.searchParams.get('from') || '').trim().replace(/^@/, '').toLowerCase();
      const [res, v] = await Promise.all([page, place(pid, okName(from) ? from : null).catch(() => null)]);
      if (!v || !(res.headers.get('content-type') || '').includes('text/html')) return res;
      const img = url.origin + await placeCardOf(v), title = placeTitle(v), line = placeLine(v);
      if (context.waitUntil) context.waitUntil(fetch(img).then((x) => x.arrayBuffer()).catch(() => {}));
      const h = [['og:image', img], ['og:image:type', 'image/jpeg'], ['og:image:alt', title], ['og:title', title], ['og:description', line], ['description', line]].reduce((a, [k, x]) => set(a, k, x), await res.text());
      return send(res, h.replace(/<title>[^<]*/, `<title>${esc(v.name)} · reccos`));
    }
    const gid = (path.match(/^g\/(\d{1,9})$/) || [])[1];
    if (gid) {
      const [res, g] = await Promise.all([page, guide(gid).catch(() => null)]);
      if (!g || !g.places.length || !(res.headers.get('content-type') || '').includes('text/html')) return res;
      const img = url.origin + await guideCardOf(g), title = guideTitle(g), line = guideLine(g);
      if (context.waitUntil) context.waitUntil(fetch(img).then((x) => x.arrayBuffer()).catch(() => {}));
      const h = [['og:image', img], ['og:image:type', 'image/jpeg'], ['og:image:alt', title], ['og:title', title], ['og:description', line], ['description', line]].reduce((a, [k, x]) => set(a, k, x), await res.text());
      return send(res, h.replace(/<title>[^<]*/, `<title>${esc(title)} · reccos`));
    }
    // A Food fight by link, and (/done) where it landed.
    const [, fc, fd] = path.match(/^fight\/([a-z0-9]{6,12})(\/done)?$/i) || [];
    if (fc && okCode(fc.toLowerCase())) {
      const [res, f] = await Promise.all([page, fight(fc.toLowerCase()).catch(() => null)]);
      if (!f || !(res.headers.get('content-type') || '').includes('text/html')) return res;
      const done = !!fd && !!f.result, img = `${url.origin}/card/f/${f.code}${done ? '-done' : ''}.jpg`, title = fightTitle(f, done), line = fightLine(f, done);
      if (context.waitUntil) context.waitUntil(fetch(img).then((x) => x.arrayBuffer()).catch(() => {}));
      const h = [['og:image', img], ['og:image:type', 'image/jpeg'], ['og:image:alt', title], ['og:title', title], ['og:description', line], ['description', line]].reduce((a, [k, x]) => set(a, k, x), await res.text());
      return send(res, h.replace(/<title>[^<]*/, `<title>${esc(title)} · reccos`));
    }
    if (!okName(name) || (!invite && NOT_PEOPLE.has(name))) return page;
    const [res, p] = await Promise.all([page, person(name).catch(() => null)]);
    if (!p || !(res.headers.get('content-type') || '').includes('text/html')) return res;
    const { n, four, path: card } = await cardOf(p), img = url.origin + card, whose = `@${p.username}’s reccos`;
    if (n && context.waitUntil) context.waitUntil(fetch(img).then((x) => x.arrayBuffer()).catch(() => {})); // drawn by the time it's asked for
    let h = await res.text();
    if (n) {
      if (!h.includes('og:image:type')) h = h.replace('<meta property="og:image:width"', '<meta property="og:image:type" content="">\n<meta property="og:image:alt" content="">\n<meta property="og:image:width"');
      h = [['og:image', img], ['og:image:type', 'image/jpeg'], ['og:image:alt', four ? `${whose}: their four` : `${whose}: some of what they’ve had`]].reduce((a, [k, x]) => set(a, k, x), h);
    }
    if (invite) h = set(h, 'og:title', `${firstName(p)} invited you to reccos 👀`);
    else {
      const about = `${firstName(p)}’s ${n ? `${n} ` : ''}${n === 1 ? 'recco' : 'reccos'} in Melbourne: restaurants, cafés, bars and pubs.`;
      h = set(set(set(h, 'og:title', whose), 'og:description', about), 'description', about).replace(/<title>[^<]*/, `<title>${esc(whose)}`);
    }
    return send(res, h);
  } catch (e) { console.error(e); return context.next(); }
};
const send = (res, h) => {
  const head = new Headers(res.headers); head.delete('content-length'); head.delete('etag'); head.set('cache-control', 'public, max-age=300');
  head.set('netlify-cdn-cache-control', 'public, max-age=60, stale-while-revalidate=86400'); head.set('netlify-vary', 'query=u|p|from'); // a minute, so a four just changed is what a friend sees; after that the next one to ask still gets an answer at once
  return new Response(h, { status: res.status, headers: head });
};
export const config = {
  cache: 'manual',
  path: ['/', '/:username', '/:username/', '/p/:id', '/p/:id/', '/g/:id', '/g/:id/', '/fight/:code', '/fight/:code/', '/fight/:code/done'],
  excludedPath: ['/*.png', '/*.svg', '/*.xml', '/*.txt', '/*.json'],
  header: { 'user-agent': '(reccos-app|facebookexternalhit|Facebot|Twitterbot|WhatsApp|TelegramBot|Slackbot|Discordbot|LinkedInBot|Applebot|Googlebot|bingbot|redditbot|Pinterest|SkypeUriPreview|Iframely|Embedly|SnapchatExternalHit|Viber|Mastodon|Bluesky|vkShare|Line/)' },
};
