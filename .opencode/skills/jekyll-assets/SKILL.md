---
name: Jekyll Assets
description: Image conventions, asset budgets, cache versioning, and lazy-load rules for the site. Use when adding images, touching assets/, or changing how fixed-URL assets are served or cached.
trigger: "Adding site images, touching assets/, or changing asset serving/caching: image conventions, budgets, check-images, cache-buster token, lazy-load."
---

# Site assets (images, cache versioning, lazy-load)

## Images (Cloudflare R2 hosting, #439)

Article images are served from Cloudflare R2 at
`https://img.mingchen.id.vn/images/<sha256>.<ext>` (content-addressed key:
the hex sha256 of the original file; list thumbnails use
`images/<sha256>-240.webp`). The local mirror under
`assets/img/<post-slug>/` stays committed to git as source/fixtures and is
uploaded to R2 by CI; posts reference R2 URLs, never local paths. The
retired GitHub `user-attachments` workaround is no longer used.

- Location of local mirror/source: `assets/img/<post-slug>/` (matching the
  post filename slug). Keep it committed even after publishing to R2 (owner
  decision, 2026-12-20); local copies are recoverable from git history.
- Naming: lowercase, hyphen-separated, no spaces, quotes, diacritics, or
  special characters (e.g. `desktop-fedora.jpg`).
- Format: JPG (photos/screenshots) or WebP; PNG only for line-art needing
  lossless. Flatten alpha to white when converting to JPG.
- Size: long edge at most **1600px**, JPEG quality ~75 (progressive,
  optimized). Each local file must be **<= 500KB** and the whole
  `assets/img/` mirror must stay **<= 6MB** (the R2 serving host does not
  remove the local gate).
- Budget policy (#33): the 6MB total is a hard CI gate. Per-post guidance: aim
  for a post's images to total **<= 500KB** (no single post should add more
  than ~1MB without review). When the folder approaches 6MB, compress existing
  images harder or remove obsolete assets before raising the budget again;
  raising the cap requires a decision recorded in the tracking issue.
- Publish an image:
  1. Add/compress the local mirror file under `assets/img/<post-slug>/`.
  2. Run `script/generate-thumbnails` so the local 240x180 variant exists
     (`assets/img/thumbs/<post-slug>/<name>-240.webp`).
  3. Get the serving URL:
     `script/r2-images url assets/img/<post-slug>/<name>.jpg` (prints
     `https://img.mingchen.id.vn/images/<sha256>.<ext>`; `script/r2-images
     key FILE` prints the object key).
  4. Reference the R2 URL in the post body with alt text + dimensions, e.g.
     `![Desktop](https://img.mingchen.id.vn/images/<sha256>.jpg){: width="1600" height="900" }`,
     and set front matter `image:` / `thumbnail:` to the R2 URL.
  5. CI (`.github/workflows/r2-images.yml`) uploads changed-post images and
     their derived thumbnails to R2 with
     `Cache-Control: public, max-age=31536000, immutable` and the matching
     `Content-Type`. Credentials live only in GitHub Actions secrets
     (`R2_ACCESS_KEY_ID`, `R2_SECRET_ACCESS_KEY`) and repo variables
     (`R2_ACCOUNT_ID`, `R2_BUCKET`, `R2_PUBLIC_BASE_URL`); never commit them.
- Enforcement:
  - `script/check-images` — local mirror budgets (500KB/file, 6MB total,
    naming, <=1600px), runs in `script/cibuild` and `ci.yaml`.
  - `script/check-external-images` — offline R2 host/prefix/alt/dimensions
    validation; `script/check-r2-images` — live oracle that every referenced
    R2 URL (including thumbnails and `og:image` from the built site) exists
    and matches the local mirror (`--offline` for format/local parity).
  - Single source of truth for host/prefix/suffix: `_data/image_hosts.yml`.
- To change an image's content, publish it under a NEW local file / new R2
  content hash — never rewrite an immutable R2 object in place.
- Optimize with imagemin/squoosh before commit.
- See the README "Image conventions" section for the Pillow compress snippet
  (single source of truth — do not drift the numbers here).

## List thumbnails (#226)

The home list and the topic pages (`_layouts/home.html`, `_layouts/topic.html`,
both languages) show post imagery again through one shared include,
`_includes/post-thumbnail.html`, with a fixed 120x90 (4:3) box for every
item (`_sass/minima/custom/_list-thumbs.scss`: `width`/`height` 120x90,
`object-fit: cover`, load-bearing `padding: 0` against the base `img` rule).

- Source chain per post: front matter `thumbnail`, else front matter `image`,
  else the first image of the post body, else a single theme-aware
  placeholder tile for posts with no image. Placeholder items render one
  `post-thumb__placeholder` div (`assets/img/placeholder.svg` artwork inlined
  as a CSS background, #245 — never an `img`, so no hidden lazy twin can
  break image decoding) in the same box; the stylesheet repaints the tile per
  theme via `html[data-theme]` (OS `prefers-color-scheme`
  fallback), so light mode is unchanged. The include emits `width="120" height="90"`
  so the box is reserved before the first byte (no CLS).
- Local sources never load the original: `script/generate-thumbnails`
  pre-generates 240x180 cover-cropped WebP variants
  (`assets/img/thumbs/<slug>/<name>-240.webp`) committed inside the 6MB
  budget — rerun it after adding or changing a post image. The URL mapping
  lives in both the script and the include; keep them in sync.
- R2-hosted sources map to their R2 thumbnail object
  (`/images/<sha256>.<ext>` -> `/images/<sha256>-240.webp`), the same variant
  relation as local `/assets/img/` thumbnails. Non-R2 external URLs keep the
  fixed CSS box unchanged.
- Guards: `tests/e2e/test_list_thumbnails.py` (chain order, identical
  rendered box at 375/768/1280px, placeholder for imageless posts, box
  reserved with images blocked). Never touch `_layouts/post.html` for list
  thumbnails.

## Asset cache versioning (#61)

GitHub Pages serves `assets/**` (via Cloudflare) with `cache-control:
max-age=14400` from a FIXED URL, while the HTML is `max-age=600`. A warm
browser can thus pair NEW HTML with an OLD asset — that is how the #58 list
sidebar went missing on the live index page for up to four hours after the
deploy.

- Every fixed-URL asset linked from a template carries the build token assigned
  in `_includes/head.html`: `/assets/css/style.css?v={{ asset_version }}` and
  `/assets/img/favicon.ico?v={{ asset_version }}`, plus the deferred scripts
  in `_includes/sub-footer.html` (`lazy-load.js`, `nav-toggle.js`,
  `copy-code.js`, `lang-switch.js`, `theme-toggle.js`). A new fixed-URL asset needs
  the same `?v=` token.
- The token is `site.time` (epoch seconds). No plugin, works with GitHub Pages
  `--safe`, `bundle exec jekyll serve` and the E2E build; it changes on every
  build — a superset of "the asset changed", so cached assets can never pair
  with newer HTML. Cost: one re-fetch per deploy (~18KB stylesheet). A
  per-file content hash needs a Jekyll plugin, which GitHub Pages does not run.
- Guards: `tests/e2e/test_stylesheet_cache_version.py` (token present on every
  page, token changes with a new build and with a CSS change, a client holding
  the old stylesheet under the unversioned URL still gets the sidebar). See the
  README "Asset cache versioning (#61)" section for the full rationale.
- GitHub Pages serves `Cache-Control: max-age=600` for HTML, longer for
  assets; do not change caching without verifying Lighthouse.

## Lazy-load (#86)

Content images are lazy-loaded at runtime by `assets/js/lazy-load.js`: the
first image of a content block stays `loading="eager"` (it can be the LCP
element), the following ones become `loading="lazy"`. The script is a
fixed-URL asset, so it carries the same `?v=` build token as the stylesheet.
