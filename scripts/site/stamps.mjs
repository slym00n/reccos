// The stamps' drawings for people's pages: the app's stampArt.ts and stampFit.ts, as data (site/img/stamps.json). Run it again whenever
// the app's drawings change:  node --experimental-strip-types scripts/site/stamps.mjs ../reccos-app
import { copyFileSync, mkdtempSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join, resolve } from 'node:path';
const app = resolve(process.argv[2] || '../reccos-app');
const tmp = join(mkdtempSync(join(tmpdir(), 'stamps-')), 'stampArt.ts');
copyFileSync(join(app, 'src/components/stampArt.ts'), tmp);
const { SEAL_D, SHAPES, STAMP_ART } = await import(tmp);
const fitAt = tmp.replace('stampArt', 'stampFit');
copyFileSync(join(app, 'src/components/stampFit.ts'), fitAt);
const { RING_FIT } = await import(fitAt); // how a drawing sits in a seal's ring, where it isn't the usual way
const art = Object.fromEntries(Object.entries(STAMP_ART).map(([k, a]) => [k, [a.name, a.shape, a.tilt, a.art, a.eyes, ...(RING_FIT[k] ? [RING_FIT[k]] : [])]]));
writeFileSync('site/img/stamps.json', JSON.stringify({ seal: SEAL_D, shapes: SHAPES, art }));
console.log(Object.keys(art).length, 'drawings');
