# Deploy Docs Website (Wiki Style)

This repository uses **MkDocs + Material for MkDocs** to provide an online wiki-style documentation website.

## 1) Local preview

```bash
pip install mkdocs mkdocs-material
mkdocs serve
```

Then visit `http://127.0.0.1:8000`.

## 2) Generate static site artifacts

```bash
mkdocs build
```

This creates a static website in the `site/` directory.

## 3) Hosting options

You can host the generated `site/` folder on:

- **GitHub Pages**
- **Netlify**
- **Vercel**
- **Cloudflare Pages**
- Any static web server (Nginx/S3 + CloudFront, etc.)

## 4) GitHub Pages quick path

### Option A: deploy from CI

1. Build docs in GitHub Actions (`mkdocs build`).
2. Publish `site/` as Pages artifact.

### Option B: `gh-pages` branch

```bash
pip install mkdocs-material ghp-import
mkdocs build
ghp-import site --push
```

Then enable GitHub Pages from the `gh-pages` branch in repo settings.

## 5) Keeping docs healthy

- Update docs when changing runtime constraints or recommendation schema.
- Keep navigation in `mkdocs.yml` current when adding/removing pages.
- Run `mkdocs build` in CI to catch broken links and markdown issues early.
