# ADR-005: Article images on Cloudflare R2 (content-addressed, immutable)

- Status: accepted (#439, 2026-12-20)
- Supersedes: ADR-002 (temporary GitHub `user-attachments` workaround)
  — see `adr-002-external-images.md` (history left intact)
- Context: the owner created a Cloudflare R2 bucket with public custom domain
  `https://img.mingchen.id.vn`; article images need a stable owner-controlled
  host, new-post CI/CD upload, and migration off local-serving/GitHub
  attachments while keeping the 6MB local mirror gate.
- Decision:
  - public base URL `https://img.mingchen.id.vn`, keys
    `images/<sha256>.<ext>` and thumbnails `images/<sha256>-240.webp`
    (sha256 of the local source file); single config `_data/image_hosts.yml`;
  - local mirror under `assets/img/` stays committed as source/fixtures and is
    still budgeted by `script/check-images` (owner decision);
  - `.github/workflows/r2-images.yml` uploads changed-post objects from
    trusted branches/PRs only (secrets never passed to forks), sets
    `Cache-Control: public, max-age=31536000, immutable` and the matching
    `Content-Type`; variables `R2_ACCOUNT_ID`, `R2_BUCKET`,
    `R2_PUBLIC_BASE_URL`, secrets `R2_ACCESS_KEY_ID`,
    `R2_SECRET_ACCESS_KEY`;
  - `script/check-external-images` validates R2 URLs offline;
    `script/check-r2-images` verifies every built-site R2 URL exists and
    matches the local mirror;
  - post body and front matter `image:`/`thumbnail:` use absolute R2 URLs;
    thumbnail includes map R2 originals to their R2 thumbnails;
  - `script/r2-images migrate` rewrote all existing local references and the
    shrimp-pond `user-attachments` images (now mirrored locally under
    `assets/img/2026-10-22-life-around-a-shrimp-pond/`).
- Consequences: R2 serves all article images; local mirror remains under the
  6MB gate; `user-attachments` allowlist removed; rollback is reverting the
  PR (local copies stay in git history) while immutable R2 objects can stay.
