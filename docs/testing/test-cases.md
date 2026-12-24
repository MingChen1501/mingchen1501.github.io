# Test cases

Status: active (pointer). This file owns no case list; cases are the
`test_*.py` files themselves plus their docstrings.

- Index intent: `tests/e2e/README.md` documents per-feature coverage.
- Ownership convention (#302): each guard docstring records what it owns;
  overlap clusters (comments, footer, i18n, images) are mapped in
  `docs/architecture/testing.md`.
- FR/NFR to guard map: `testing/traceability.md`.
- Largest guards: `test_sidebar_layout.py`, `test_giscus_comments.py`,
  `test_i18n.py`; JS-adjacent coverage consolidated in
  `test_site_utils.py` after #349 removed search.

## Topic rename planned cases (#444, T3)

Scope/naming: `docs/product/topic-taxonomy-rename.md`; contract, redirect
map, and copy oracle: ADR-006 §1-§6
(`docs/architecture/decisions/adr-006-topic-taxonomy-rename.md`);
traceability: `testing/traceability.md`. Planned guards marked **[new]**
are required in the implementation PR. Cases below name the future guard
files/functions; the redirect map and exact copy live in the ADR, not
here.

### New guards

- `tests/e2e/test_topic_front_matter.py` **[new]** (static, no Ruby):
  - `test_every_post_in_both_collections_uses_topics_without_tags` —
    every source in `_posts/` (12, including the unpublished sample
    `2016-05-19-codeblocks-ahoy.md`) and `_vi_posts/` (11, including the
    wedding pair `dam-cuoi-tran-trung-tu-hom-ap-rap-den-phong-karaoke.md`)
    has a `topics:` front-matter key and no `tags:` key; prose mentions
    in post bodies are ignored.
  - `test_topics_are_1_to_4_unique_pillar_keys` — `topics:` is a YAML
    sequence of 1-4 unique strings, and every entry is a canonical
    pillar key (`entry.pillar is True` in `_data/topic_labels.yml`); a
    label key with `pillar: false` is rejected (FR-15 / ADR-006 §6
    precision note: pin pillar membership, not every label key).
  - `test_migration_preserves_existing_topic_values` — all 23 posts keep
    their pre-rename key values unchanged (e.g. `doi-song`, never the
    localized slug `life`); wedding pair + unpublished sample included.
  - `test_topics_validator_rejects_invalid_forms` — synthetic scalar,
    empty list, duplicate, unknown key, non-pillar key, >4 keys, and
    legacy `tags:` (alone or alongside `topics:`) each fail validation.
  - `test_no_secondary_taxonomy_front_matter_key` — no post declares
    another taxonomy key (`tag:`, `tags:`, `category:`, `categories:`)
    (FR-15; no second taxonomy).
- `tests/e2e/test_topic_redirects.py` **[new]** (source contract,
  static; built assertions use `built_site`):
  - `test_topic_pages_declare_layout_topic_key_ref_and_redirect_from` —
    `topics.md`, `vi/topics.md`, each `topics/*.md` and `vi/topics/*.md`
    declare `layout: topic`, `topic: <key>`, `ref: topic-<key>`, the
    localized permalink, and the exact `redirect_from` list from ADR-006
    §3.
  - `test_old_topic_urls_are_redirect_stubs_to_exact_new_urls` — every
    old URL in ADR-006 §3 has a built redirect stub (`meta http-equiv`
    refresh 0 + canonical target; the site's HTML permanent-redirect
    convention, no HTTP 301 on Pages) pointing to the exact new URL,
    language-correct (`/tags/doi-song/` -> `/topics/life/`, never
    `/vi/...`; `/vi/tags/doi-song/` -> `/vi/topics/doi-song/`).
  - `test_redirect_stubs_are_single_hop_and_new_pages_are_real` — no
    redirect chain or loop; every new topic page renders real content
    (not `layout: redirect`), carries no redirect meta; stubs have no
    `ref`.
  - `test_old_redirect_urls_never_enter_sitemap_llms_or_feeds` — no old
    `/tags/` or `/vi/tags/` URL in `sitemap.xml`, `llms.txt`,
    `/feed.xml`, or `/vi/feed.xml`.
  - `test_new_topic_indexes_and_pillar_pages_are_in_sitemap_with_alternates` —
    `/topics/`, `/vi/topics/`, and all four EN + four VI pillar pages
    appear in `sitemap.xml` once, with matching `topic-<key>` alternates;
    `llms.txt` lists the two indexes (layout-page scope) but not pillar
    pages or stubs.
- `tests/e2e/test_topic_surfaces.py` **[new]** (static scan + built
  pages):
  - `test_scoped_active_sources_have_no_stale_tag_taxonomy_tokens` —
    scans scoped active sources (ADR-006 §2: data, layouts, includes,
    config, header/404, sitemap/llms/feeds, Lighthouse configs,
    README/author templates, root `AGENTS.md` skill pointer table,
    `.opencode`, `.github` templates/workflows, script comments, current
    docs/tests; root `AGENTS.md` is an active source surface even though it
    is excluded from the built site per FR-9) for the stale
    identifiers/copy in ADR-006 §6 (`tag_labels`, `layout: tag`, `tag:`,
    `tags:`, `tag-label`, `post-tags`, `.tag-`, `/tags/`, `Tag:`, `>Tags<`,
    `tagged with`, `bài viết với tag`, `rel="tag"`), with explicit
    exemptions per ADR-006 §5 (immutable ADR-001..005, release notes,
    point-in-time working notes, product/requirements specs, and ADR-006
    itself).
  - `test_rendered_taxonomy_surfaces_use_topic_and_chu_de` — built nav,
    home chips, post sidebar heading, `/topics/` and `/vi/topics/`
    indexes, four EN+VI pillar pages, 404, page titles/meta descriptions
    and aria labels carry English `Topics`/`topic` and Vietnamese
    `Chủ đề`/`chủ đề`; no stale taxonomy wording remains on rendered
    surfaces; taxonomy links stay in the page language.
  - `test_topic_pages_have_no_legacy_rel_tag_or_old_selectors` — built
    topic markup uses `.topic-*` / `.sidebar-topic*` (and
    `.layout-topic`), no `rel="tag"` and no `.tag-*` /
    `.sidebar-tag*`.
  - `test_no_granular_tag_input_cloud_or_second_taxonomy` — templates
    read `post.topics`/`page.topics` only (no `site.tags`, `page.tags`,
    `post.tags`, `site.categories`) and ship no tag input/cloud or free
    form taxonomy UI (FR-15).

### Renamed guards (same behaviour, topic names/paths)

- `tests/e2e/test_topic_localization.py` (renamed from
  `test_tag_localization.py`, 14 functions):
  `test_topic_labels_is_the_single_source_of_truth`,
  `test_english_life_page_replaces_doi_song_with_a_redirect`,
  `test_vietnamese_doi_song_page_keeps_slug_with_localized_title`,
  `test_post_taxonomy_keeps_the_canonical_doi_song_key`,
  `test_topic_label_partial_is_the_single_source_of_truth`,
  `test_topic_index_pages_keep_their_direct_label_read`,
  `test_topic_label_partial_renders_labels_and_falls_back_to_the_key`,
  `test_english_life_page_renders_and_old_url_redirects`,
  `test_vietnamese_doi_song_page_renders_localized_label`,
  `test_post_chips_link_the_topic_page_of_the_current_language`,
  `test_topic_hreflang_pairs_english_life_with_vietnamese_doi_song`,
  `test_sitemap_lists_life_and_not_the_old_url`,
  `test_technical_topics_are_unchanged_in_both_languages`,
  `test_feeds_never_list_topic_page_urls`.
- `tests/e2e/test_topic_index_descriptions.py` (renamed from
  `test_tag_index_descriptions.py`, 6 functions):
  `test_every_pillar_has_a_one_line_description_per_language`,
  `test_descriptions_reuse_the_topic_page_copy_without_drift`,
  `test_topic_indexes_render_descriptions_from_topic_labels_yml`,
  `test_english_index_lists_the_published_descriptions`,
  `test_vietnamese_index_lists_the_published_descriptions`,
  `test_topic_index_chips_and_urls_are_unchanged`.
- `tests/e2e/test_pillar_topics.py` (renamed from `test_pillar_tags.py`,
  9 functions): `test_topic_labels_declares_pillar_and_order_per_topic`,
  `test_topic_label_partial_returns_curation_metadata`,
  `test_sidebar_renders_only_pillars_capped_at_six`,
  `test_topic_indexes_are_data_driven_with_more_topics_group`,
  `test_sidebar_lists_pillars_in_order_with_all_topics_link`,
  `test_topic_indexes_list_pillars_in_order_without_more_group`,
  `test_brand_new_topics_reach_the_more_topics_group`,
  `test_sidebar_cap_binds_at_six_pillars`,
  `test_capped_sidebar_has_no_overflow_at_phone_widths`.
- `tests/e2e/test_multi_topic_posts.py` (renamed from
  `test_multi_tag_posts.py`, 10 functions):
  `test_layout_unions_every_topic_in_the_pages_language`,
  `test_layout_latest_section_excludes_related_and_current`,
  `test_sidebar_topic_groups_key_off_membership`,
  `test_topic_pages_key_off_membership`,
  `test_chip_list_wraps_two_chips_plus_counts`,
  `test_en_multi_topic_post_unions_both_topics`,
  `test_vi_multi_topic_post_unions_both_topics`,
  `test_multi_topic_post_appears_on_both_topic_pages`,
  `test_multi_topic_post_renders_two_chips`,
  `test_two_chips_fit_at_320px`.
- `tests/e2e/test_home_topic_chips.py` (renamed from
  `test_home_tag_chips.py`):
  `test_home_list_shows_the_same_chips_as_the_post_page`,
  `test_home_chips_link_to_topic_pages_that_exist_in_the_build`,
  `test_home_chips_reuse_the_post_sidebar_chip_style`,
  `test_home_list_does_not_scroll_sideways_at_phone_widths`,
  `test_home_layout_renders_the_chips_from_the_shared_include`.

### Updated existing guards (behaviour preserved)

- Front matter/i18n: `test_i18n.py` (`test_every_published_post_declares_lang_ref_and_pillar_topics`,
  `test_sidebar_and_topic_pages_stay_in_their_language`,
  `test_topic_pages_list_only_their_own_language`; legacy `/tags/`
  assertions retained for redirect compatibility only),
  `test_post_layout_markup.py` (reads `topics`, topic pages
  `layout: topic`/`topic:`), `test_post_counts.py` (topic page intro
  count copy), `test_related_posts_fallback.py` (union over `topics`).
- Rendering/ordering: `test_reading_time.py` (cases move to
  `/topics/life/`, `/topics/backend-production/`, `/vi/topics/doi-song/`,
  `/vi/topics/backend-production/`; layout `_layouts/topic.html`; label
  `lang=topic_lang`; functions
  `test_post_header_renders_reading_time_from_page_content`,
  `test_list_layouts_render_reading_time_from_full_post_content`,
  `test_list_layouts_keep_the_page_language_for_the_label`,
  `test_post_page_shows_a_localized_reading_time_of_at_least_one_minute`,
  `test_list_and_post_page_agree_on_the_reading_time`),
  `test_same_day_post_order.py`
  (`test_built_topic_pages_list_newer_same_day_post_first` moves to
  `/topics/ai-agent/` and `/vi/topics/ai-agent/`;
  `test_no_duplicate_effective_timestamps_within_a_language`,
  `test_same_day_pairs_follow_true_publish_order`,
  `test_built_home_lists_newer_same_day_post_first`,
  `test_built_feeds_emit_newer_same_day_entry_first`,
  `test_built_sitemap_emits_newer_same_day_post_first` keep their
  ordering assertions).
- Naming/copy: `test_post_chrome_i18n.py`
  (`test_post_sidebar_topics_heading_matches_the_page_language`: EN
  `Topics`, VI `Chủ đề`), `test_404.py`
  (`test_404_source_links_home_and_topics_in_both_languages`), `test_nav_a11y.py`,
  `test_axe_a11y.py`, `test_post_toc.py`,
  `test_reading_progress.py`, `test_share_buttons.py`.
- Discovery/feed/sitemap: `test_robots_sitemap_llms.py`,
  `test_seo_bilingual.py` (root `/feed.xml` source reads `topics`;
  `vi/feed.xml` reads `post.topics`; nil-safe; `<category term>` uses
  canonical keys; both feeds list post URLs only; sitemap/llms
  `/topics/`). See traceability FR-5 note for the expected scope.
- Links/CSS/assets: `test_internal_link_crawl.py` (new paths; old
  redirects resolve; no 404), `test_css_parity.py` (`topics` partial,
  cascade order preserved, new hash only after intentional diff),
  `test_asset_budget.py`, `test_stylesheet_cache_version.py`,
  `test_theme_toggle.py`, `test_motion_polish.py` (`_topics.scss`),
  `test_small_text_legibility.py`, `test_tap_targets.py`,
  `test_layout_overflow.py`, `test_list_thumbnails.py`,
  `test_sidebar_layout.py`, `test_footer_i18n.py`,
  `test_post_only_js.py`, `test_syntax_highlight_css.py`.
- Visual: `test_visual_regression.py` renamed/regenerated 36 baselines;
  paths and stems per `testing/test-data.md`.
