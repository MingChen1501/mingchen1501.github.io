# Non-functional requirements (NFR)

Status: active. Each item names the guard that enforces it; budgets are
declared once in `script/` and never redeclared here. #444 traceability
inputs are the `Guards:` lines (planned paths marked **[new]**); `qa-lead`
maps them into `docs/testing/traceability.md`. Owner-fixed scope and naming:
`docs/product/topic-taxonomy-rename.md`.

- NFR-1 Images: each file <= 500KB, `assets/img/` total <= 6MB.
  Guards: `script/check-images` (+ `image-budget.sh`), `test_check_images.py`.
- NFR-2 First-party JS/CSS bytes under the ceilings in
  `script/asset-budget.sh` (page 23,552 B, post 59,904 B, CSS main
  57,344 B, syntax companion 19,456 B). Guards: `test_asset_budget.py`,
  `test_syntax_highlight_css.py`; parity pinned by `test_css_parity.py`.
  `script/asset-budget.sh` is the single source of truth; the numbers
  here are informational only and must not be used to pin new ceilings.
- NFR-3 Lighthouse: desktop and mobile LHCI passes on every full-suite
  run (`.github/workflows/e2e.yml`, `lighthouserc.json`,
  `lighthouserc.mobile.json`); reports uploaded from `.lighthouseci/`;
  the audited URL lists include the renamed `/topics/` index after #444.
- NFR-4 Accessibility: axe-core clean on audited pages plus targeted
  a11y guards (nav, footer social/email, alt text); renamed topic pages
  keep localized aria labels and the audited page set uses `/topics/`
  (replacing `/tags/`). Guards: `test_axe_a11y.py`, `test_nav_a11y.py`,
  `test_footer_*_a11y.py`, `test_en_alt_text.py`,
  `test_vi_alt_text.py`, `test_404.py`.
- NFR-5 Privacy: zero third-party requests except the Giscus embed on
  production post pages; no analytics, no webfonts. Guards:
  `test_about_privacy.py` and the inventory in
  `docs/architecture/privacy-csp.md`.
- NFR-6 Robustness: no broken internal links, no bare-URL posts, no
  layout overflow; internal taxonomy links target only the new `/topics/`
  URLs and old `/tags/...` redirect stubs resolve permanently. Guards:
  `test_internal_link_crawl.py`, `test_topic_redirects.py` **[new]**,
  `test_post_bare_urls.py`, `test_layout_overflow.py`,
  `test_code_table_overflow.py`.
- NFR-7 Language-preference cookie (#423): a single first-party `lang`
  cookie (`en`/`vi`, no PII, no tracking); no layout or CLS impact;
  with JS disabled the switcher keeps current behaviour (counterpart
  top, no cookie). Guards: `test_lang_switch_fragment.py`,
  `test_about_privacy.py`.
- NFR-8 Rename compatibility and SEO hygiene (#444): old `/tags/`,
  `/tags/<slug>/`, `/vi/tags/`, and `/vi/tags/<slug>/` URLs return
  permanent redirects to the matching new topic URL (no 404, no loop, no
  cross-language target); redirect stubs are excluded from `sitemap.xml`,
  `llms.txt`, feeds, canonical, and hreflang; sitemap/llms list the new
  `/topics/` URLs with correct language alternates and no duplicates.
  Guards: `test_topic_redirects.py` **[new]**,
  `test_robots_sitemap_llms.py`, `test_seo_bilingual.py`,
  `test_topic_localization.py`.
