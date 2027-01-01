# Test strategy

Status: active (thin). Owns the strategy statement; structure and overlap
map live in `docs/architecture/testing.md`, per-feature coverage in
`tests/e2e/README.md`.

Two layers by design: static guards (markup, budgets, image rules — no
browser, run always) and browser tests (Playwright + LHCI + visual
compares — full-suite PRs, opt-in locally via `E2E_VISUAL=1`). One shared
Jekyll build feeds every layer (`E2E_PREBUILT_SITE`). Budgets are declared
once in `script/` and parsed by both shell and Python guards — never
redeclared. FR/NFR to guard map: `testing/traceability.md`. CI runs are
the report; no checked-in report file (see `testing/test-report.md`,
stub).

## Topic rename (#444, T3)

Owner scope/naming: `docs/product/topic-taxonomy-rename.md`; contract,
redirect map, and guard plan: ADR-006
(`docs/architecture/decisions/adr-006-topic-taxonomy-rename.md`); FR/NFR
wording: `docs/requirements/fr.md` (FR-2/3/5/7, FR-11..FR-15) and
`nfr.md` (NFR-3/4/6, NFR-8); guard map: `testing/traceability.md`.

- The two-layer strategy is unchanged; the rename adds no new layer:
  - **Static (no Ruby, no browser):** `test_topic_front_matter.py` (all
    23 post sources, `topics:` key/pillar membership/migration values);
    the source-contract half of `test_topic_redirects.py` (declared
    `redirect_from` map and `layout: topic`/`topic:`/`ref:` front
    matter); `test_topic_surfaces.py` (scoped stale-token/wording scan);
    plus renamed and updated localization, index-description, pillar,
    multi-topic, home-chip, i18n, nav/404, layout-markup, feed/sitemap,
    CSS-parity and budget guards.
  - **Build (shared `built_site`, no browser):** `test_topic_redirects.py`
    (built redirect stubs, exact targets, no chain/loop, sitemap/llms/feed
    exclusion of old URLs), the built-page half of
    `test_topic_surfaces.py` (EN/VI topic wording), updated
    sitemap/llms/feeds, internal-link crawl, post-count/reading guards,
    and renamed guards.
  - **Browser / full suite:** a11y (`test_axe_a11y.py`,
    `test_nav_a11y.py`, `test_tap_targets.py`), overflow
    (`test_layout_overflow.py`), list/sidebar geometry and thumbnails,
    `test_visual_regression.py`, and both Lighthouse profiles with the
    audited URL on `/topics/`.
- Ownership boundaries: `test_topic_redirects.py` owns legacy-URL
  compatibility and redirect-stub exclusion; `test_topic_localization.py`
  owns slug/label/hreflang language mapping; `test_robots_sitemap_llms.py`
  and `test_seo_bilingual.py` own sitemap/llms/feed structure and URL
  resolution; `test_topic_surfaces.py` owns stale-identifier/copy scans.
  Existing guards keep their assertions under the new names; no guard is
  deleted or relaxed (FR-14).
- Failure policy: invalid authored topic content (scalar, empty,
  duplicate, >4 keys, unknown or non-pillar key, legacy tag front-matter key) and any
  stale in-scope surface fail a guard. No new silent fallback is added.
  Human-verifiable acceptance checks and the full redirect map live in
  the ADR and product spec, linked rather than duplicated here.
