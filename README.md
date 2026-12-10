# reccos

The public web pages for reccos, served by Netlify at `https://getreccos.com`:

- `getreccos.com/<username>` shows that person's reccos (old form `/?u=<username>` still works).
- `getreccos.com/p/<venue id>` shows a shared place (old form `/?p=<id>`).
- `getreccos.com/join/?from=<username>` is the invite page.

`_redirects` sends every other path to `index.html` with a 200, so link previews work. `_headers` serves Apple's Universal Links file as JSON.

It's one static page (`index.html`) that reads public data with the app's public (publishable) key. The app's code is in a separate, private repo; this page is a copy of its `web/index.html`.
