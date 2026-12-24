# Functional requirements (FR)

Status: active. Each item names the guard test that enforces it; behaviour
detail lives in `docs/architecture/content-pipeline.md`. Owner-fixed scope
and bilingual naming for #444 live in `docs/product/topic-taxonomy-rename.md`;
this file owns the FR wording and the traceability inputs (`Guards:`) that
`qa-lead` maps into `docs/testing/traceability.md`. Planned guard names
marked **[new]** are missing guards the implementation must add; renamed
guards carry their current name in parentheses and the final paths follow
the ADR.

- FR-1 Bilingual posts: EN in `_posts/`, VI in `_vi_posts` (`/vi/...`),
  cross-linked by `lang`/`ref`. Guards: `test_i18n.py`,
  `test_lang_switcher.py`, `test_post_chrome_i18n.py`.
- FR-2 Topic taxonomy (#444, renamed from tag taxonomy): the four pillars
  keep their canonical keys (`backend-production`, `ai-agent`,
  `linux-tooling`, `doi-song`), display labels, order, and one-line
  descriptions; labels, localized URL slugs, descriptions, and curation
  (`pillar`/`order`) live in the topic labels data file (renamed
  `_data/tag_labels.yml`; final name per ADR). Post front matter keeps the
  canonical key, and templates resolve labels/slugs per page language.
  Guards: `test_topic_localization.py` (renamed from
  `test_tag_localization.py`), `test_topic_index_descriptions.py` (renamed
  from `test_tag_index_descriptions.py`), `test_pillar_topics.py` (renamed
  from `test_pillar_tags.py`).
- FR-3 Home and topic lists render shared post cards with sidebar
  highlights (fallback: 5 newest), topic chips linking to the current
  language's topic page, and the curated pillar sidebar rows (`pillar: true`,
  order, cap 6, `All topics`/`Tất cả chủ đề` link to the topic index).
  Guards: `test_sidebar_layout.py`, `test_home_topic_chips.py` (renamed from
  `test_home_tag_chips.py`), `test_list_thumbnails.py`,
  `test_pillar_topics.py`.
- FR-4 Comments on posts via Giscus in production builds only.
  Guards: `test_giscus_comments.py`, `test_comments.py`,
  `test_comments_markup.py`.
- FR-5 Feeds and discovery: Atom feed (EN `/feed.xml`, VI `/vi/feed.xml`),
  sitemap with hreflang alternates, `llms.txt`. After #444 feeds list post
  URLs only (no topic-page URLs) and their `<category>` terms resolve from
  `post.topics` canonical keys; `sitemap.xml` lists the new topic indexes
  (`/topics/`, `/vi/topics/`) and the four EN + four VI pillar pages with
  language alternates; `llms.txt` keeps its page+post scope and lists the
  new topic indexes only (layout `page` scope, not pillar pages); only old
  `/tags/...` redirect stubs are excluded from feeds, sitemap, and llms.
  Guards: `test_robots_sitemap_llms.py`, `test_seo_bilingual.py`,
  `test_topic_localization.py`, `test_topic_redirects.py` **[new]**.
- FR-6 Reader tools: theme toggle, lazy images, lightbox, copy-code,
  reading progress, share intents. Guards: `test_lightbox.py`,
  `test_copy_code.py`, `test_lazy_load_images.py`.
- FR-7 Pagination (5 per page), manual VI pagination pages, and
  topic/about/resume pages render; after the topic migration every
  published VI post still appears on exactly one hand-paginated VI page.
  Guards: `test_pagination.py`, `test_resume_h1.py`,
  `test_about_privacy.py`.
- FR-8 No search page (removed #349): no `search.html`, no `search.js`.
  Guard: `test_site_utils.py` (post-#342 JS-adjacent coverage) and the
  absence pinned in `docs/architecture/javascript.md`.
- FR-9 Excluded internals never ship (`AGENTS.md`, `.opencode/`, `tests/`,
  `script/`, `docs/`). Guard: `test_excluded_paths.py`.
- FR-10 Language preference (#423): an explicit switcher choice sticks
  via a first-party `lang` cookie (`en`/`vi`, `path=/`, one year,
  `SameSite=Lax`); first-visit VN readers still land on `/vi/`, the
  choice survives reload and navigation in both directions, and page
  bytes stay static per URL so caches are unaffected. Guards:
  `test_lang_switch_fragment.py`, `test_about_privacy.py`.
- FR-11 Topic front-matter model and migration (#444, new): every post in
  `_posts/` and `_vi_posts/` declares `topics:` as a YAML list of 1–4
  canonical pillar keys, no post front matter uses `tags:`, and existing
  posts migrate with their topic values unchanged — including the wedding
  article pair and the unpublished EN sample post. Field constraints live
  in `requirements/data-dictionary.md`; migration scope in the product
  spec. Guards: `test_topic_front_matter.py` **[new]** (key present, legacy
  `tags:` absent, 1–4 keys, pillar membership, wedding pair + unpublished
  sample migrated); `test_i18n.py` (post lang/ref/topics guard updated);
  `test_post_layout_markup.py` and `test_post_counts.py` (front-matter
  readers updated); `test_multi_topic_posts.py` (renamed from
  `test_multi_tag_posts.py`).
- FR-12 Topic pages, URLs, and redirects (#444, new): topic index pages
  render at `/topics/` (EN) and `/vi/topics/` (VI); pillar pages render at
  `/topics/<slug>/` and `/vi/topics/<slug>/` using the localized slug
  mapping (`doi-song` -> `/topics/life/` EN, `/vi/topics/doi-song/` VI);
  old `/tags/`, `/tags/<slug>/`, `/vi/tags/`, and `/vi/tags/<slug>/` URLs
  (including `/tags/doi-song/`) permanently redirect to the matching new
  topic URL with no 404 or redirect loop; nav/404 links target the new
  `/topics/` indexes; canonical/hreflang alternates point at the new URLs
  only. Guards: `test_topic_redirects.py` **[new]** (all old URL families
  redirect permanently to the language-correct target, no loops,
  sitemap/llms/feed exclusion); `test_topic_localization.py` (slug mapping,
  hreflang, old lifestyle URL); `test_404.py`, `test_nav_a11y.py`,
  `test_i18n.py`, `test_internal_link_crawl.py`.
- FR-13 Bilingual reader-facing wording (#444, new): the taxonomy reads
  `topic` / `topics` / `Topics` in English and `chủ đề` / `Chủ đề` in
  Vietnamese across nav, 404, home-list chips, post sidebar heading, topic
  index headings/copy, topic page titles/headings/intros/back link/aria
  labels, page titles, and meta descriptions; no stale tag wording remains
  on rendered taxonomy surfaces; taxonomy links stay in the page language.
  Guards: `test_post_chrome_i18n.py`, `test_i18n.py`,
  `test_post_counts.py`, `test_post_layout_markup.py`, `test_post_toc.py`,
  `test_404.py`, `test_nav_a11y.py`, `test_axe_a11y.py`,
  `test_topic_surfaces.py` **[new]** (static scan of scoped taxonomy
  surfaces).
- FR-14 Supporting surfaces and guards renamed (#444, new): the topic
  labels data file and its readers, topic layout/includes/CSS identifiers,
  config/nav entries, README/author templates, `.opencode` agents/skills/
  front-matter reference, current-state docs, guards/tests, and visual
  baselines carry the topic terminology and identifiers chosen in the ADR;
  historical immutable ADRs and release records stay as history; no guard
  is deleted or silently relaxed and the full CI suite (not content-only)
  passes. Guards: `test_topic_surfaces.py` **[new]** (no stale tag
  identifier/wording in scoped current files, historical records exempted);
  `test_visual_regression.py` (renamed/regenerated topic index and page
  baselines); `test_css_parity.py`, `test_asset_budget.py`,
  `test_stylesheet_cache_version.py`, `test_theme_toggle.py`, and the
  build/full CI suite.
- FR-15 No granular tags (#444, deferred): the four pillars remain the
  only taxonomy; no free-form tag input/UI, tag cloud, second taxonomy, or
  extra post front-matter taxonomy key is added. Guards:
  `test_pillar_topics.py`, `test_multi_topic_posts.py`,
  `test_topic_front_matter.py` **[new]** (every post key is a pillar and no
  other taxonomy field exists).
