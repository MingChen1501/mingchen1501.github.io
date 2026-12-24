# Test data

Status: active. Owns the test-data inventory; fixtures live in
`tests/e2e/fixtures/`.

- `tests/e2e/fixtures/`: canned inputs for guards that need them.
- Vendored `tests/e2e/axe-core/`: pinned accessibility engine, not
  fetched at test time.
- No production data is used in tests; no PII, no fixture contains
  reader information. External-image guards use the allowlisted R2 host
  (`_data/image_hosts.yml`, #439).
- Visual baselines: regenerated only for intentional visual changes via
  `script/update-visual-baselines`, diff reviewed before commit.

## Topic rename test data (#444, T3)

- **Taxonomy data:** `_data/topic_labels.yml` (renamed from
  `tag_labels.yml`) is the single source of labels, localized slugs,
  descriptions, and `pillar`/`order` curation. Pillar set under test:
  `backend-production`, `ai-agent`, `linux-tooling`, `doi-song`
  (`pillar: true`, order 1-4, sidebar cap 6). Schema:
  `technical/schema-spec.md`; structural detail:
  `architecture/data-model.md`.
- **Migration corpus:** real repo sources, no fixture copies — 12
  `_posts/` files (including `2026-12-23-tran-trung-wedding.md` and the
  unpublished `2016-05-19-codeblocks-ahoy.md`) plus 11 `_vi_posts/` files
  (including
  `dam-cuoi-tran-trung-tu-hom-ap-rap-den-phong-karaoke.md`) = 23 files.
  Key-only change `tags:` -> `topics:`; values unchanged (e.g.
  `doi-song`, never `life`). Guards parse source front matter directly
  (no Ruby needed).
- **Negative front-matter samples (synthetic, in-memory or `tmp_path`):**
  scalar `topics:`, empty list, duplicate key, >4 keys, unknown key,
  non-pillar label key (`pillar: false`), legacy `tags:` present, extra
  taxonomy key (`tag`/`category`/`categories`). Each must fail
  `test_topic_front_matter.py`; no production data is mutated.
- **Redirect map:** ADR-006 §3 is the single source (11 old URLs -> new
  URLs, including `/tags/doi-song/` -> `/topics/life/` and
  `/vi/tags/doi-song/` -> `/vi/topics/doi-song/`). Guards assert built
  stubs, target resolution, and sitemap/llms/feed exclusion; no static
  redirect fixture files are checked in.
- **Copy oracle:** ADR-006 §4 pins EN/VI naming and copy (`Topics`,
  `Chủ đề`, intro/back-link/aria strings, 404/index links); guards assert
  built output against it. Not duplicated in `docs/testing/`.
- **Visual baselines:** `tests/e2e/visual/baseline/` 12 stems x 3
  viewports = 36 files. Rename stems `tags-index-*` -> `topics-index-*`
  and `tag-page-*` -> `topic-page-*`; regenerate only in the
  implementation PR via `script/update-visual-baselines`, reviewing that
  diffs stay within ADR-006 §6's expected list (nav `Topics`, EN post
  sidebar heading, topic index body/title, topic-page intro). No
  production/PII data; existing external-image fixtures unchanged.
