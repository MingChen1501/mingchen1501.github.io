# Schema specification

Status: active. Owns the `_data/*.yml` schemas; front-matter fields are
owned by `requirements/data-dictionary.md`, structural role by
`docs/architecture/data-model.md`. This file adds only the shapes.

- `highlights.yml`: `{ en: [slug...], vi: [slug...] }`, ≤5 ordered slugs
  per language; unknown/unpublished slugs skipped silently, empty/missing
  list falls back to the 5 newest posts of that language.
- `topic_labels.yml` (renamed from `tag_labels.yml`, #444; contract
  `architecture/decisions/adr-006-topic-taxonomy-rename.md`): canonical key →
  `{ en, vi, slug_en, slug_vi, description_en, description_vi, pillar, order }`
  (`pillar: true` entries are the curated sidebar set, ordered by `order`,
  capped at 6); per-topic `topics/*.md` and `vi/topics/*.md` bodies must be
  kept in sync by hand (header comment in the file). Post front matter owns
  `topics:` (`requirements/data-dictionary.md`); topic page front matter
  (`layout: topic`, `topic: <key>`, `ref: topic-<key>`) lives in
  `docs/architecture/data-model.md` (with ADR-006 §2).
- `image_hosts.yml` (#439): `{ scheme: https, public_base_url,
  object_key_prefix, thumbnail_suffix, allowed_hosts, allowed_path_prefixes }`
  for the Cloudflare R2 article-image host; single source for
  `script/check-external-images`, `script/check-r2-images`/`script/r2-images`,
  and the thumbnail includes.

Readers and guard chains per file: `docs/architecture/data-model.md`.
