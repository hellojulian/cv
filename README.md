# Jules Conway — CV

Personal CV website, published at **https://hellojulian.github.io/cv/**.

Static HTML, CSS and a small JavaScript file. No package installation, build step,
Framer runtime, tracking script or external asset hosting is required.

## Edit and preview

- `index.html`: CV text, links and original responsive markup.
- `styles.css`: visual styles captured from the original site.
- `site.css`: native carousel and navigation refinements.
- `site.js`: carousel controls and active section indication.
- `assets/`: local images, fonts and the supplied `jules-conway-cv.pdf`.

Run `python3 -m http.server 8080` in this directory and visit
`http://localhost:8080`. Push changes to `main` to publish them through GitHub Pages.

## Source

Adapted from the owner's public CV at
https://enthusiastic-need-899014.framer.app/ with the layout and content preserved.
The Framer badge, editor and analytics scripts were removed. Template contact and
mobile project/social links were corrected. Download CV links to the owner's
supplied PDF in `assets/jules-conway-cv.pdf`. Replace that file to update the
download without changing the link.

`scripts/import_site.py` is the original import utility (requires
`beautifulsoup4`). Running it replaces the HTML and captured stylesheet from the
Framer source; review local edits before running it. The imported visual assets
remain their respective owners' work.
