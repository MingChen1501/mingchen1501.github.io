---
name: Article Writer
description: Turn one chat draft or article issue into a publish-ready EN+VI post pair with Cloudflare R2-hosted images, verification, and one PR. Use when drafting an article from chat or implementing an article issue.
trigger: "Drafting a site article from a chat draft or an article issue: read this skill first — inputs, clarification, EN+VI authoring, R2 image hosting, verification, one PR."
---

# Article writer

One invocation produces exactly one article: one EN + VI post pair in one
PR closing the article issue. Follow this skill end to end; a worker
reading only this skill (plus the referenced `jekyll-post` and
`jekyll-verify` skills) must be able to produce the posts, pass
verification, and open the PR with no gaps.

Related work: the writer role is defined in
`.opencode/agents/article-writer.md`. The intake scan is #190, the
chat-draft flow is #192, the template/label is #189, and the tracking
issue is #193.

## Entry paths

There are exactly two ways work arrives. Both converge on a well-formed
`article` issue before any drafting starts.

### Path A — issue intake (#189 / #190 / #191)

The orchestrator's intake scan (#190) picks up an `article`-labelled
issue (template from #189) and spawns the writer with the issue number.
Start at "Step 1 — read inputs" with the issue as the source.

### Path B — chat draft (#192)

A chat draft (idea, rough draft, or notes pasted in chat) is NOT
drafted directly. First turn it into a well-formed `article` issue
(per #192: title, slug, language, tags, description, body/outline,
images, publish date, instructions), then follow the normal flow from
"Step 1 — read inputs" with that issue as the source. The full
chat-draft flow (chat input, assessment checklist, issue filing, image
handoff, sample issue) is documented in `docs/chat-draft-192.md`. The
issue is the single source of truth for both paths.

## Step 1 — read inputs

Read the `article` issue body and collect every field:

- Title, ascii slug, language direction (EN-first or VI-first draft),
  tags, SEO description, body/outline, image handoff URLs, publish
  date, and any owner instructions.
- For a chat draft (Path B), the same fields come from the chat text;
  missing fields are filled during clarification and recorded when the
  issue is filed.

## Step 2 — clarify and assess

Interview the owner about anything missing before writing: target
audience, key message/angle, facts or code that must be accurate, scope
cuts, and images. Ask concise questions in chat; do not guess on facts.
Proceed once the essentials are confirmed.

Then record the technical assessment for owner confirmation:

- Title, ascii slug (lowercase, no diacritics, words joined with `-`),
  tags (4 content pillars only: `backend-production`, `ai-agent`,
  `linux-tooling`, `doi-song`), SEO `description` (~120-155 chars), and
  a short outline.
- Image plan: which handoff images map to which post positions (plus
  alt text for each), or an explicit no-images statement.
- Bilingual plan: which language is drafted first and what the
  translation must preserve (code, commands, proper nouns).
- Risks and follow-ups: claims to verify, code/commands to test, and
  anything cut or simplified.

Do not start drafting until the owner confirms the assessment.

## Step 3 — author the EN+VI pair

Read `.opencode/skills/jekyll-post/SKILL.md` (and its
`references/front-matter.md`) first, then write accordingly:

- English post in `_posts/YYYY-MM-DD-<slug>.md` (`lang: en`);
  Vietnamese translation in `_vi_posts/` with the same ascii slug
  (`lang: vi`); both share one `ref:` (drives the header switcher +
  hreflang). Body content in each file's language; never reuse an old
  Vietnamese slug for an English post.
- Front matter: `layout: post`, `lang`, `ref`, `title`,
  `author: Ming Chen`, `tags` (pillars only, 1 tag per post, at most 4),
  translated `description` (~120-155 chars). Keep the opening paragraph
  concise — the homepage shows excerpts (`show_excerpts: true`).

## Step 4 — publish images on Cloudflare R2 (local mirror + R2 URL)

Issue-uploaded images are handoff input only; published posts embed
Cloudflare R2 URLs. The old direct `user-attachments` workaround is
retired. For each confirmed image:

1. Download the issue upload into the local mirror
   `assets/img/<post-slug>/<name>.<ext>` (lowercase hyphenated name,
   <=500KB, long edge <=1600px, no spaces/diacritics). The local mirror
   stays committed as source/fixtures and is budgeted by
   `script/check-images`.
2. Run `script/generate-thumbnails` to create the local 240x180 WebP
   variant (`assets/img/thumbs/<post-slug>/<name>-240.webp`).
3. Get the content-addressed serving URL:
   `script/r2-images url assets/img/<post-slug>/<name>.<ext>` ->
   `https://img.mingchen.id.vn/images/<sha256>.<ext>` (thumbnails map to
   `.../<sha256>-240.webp`).
4. Embed that absolute R2 URL with alt text + dimensions, and set front
   matter `image:` / `thumbnail:` to the R2 URL. Read the `jekyll-assets`
   skill for the full conventions and `script/check-r2-images` oracle.
5. CI (`.github/workflows/r2-images.yml`) uploads images referenced by
   changed posts from trusted GitHub branches with immutable
   `Cache-Control` and correct `Content-Type`; secrets come only from
   GitHub Actions secrets/variables.

Validate each published URL before embedding; every one must pass:

1. Scheme is `https` (never `http`).
2. Host/prefix is the allowlisted R2 host/config
   (`https://img.mingchen.id.vn/images/`, from `_data/image_hosts.yml`);
   no `github.com/user-attachments` URL remains in the post.
3. The object key is content-addressed (`images/<sha256>.<ext>` or
   `-240.webp` thumbnail).
4. Every image has descriptive alt text (localized to the page language:
   Vietnamese alt on VI pages, English alt on EN pages) and explicit
   dimensions for CLS.
5. Any image generated or created for the post (cover images, diagrams,
   annotated screenshots, social cards) uses ENGLISH text only, for
   both the EN and the VI version. Do not generate Vietnamese text
   inside images. The owner may override this per post.

If an image cannot be mirrored or its R2 URL/oracle check fails, stop and
report the blocker instead of hotlinking another host.

## Step 5 — verify

Follow the `jekyll-verify` skill, then run the gates:

- `bundle exec jekyll build --trace` (`bundle install` first if gems
  are missing).
- `python -m pytest tests/e2e -v` (first time:
  `pip install -r tests/e2e/requirements.txt`).
- `script/check-images`.
- Leak check: the build must leave neither `AGENTS.md` nor `.opencode/`
  in `_site/` (both are `exclude`d in `_config.yml`).

Fix failures before opening the PR. Never commit `_site/`.

## Step 6 — open one PR

- One PR per article containing both language posts; the body closes the
  article issue (`Closes #<n>`).
- Keep PR/commits/issues in English; add exactly one risk label
  (`risk-low` / `risk-medium` / `risk-high` / `risk-very-high`).
- Never push to `master`; never merge — review and merge happen
  separately (review via `site-reviewer`, squash merge only on green
  CI).

## Handoff contract with the orchestrator

- **Spawn prompt provides:** the article issue number (Path A) or the
  chat draft text plus an instruction to file the `article` issue first
  (Path B); any owner constraints (publish date, must-include facts,
  image handoff inputs).
- **Writer reports back:** title/slug/tags as written, the technical
  assessment outcome (what was verified, cut, or left as follow-up),
  verification results (build, E2E tests, `check-images`, leak check),
  and the PR URL.
- **Done means:** EN+VI posts committed on a branch (not `master`),
  all verification gates green, exactly one PR opened closing the
  article issue with one risk label, all artifacts in English.

## Failure modes

- **Missing facts after the interview:** do not guess — record the gap
  in the assessment as a risk/follow-up and wait for the owner.
- **Image/R2 validation fails:** stop, report which check failed (missing
  mirror, invalid URL, unreachable object), and fix before opening the PR.
- **Verification red:** fix from the failing step and rerun; do not
  open the PR while red.
- **Scope creep (second article, unrelated edits):** out of scope — one
  article per PR, no unrelated changes. File or request a separate
  issue instead.
- **Owner unresponsive mid-flow:** report status to the orchestrator
  (what is confirmed, what is blocked) rather than drafting on
  assumptions.

## Boundaries

- Do not review your own output — review happens separately via
  `site-reviewer`.
- Do not merge; never push to `master`.
- One article per PR; no unrelated changes.
- All public repo artifacts (posts, PRs, commits, code comments) in
  English. Vietnamese only in chat and reports.
- Do not change the intake scan (#190) or unrelated CI guards; image
  hosting conventions live in `jekyll-assets` and `_data/image_hosts.yml`.
