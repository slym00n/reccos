// Draws people's link cards before anyone needs them (Simon, 22 Dec: his invite arrived in WhatsApp with no picture). A
// card takes a few seconds the first time, and a chat app won't wait. Every two hours this asks for each one: those
// already drawn come straight from the CDN, new or changed ones are drawn. A deploy empties the CDN, so it refills here.
import { cardOf, q } from '../people.mjs';

export default async () => {
  const people = await q('profiles?select=id,username,display_name,is_creator,claimed_at,avatar_path&order=onboarded_at.desc.nullslast&limit=300');
  const site = process.env.URL || 'https://getreccos.com', left = [...people]; let done = 0, missed = 0;
  await Promise.all(Array.from({ length: 6 }, async () => {
    while (left.length) { const p = left.shift(); try { const c = await cardOf(p); if (c.n) { const r = await fetch(site + c.path); await r.arrayBuffer(); r.ok ? done++ : missed++; } } catch { missed++; } }
  }));
  console.log(`cards ready: ${done}, missed: ${missed}`);
};
export const config = { schedule: '7 */2 * * *' };
