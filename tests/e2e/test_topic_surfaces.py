"""Scoped taxonomy-surface guard (#444, FR-13/FR-14/FR-15/NFR-4).

Owns the stale-identifier/copy scan and the rendered-surface contract:

- static scan of active source surfaces (data, layouts, includes, SCSS,
  config/header/404, sitemap/llms/feeds, Lighthouse configs, README/root
  `AGENTS.md`, `.opencode`, `.github`, scripts, current docs/tests) for the
  ADR-006 §6 stale taxonomy tokens, with the ADR-006 §5 historical/spec
  exemptions and the required legacy `redirect_from` declarations on the
  new topic pages allowed;
- built pages: nav, home chips, post sidebar, topic indexes, all four EN +
  VI pillar pages, 404, page titles/meta descriptions and aria labels use
  English `Topics`/`topic` and Vietnamese `Chủ đề`/`chủ đề`; taxonomy links
  stay in the page language; no stale tag wording remains on rendered
  taxonomy surfaces;
- built topic markup uses `.topic-*` / `.sidebar-topic*` / `.layout-topic`
  and the compiled stylesheet carries the renamed selectors, with no
  legacy `rel="tag"` or old tag/sidebar selectors;
- no granular tag feature: templates read `post.topics`/`page.topics` only
  (no Jekyll built-in tag/category collections), ship no tag input/cloud,
  and add no second taxonomy.
"""

from __future__ import annotations

import re
from pathlib import Path

import pytest
import yaml

REPO_ROOT = Path(__file__).resolve().parents[2]

FRONT_MATTER_RE = re.compile(r"\A---\s*\n(.*?)\n---\s*\n", re.S)

# ADR-006 §6 stale identifiers/copy (plus the renamed file/selector tokens).
STALE_TOKENS = (
    "tag_labels",
    "layout: tag",
    "tag:",
    "tags:",
    "tag-label",
    "post-tags",
    ".tag-",
    "/tags/",
    "Tag:",
    ">Tags<",
    "tagged with",
    "bài viết với tag",
    'rel="tag"',
    ".sidebar-tag",
    "_tags.scss",
    "tags-index-",
    "tag-page-",
    "test_tag_",
    "test_pillar_tags",
    "test_multi_tag_posts",
    "test_home_tag_chips",
)

# ADR-006 §5 historical/migration/spec documents exempt from the stale scan.
EXEMPT_DOCS = {
    "docs/release/release-notes.md",
    "docs/jekyll-plugin-audit-90.md",
    "docs/conventions-173.md",
    "docs/chat-draft-192.md",
    "docs/upstream-baseline-184.md",
    "docs/product/topic-taxonomy-rename.md",
}
EXEMPT_DOC_PREFIXES = (
    "docs/architecture/decisions/adr-001",
    "docs/architecture/decisions/adr-002",
    "docs/architecture/decisions/adr-003",
    "docs/architecture/decisions/adr-004",
    "docs/architecture/decisions/adr-005",
    "docs/architecture/decisions/adr-006",
    "docs/requirements/",
)
# Guard files that deliberately own legacy redirect / stale-token assertions.
EXEMPT_TESTS = {
    "tests/e2e/test_topic_front_matter.py",
    "tests/e2e/test_topic_localization.py",
    "tests/e2e/test_topic_redirects.py",
    "tests/e2e/test_topic_surfaces.py",
}
# The new topic pages must declare the legacy redirects from ADR-006 §3.
LEGACY_REDIRECT_FILES = {
    "topics.md",
    "vi/topics.md",
    "topics/backend-production.md",
    "topics/ai-agent.md",
    "topics/linux-tooling.md",
    "topics/life.md",
    "vi/topics/backend-production.md",
    "vi/topics/ai-agent.md",
    "vi/topics/linux-tooling.md",
    "vi/topics/doi-song.md",
}

ROOT_FILES = (
    "404.html",
    "AGENTS.md",
    "README.md",
    "_config.yml",
    "_config_theme-dev.yml",
    "about.md",
    "feed.xml",
    "index.html",
    "llms.txt",
    "resume.md",
    "sitemap.xml",
    "topics.md",
    "vi/about.md",
    "vi/index.html",
    "vi/page2/index.html",
    "vi/page3/index.html",
    "vi/resume.md",
    "vi/topics.md",
    "lighthouserc.json",
    "lighthouserc.mobile.json",
)
SCAN_DIRS = (
    "_data",
    "_layouts",
    "_includes",
    "_sass",
    "topics",
    "vi/topics",
    ".opencode",
    ".github",
    "script",
    "docs",
    "tests/e2e",
)
TEXT_SUFFIXES = {
    "", ".md", ".html", ".yml", ".yaml", ".json", ".jsonc", ".scss",
    ".py", ".txt", ".sh", ".ts",
}

TOPIC_PAIRS = [
    ("topics", "en"),
    ("vi/topics", "vi"),
]


def _is_exempt(rel):
    if rel in EXEMPT_DOCS or rel in EXEMPT_TESTS:
        return True
    if rel.startswith(EXEMPT_DOC_PREFIXES):
        return True
    return False


def _iter_scanned_sources():
    seen = set()
    for name in ROOT_FILES:
        path = REPO_ROOT / name
        if path.is_file():
            seen.add(path)
    for dirname in SCAN_DIRS:
        base = REPO_ROOT / dirname
        if not base.is_dir():
            continue
        for path in sorted(base.rglob("*")):
            if not path.is_file():
                continue
            if path.suffix not in TEXT_SUFFIXES:
                continue
            if any(part in {"__pycache__", ".pytest_cache", "visual"} for part in path.parts):
                continue
            seen.add(path)
    for path in sorted(seen, key=lambda p: p.relative_to(REPO_ROOT).as_posix()):
        rel = path.relative_to(REPO_ROOT).as_posix()
        if _is_exempt(rel):
            continue
        if rel.startswith(("_posts/", "_vi_posts/")):
            continue
        yield rel, path


def _scan_text(rel, text):
    if rel in LEGACY_REDIRECT_FILES:
        text = "\n".join(
            line for line in text.splitlines()
            if not re.match(r"^\s*-\s*/(?:vi/)?tags/", line)
        )
    hits = []
    for lineno, line in enumerate(text.splitlines(), 1):
        for token in STALE_TOKENS:
            pattern = r"(?<![A-Za-z0-9_])" + re.escape(token)
            if re.search(pattern, line):
                hits.append((rel, lineno, token, line.strip()[:160]))
    return hits


def _read(path):
    return Path(path).read_text(encoding="utf-8")


def _built(built_site, rel):
    return (built_site / rel.lstrip("/")).read_text(encoding="utf-8")


def _labels():
    return yaml.safe_load(_read(REPO_ROOT / "_data" / "topic_labels.yml")) or {}


def _topic_chips(html_text):
    return re.findall(
        r'<a class="topic-chip"[^>]*href="([^"]+)"[^>]*>(.*?)</a>',
        html_text,
        re.S,
    )


def _sidebar_topic_hrefs(html_text):
    return re.findall(
        r'<a class="sidebar-topic__more" href="([^"]+)"', html_text
    ) + re.findall(
        r'<a class="sidebar-topics__all" href="([^"]+)"', html_text
    )


def _nav_items(html_text):
    return re.findall(
        r'<a class="nav-item" href="([^"]+)">(.*?)</a>', html_text, re.S
    )


@pytest.mark.static
def test_scoped_active_sources_have_no_stale_tag_taxonomy_tokens():
    hits = []
    scanned = 0
    for rel, path in _iter_scanned_sources():
        try:
            text = path.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            continue
        scanned += 1
        hits.extend(_scan_text(rel, text))
    assert scanned > 50, f"surface scan measured only {scanned} files"
    assert not hits, "stale taxonomy tokens in active sources:\n" + "\n".join(
        f"{rel}:{lineno}: {token!r}: {preview}"
        for rel, lineno, token, preview in hits
    )


def test_rendered_taxonomy_surfaces_use_topic_and_chu_de(built_site):
    labels = _labels()

    # EN home: nav, chips and sidebar heading.
    en_home = _built(built_site, "/index.html")
    assert any(href == "/topics/" and label.strip() == "Topics" for href, label in _nav_items(en_home))
    en_chips = _topic_chips(en_home)
    assert en_chips, "English home list has no topic chips"
    for href, label in en_chips:
        assert href.startswith("/topics/") and href.endswith("/"), href
        assert label.strip()
    assert any(label.strip() == "Topics" for _, label in _nav_items(en_home))
    assert "Topics" in en_home
    assert ">Tags<" not in en_home
    assert 'href="/tags/' not in en_home and 'href="/vi/tags/' not in en_home
    assert _sidebar_topic_hrefs(en_home)
    for href in _sidebar_topic_hrefs(en_home):
        assert href.startswith("/topics/") or href == "/topics/"

    # VI home: nav, chips and sidebar heading.
    vi_home = _built(built_site, "/vi/index.html")
    assert any(href == "/vi/topics/" and label.strip() == "Chủ đề" for href, label in _nav_items(vi_home))
    vi_chips = _topic_chips(vi_home)
    assert vi_chips, "Vietnamese home list has no topic chips"
    for href, label in vi_chips:
        assert href.startswith("/vi/topics/") and href.endswith("/"), href
        assert label.strip()
    assert "Chủ đề" in vi_home
    assert 'href="/tags/' not in vi_home and 'href="/vi/tags/' not in vi_home
    for href in _sidebar_topic_hrefs(vi_home):
        assert href.startswith("/vi/topics/") or href == "/vi/topics/"

    # Topic indexes: titles, headings, body copy, chips and links.
    en_index = _built(built_site, "/topics/index.html")
    vi_index = _built(built_site, "/vi/topics/index.html")
    assert "<title>" in en_index and "Topics" in re.search(r"<title>(.*?)</title>", en_index, re.S).group(1)
    assert re.search(r'<h1 class="post-title">Topics</h1>', en_index)
    assert (
        "Posts are grouped by topic: curated pillars first, then more topics. "
        "Pick a topic to see its posts."
    ) in re.sub(r"\s+", " ", en_index)
    assert "More topics" not in en_index, "all four pillars are curated; the more group stays hidden"
    assert "Tag:" not in en_index
    assert "tagged with" not in en_index
    en_index_chips = dict((href, label.strip()) for href, label in _topic_chips(en_index))
    for key, entry in labels.items():
        href = f"/topics/{entry['slug_en']}/"
        assert href in en_index_chips, f"EN index missing chip {href}"
        assert en_index_chips[href] == entry["en"]
        assert entry["description_en"] in en_index

    assert "Chủ đề" in re.search(r"<title>(.*?)</title>", vi_index, re.S).group(1)
    assert re.search(r'<h1 class="post-title">Chủ đề</h1>', vi_index)
    vi_body = re.sub(r"\s+", " ", vi_index)
    assert "Chọn một chủ đề để xem các bài viết cùng chủ đề." in vi_body
    assert "cùng tag" not in vi_index
    assert "Chủ đề khác" not in vi_index
    vi_index_chips = dict((href, label.strip()) for href, label in _topic_chips(vi_index))
    for key, entry in labels.items():
        href = f"/vi/topics/{entry['slug_vi']}/"
        assert href in vi_index_chips, f"VI index missing chip {href}"
        assert vi_index_chips[href] == entry["vi"]
        assert entry["description_vi"] in vi_index

    # Pillar pages (EN + VI): titles, headings, intro/back copy, aria labels.
    for key, entry in labels.items():
        en_rel = f"/topics/{entry['slug_en']}/index.html"
        vi_rel = f"/vi/topics/{entry['slug_vi']}/index.html"
        en_html = _built(built_site, en_rel)
        vi_html = _built(built_site, vi_rel)
        en_title = re.search(r"<title>(.*?)</title>", en_html, re.S).group(1)
        vi_title = re.search(r"<title>(.*?)</title>", vi_html, re.S).group(1)
        assert f"Topic: {entry['en']}" in en_title, en_title
        assert f"Chủ đề: {entry['vi']}" in vi_title, vi_title
        assert re.search(
            rf'<h1 class="page-heading">{re.escape(entry["en"])}</h1>', en_html
        )
        assert re.search(
            rf'<h1 class="page-heading">{re.escape(entry["vi"])}</h1>', vi_html
        )
        assert re.search(r"\d+ posts? in topic", re.sub(r"\s+", " ", en_html))
        assert "bài viết với chủ đề" in vi_html
        assert "tagged with" not in en_html
        assert "bài viết với tag" not in vi_html
        assert "All topics" in en_html
        assert "Tất cả chủ đề" in vi_html
        assert "Featured posts and topics" in en_html
        assert "Bài nổi bật và chủ đề" in vi_html
        en_pillar_chips = dict((h, l.strip()) for h, l in _topic_chips(en_html))
        vi_pillar_chips = dict((h, l.strip()) for h, l in _topic_chips(vi_html))
        assert en_pillar_chips.get(f"/topics/{entry['slug_en']}/") == entry["en"]
        assert vi_pillar_chips.get(f"/vi/topics/{entry['slug_vi']}/") == entry["vi"]
        for href in _sidebar_topic_hrefs(en_html):
            assert href.startswith("/topics/") or href == "/topics/"
        for href in _sidebar_topic_hrefs(vi_html):
            assert href.startswith("/vi/topics/") or href == "/vi/topics/"
        for html_text in (en_html, vi_html):
            for stale in ("/tags/", "/vi/tags/", ">Tags<", "Tag:", "rel=\"tag\"", "tagged with", "bài viết với tag"):
                assert stale not in html_text, f"{en_rel}/{vi_rel} still contains {stale!r}"

    # Posts: post sidebar heading, chips and aria labels in each language.
    en_post = _built(built_site, "/2022/10/27/brewing-vietnamese-coffee.html")
    vi_post = _built(built_site, "/vi/2022/10/27/cach-pha-ca-phe.html")
    assert 'class="post-sidebar__heading">Topics</h2>' in en_post
    assert 'class="post-sidebar__heading">Chủ đề</h2>' in vi_post
    assert "Post topics" in en_post and "Chủ đề của bài viết" in vi_post
    en_post_chips = dict((h, l.strip()) for h, l in _topic_chips(en_post))
    vi_post_chips = dict((h, l.strip()) for h, l in _topic_chips(vi_post))
    assert en_post_chips.get("/topics/life/") == "Life"
    assert vi_post_chips.get("/vi/topics/doi-song/") == "Đời sống"
    assert all(href.startswith("/topics/") for href in en_post_chips)
    assert all(href.startswith("/vi/topics/") for href in vi_post_chips)

    # 404 links to the topic indexes with the reader wording.
    not_found = _built(built_site, "/404.html")
    assert '<a href="/topics/">Topics</a>' in not_found
    assert '<a href="/vi/topics/">Chủ đề</a>' in not_found
    assert "/tags/" not in not_found and "/vi/tags/" not in not_found

    # Index meta descriptions carry topic/chủ đề wording (existing copy).
    en_desc = re.search(
        r'<meta name="description" content="([^"]*)"', en_index
    )
    vi_desc = re.search(
        r'<meta name="description" content="([^"]*)"', vi_index
    )
    assert en_desc and "topic" in en_desc.group(1).lower()
    assert vi_desc and "chủ đề" in vi_desc.group(1).lower()


def test_topic_pages_have_no_legacy_rel_tag_or_old_selectors(built_site):
    checked = [
        "/index.html",
        "/vi/index.html",
        "/topics/index.html",
        "/vi/topics/index.html",
        "/topics/life/index.html",
        "/vi/topics/doi-song/index.html",
        "/2022/10/27/brewing-vietnamese-coffee.html",
        "/vi/2022/10/27/cach-pha-ca-phe.html",
    ]
    old_class_re = re.compile(
        r"\b(?:tag-chip|tag-chip-list|tag-index|tag-page|sidebar-tag|sidebar-tags|layout-tag)\b"
    )
    for rel in checked:
        html_text = _built(built_site, rel)
        assert "rel=\"tag\"" not in html_text, f"{rel} still carries rel=\"tag\""
        assert not old_class_re.search(html_text), (
            f"{rel} still uses an old tag selector: "
            f"{old_class_re.search(html_text).group(0)}"
        )
        assert 'href="/tags/' not in html_text
        assert 'href="/vi/tags/' not in html_text
        assert "topic-chip" in html_text, f"{rel} has no topic chips"
    for rel in (
        "/topics/life/index.html",
        "/vi/topics/doi-song/index.html",
    ):
        html_text = _built(built_site, rel)
        assert 'class="layout-topic"' in html_text
        assert 'class="topic-page"' in html_text
        assert 'class="sidebar-topics"' in html_text
        assert 'class="sidebar-topic"' in html_text
    for rel in ("/topics/index.html", "/vi/topics/index.html"):
        html_text = _built(built_site, rel)
        assert 'class="topic-index"' in html_text
    for rel in (
        "/2022/10/27/brewing-vietnamese-coffee.html",
        "/vi/2022/10/27/cach-pha-ca-phe.html",
    ):
        html_text = _built(built_site, rel)
        assert 'class="topic-chip-list"' in html_text
        assert 'class="post-sidebar"' in html_text

    css = _built(built_site, "/assets/css/style.css")
    for old in (".tag-chip", ".tag-index", ".tag-page", ".sidebar-tag", ".layout-tag"):
        assert old not in css, f"compiled CSS still carries {old}"
    for new in (".topic-chip", ".topic-index", ".topic-page", ".sidebar-topic", ".layout-topic"):
        assert new in css, f"compiled CSS is missing {new}"


@pytest.mark.static
def test_no_granular_tag_input_cloud_or_second_taxonomy():
    templates = [
        REPO_ROOT / "topics.md",
        REPO_ROOT / "vi" / "topics.md",
    ]
    templates += sorted((REPO_ROOT / "_layouts").glob("*.html"))
    templates += sorted((REPO_ROOT / "_includes").glob("*.html"))
    forbidden_collection = re.compile(
        r"\b(?:site|page|post|include\.post)\.(?:tags|categories)\b"
    )
    for path in templates:
        text = _read(path)
        rel = path.relative_to(REPO_ROOT).as_posix()
        match = forbidden_collection.search(text)
        assert not match, f"{rel} reads the legacy taxonomy collection {match.group(0)!r}"
        lower = text.lower()
        for needle in ("tag-cloud", "tagcloud", "tag cloud", "tag editor"):
            assert needle not in lower, f"{rel} ships a granular tag feature ({needle})"
        assert not re.search(r"<input[^>]*name=[\"']tags?[\"']", text, re.I), (
            f"{rel} ships a free-form tag input"
        )
    for path in sorted((REPO_ROOT / "assets" / "js").glob("*.js")):
        lower = _read(path).lower()
        for needle in ("tag-cloud", "tagcloud", "tag cloud", "tag editor"):
            assert needle not in lower, f"{path.name} ships a granular tag feature ({needle})"
