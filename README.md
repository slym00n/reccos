# reccos

The public web pages for reccos, served by Netlify at `https://getreccos.com`:

- `getreccos.com/<username>` shows that person's reccos (old form `/?u=<username>` still works).
- `getreccos.com/p/<venue id>` shows a shared place (old form `/?p=<id>`).
- `getreccos.com/join/?from=<username>` is the invite page.
- `getreccos.com/terms/`, `/privacy/`, `/guidelines/` and `/support/` (Help) are the legal pages and Help. `/help` goes to `/support/`.

`_redirects` sends every other path to `index.html` with a 200, so link previews work. `_headers` serves Apple's Universal Links file as JSON. That file keeps `/join`, `/test` and the four pages above in Safari; everything else opens the app.

`index.html` is one static page that reads public data with the app's public (publishable) key. The app's code is in a separate, private repo; this page is a copy of its `web/index.html`, and the whole site is a copy of its `web/` folder.

The four pages are made on the `landing` branch, from the app's own legal text. When the legal text changes:

1. Run `python3 scripts/site/sync_legal.py <path to reccos-app>` on that branch.
2. Run `python3 scripts/site/docs.py <a main checkout> --get /join/`. Before the App Store launch, Get the app points at the invite page.
3. Copy the four folders into the app's `web/` folder too.
