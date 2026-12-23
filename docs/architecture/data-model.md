# Data model

Purpose: the three `_data/` files — what each owns and who reads it.
Taxonomy names and contracts below are the target model for #444 (ADR-006,
proposed; implementation is gated on owner acceptance). Scope and
acceptance: `docs/product/topic-taxonomy-rename.md`; field schema:
`docs/requirements/data-dictionary.md` and `docs/technical/schema-spec.md`.

## Current structure

`_data/` holds 3 files (renames only for #444; 103 LOC total).

- `highlights.yml` — per-language sidebar highlight slugs (`en:` / `vi:`,
  ≤5, ordered). Unknown/unpublished slugs are skipped silently; an
  empty/missing list falls back to the 5 newest posts of that language.
  Sole reader: `_includes/site-sidebar.html:100`. Content-only path
  (#229): editing it skips the browser matrix.
- `topic_labels.yml` (renamed from `tag_labels.yml`) — taxonomy source of
  truth: canonical key → `en`/`vi` labels, `slug_en`/`slug_vi`, one-line
  `description_en`/`description_vi`, plus optional `pillar`/`order`
  (`pillar: true` entries are the curated sidebar set, rendered in ascending
  `order` and capped at 6). The four canonical keys stay unchanged
  (`backend-production`, `ai-agent`, `linux-tooling`, `doi-song`); `doi-song`
  maps to EN slug `life` and VI slug `doi-song`. Readers:
  `topic-label.html`, `topics.md`, `vi/topics.md`, topic pages. Bodies of
  `topics/*.md` + `vi/topics/*.md` and descriptions here must be kept in
  sync by hand (header comment in the file).
- `image_hosts.yml` — Cloudflare R2 article-image host config (#439,
  replacing the temporary #195 attachment workaround): `scheme`,
  `public_base_url`, `object_key_prefix`, `thumbnail_suffix`,
  `allowed_hosts`, `allowed_path_prefixes`. The local mirror still lives
  under `assets/img/` and stays subject to the 6MB budget. Readers:
  `script/check-external-images`, `test_external_images.py`, plus the
  README image-conventions section and `docs/conventions-173.md`. The file
  header records the full migration checklist (repoint, rewrite URLs,
  drop the Lighthouse exemption, update docs).

## Boundaries

- Labels, slugs, and descriptions belong in `topic_labels.yml` — never
  hardcoded in layouts (the `doi-song` key vs `life` EN slug split is
  resolved there, not in `topic.html`).
- `highlights.yml` is the only `_data/` file on the content-only path;
  `topic_labels.yml` and `image_hosts.yml` changes run the full CI suite.
- `image_hosts.yml` is temporary by design; every consumer added for #195
  must be easy to remove (see ADR-002).
- Topic membership comes only from post `topics:` front matter
  (`post.topics contains <key>` over `site.posts` / nil-safe
  `site.vi_posts`); templates never read `site.tags`, `page.tags`, or
  `post.tags`. `tags:` is invalid on posts after migration (ADR-006,
  BR-5).
- Topic pages declare `layout: topic`, `topic: <key>`, `ref: topic-<key>`
  and permalinks `/topics/<slug>/` (EN) or `/vi/topics/<slug>/` (VI); old
  `/tags/...` URLs are `redirect_from` stubs on those pages
  (`docs/architecture/decisions/adr-006-topic-taxonomy-rename.md`).

## Coupling notes

- Sidebar chain: `highlights.yml` → `site-sidebar.html:100-105` →
  `home.html` / `topic.html` layouts. Slug typos fail silently (skip +
  fallback), so the highlights guard (`test_sidebar_layout.py`) is the
  only tripwire.
- Topic chain: `topic_labels.yml` ↔ `topics/*.md` / `vi/topics/*.md`
  bodies (manual sync) → `topics.md` / `vi/topics.md` indexes →
  `topic.html` pages. Guarded by `test_topic_localization.py`,
  `test_topic_index_descriptions.py`, `test_pillar_topics.py`, plus
  `test_topic_front_matter.py` and `test_topic_redirects.py` (planned for
  #444).
- Multi-topic posts (#343): a post may carry more than one pillar topic
  (1–4, max 4). Topic pages and the list-sidebar topic groups filter by
  membership (`post.topics contains <key>`), so such a post appears under
  every topic it carries; the post sidebar's Related list is the union over
  all of the page's topics — newest first, same-date ties broken by URL,
  de-duplicated, current page excluded, capped at five — with the
  Latest-posts fallback keyed off that union. Guarded by
  `test_multi_topic_posts.py` (overlay build with synthetic two-topic
  posts) plus the singleton-fallback guards in
  `test_related_posts_fallback.py`.
- Image-host chain: `image_hosts.yml` → guard script + E2E test + README
  + `docs/conventions-173.md`. Four consumers of one 20-line file; the
  migration must touch all four.

## Known findings

- Silent-skip semantics in `highlights.yml` (typo → fallback, no error)
  have caused no incident but are a known footgun; a warning-level lint
  would be a valid micro-issue (noted, no issue filed).
- Topic descriptions live in two places (per-topic page bodies +
  `topic_labels.yml`) with manual sync; drift is guarded only by
  `test_topic_index_descriptions.py`.
- Legacy `/tags/...` compatibility depends on `redirect_from` stubs whose
  targets live in topic page front matter; `test_topic_redirects.py` is the
  tripwire after #444 (QA-owned).

## Open questions

- Should `highlights.yml` gain a CI warning on unresolvable slugs?
- When dedicated image storage lands, who runs the #195 migration
  checklist in `image_hosts.yml`?

## Series (proposed, ADR-004)

Series support is decided but not yet implemented: no `_data/` file, no
template, and no series post exist — this section records the contract so
Phase 2 only adds front matter, not template rewrites. (ADR-004 predates
the #444 rename and names the old taxonomy; this section uses the current
names.)

- Planned `_data/series_labels.yml` — series source of truth, mirroring
  `topic_labels.yml`: canonical language-neutral key → `en`/`vi` titles,
  `slug_en`/`slug_vi`, `description_en`/`description_vi`, plus
  `coming_soon_en`/`coming_soon_vi` labels for unlinked gap positions
  (concrete keys Phase 2 templates read). Templates never
  hold series copy. Full CI suite on change (like `topic_labels.yml`); series
  front matter on posts stays on the content-only path (#229).
- Front matter: `series: <key>` + `series_order: <int>` (1-based, no
  per-post `series_title`). A post belongs to at most one series: `series`
  is a scalar key; the array form is out of scope and Phase 2 validators
  must reject a sequence value. Strict validation — `series` without
  `series_order` (or the reverse, non-integer/non-positive order, duplicate
  order within one series + language) fails the guard; order is never
  derived from the date.
- i18n: EN/VI twins share the key via the `lang`/`ref` pipeline (ADR-003)
  and must share `series_order` (parity guard). VI may lag behind EN:
  nav/index render within the reader's language, missing twins are skipped
  by prev/next and unlinked on the index — never cross-linked, never 404
  (same rule class as #93/#172).
- Rendering (Phase 2): `<nav class="series-nav">` (part N of M, prev/next
  with titles, index link) inside `.post-main` after `share.html`, sidebar
  untouched; index pages at `/series/<slug>/` + `/vi/series/<slug>/` on a
  `topic.html`-mirroring layout; installments stay normal posts in all lists.
  "Part N of M" numbering is global, not per-language (M is the highest
  published order in the reader's language, never a count), so gaps render
  as unlinked coming-soon labels and a "Part 5 of 3" can never occur.
  JSON-LD gains `isPartOf` + `position`.
- Full contract, feature interactions (#343/#344/#345, RSS/sitemap/JSON-LD,
  CI classification), guard plan, and open questions: see
  [`adr-004-series-posts.md`](decisions/adr-004-series-posts.md).
