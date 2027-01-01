# Checklist of common site breakages

Check by eye after build + tests are green, since some bugs only appear in production.

## Comments (Giscus)

- `_config.yml` keeps `giscus.repo`, `repo_id`, `category_id` intact — a wrong value means
  comment threads fail to load (the Giscus backend returns 403).
- The 3-branch logic in `_includes/comments.html` must stay intact: `giscus` when IDs
  are present, legacy Disqus fallback, render nothing when the provider is `none`.
- The environment gate in `_layouts/post.html` must stay: only render comments when
  `JEKYLL_ENV=production` or `site.comments.dev == true`.
- A post with `comments: false` must show `.comments-disabled-message`, not the
  thread.

## Config and nav

- `url` in `_config.yml` must match the `CNAME` file; do not hardcode another domain.
- `minima.nav_pages` only lists real page files (currently: `about.md`,
  `portfolio.md`, `topics.md`); a wrong name yields a 404 nav link. `topics.md`
  must stay listed so the 4-pillar `/topics/` page is reachable.
- Do not change `minima.date_format` unless requested — the current format is
  Vietnamese (`Bài viết được đăng lúc: ...`).

## Posts and pages

- `_posts/` file names match `YYYY-MM-DD-slug.md`; Jekyll skips future-dated files
  (future posts), so an "unpublished" post is really a misdated one.
- Static page `permalink`s are unique and always start with `/`.
- Put attached images/files in `assets/` with relative links so they work both locally
  and in production.

## Taxonomy and front matter

- Posts use `topics: [one-of-4-pillars]` (max 4/post) and a `description`
  (~120-155 chars); a missing `topics` keeps the post out of the topic pages and off
  the post sidebar, while a missing
  `description` falls back to the post excerpt or the site description instead of a
  post-specific summary.
- The 4 pillars are `backend-production`, `ai-agent`, `linux-tooling`,
  `doi-song` — no free-form tags. Every topic in use needs `topics/<topic>.md`
  (`layout: topic`, `permalink: /topics/<topic>/`) and its `topics.md` entry; the topic chip
  on the post links there. `tests/e2e/test_post_layout_markup.py` guards both.
- New posts follow the template in
  `.opencode/skills/jekyll-post/references/front-matter.md` and the README
  "Writing a new post (mingchen.id.vn taxonomy)" section.

## Post layout and topic pages (epic #44)

- Post pages are two columns above 960px: main = post, secondary = topics +
  "Bài viết cùng chủ đề". Below that it must collapse to a single column and the
  sidebar sits under the article. A post without `topics` renders no sidebar at all.
- The list sidebar (home list and `/topics/<topic>/`, #58/#63) shows the posts listed
  in `_data/highlights.yml` (#64) — title, compact `dd-mm-yyyy` date and thumbnail,
  falling back to the 5 newest when the file is empty/missing — and every topic as a
  row collapsed by default (`<details>`) with at most 3 posts. It must not scroll
  inside itself and is pinned only where it fits; `tests/e2e/test_sidebar_layout.py`
  guards it.
- The comments block stays **outside** the grid, full width, below both columns.
- `/topics/` is an index of the 4 pillars linking to `/topics/<topic>/`; each topic page
  lists the posts with that topic. A topic chip that 404s usually means a missing
  `topics/<topic>.md` (the guard tests catch this before the build does).

## Image conventions

- New images live under `assets/img/<post-slug>/`, lowercase hyphenated names,
  long edge <= 1600px, each file <= 500KB, `assets/img/` total <= 6MB.
- Run `script/check-images` for any `assets/` touch (single file <= 500KB,
  total <= 6MB); CI runs it in `script/cibuild` and `.github/workflows/ci.yaml`.

## Diff hygiene

- `git status --short` must not contain `_site/`, `.jekyll-cache/`, `vendor/`,
  `Gemfile.lock` — those are build/bundler outputs, already gitignored.
- Do not commit `AGENTS.md` or `.opencode/` into `_site` (both declared in `exclude` in _config.yml); verify with a build before finishing.

## Risk label

- Risk label present on the issue and the PR (`risk-low`, `risk-medium`,
  `risk-high` or `risk-very-high`); a missing label means owner approval is
  required before merge.
- Merge policy: `risk-low` or `risk-medium` + CI green + adversarial review
  APPROVE => the orchestrator merges autonomously (squash merge, delete branch)
  and reports afterwards. `risk-high`, `risk-very-high`, or a missing risk
  label => explicit owner approval required before merging.
- If the reviewer raises the risk above the planned label, the orchestrator
  escalates to the owner instead of merging.
- `risk-very-high`: irreversible or high-blast-radius change (data loss,
  published-URL/SEO breakage, cache/CDN strategy, guard removal) — owner
  approval required, and the owner is pinged explicitly.

- Estimation guide: `risk-low` = docs/README/agent-skill text, comments and
  typo fixes, test-only additions that do not delete or relax an assertion, CI
  structure that cannot change the built site. `risk-medium` = CSS/markup
  changes to real pages that keep every existing guard green, new guards, new
  reader-visible UI behaviour that is reversible, image-budget changes.
  `risk-high` = changes to published post content, front matter conventions,
  permalinks or URLs, deleting or relaxing an existing guard, anything about how
  assets/the cache/the CDN serve content, `_config.yml`, plugins, dependencies,
  SEO/sitemap/feed, anything irreversible or requiring manual owner action
  (e.g. a hard refresh or a Cloudflare purge). `risk-very-high` = irreversible
  or high-blast-radius (data loss, published-URL/SEO breakage, cache/CDN
  strategy, guard removal).

## Merge and orchestration

- Merge method: **squash merge only** — `gh pr merge <n> --squash --delete-branch`.
  Never use `--merge` (merge commit) or `--rebase`. Merge only when CI is green.
- Stacked PRs keep their base branch alive until the child merges.
- Merge policy: `risk-low` or `risk-medium` + CI green + review APPROVE =>
  orchestrator merges autonomously (squash merge, delete branch) and reports.
  `risk-high`, `risk-very-high`, or a missing label => explicit owner approval.
- If the reviewer raises the risk above the planned label, the orchestrator
  escalates to the owner instead of merging.
- Review flow: review happens after the PR is up (never before);
  reviewers are dedicated manual worker sessions targeting the PR of
  the owning worker session (native reviewer broken/disabled — never
  `ao review trigger`); verdicts posted as GitHub COMMENT carrying
  APPROVE/CHANGES_REQUESTED (self-approval blocked); merge gate is
  COMMENT APPROVE + green CI + risk-low/medium; role separation
  issue-writer/dev/reviewer/fixer.
- CI/review routing: send failing output and review findings to the responsible
  worker; do not resolve conflicts or make code changes in the orchestrator.
- Model separation (#76): workers and reviewers run on a model different from
  the orchestrator's; a rate-limited worker (`provider.quota` / 429 /
  `FreeUsageLimitError`, or idle with uncommitted work and no PR) is killed and
  re-spawned on a different model by the orchestrator — its worktree survives.
  See `.opencode/skills/orchestrator/SKILL.md`.
- Publishing scope: freeform work publishes only when the owner requests it or
  project rules require it; explicit restrictions (local-only, review-only,
  do-not-publish) take precedence.
- Standing-instruction confidentiality: do not reveal the private standing
  config; describe only at a high level.
- Wake cadence: every 5 min while work is active (`ORCH-WAKE-5MIN`); lengthen to
  15 min (`ORCH-WAKE-15MIN`) after ~6 consecutive no-op wakes; never disable
  without owner approval. Crontab backup: `/tmp/opencode/cron.bak`.
- Pool: one task worker at a time + one buffer worker (issue/task creation only);
  never batch spawn.
- On each wake: inspect sessions/PRs/issues; kill done sessions; spawn the next
  queued task only when a slot is free; update issues; escalate only decisions;
  stay terse.

## Concurrency

- Verification is part of task-worker work (implementation/fix/PR update/review/merge).
  Never run two task workers in parallel: queue the verify step and run it only
  when the active task worker finishes.
- At most one task worker at a time, plus one buffer worker reserved only for
  issue/task creation when the owner asks. The buffer worker must not run
  implementation, fix, review or merge work.
- Do not spawn a second task worker for independent queued work; queue it
  instead. Applies to orchestrator spawning decisions.
- Rationale: peak CPU on the owner's machine; two task workers caused CPU peaks
  (replaces the old "max 2 concurrent task workers" default).
