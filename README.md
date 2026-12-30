# Chateau Mar Vista website

Static site for Chateau Mar Vista (Playa Hermosa, Costa Rica).

- Edit page bodies in `src/*.html`, shared styles in `site/css/site.css`, behavior in `site/js/site.js`.
- Rebuild with `python3 build.py` (writes `site/*.html`), then push to `main`. GitHub Actions deploys `site/` to GitHub Pages.
- Inquiries POST to the Mar Vista Command Center (`/api/inquiry`), which saves them and emails the owners from Giselle's inbox.
