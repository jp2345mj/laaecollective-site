# LAAE Collective website (new laaecollective.com)
Static site, built 2026-12-25. NOT published yet. Old site is still the GoDaddy builder page.

- Build: `python3 build.py` -> `site/` (home, about/, apps/<slug>/, 404, sitemap). Preview: `cd site && python3 -m http.server 8765`.
- Apps list and text: `data/apps.json` (add an app = one entry + `site/assets/apps/<slug>/icon.jpg`, `shot1..5.jpg`). App Store text/links come from `data/store_meta.json` (public iTunes lookup).
- Look: modeled on gamebond.party (same fonts, tiles, chips, shapes) but white. Styles `site/assets/style.css`.
- Contact form: `site.form_access_key` in apps.json is empty, so the form opens the visitor's email app (support@laaecollective.com). Put a Web3Forms access key there to get emails from the form.
- Owner rules: ask before publishing anything; list only apps already public in a store. Left out on purpose: GameBond Party, GameBond Nightlife, Kiddie Tracks, Paddock, The Floor is Lava.
- Not done: hosting choice and publish, DNS change at GoDaddy (keep MX/email records), Amazon store links, Squish has no Play link (page not public).
