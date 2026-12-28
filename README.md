# reccos

The public website for reccos, **getreccos.com**, served by Netlify from this repo's `main` branch. Netlify publishes the `site/` folder as it is (`netlify.toml`); there's no build step on Netlify.

## What's where

Everything people can open is in `site/`:

- `index.html`: the landing page, built from live data by `scripts/site/build.py`, with its images in `img/` and `data.json` (what the page shows, so each refresh's diff says what changed).
- `profile.html`: someone's reccos at `getreccos.com/<username>`, and a shared place at `getreccos.com/p/<venue id>`. The old forms `/?u=<username>` and `/?p=<id>` still work. It's one static page that reads public data with the app's public (publishable) key; its source is the app's `web/index.html` (private repo `reccos-app`).
- `fight.html`: a Food fight by link, at `getreccos.com/fight/<code>`, for anyone without the app; `/fight/<code>/done` is the same page with its result's own link preview. The game runs in the database; its source is the app's `web/fight.html`.
- `join/`: the invite page (`/join/?from=<username>`). Until reccos is on the App Store, every Get the app on the site goes here; it walks people through Apple's TestFlight.
- `terms/`, `privacy/`, `guidelines/` and `support/` (Help): built by `build.py` (through `scripts/site/docs.py`) from the app's own legal text. `/help` goes to `/support/`.
- `test/`: test pages.
- `_redirects`: sends the profile links to `profile.html` with a 200, so link previews work. Files and folders that exist are served first.
- `_headers`: serves Apple's Universal Links file as JSON.
- `.well-known/apple-app-site-association`: Apple's Universal Links file. People's and places' links open the app; the landing page, its files, `join/`, `test/` and the four pages stay in Safari.
- `robots.txt` and `sitemap.xml`: the site is open to search engines (since 11 Dec 2026).

`CNAME` and `.nojekyll` at the root keep the old GitHub Pages address (slym00n.github.io/reccos) forwarding to getreccos.com.

## The landing page

`site/index.html` is built by `scripts/site/build.py` from reccos' public data, the same reads the profile page makes:

- the hero's counts (foodies, reviews, places) and its creator profile;
- on phones, the pool the hero deals three dishes from each visit: the best-looking photo among each creator's newest (`hero_pool()` in `parts_v2.py`);
- the creator cards (photo, followers, reviews, top 3) and the creators strip;
- Guides, Just opened (by the app's rules in `src/lib/openings.ts`; its cards are the app's boards, `Board.tsx`, and its mark the door sign, `DoorSign.tsx`), On this week's Heading to cards, and the Ask demo's place and foodies.

Who and what is featured is chosen in `scripts/site/content.json`; everything else is live. The page's phone screens are scripted stories drawn to match the app.

**Effects:** `scripts/site/fx.js` and `fx.css` hold three effects adapted from React Bits (the headline's last words, the hero's counts, the closing ticket that tears), in plain JS. The site has no React, so its components can't be installed as they are. Its licence (MIT + Commons Clause) allows use as part of a site, not resale as components. `fxcards.js` and `fxcards.css` hold the cards' (tilt, deal, fan and lean), at the app's own numbers where it has them (LeanRail, Swing, ConsensusDeck).

**The place marks** (cloche, cup, coupe, mug) come from the app: `node scripts/place-marks.mjs <path to this repo>` in `reccos-app` writes them into the pages, `scripts/site/defs.svgfrag` and the link cards' `brand.mjs`. Don't edit them here.

**Build locally:** `python3 scripts/site/build.py` (Python 3.9+, standard library only), then open the page through a local server (`cd site && python3 -m http.server`).

**Refresh:** `.github/workflows/landing-data.yml` rebuilds the page each Monday morning and commits only when it changed. Run it by hand from the Actions tab ("Landing page data", Run workflow). A failed or empty read fails the run and keeps the last good page. Between runs, the page hides Heading to events and openings whose date has passed.

**Netlify credits:** the account is on Netlify's free plan, 300 credits a month. Each deploy (each push to `main`) costs 15, and traffic costs about 20 a GB, so keep pushes to `main` few: test on a pull request's deploy preview first (those are free).

**Terms, Privacy, Guidelines and Help:** `scripts/site/legal.json` is copied from the app's `src/lib/legalText.ts` with `python3 scripts/site/sync_legal.py <path to reccos-app>`; run it whenever the app's legal text changes, then `build.py`. Help is written in `scripts/site/docs.py`; it's the support URL App Store review asks for.

## At the App Store launch

- Get the app (landing page, the four pages, the QR) goes to the App Store listing: Apple's badge artwork and link in `build.py`, and `build_all(..., get=...)`.
- Apple's smart app banner on the landing and profile pages.
- The profile and invite pages' TestFlight steps become the App Store link (app repo `web/`, then copied here).
