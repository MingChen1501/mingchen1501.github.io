# ADR-006: Rename the tag taxonomy to topic (front matter, URLs, templates)

- Status: accepted (2027-01-02; owner accepted `proposed -> accepted` per the
  issue #444 decision; T3 implementation PR gate satisfied)
- Date: 2026-12-24
- Context: #444 owner decision (2026-12-23): rename **everything** from the
  4-pillar "tag" taxonomy to "topic" — concept, front matter key, pages and
  URLs, labels, templates, supporting repo surfaces, guards and tests.
  Granular/free-form tags stay deferred. Product scope and owner-fixed naming:
  [`docs/product/topic-taxonomy-rename.md`](../../product/topic-taxonomy-rename.md).
  Requirement delta: [`docs/requirements/fr.md`](../../requirements/fr.md)
  (FR-11..FR-15), [`nfr.md`](../../requirements/nfr.md) (NFR-8),
  [`business-rules.md`](../../requirements/business-rules.md),
  [`data-dictionary.md`](../../requirements/data-dictionary.md). The site is
  a GitHub Pages `--safe` build with no custom plugins, so all mechanics must
  work with the whitelisted `jekyll-redirect-from` and plain Liquid; the
  Vietnamese collection `site.vi_posts` never populates `site.tags`.

## Decision

### 1. Vocabulary and post front matter

- Reader-facing words: English `topic` / `topics` / `Topics`; Vietnamese
  `chủ đề` / `Chủ đề`. The four pillars keep their canonical language-neutral
  keys (`backend-production`, `ai-agent`, `linux-tooling`, `doi-song`),
  display labels, order, descriptions, and max-4 rule.
- Every post in `_posts/` and `_vi_posts/` (23 files, including the wedding
  pair and the unpublished `2016-05-19-codeblocks-ahoy.md` sample) uses
  `topics:` — a YAML sequence of 1–4 unique canonical keys — instead of
  `tags:`. No post front matter may keep `tags:` after migration. Migration
  changes only the key: each post's existing values stay byte-for-byte the
  same (`doi-song` stays `doi-song`; localized URL slugs are never authored).
  Post bodies are not edited; historical prose that happens to mention tags
  is content.
- Templates stop using Jekyll's built-in `tags` machinery entirely (no
  `site.tags`, `page.tags`, `post.tags`, or `tag` front matter). They read
  `page.topics` / `post.topics` and filter membership with
  `where_exp: "post", "post.topics contains key"` over `site.posts` (EN) or
  `site.vi_posts` (VI). The collection source is read through a nil-guarded
  local in VI paths (`"" | split: ""` when `site.vi_posts` is undefined in
  the upstream `_config_theme-dev.yml` CI build), matching the existing
  pattern. Topic-name discovery for dynamic lists uses
  `source | map: "topics" | join: "," | split: "," | uniq | sort`. A scalar
  `topics:` value, an empty list, >4 keys, duplicates, or a key that is
  not a canonical pillar key in `_data/topic_labels.yml`
  (`entry.pillar is True`; non-pillar label keys are rejected) is invalid
  authored content and is guarded (`test_topic_front_matter.py`).

### 2. Data model and identifiers

- `_data/tag_labels.yml` -> `_data/topic_labels.yml`; its schema is
  unchanged: canonical key -> `{ en, vi, slug_en, slug_vi, description_en,
  description_vi, pillar, order }`. Pillar keys, labels, slugs, order,
  descriptions and the sidebar cap (6) are unchanged. It remains the single
  source of truth; no template hardcodes pillar labels/lists.
- Topic pages: `topics.md` (`/topics/`, `ref: topics`, `title: Topics`) and
  `vi/topics.md` (`/vi/topics/`, `ref: topics`, `title: Chủ đề`); pillar
  pages move from `tags/*.md` to `topics/*.md` and `vi/tags/*.md` to
  `vi/topics/*.md`. Their front matter uses `layout: topic`, `topic: <key>`,
  `ref: topic-<key>`, and the localized permalinks in section 3. The
  `tags/`, `vi/tags/`, `tags.md`, `vi/tags.md` sources are deleted.
- Layout and includes: `_layouts/tag.html` -> `_layouts/topic.html`;
  `_includes/tag-label.html` -> `_includes/topic-label.html` (returns
  `topic_label`, `topic_slug`, `topic_pillar`, `topic_order`; locals
  `topiclabel_*`; reads `site.data.topic_labels`);
  `_includes/post-tags.html` -> `_includes/post-topics.html` (params
  `topics=` and `class=`); `post-card.html` passes `show_topics=false` on
  topic pages (was `show_tags=false`).
- CSS and internal names: `_sass/minima/custom/_tags.scss` ->
  `_topics.scss` (same cascade slot/order); selectors `.tag-chip`,
  `.tag-chip-list`, `.tag-chip-list--home`, `.tag-index*`, `.tag-page*`,
  `.sidebar-tags*`, `.sidebar-tag*` become `.topic-chip`,
  `.topic-chip-list`, `.topic-chip-list--home`, `.topic-index*`,
  `.topic-page*`, `.sidebar-topics*`, `.sidebar-topic*`; `.layout-tag` ->
  `.layout-topic`; `layout-` class follows the renamed layout. Sidebar and
  layout locals (`sidebar_tag_*`, `tag_lang`, `tag_posts`, `post_tags`,
  `rel_tag`, `tag_posts`) become `topic`/`related` names. `rel="tag"` is
  removed rather than replaced (no standard `rel="topic"` relation; nothing
  consumes it, and keeping it would leave a stale taxonomy token in markup).
- Config/supporting surfaces renamed in the same change: `_config.yml`
  `minima.nav_pages` (`tags.md` -> `topics.md`), `_includes/header.html`
  Vietnamese path list (`vi/tags.md` -> `vi/topics.md`), `404.html` links and
  labels, `sitemap.xml` layout checks, root `AGENTS.md` skill pointer table
  (`tags` -> `topics`), `README.md` authoring sections,
  `.opencode` skills/agents/front-matter reference, `.github` issue/PR
  templates and workflow comments, `lighthouserc*.json` URL
  (`/tags/` -> `/topics/`), `script/generate-thumbnails` comments, and
  current-state docs/tests listed in section 6 and the implementation plan.

### 3. URLs, slugs, and redirects

URL shape stays `/topics/` (EN) and `/vi/topics/` (VI); pillar slugs keep
their existing localized mapping so no canonical key changes and existing
links keep one well-known destination:

| Canonical key | EN URL | VI URL |
|---|---|---|
| (index) | `/topics/` | `/vi/topics/` |
| `backend-production` | `/topics/backend-production/` | `/vi/topics/backend-production/` |
| `ai-agent` | `/topics/ai-agent/` | `/vi/topics/ai-agent/` |
| `linux-tooling` | `/topics/linux-tooling/` | `/vi/topics/linux-tooling/` |
| `doi-song` | `/topics/life/` (label Life) | `/vi/topics/doi-song/` (label Đời sống) |

- Mechanism: `jekyll-redirect-from` `redirect_from:` front matter on the
  new pages (already enabled in `_config.yml`/`Gemfile`, Pages-whitelisted,
  and used by this repo for pre-#93 URLs and the old `/tags/doi-song/`
  alias). No checked-in static stub files are duplicated by hand.
- Exact old -> new map (every old URL is generated by exactly one new page;
  no new page uses an old path as its permalink, so there are no loops):

| Old URL | New URL | Declared on |
|---|---|---|
| `/tags/` | `/topics/` | `topics.md` |
| `/vi/tags/` | `/vi/topics/` | `vi/topics.md` |
| `/tags/backend-production/` | `/topics/backend-production/` | `topics/backend-production.md` |
| `/tags/ai-agent/` | `/topics/ai-agent/` | `topics/ai-agent.md` |
| `/tags/linux-tooling/` | `/topics/linux-tooling/` | `topics/linux-tooling.md` |
| `/tags/life/` | `/topics/life/` | `topics/life.md` |
| `/tags/doi-song/` (legacy alias) | `/topics/life/` | `topics/life.md` |
| `/vi/tags/backend-production/` | `/vi/topics/backend-production/` | `vi/topics/backend-production.md` |
| `/vi/tags/ai-agent/` | `/vi/topics/ai-agent/` | `vi/topics/ai-agent.md` |
| `/vi/tags/linux-tooling/` | `/vi/topics/linux-tooling/` | `vi/topics/linux-tooling.md` |
| `/vi/tags/doi-song/` | `/vi/topics/doi-song/` | `vi/topics/doi-song.md` |

- Pages static-hosting constraint: the repo cannot set an HTTP 301 response
  on GitHub Pages; `jekyll-redirect-from` emits a generated HTML redirect
  page (`meta http-equiv="refresh" content="0"`, `<link rel="canonical">
  to the target, JS location fallback) which is this site's existing
  "permanent redirect" convention for moved URLs. Edge/Cloudflare 301 rules
  are dashboard state outside this repo and out of scope (not testable in
  CI). No wildcard redirect exists for never-published slugs; a truly
  unknown `/tags/<slug>/` still 404s as before.
- Canonical/hreflang/SEO hygiene: only the new `/topics/...` pages carry
  page content and `ref: topic-<key>` pairs; the redirect stubs are
  generated pages with layout `redirect`, no `ref`, and never appear in
  `sitemap.xml`, `llms.txt`, feeds, nav, or `ref-urls` resolution. The
  sitemap lists the new indexes via its `layout == "page"` loop and the
  pillar pages via a `layout == "topic"` loop, with alternates from
  `ref: topic-<key>`. `llms.txt` keeps its existing scope (layout `page`
  pages + posts): `/topics/` and `/vi/topics/` replace `/tags/` and
  `/vi/tags/`; pillar pages are not listed there, as before.

### 4. Feed, sitemap, llms, lists, sidebar behaviour

- Feeds: post URLs and ordering are unchanged; entries stay English-only in
  `/feed.xml` and Vietnamese-only in `/vi/feed.xml`. `jekyll-feed` 0.18.0
  emits `<category>` from `post.tags`, which no longer exists, so the
  implementation adds a repo-owned root `feed.xml` Liquid source (the same
  Atom shape as `vi/feed.xml`, with `layout: null`) over `site.posts` and
  updates `vi/feed.xml` so both loop `post.topics` to emit
  `<category term="{{ topic }}">` (canonical keys; raw topic labels are not
  substituted into feed terms). Because `feed.xml` exists in the source
  tree, `jekyll-feed`'s generator skips emitting its own English feed
  (`file_exists?` check); the plugin stays installed only for its
  `{% feed_meta %}` tag used by `_includes/head.html`. Both feed files remain
  nil-safe for `site.vi_posts`.
- Home list, pagination, post counts, highlights, sidebar curation and
  Related/Latest ordering are behaviour-preserving: chips read `topics`,
  filter membership by `post.topics contains key`, keep same-language links,
  the two-column shell, the capped pillar rows (6), per-row post cap (3),
  highlights/fallback, Related union (newest first, URL tiebreak,
  de-duplicated, current excluded, cap 5) and Latest fallback (cap 3, no
  overlap). Topic indexes remain data-driven (pillars first by `order`, then
  non-pillars under `More topics` / `Chủ đề khác` sorted by localized label;
  empty groups hidden).
- Reader-facing copy pinned for implementation:
  - EN: nav/topic index title `Topics`; topic page `<title>` `Topic: <label>`;
    topic page intro `N post(s) in topic <chip>`; sidebar/post sidebar
    heading `Topics`; index body `Posts are grouped by topic: curated
    pillars first, then more topics. Pick a topic to see its posts.`; 404
    link `Topics` -> `/topics/`; `All topics`, `More topics`.
  - VI: nav/index title `Chủ đề`; topic page `<title>` `Chủ đề: <label>`;
    topic page intro `N bài viết với chủ đề <chip>` (no plural branch); post
    sidebar heading `Chủ đề`; index body keeps the existing topic copy and
    ends `Chọn một chủ đề để xem các bài viết cùng chủ đề.`; 404 link
    `Chủ đề` -> `/vi/topics/`; `Tất cả chủ đề`, `Chủ đề khác`.
  - Existing aria labels (`Featured posts and topics` / `Bài nổi bật và chủ
    đề`, `Post topics` / `Chủ đề của bài viết`) and the meta descriptions
    stay as they are (already topic-worded). Descriptions in
    `topic_labels.yml` keep matching pillar page bodies.
- `lighthouserc.json` / `lighthouserc.mobile.json` audited URL `/tags/` ->
  `/topics/`; CI comments/names that say tag are updated but the
  content-only classifier logic (#229) is unchanged (the implementation PR
  is a full-suite PR).

### 5. Migration and historical records

- One atomic implementation PR migrates all posts and pages together:
  1. Data + content: rename the data file; move topic page files/directories;
     rewrite post `tags:` -> `topics:` on all 23 post sources (wedding pair
     and unpublished sample included); update page front matter/refs/titles/
     redirect_from and index copy.
  2. Templates/styles/assets: layout, includes, sidebar, post/home/card,
     CSS partials/selectors, 404, sitemap, feed sources, llms comments.
  3. Config/support surfaces: `_config.yml`, header VI paths, README,
     `.opencode` skills/agents/references, `.github` templates/workflows,
     Lighthouse URLs, script comments.
  4. Guards + visual baselines: rename/update tests (section 6) and refresh
     the canonical visual baselines in the same PR.
  5. Docs: current-state docs (`docs/architecture/*`, `docs/technical/*`,
     `docs/testing/*`, `docs/product/scope.md`, `docs/project/risk-register.md`)
     and QA traceability map.
- One PR, staged commits are optional, no stacked partial merge: the URL
  switch and guards must land in the same deploy; splitting would leave
  either stale `/tags/` pages or missing guards on `master`.
- History stays history: ADR-001..005 (immutable), existing
  `docs/release/release-notes.md` entries, and point-in-time working notes
  (`docs/jekyll-plugin-audit-90.md`, `docs/conventions-173.md`,
  `docs/chat-draft-192.md`, `docs/upstream-baseline-184.md`) are not
  rewritten. This ADR necessarily names old identifiers in its migration
  map and is exempt from stale-token scans. Spec docs that describe the
  rename (`docs/product/topic-taxonomy-rename.md`, `docs/requirements/*`,
  this ADR) are exempt too; active current-state docs (architecture,
  technical, testing, product scope, risk register) use topic wording.

### 6. Guard and test strategy (traceability input for `qa-lead`)

- New guards (required by FR-11..FR-15 / NFR-8):
  - `test_topic_front_matter.py` — every published and unpublished post in
    both collections has `topics:` as a non-empty 1–4 key list of unique
    canonical pillar keys from `topic_labels.yml` (`entry.pillar is True`;
    non-pillar label keys rejected); no post uses `tags:`; migration keeps
    values unchanged (including wedding pair and unpublished sample);
    scalar/empty/duplicate/unknown/non-pillar keys fail.
  - `test_topic_redirects.py` — every old URL in the map exists as a built
    redirect stub whose target is the exact new URL (EN vs VI correct,
    including `/tags/doi-song/` -> `/topics/life/`); no redirect chain/loop;
    new pages are real pages, not redirects; old stubs are absent from
    `sitemap.xml`, `llms.txt`, and both feeds; new topic index/pillar URLs
    are in sitemap with correct alternates.
  - `test_topic_surfaces.py` — static scan of active source surfaces and
    built taxonomy pages for stale taxonomy identifiers/copy
    (`tag_labels`, `layout: tag`, `tag:`, `tags:`, `tag-label`,
    `post-tags`, `.tag-`, `/tags/`, `Tag:`, `>Tags<`, `tagged with`,
    `bài viết với tag`, `rel="tag"`), scoped to implementation files and
    rendered pages, including root `AGENTS.md` (its skill pointer table is
    an active source surface even though the file is excluded from the
    built site), and exempting the historical/migration/spec documents
    listed in section 5 (immutable ADR-001..005, release notes,
    point-in-time working notes, product/requirements specs, and ADR-006
    itself). It checks topic wording (`Topics`/`Chủ đề`) on nav,
    home chips, post sidebar, indexes, pillar pages, 404 and titles.
- Renamed guards (same behaviour, new vocabulary/paths):
  `test_tag_localization.py` -> `test_topic_localization.py`;
  `test_tag_index_descriptions.py` -> `test_topic_index_descriptions.py`;
  `test_pillar_tags.py` -> `test_pillar_topics.py`;
  `test_multi_tag_posts.py` -> `test_multi_topic_posts.py`;
  `test_home_tag_chips.py` -> `test_home_topic_chips.py`.
- Existing guards to update (paths, selectors, front-matter field, expected
  `/topics/` URLs, topic copy, feed-source assertions):
  `conftest.py` comments; `test_404.py`, `test_asset_budget.py`,
  `test_axe_a11y.py`, `test_css_parity.py` (partial name `topics`, cascade
  order preserved, new compiled-CSS hash only after intentional diff),
  `test_footer_i18n.py`, `test_i18n.py` (front matter `topics`, page paths,
  EN/VI markers: `bài viết với chủ đề`, `in topic`, headings; retain
  legacy `/tags/` compatibility assertions for redirects only),
  `test_internal_link_crawl.py` (new paths; no broken links; redirects
  resolve), `test_layout_overflow.py`, `test_list_thumbnails.py`,
  `test_motion_polish.py` (`_topics.scss`), `test_nav_a11y.py`
  (topic pages), `test_post_bare_urls.py` only if it references paths,
  `test_post_chrome_i18n.py` (`Topics` heading on EN, `Chủ đề` on VI),
  `test_post_counts.py`, `test_post_layout_markup.py`, `test_post_only_js.py`,
  `test_post_toc.py`, `test_reading_progress.py` (page paths),
  `test_reading_time.py`, `test_related_posts_fallback.py`,
  `test_robots_sitemap_llms.py`, `test_same_day_post_order.py` (old
  `/tags/ai-agent/` and `/vi/tags/ai-agent/` paths ->
  `/topics/ai-agent/` and `/vi/topics/ai-agent/`), `test_seo_bilingual.py`
  (both feed sources read `topics`, root feed override, sitemap/llms use
  `/topics/`),
  `test_share_buttons.py` (page path if any), `test_sidebar_layout.py`,
  `test_small_text_legibility.py`, `test_stylesheet_cache_version.py`,
  `test_syntax_highlight_css.py`, `test_tap_targets.py`,
  `test_theme_toggle.py`, `test_visual_regression.py`.
- Visual baselines: rename stems `tags-index-*` -> `topics-index-*` and
  `tag-page-*` -> `topic-page-*`; regenerate all 12 stems × 3 viewports
  (36 files) in the implementation PR only (never in a content-only PR).
  Expected visual diffs are limited to the nav label `Topics`, EN post
  sidebar heading `Topics`, topic index body/title wording, and topic-page
  intro copy; any other diff is a regression to review.
- Verification (human-verifiable): `bundle exec jekyll build --trace`;
  `bundle exec jekyll serve` check `/topics/`, `/vi/topics/`, all four
  pillar pages EN+VI, and every old `/tags/...` URL redirects to the right
  new URL with no loop; inspect `sitemap.xml`, `llms.txt`, `/feed.xml` and
  `/vi/feed.xml` contain only new URLs/feed entries with topic category
  terms; `python -m pytest tests/e2e -v` (full mode, not content-only);
  `script/check-images` unchanged; Lighthouse URLs updated. Implementation
  PR risk label: `risk-high` is expected under the `jekyll-review` risk
  guide (URLs/permalinks, front-matter conventions, SEO/feed/sitemap, and
  renamed guards); the review flow confirms/raises it, and owner approval
  is required in addition to ADR acceptance.

## Alternatives considered and rejected

- **Keep `tags:` / `site.tags` and only change labels/headings.** Rejected by
  the owner's "rename everything" decision, and `site.tags` is
  English-`_posts`-only built-in behavior; it would not cover `site.vi_posts`
  or remove the misleading magic.
- **Keep `/tags/` URLs with topic wording.** Rejected: owner explicitly put
  pages/URLs in scope; keeping them leaves the old concept in every path and
  canonical.
- **Rename canonical key `doi-song` to `life` for symmetry.** Rejected:
  owner said pillar keys/meaning stay unchanged; the key is
  language-neutral and migrating front matter values would turn a key
  rename into content churn, and an EN `life`/VI `doi-song` slug split is
  already documented.
- **Hand-written static redirect stubs under `tags/` instead of
  `redirect_from`.** Rejected: duplicates HTML per old path, risks drift
  from the new pages, and ignores the already-enabled Pages-whitelisted
  plugin and verified existing pattern.
- **Cloudflare 301 rules for old URLs.** Rejected as repo mechanism: not in
  git, not testable here, and owner/dashboard state; the redirect page is the
  site's Pages-safe compatibility contract. Could be layered later outside
  this decision.
- **Keep plugin-generated `/feed.xml` and drop feed categories.** Rejected:
  FR-5 requires feed category terms to resolve from `topics`; a Liquid root
  feed keeps the same Atom shape and URLs while emitting terms from the new
  key.
- **Rewrite historical ADRs/notes or split the work into multiple PRs.**
  Rejected: ADR/spec history is immutable, and splitting URL/page changes
  from templates/guards would leave a broken intermediate deploy on master.

## Consequences

- Reader URLs change once to `/topics/...`; permanent redirect stubs preserve
  old links, and sitemap/canonical/feeds converge on the new URLs. External
  inbound links to `/tags/...` rely on the redirect stub rather than an HTTP
  301.
- Front matter and Liquid become explicit (`topics:` / `post.topics`), both
  languages share one membership contract, and future granular tags remain
  a separate decision without a second taxonomy key.
- Guard churn is broad (renamed files, selectors, baselines, feed source);
  QA traceability and the surface scan must be updated in the implementation
  PR. Rollback: revert the squash-merged implementation commit; Pages
  redeploys the previous `/tags/` build and old URLs resolve again, with
  `topics:` content and renamed tests restored together. Any reverse
  redirect for already-shared `/topics/` links would be a follow-up only if
  the deploy lived long enough to matter.

## Open implementation choices resolved here

The product spec left exact names, Liquid mapping, redirect mechanics,
history scope, baselines and PR risk to the architect/QA/reviewer; this ADR
resolves them as above: `topic_labels.yml` / `topic.html` /
`topic-label.html` / `post-topics.html` / `_topics.scss` and `.topic-*` /
`.sidebar-topic*` identifiers; `topics:` + `post.topics` + nil-safe
`where_exp`; localized slug map unchanged with `redirect_from` on new pages;
history notes frozen; all 36 baseline captures regenerated; implementation
PR expected `risk-high`.
