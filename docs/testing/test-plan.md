# Test plan

Status: active (thin). Owns the per-change test selection; scope matrix
detail lives in the `jekyll-verify` skill and `tests/e2e/README.md`.

- Content-only change (`_posts/`, `_vi_posts/`, `assets/img/`,
  `_data/highlights.yml`): build + static guards; browser matrix,
  baselines, and Lighthouse are skipped (#229). Never regenerate visual
  baselines for content-only PRs.
- Layout/include/SCSS/JS/config change: full suite (static + browser +
  both LHCI passes + visual compares in CI).
- New behaviour: add or extend a guard in the same PR; record ownership
  in the guard docstring (#302 convention).
- Classifier contract: `script/classify-content-only`, pinned by
  `test_content_only_classification.py`.

## Topic rename selection (#444, T3)

Selection: **full-suite PR**. The implementation changes config, layouts,
includes, SCSS selectors, feeds, sitemap/llms, README/AGENTS/skills,
guards, and visual baselines, so the content-only classifier (#229) path
does not apply (its logic is unchanged). The docs-only spec PR carrying
this delta changes only `docs/` and runs no build or baseline update.

Required in the implementation PR:

1. `bundle exec jekyll build --trace`; `python -m pytest tests/e2e -v`
   (full mode; `E2E_VISUAL=1` locally for visual compares).
2. New guards: `test_topic_front_matter.py` **[new]** (static),
   `test_topic_redirects.py` **[new]** (source contract + built site),
   `test_topic_surfaces.py` **[new]** (static scan + built pages).
3. Renamed guards: `test_topic_localization.py`,
   `test_topic_index_descriptions.py`, `test_pillar_topics.py`,
   `test_multi_topic_posts.py`, `test_home_topic_chips.py` (same
   behaviour, new vocabulary/paths/selectors).
4. Updated guards from ADR-006 §6: taxonomy front-matter readers, i18n
   copy/paths, 404/nav/internal crawl, sitemap/llms/feeds, CSS
   parity/budget/cache/theme, layout/tap/sidebar/a11y/visual guards,
   `test_reading_time.py` (`/topics/...` paths and `topic_lang`), and
   `test_same_day_post_order.py` (`/topics/ai-agent/` and
   `/vi/topics/ai-agent/` paths). Cases and planned function names:
   `testing/test-cases.md`.
5. Browser/a11y/full suite: axe + nav + tap-target + overflow + sidebar
   geometry + thumbnails; both LHCI passes with `lighthouserc*.json`
   audited URL `/topics/`.
6. Visual baselines: regenerate only in the implementation PR via
   `script/update-visual-baselines` — 12 stems x 3 viewports = 36 files.
   Rename stems `tags-index-*` -> `topics-index-*` and `tag-page-*` ->
   `topic-page-*`; `test_visual_regression.py` paths move to `/topics/`,
   `/vi/topics/`, `/topics/life/`, `/vi/topics/doi-song/`. Expected visual
   diffs are limited to nav `Topics`, EN post sidebar heading, topic index
   body/title, and topic-page intro; any other diff is a regression to
   review. Never regenerate for content-only PRs.
7. Pre-merge human checks (product acceptance criteria): browse
   `/topics/`, `/vi/topics/`, all four pillars EN+VI; exercise every old
   `/tags/...` URL -> new URL mapping (no 404, no loop, correct language
   target); inspect `sitemap.xml`, `llms.txt`, `/feed.xml`, `/vi/feed.xml`;
   run `script/check-images` unchanged.

| Touch area | Guards to run / update |
|---|---|
| `_posts/`, `_vi_posts/` `topics:` migration | `test_topic_front_matter.py` **[new]**, `test_i18n.py`, `test_post_layout_markup.py`, `test_post_counts.py`, `test_multi_topic_posts.py`, `test_related_posts_fallback.py` |
| `_data/topic_labels.yml`, `topics/*.md`, `vi/topics/*.md`, `topics.md`, `vi/topics.md` | `test_topic_localization.py`, `test_topic_index_descriptions.py`, `test_pillar_topics.py`, `test_home_topic_chips.py`, `test_topic_redirects.py` **[new]**, `test_reading_time.py`, `test_same_day_post_order.py` |
| layouts / includes / SCSS / selectors | full browser + visual + LHCI suite; `test_css_parity.py`, `test_asset_budget.py`, `test_syntax_highlight_css.py`, `test_stylesheet_cache_version.py`, `test_theme_toggle.py`, `test_motion_polish.py`, `test_small_text_legibility.py`, `test_layout_overflow.py`, `test_tap_targets.py` |
| `_config.yml`, nav/header, `404.html`, feeds, `sitemap.xml`, `llms.txt`, Lighthouse configs | `test_topic_redirects.py` **[new]**, `test_robots_sitemap_llms.py`, `test_seo_bilingual.py`, `test_404.py`, `test_nav_a11y.py`, `test_internal_link_crawl.py`, `test_topic_surfaces.py` **[new]**, both LHCI profiles |
| README / `AGENTS.md` / `.opencode` / `.github` / scripts / current docs | `test_topic_surfaces.py` **[new]** (root `AGENTS.md` skill pointer table included in the source scan though excluded from the built site; historical/spec exemptions per ADR-006 §5), `test_excluded_paths.py` (internals still excluded) |
