# Traceability matrix

Status: active. Maps each FR/NFR id to the guard file(s) that enforce it;
requirements wording: `requirements/fr.md` and `requirements/nfr.md`;
topic-rename contract and redirect map: ADR-006
(`architecture/decisions/adr-006-topic-taxonomy-rename.md`) and product
spec (`product/topic-taxonomy-rename.md`). Guards marked **[new]** do not
exist on `master` yet: the implementation PR must add them before merge.
Renamed guards carry their old file name in parentheses; planned cases
and function names are in `testing/test-cases.md`.

| ID | Guard file(s) | #444 expectation / notes |
|---|---|---|
| FR-1 | `test_i18n.py`, `test_lang_switcher.py`, `test_post_chrome_i18n.py` | Unchanged bilingual contract; `test_i18n.py` updates its front-matter field to `topics:` and topic-page paths/copy. |
| FR-2 | `test_topic_localization.py` (renamed from `test_tag_localization.py`), `test_topic_index_descriptions.py` (renamed from `test_tag_index_descriptions.py`), `test_pillar_topics.py` (renamed from `test_pillar_tags.py`) | Same guards under topic names: `_data/topic_labels.yml` schema/labels/slugs/descriptions/curation, canonical keys in both languages, localized labels/slugs per page language. |
| FR-3 | `test_sidebar_layout.py`, `test_home_topic_chips.py` (renamed from `test_home_tag_chips.py`), `test_list_thumbnails.py`, `test_pillar_topics.py`, `test_multi_topic_posts.py` | Shared post cards, home chips and curated pillar sidebar rows (`pillar: true`, order, cap 6, `All topics`/`Tất cả chủ đề` links) keep behaviour with `/topics/` links in the current language. |
| FR-4 | `test_giscus_comments.py`, `test_comments.py`, `test_comments_markup.py` | Unchanged. |
| FR-5 | `test_robots_sitemap_llms.py`, `test_seo_bilingual.py`, `test_topic_localization.py`, `test_topic_redirects.py` **[new]** | Expected QA interpretation after #444 (see wording note below): feeds list post URLs only, with `<category>` terms read from `post.topics` (canonical keys; root `/feed.xml` plus `vi/feed.xml`); `sitemap.xml` lists the new `/topics/` + `/vi/topics/` indexes and the four EN+VI pillar pages with alternates; `llms.txt` keeps its page+post scope (new topic indexes, not pillar pages); old `/tags/...` redirect stubs are excluded from sitemap, llms, and both feeds. |
| FR-6 | `test_lightbox.py`, `test_copy_code.py`, `test_lazy_load_images.py` | Unchanged. |
| FR-7 | `test_pagination.py`, `test_resume_h1.py`, `test_about_privacy.py` | Existing guards; migration must keep post counts/pagination and every published VI post on exactly one hand-paginated VI page (`test_post_counts.py` also reads front matter). |
| FR-8 | `test_site_utils.py` (+ `docs/architecture/javascript.md`) | Unchanged. |
| FR-9 | `test_excluded_paths.py` | Unchanged: `AGENTS.md`, `.opencode/`, `tests/`, `script/`, `docs/` still never ship. |
| FR-10 | `test_lang_switch_fragment.py`, `test_about_privacy.py` | Unchanged. |
| FR-11 | `test_topic_front_matter.py` **[new]**, `test_i18n.py`, `test_post_layout_markup.py`, `test_post_counts.py`, `test_multi_topic_posts.py` | Every `_posts/` + `_vi_posts/` file (23 total, wedding pair and unpublished sample included) has `topics:` (1-4 unique canonical **pillar** keys), no `tags:` key, values unchanged from migration; invalid forms rejected. |
| FR-12 | `test_topic_redirects.py` **[new]**, `test_topic_localization.py`, `test_404.py`, `test_nav_a11y.py`, `test_i18n.py`, `test_internal_link_crawl.py` | New `/topics/` + `/vi/topics/` indexes and localized pillar pages (EN `/topics/life/`, VI `/vi/topics/doi-song/`), old `/tags/...` (incl. `/tags/doi-song/`) redirect permanently to the exact language-correct target with no 404/loop; nav/404 links use `/topics/`; canonical/hreflang/alternates point at new URLs only. |
| FR-13 | `test_post_chrome_i18n.py`, `test_i18n.py`, `test_post_counts.py`, `test_post_layout_markup.py`, `test_post_toc.py`, `test_404.py`, `test_nav_a11y.py`, `test_axe_a11y.py`, `test_topic_surfaces.py` **[new]** | EN `topic`/`topics`/`Topics`, VI `chủ đề`/`Chủ đề` across nav, 404, home chips, post sidebar heading, topic indexes, pillar page titles/headings/intros/back links/aria labels, meta descriptions; no stale tag wording on rendered taxonomy surfaces; links stay in page language. |
| FR-14 | `test_topic_surfaces.py` **[new]**, `test_visual_regression.py`, `test_css_parity.py`, `test_asset_budget.py`, `test_stylesheet_cache_version.py`, `test_theme_toggle.py`, `test_excluded_paths.py`, full CI suite | Scoped active sources renamed with no stale taxonomy tokens (historical ADRs/release notes exempt per ADR-006 §5); 36 visual baselines renamed/regenerated in the implementation PR only; no guard deleted or silently relaxed; full-suite PR (not content-only). |
| FR-15 | `test_pillar_topics.py`, `test_multi_topic_posts.py`, `test_topic_front_matter.py` **[new]**, `test_topic_surfaces.py` **[new]** | Four pillars only: no free-form/granular tag input, cloud, or second taxonomy; no extra front-matter taxonomy key; front-matter guard pins **pillar membership** (`pillar: true`), not every label key in the file (see precision note below). |
| NFR-1 | `script/check-images`, `test_check_images.py` | Unchanged budgets; `script/check-images` re-run in the implementation verification. |
| NFR-2 | `test_asset_budget.py`, `test_syntax_highlight_css.py`, `test_css_parity.py` | Ceilings unchanged; `_topics.scss` rename keeps cascade slot/order and the parity hash changes only after the intentional diff. |
| NFR-3 | LHCI desktop + mobile (`e2e.yml`, `lighthouserc.json`, `lighthouserc.mobile.json`) | Audited URL updated from `/tags/` to `/topics/`; both LHCI passes required on the full-suite implementation PR. |
| NFR-4 | `test_axe_a11y.py`, `test_nav_a11y.py`, `test_footer_*_a11y.py`, `test_en_alt_text.py`, `test_vi_alt_text.py`, `test_404.py`, `test_topic_surfaces.py` **[new]** | Audited page set uses `/topics/`; renamed topic pages keep localized aria labels and axe-clean markup. |
| NFR-5 | `test_about_privacy.py` (+ `docs/architecture/privacy-csp.md`) | Unchanged. |
| NFR-6 | `test_internal_link_crawl.py`, `test_topic_redirects.py` **[new]**, `test_post_bare_urls.py`, `test_layout_overflow.py`, `test_code_table_overflow.py` | Internal taxonomy links target only new `/topics/` URLs; old `/tags/...` redirect stubs resolve permanently with no broken link and no overflow. |
| NFR-7 | `test_lang_switch_fragment.py`, `test_about_privacy.py` | Unchanged. |
| NFR-8 | `test_topic_redirects.py` **[new]**, `test_robots_sitemap_llms.py`, `test_seo_bilingual.py`, `test_topic_localization.py` | All old `/tags/`, `/tags/<slug>/`, `/vi/tags/`, `/vi/tags/<slug>/` URLs redirect permanently to the matching language-correct new topic URL (no 404/loop/cross-language target); redirect stubs excluded from sitemap, llms, feeds, canonical, hreflang; sitemap/llms list new topic URLs with correct alternates and no duplicates. |

## Coverage audit (#444)

- **Completeness:** every FR-1..FR-15 and NFR-1..NFR-8 has at least one
  mapped guard; the planned matrix has no unguarded requirement.
- **Current gaps on `master`:** the three new guard files
  (`test_topic_front_matter.py`, `test_topic_redirects.py`,
  `test_topic_surfaces.py`) do not exist yet, so the new behaviour for
  FR-5, FR-11..FR-15, NFR-6, and NFR-8 has no shipped guard until the
  implementation PR. **Expected fix:** add the three files and
  rename/update the existing guards named in ADR-006 §6 in the same
  atomic implementation PR; no guard deletion or relaxed assertion.
- **FR-15 / ADR-006 §1+§6 guard precision:** FR-11/FR-15 and the product
  spec require every post `topics:` entry to be a canonical pillar key.
  `test_topic_front_matter.py` therefore validates against
  `{key for key, entry in topic_labels.yml.items() if entry.pillar is True}`,
  not every key present in the labels file; a synthetic `pillar: false`
  label key must be rejected. ADR-006 §1/§6 wording ("keys from
  `topic_labels.yml`") should be tightened by the architect to say
  pillar key.
- **FR-5 wording vs FR-12/NFR-8/ADR-006 §3:** `fr.md` FR-5 currently
  reads as if "topic-page URLs never enter feeds, sitemap, or llms".
  QA's binding traceability expectation is the FR-5 row above: feed
  entries are post URLs only (no topic-page URLs); `sitemap.xml` **does**
  list the new topic indexes and pillar pages (FR-12/NFR-8/ADR-006 §3);
  `llms.txt` lists only the new topic indexes, not pillar pages; only the
  old `/tags/...` redirect stubs are excluded everywhere. Business-analyst
  wording clarification remains for the spec-reviewer gate.

## Open cross-role items (not qa-lead-owned; spec-reviewer gate)

- **Architect — `schema-spec.md` cross-reference:**
  `docs/technical/schema-spec.md:17-18` points topic-page front matter
  keys to `architecture/content-pipeline.md`, but the explicit
  `layout: topic`, `topic: <key>`, `ref: topic-<key>` contract lives in
  `docs/architecture/data-model.md:52-53` and ADR-006 §2. Architect
  should point the cross-reference at `data-model.md` (or add the keys
  to `content-pipeline.md`) so the contract has one home.
- **Architect — `AGENTS.md` surface item:** ADR-006 §2 lists README and
  `.opencode` but omits root `AGENTS.md` (its skill pointer table names
  `tags`). Either add `AGENTS.md` to the rename scope and to the
  `test_topic_surfaces.py` scan, or record why it is out of scope for the
  implementation PR.
