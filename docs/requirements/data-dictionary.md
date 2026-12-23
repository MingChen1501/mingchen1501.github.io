# Data dictionary

Status: active. Owns the front-matter field reference; structural detail
lives in `docs/architecture/data-model.md` and `technical/schema-spec.md`.
For #444 scope and naming see `docs/product/topic-taxonomy-rename.md`;
topic domain policy lives in `requirements/business-rules.md`.

| Field | Type | Required | Used by |
|---|---|---|---|
| `title` | string | yes | every page; `<title>`, cards, feeds |
| `date` | date | posts only | ordering, pagination, permalinks |
| `topics` | list of canonical topic keys | yes, on posts (1–4 keys) | topic pages, chips, indexes, sidebar, Related posts, feeds |
| `lang` | `en` \| `vi` | yes | language switch, feeds, sitemap alternates |
| `ref` | string slug | translated pages | EN↔VI cross-link (`lang-switch.js`) |
| `image` | asset path | optional | cards, thumbnails, og image |
| `description` | string | optional | excerpts, meta/og description |
| `series*` | string/intent marker | optional | series pairing (e.g. orchestration sequel pair, #330) |

## `topics` field (#444, renamed from `tags`)

- **Field name:** `topics` — a YAML list/sequence of strings; replaces
  `tags` on posts. No post front matter may use `tags` after migration.
- **Required:** yes, on every post in `_posts/` and `_vi_posts/`.
- **Allowed values:** canonical language-neutral keys declared in the
  topic labels data file (renamed `_data/topic_labels.yml`; final name per
  ADR). Currently the four pillars: `backend-production`, `ai-agent`,
  `linux-tooling`, `doi-song`. Use the canonical key in both languages,
  never a localized URL slug (`life` -> `doi-song`). Free-form or granular
  tags are not allowed; the four pillars remain the only taxonomy.
- **Cardinality:** 1–4 keys per post, no duplicates; multi-topic posts are
  allowed (a post appears under every matching topic; the max-4 rule is
  unchanged by #444).
- **Constraints:** every key must match an entry in the topic labels data
  file (unknown keys degrade in rendering but are not valid authored
  content); front-matter order does not create a primary topic; migration
  keeps each post's existing values unchanged (migration scope in the
  product spec).
- **Topic-page front matter:** topic pages remain front-matter-only pages
  rendered by the renamed topic layout; exact layout/key/ref names and
  permalinks follow the ADR and are documented in `data-model.md` /
  `content-pipeline.md`.

Defaults: site `lang: en` in `_config.yml`; every Vietnamese page sets
`lang: vi` (#93). Violations surface as build output or guard failures,
never silently — except `highlights.yml` slug typos, which fall back
silently (known footgun, see `docs/architecture/data-model.md`).
