# Business Rules

Status: active. Domain policy for the topic taxonomy (#444, renamed from
tag). Owner-fixed naming and migration scope: `product/topic-taxonomy-rename.md`;
field schema: `requirements/data-dictionary.md`; FR/NFR wording and guard
mapping: `requirements/fr.md` and `requirements/nfr.md`.

- **BR-1 Topic cardinality:** every post declares 1–4 topics; multi-topic
  posts are allowed (not restricted to one) and capped at 4. A post appears
  under every matching topic page/sidebar group, and Related posts is the
  union over all its topics (deduplicated, newest first, cap 5).
  Enforced via FR-11/FR-15; planned guards: `test_topic_front_matter.py`
  **[new]**, `test_multi_topic_posts.py`, `test_related_posts_fallback.py`,
  `test_pillar_topics.py`.
- **BR-2 Allowed values:** topics are canonical language-neutral keys from
  the topic labels data file (currently the four pillars:
  `backend-production`, `ai-agent`, `linux-tooling`, `doi-song`).
  Localized slugs are for URLs/display only; no free-form/granular tags and
  no second taxonomy. Enforced via FR-11/FR-15; planned guards:
  `test_topic_front_matter.py` **[new]**, `test_pillar_topics.py`.
- **BR-3 Canonical key across languages:** EN and VI posts keep the
  canonical key (e.g. `doi-song`), never the localized URL slug (`life`),
  in front matter, chips, topic pages, feeds, and Related posts. Enforced
  via FR-2/FR-11; planned guards: `test_topic_localization.py`,
  `test_topic_front_matter.py` **[new]**.
- **BR-4 Single source of truth:** labels, localized slugs, descriptions,
  and pillar/order curation live in the topic labels data file; templates
  resolve through the shared label partial and never hardcode pillar lists
  or labels. A new topic needs a data entry plus page(s) in both languages,
  with no template edit. Enforced via FR-2/FR-14; planned guards:
  `test_topic_localization.py`, `test_topic_index_descriptions.py`,
  `test_pillar_topics.py`.
- **BR-5 Legacy key invalid:** after migration, `tags` is not a valid post
  front-matter key for this taxonomy; all posts use `topics` only.
  Enforced via FR-11; planned guard: `test_topic_front_matter.py` **[new]**.
