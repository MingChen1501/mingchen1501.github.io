# Topic taxonomy rename (#444)

Status: active. Product spec for renaming the 4-pillar taxonomy from
"tag" to "topic". Owner decision (2026-12-23, issue #444): rename
**everything** from tag to topic; granular tags stay deferred. General
delivery rules live in `product/acceptance-criteria.md`; this file owns the
change's scope, owner naming, and change-specific acceptance criteria.

## Tier

T3 architectural (recorded on #444): a data-model change (front-matter key,
taxonomy source of truth, page URLs/redirects) plus template, doc, and
guard renames. Required before implementation: this product scope +
acceptance criteria, requirements delta (business-analyst), ADR +
HLD/architecture updates (architect), test traceability (qa-lead); the
owner accepts the ADR (`proposed -> accepted`) before the implementation
PR merges. Gate mechanics live in the `spec-gate` skill.

## Owner decisions (fixed)

- Rename the current 4-pillar taxonomy from tag(s) to topic(s) everywhere:
  term, concept, front matter, URLs, and supporting assets.
- Reader-facing naming: English `topic` / `topics` / `Topics`; Vietnamese
  `chủ đề` / `Chủ đề`. Existing pillar display names, keys, order, and
  descriptions keep their current meaning; only the taxonomy word changes.
- Front matter key: posts use `topics:`. All existing posts migrate from
  `tags:` to `topics:`, in both languages, including the just-merged
  wedding article pair and the unpublished sample post.
- Pages and URLs: topic pages move under `/topics/` (EN) and `/vi/topics/`
  (VI), or a documented equivalent; old `/tags/...` URLs redirect to their
  new counterparts where feasible.
- No further owner decision is needed to proceed.

## In scope

- Taxonomy surfaces: `_data/tag_labels.yml` and its consumers, topic index
  pages (`tags.md`, `vi/tags.md`) and pillar pages (`tags/*.md`,
  `vi/tags/*.md`), and layouts/includes/styles that render chips, the
  sidebar, the index, and topic pages.
- Reader-facing wording in both languages: navigation (including 404 page
  links), post cards/chips, post sidebar heading (`Topics` / `Chủ đề`),
  topic index headings/copy, topic page titles/headings/intros/back link,
  aria labels, page titles, and meta descriptions.
- Front matter migration: every post under `_posts/` (12 files, including
  `2026-12-23-tran-trung-wedding.md` and the unpublished
  `2016-05-19-codeblocks-ahoy.md`) and `_vi_posts/` (11 files, including
  `dam-cuoi-tran-trung-tu-hom-ap-rap-den-phong-karaoke.md`) moves to
  `topics:`.
- Static pages and config: root and Vietnamese topic pages, the
  `_config.yml` nav entry (`minima.nav_pages`), the header Vietnamese page
  list, `sitemap.xml` topic entries/alternates, and `llms.txt` (follows
  page URLs automatically).
- Supporting repo surfaces describing or enforcing the current taxonomy:
  README/author template, `.opencode` agents/skills/front-matter reference,
  current-state docs (`requirements/data-dictionary.md`,
  `architecture/data-model.md`, `architecture/content-pipeline.md`,
  `technical/schema-spec.md`, `product/scope.md`, testing docs), guards and
  E2E tests (names + assertions), and issue/PR templates that name the
  taxonomy.
- Backward compatibility: permanent redirects for old tag URLs where
  feasible, following existing URL/redirect conventions, with no broken
  internal taxonomy links.

## Out of scope

- Granular/free-form tag system (later task): do not add a tag editor,
  arbitrary tags, tag clouds, or a second taxonomy.
- Changing the 4 pillars themselves: no new/removed pillar, no change to
  pillar keys, display names, order, descriptions, the max-4-per-post rule,
  sidebar curation/cap, layout, or Related-posts semantics.
- Restyling or new features; unrelated content edits; incidental mentions
  of the old tag implementation inside historical article prose (front
  matter and taxonomy UI/static pages are migrated; essay bodies are
  content).
- Changes to `CNAME`, `url`, or Giscus IDs (owner-confirmed values).
- Rewriting immutable historical ADRs or release records; they stay
  history and the new ADR records the rename (see open choices).

## Acceptance criteria (human-verifiable)

- [ ] Front matter migration: `topics:` is present on every post in
      `_posts/` and `_vi_posts/` (all 23 files, including the wedding pair
      and unpublished sample), and no post front matter uses `tags:`.
- [ ] New topic pages render: `/topics/` and `/vi/topics/` indexes list
      the 4 pillars with posts, counts, and one-line descriptions; each
      pillar page under `/topics/<slug>/` and `/vi/topics/<slug>/` lists
      its posts and uses Topic/Chủ đề wording in its title/heading, intro,
      back link, and aria label.
- [ ] Old URLs still resolve: `/tags/`, `/tags/<slug>/`, `/vi/tags/`, and
      `/vi/tags/<slug>/` (including `/tags/doi-song/` -> English Life
      topic) permanently redirect to the matching new topic URLs; no 404,
      no redirect loop; sitemap/canonical/hreflang point at the new URLs
      only.
- [ ] Bilingual reader-facing surfaces use topic/chủ đề consistently (EN
      `Topics`, VI `Chủ đề`): nav/404, home list chips, post sidebar
      heading, topic indexes, topic pages, page titles/descriptions, and
      aria labels; no stale tag wording for the 4-pillar taxonomy remains
      in rendered taxonomy surfaces.
- [ ] Language behavior is preserved: taxonomy links stay inside the page
      language, and a post carrying one or more topics appears under every
      matching topic page in its language; home/post/sidebar chips and
      Related posts behave as before with the renamed key.
- [ ] Supporting surfaces are renamed: the taxonomy data file and its
      readers, topic layout/include/CSS identifiers as decided in the ADR,
      config/nav paths, README/author templates, `.opencode`
      skills/agents, current-state docs, and tests carry the topic
      terminology; no stale tag identifier/wording remains in those scoped
      files (historical ADR/release entries excepted).
- [ ] Guards/tests updated and green: existing taxonomy guards keep
      asserting the same behavior under the new names, plus coverage for
      redirects and `topics:` front matter; no guard is deleted or
      silently relaxed. `bundle exec jekyll build --trace` passes and the
      full CI suite passes (not a content-only change).
- [ ] No granular tag feature was added; the 4 pillars remain the only
      taxonomy and no free-form tag input/UI exists.
- [ ] General delivery rules from `product/acceptance-criteria.md` hold
      (green CI, English artefacts, one risk label, squash merge, no new
      source of truth). This docs PR is `docs` + `risk-low`; the
      implementation PR's risk label is set by its own review flow.

## Open implementation choices (architect/spec-reviewer, not owner decisions)

The owner fixed the naming and "rename everything"; these mechanics need
the architect's ADR/HLD and the spec-reviewer's check:

- Exact internal renames: data file name (`_data/tag_labels.yml` ->
  `_data/topic_labels.yml`?), layout (`_layouts/tag.html` ->
  `_layouts/topic.html`?), includes (`post-tags.html` -> `post-topics.html`,
  `tag-label.html` -> `topic-label.html`?), CSS classes/selectors, test
  file names, and whether front-matter metadata (`layout: tag`,
  `tag: <pillar>`, `ref: tag-<key>`, directories `tags/` -> `topics/`,
  `vi/tags/` -> `vi/topics/`) changes wholesale.
- How `topics:` maps to Liquid: decide how templates derive topic lists
  (e.g. from `page.topics` plus collection filters) without silently
  depending on Jekyll's built-in `site.tags`/`page.tags`; keep nil-safety
  for the upstream `_config_theme-dev.yml` build.
- URL/slug mapping and redirect mechanics: whether to keep the localized
  EN `life` slug for the `doi-song` key and the existing technical slugs,
  the redirect method (`jekyll-redirect-from` `redirect_from` vs static
  redirect stubs), canonical/redirect behavior, and how old `/tags/...`
  URLs stay out of sitemap/llms while remaining redirects.
- Whether historical references in immutable ADR-001..005 and release
  notes are left as history with the new ADR linking them, and which
  current audit/working notes (`docs/jekyll-plugin-audit-90.md`,
  `docs/conventions-173.md`, `docs/chat-draft-192.md`, etc.) are current
  state versus history.
- Visual baseline and guard-suite handling: which affected canonical
  captures to regenerate (home/post/tag/topic-index pages EN+VI) and how
  renamed/new guards map in `testing/traceability.md`.
- Implementation PR risk label: #444 is currently `risk-medium`; because
  URLs/redirects/SEO and guard updates are involved, review flow confirms
  whether `risk-high` is required (a merge-gate decision, not an owner
  scope change).
