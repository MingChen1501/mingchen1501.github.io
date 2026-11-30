"""Resume pages are blank pending new owner content (#437).

`/resume/` and `/vi/resume/` use `_layouts/page.html`, which renders the page
`title` ("Resume" / "Hồ sơ") as the single `<h1 class="post-title">` (#143).
#387 renamed the pages from `portfolio` to `resume` (`/resume/`,
`/vi/resume/`, `ref: resume`) and kept the old `/portfolio/` URLs alive as
`redirect_from` stubs.

#437 (owner direction) blanked the published CV copy until the owner refills
it. Both pages keep their front matter (layout, `lang`, `ref: resume`, title,
permalink, `redirect_from`) and their routes, but the body holds at most one
short placeholder line and no CV markup.

Static guards (no Ruby) pin the source contract; build guards (need Ruby, no
browser) pin the emitted pages: exactly one `<h1` (the layout title), the
placeholder, no leftover CV content, and working `/portfolio/` redirects.
"""

from __future__ import annotations

import re
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parents[2]
EN_PAGE = REPO_ROOT / "resume.md"
VI_PAGE = REPO_ROOT / "vi" / "resume.md"
PAGE_LAYOUT = REPO_ROOT / "_layouts" / "page.html"

PLACEHOLDERS = {
    EN_PAGE: "This page is being updated. Please check back soon.",
    VI_PAGE: "Trang này đang được cập nhật. Vui lòng quay lại sau.",
}

FRONT_MATTER_RE = re.compile(r"\A---\s*\n(.*?)\n---\s*\n", re.S)


def _read(path):
    return path.read_text(encoding="utf-8")


def _body(path):
    match = FRONT_MATTER_RE.match(_read(path))
    assert match, f"{path} has no front matter"
    return _read(path)[match.end():]


def _front_matter_block(path):
    match = FRONT_MATTER_RE.match(_read(path))
    assert match, f"{path} has no front matter"
    return match.group(1)


# --- static guards (no Ruby, no browser) -------------------------------------


@pytest.mark.static
def test_resume_bodies_hold_at_most_one_placeholder_line():
    """#437: no CV copy left, only a single short placeholder line."""
    for page, placeholder in PLACEHOLDERS.items():
        lines = [line for line in _body(page).splitlines() if line.strip()]
        assert len(lines) <= 1, (
            f"{page.relative_to(REPO_ROOT)} must keep at most one placeholder "
            f"line until the owner refills the CV (#437), found {len(lines)}"
        )
        if lines:
            assert lines[0].strip() == placeholder, (
                f"{page.relative_to(REPO_ROOT)} placeholder changed; keep the "
                f"short localized line (#437): {placeholder!r}"
            )


@pytest.mark.static
def test_resume_bodies_keep_no_cv_content():
    """#437: headings, contacts, PDF embed and owner markers are all gone."""
    for page in (EN_PAGE, VI_PAGE):
        body = _body(page)
        assert not re.search(r"^#{1,6} ", body, re.M), (
            f"{page.relative_to(REPO_ROOT)} still has a Markdown heading (#437)"
        )
        for leftover in ("<object", "OWNER FACT NEEDED", "resume-tran-cong-minh"):
            assert leftover not in body, (
                f"{page.relative_to(REPO_ROOT)} still contains {leftover!r} "
                "(#437)"
            )


@pytest.mark.static
def test_resume_front_matter_keeps_permalink_ref_and_title():
    for page, permalink, ref, title in (
        (EN_PAGE, "/resume/", "resume", "Resume"),
        (VI_PAGE, "/vi/resume/", "resume", "Hồ sơ"),
    ):
        block = _front_matter_block(page)
        assert re.search(rf"^permalink:\s*{re.escape(permalink)}\s*$", block, re.M)
        assert re.search(rf"^ref:\s*{re.escape(ref)}\s*$", block, re.M)
        assert re.search(rf"^title:\s*{re.escape(title)}\s*$", block, re.M)
        assert re.search(r"^lang:\s*(en|vi)\s*$", block, re.M)


@pytest.mark.static
def test_resume_front_matter_keeps_old_portfolio_redirects():
    """#387: the old `/portfolio/` URLs must survive via `redirect_from`."""
    for page, old_url in (
        (EN_PAGE, "/portfolio/"),
        (VI_PAGE, "/vi/portfolio/"),
    ):
        block = _front_matter_block(page)
        assert re.search(r"^redirect_from:\s*$", block, re.M), (
            f"{page.relative_to(REPO_ROOT)} must declare `redirect_from:`"
        )
        assert re.search(rf"^[ \t]*-[ \t]*{re.escape(old_url)}\s*$", block, re.M), (
            f"{page.relative_to(REPO_ROOT)} must redirect {old_url} "
            "so old links do not 404 (#387)"
        )


@pytest.mark.static
def test_page_layout_h1_is_untouched():
    html = _read(PAGE_LAYOUT)
    assert html.count("<h1") == 1, "page layout must render exactly one H1"
    assert '<h1 class="post-title">{{ page.title | escape }}</h1>' in html


# --- build guards (need Ruby; no browser) ------------------------------------


def _built_html(built_site, *parts):
    return (built_site.joinpath(*parts)).read_text(encoding="utf-8")


@pytest.mark.parametrize(
    "parts,title,placeholder",
    [
        (
            ("resume", "index.html"),
            "Resume",
            "This page is being updated. Please check back soon.",
        ),
        (
            ("vi", "resume", "index.html"),
            "Hồ sơ",
            "Trang này đang được cập nhật. Vui lòng quay lại sau.",
        ),
    ],
)
def test_resume_pages_render_exactly_one_h1_and_placeholder(
    built_site, parts, title, placeholder
):
    html = _built_html(built_site, *parts)
    assert len(re.findall(r"<h1[\s>]", html)) == 1, (
        f"{'/'.join(parts)} must render exactly one H1 (#143)"
    )
    assert re.search(rf"<h1[^>]*>{re.escape(title)}</h1>", html), (
        f"{'/'.join(parts)} must use the page title as its H1"
    )
    assert placeholder in html, (
        f"{'/'.join(parts)} lost its placeholder line (#437)"
    )
    for leftover in ("OWNER FACT NEEDED", "resume-tran-cong-minh.pdf", "<object"):
        assert leftover not in html, (
            f"{'/'.join(parts)} still renders {leftover!r} (#437)"
        )
    assert 'id="cv"' not in html, f"{'/'.join(parts)} still renders the #cv anchor (#437)"


@pytest.mark.parametrize(
    "old,new",
    [
        (("portfolio", "index.html"), "/resume/"),
        (("vi", "portfolio", "index.html"), "/vi/resume/"),
    ],
)
def test_old_portfolio_urls_emit_redirects_to_resume(built_site, old, new):
    """#387: `/portfolio/` and `/vi/portfolio/` redirect, never 404."""
    stub = built_site.joinpath(*old)
    assert stub.is_file(), f"/{'/'.join(old)} is missing from the build (404)"
    html = stub.read_text(encoding="utf-8")
    assert 'http-equiv="refresh"' in html, (
        f"/{'/'.join(old)} must emit a redirect stub, not a page"
    )
    assert new in html, f"/{'/'.join(old)} must redirect to {new}"
