# Sanjai Katari — portfolio

A single-page portfolio for Sanjai Katari, entrepreneur, business promoter and international trader. Static HTML, CSS and JavaScript. There is no build step.

## Run locally

```bash
python3 serve.py
```

Then open http://localhost:4182. The pages use root-relative paths (`/assets/...`, `/_ext/...`), so open them through a server rather than as a `file://` page.

## Deploy on Vercel

Import this repository into Vercel and keep the defaults: Framework Preset **Other**, no build command, output directory left at the repo root. `vercel.json` sets clean URLs, cache headers and a few security headers. `.vercelignore` keeps `tools/`, `serve.py` and this README out of the deployment.

## Where things live

| Path | What it is |
| --- | --- |
| `index.html` | All page content and section markup |
| `assets/css/katari.css` | Styles added for this portfolio (stats, farm tiles, group cards, venture slides, …) |
| `assets/js/contact.js` | Contact form handler. **Set `FORM_ENDPOINT` or `CONTACT_EMAIL` before going live** |
| `assets/js/reveal.js` | Scroll reveal for the card grids |
| `assets/svg/` | Custom illustrations, icons, logo and favicon |
| `assets/img/` | Hero photo in web sizes |
| `_ext/` | Base layout CSS, Webflow runtime, GSAP, Lenis and the BDO Grotesk fonts |
| `tools/svg/` | Generator for every SVG in `assets/svg/` |

## Editing the illustrations

The SVGs are generated from the portfolio brief by a Python script. Text inside them is converted to outlines from the site's own BDO Grotesk fonts, so they match the page even when loaded as `<img>`.

```bash
pip install fonttools brotli
python3 tools/svg/build.py
```

Edit the numbers, labels or drawings in `tools/svg/build.py` and run it again. Output is deterministic.

## Contact form

The form does not send anywhere yet. Open `assets/js/contact.js` and set one of:

- `FORM_ENDPOINT`: any URL that accepts a POST of form data (Formspree, Getform, your own API)
- `CONTACT_EMAIL`: opens the visitor's mail app addressed to this inbox

Until one is set, submitting shows "The contact form is not connected yet."
