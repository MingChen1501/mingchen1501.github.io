"""Topic URL, front-matter, and redirect contract guard (#444, FR-12/NFR-8).

Owns the ADR-006 §3 URL map and the legacy `/tags/...` redirect contract:

- source contract: the new index and pillar pages declare
  `layout: page|topic`, `topic: <key>` (pillar pages), `ref: topic-<key>`,
  the localized permalink, and the exact `redirect_from` list from ADR-006;
- built site: every old URL renders the Pages-safe
  `jekyll-redirect-from` HTML stub (meta refresh 0 + canonical target)
  pointing at the exact language-correct new URL (including the legacy
  `/tags/doi-song/` -> `/topics/life/` alias); no chain/loop; the new
  pages are real content pages with no redirect meta and no `ref` on stubs;
- discovery: old redirect URLs never enter `sitemap.xml`, `llms.txt`, or
  either Atom feed; the new topic indexes and all four EN + four VI pillar
  pages are in the sitemap exactly once with matching `topic-<key>`
  alternates; `llms.txt` lists the two indexes and not pillar pages.
"""

from __future__ import annotations

import html
import re
import xml.etree.ElementTree as ET
from pathlib import Path

import pytest
import yaml

REPO_ROOT = Path(__file__).resolve().parents[2]
SITE_URL = "https://mingchen.id.vn"
SITEMAP_NS = "http://www.sitemaps.org/schemas/sitemap/0.9"
XHTML_NS = "http://www.w3.org/1999/xhtml"

FRONT_MATTER_RE = re.compile(r"\A---\s*\n(.*?)\n---\s*\n", re.S)

# ADR-006 §3: exact old -> new map (11 old URLs, language-correct targets).
OLD_TO_NEW = {
    "/tags/": "/topics/",
    "/vi/tags/": "/vi/topics/",
    "/tags/backend-production/": "/topics/backend-production/",
    "/tags/ai-agent/": "/topics/ai-agent/",
    "/tags/linux-tooling/": "/topics/linux-tooling/",
    "/tags/life/": "/topics/life/",
    "/tags/doi-song/": "/topics/life/",
    "/vi/tags/backend-production/": "/vi/topics/backend-production/",
    "/vi/tags/ai-agent/": "/vi/topics/ai-agent/",
    "/vi/tags/linux-tooling/": "/vi/topics/linux-tooling/",
    "/vi/tags/doi-song/": "/vi/topics/doi-song/",
}

# Explicit `redirect_from` declarations per new page (ADR-006 §3 "Declared on").
INDEX_PAGES = {
    "topics.md": {
        "lang": "en",
        "ref": "topics",
        "title": "Topics",
        "permalink": "/topics/",
        "redirect_from": ["/tags/"],
        "topic": None,
    },
    "vi/topics.md": {
        "lang": "vi",
        "ref": "topics",
        "title": "Chủ đề",
        "permalink": "/vi/topics/",
        "redirect_from": ["/vi/tags/"],
        "topic": None,
    },
}

PILLAR_PAGES = {
    "topics/backend-production.md": {
        "lang": "en",
        "topic": "backend-production",
        "ref": "topic-backend-production",
        "title": "Topic: Backend Production",
        "permalink": "/topics/backend-production/",
        "redirect_from": ["/tags/backend-production/"],
    },
    "topics/ai-agent.md": {
        "lang": "en",
        "topic": "ai-agent",
        "ref": "topic-ai-agent",
        "title": "Topic: AI Agent",
        "permalink": "/topics/ai-agent/",
        "redirect_from": ["/tags/ai-agent/"],
    },
    "topics/linux-tooling.md": {
        "lang": "en",
        "topic": "linux-tooling",
        "ref": "topic-linux-tooling",
        "title": "Topic: Linux Tooling",
        "permalink": "/topics/linux-tooling/",
        "redirect_from": ["/tags/linux-tooling/"],
    },
    "topics/life.md": {
        "lang": "en",
        "topic": "doi-song",
        "ref": "topic-doi-song",
        "title": "Topic: Life",
        "permalink": "/topics/life/",
        "redirect_from": ["/tags/life/", "/tags/doi-song/"],
    },
    "vi/topics/backend-production.md": {
        "lang": "vi",
        "topic": "backend-production",
        "ref": "topic-backend-production",
        "title": "Chủ đề: Backend Production",
        "permalink": "/vi/topics/backend-production/",
        "redirect_from": ["/vi/tags/backend-production/"],
    },
    "vi/topics/ai-agent.md": {
        "lang": "vi",
        "topic": "ai-agent",
        "ref": "topic-ai-agent",
        "title": "Chủ đề: AI Agent",
        "permalink": "/vi/topics/ai-agent/",
        "redirect_from": ["/vi/tags/ai-agent/"],
    },
    "vi/topics/linux-tooling.md": {
        "lang": "vi",
        "topic": "linux-tooling",
        "ref": "topic-linux-tooling",
        "title": "Chủ đề: Linux Tooling",
        "permalink": "/vi/topics/linux-tooling/",
        "redirect_from": ["/vi/tags/linux-tooling/"],
    },
    "vi/topics/doi-song.md": {
        "lang": "vi",
        "topic": "doi-song",
        "ref": "topic-doi-song",
        "title": "Chủ đề: Đời sống",
        "permalink": "/vi/topics/doi-song/",
        "redirect_from": ["/vi/tags/doi-song/"],
    },
}

NEW_URLS = set(OLD_TO_NEW.values())

# EN/VI pairs that must be in the sitemap with matching alternates.
TOPIC_PAIRS = [
    ("/topics/", "/vi/topics/"),
    ("/topics/backend-production/", "/vi/topics/backend-production/"),
    ("/topics/ai-agent/", "/vi/topics/ai-agent/"),
    ("/topics/linux-tooling/", "/vi/topics/linux-tooling/"),
    ("/topics/life/", "/vi/topics/doi-song/"),
]


def _front_matter(path):
    text = path.read_text(encoding="utf-8")
    match = FRONT_MATTER_RE.match(text)
    assert match, f"{path.relative_to(REPO_ROOT)} has no front matter"
    data = yaml.safe_load(match.group(1))
    assert isinstance(data, dict)
    return data


def _file_for(site_dir, url_path):
    if url_path in ("", "/"):
        return site_dir / "index.html"
    clean = url_path.lstrip("/")
    if clean.endswith("/"):
        return site_dir / clean / "index.html"
    candidate = site_dir / clean
    if candidate.is_dir():
        return candidate / "index.html"
    return candidate


def _norm_url(value):
    value = html.unescape(value.strip())
    if value.startswith(SITE_URL):
        value = value[len(SITE_URL):]
    if not value.startswith("/"):
        value = "/" + value
    return value


def _meta_refresh_target(html_text):
    tag = re.search(
        r'<meta[^>]*http-equiv=["\']refresh["\'][^>]*>', html_text, re.I
    )
    assert tag, "no meta refresh tag in redirect stub"
    content = re.search(
        r'content=["\']0;\s*url=([^"\']+)["\']', tag.group(0), re.I
    )
    assert content, f"meta refresh tag has no target: {tag.group(0)!r}"
    return _norm_url(content.group(1))


def _canonical(html_text):
    match = re.search(
        r'<link rel="canonical" href="([^"]+)"', html_text, re.I
    )
    assert match, "redirect stub has no canonical link"
    return _norm_url(match.group(1))


@pytest.mark.static
def test_topic_pages_declare_layout_topic_key_ref_and_redirect_from():
    # The old source directories/files are gone; only the new pages remain.
    for gone in (REPO_ROOT / "tags", REPO_ROOT / "vi" / "tags", REPO_ROOT / "tags.md", REPO_ROOT / "vi" / "tags.md"):
        assert not gone.exists(), f"{gone.relative_to(REPO_ROOT)} must be deleted after the move"

    seen_permalinks = set()
    seen_redirects = set()

    for rel, expected in INDEX_PAGES.items():
        data = _front_matter(REPO_ROOT / rel)
        assert data.get("layout") == "page", f"{rel} must keep layout: page"
        assert data.get("lang") == expected["lang"]
        assert data.get("ref") == expected["ref"]
        assert data.get("title") == expected["title"]
        assert data.get("permalink") == expected["permalink"]
        redirects = data.get("redirect_from") or []
        assert isinstance(redirects, list)
        assert redirects == expected["redirect_from"], f"{rel} redirect_from drifted"
        seen_permalinks.add(data["permalink"])
        seen_redirects.update(redirects)

    for rel, expected in PILLAR_PAGES.items():
        data = _front_matter(REPO_ROOT / rel)
        assert data.get("layout") == "topic", f"{rel} must declare layout: topic"
        assert data.get("lang") == expected["lang"]
        assert data.get("topic") == expected["topic"], f"{rel} topic key drifted"
        assert data.get("ref") == expected["ref"]
        assert data.get("title") == expected["title"]
        assert data.get("permalink") == expected["permalink"]
        redirects = data.get("redirect_from") or []
        assert isinstance(redirects, list)
        assert set(redirects) == set(expected["redirect_from"]), (
            f"{rel} redirect_from drifted: {redirects}"
        )
        seen_permalinks.add(data["permalink"])
        seen_redirects.update(redirects)

    assert seen_redirects == set(OLD_TO_NEW)
    assert seen_permalinks == NEW_URLS
    # Every old URL maps to exactly one new page, and no new page uses an old
    # path as its permalink (no loops).
    assert not (seen_permalinks & set(OLD_TO_NEW))
    for old in OLD_TO_NEW:
        declaring = [
            rel for rel, expected in {**INDEX_PAGES, **PILLAR_PAGES}.items()
            if old in expected["redirect_from"]
        ]
        assert len(declaring) == 1, f"{old} must be declared on exactly one page: {declaring}"


def test_old_topic_urls_are_redirect_stubs_to_exact_new_urls(built_site):
    for old, new in OLD_TO_NEW.items():
        stub = _file_for(built_site, old)
        assert stub.is_file(), f"old URL {old} is missing from the build (404)"
        html_text = stub.read_text(encoding="utf-8")
        assert _meta_refresh_target(html_text) == new, (
            f"{old} must redirect to the exact target {new}"
        )
        assert _canonical(html_text) == new, (
            f"{old} canonical must be the exact target {new}"
        )
        assert "class=\"topic-page\"" not in html_text
        assert "class=\"topic-index\"" not in html_text


def test_redirect_stubs_are_single_hop_and_new_pages_are_real(built_site):
    for old, new in OLD_TO_NEW.items():
        stub_html = _file_for(built_site, old).read_text(encoding="utf-8")
        target = _meta_refresh_target(stub_html)
        assert target == new
        assert target in NEW_URLS, f"{old} redirects to non-topic URL {target}"
        assert target not in OLD_TO_NEW, f"{old} chains to another redirect ({target})"
        assert target != old, f"{old} redirects to itself (loop)"
        assert "hreflang=" not in stub_html, (
            f"redirect stub {old} must carry no ref/alternates"
        )

    for new in NEW_URLS:
        page = _file_for(built_site, new)
        assert page.is_file(), f"new topic URL {new} is missing from the build"
        html_text = page.read_text(encoding="utf-8")
        assert "http-equiv=\"refresh\"" not in html_text, (
            f"new topic page {new} must be a real page, not a redirect"
        )
        assert 'id="main-stylesheet"' in html_text
        if new in ("/topics/", "/vi/topics/"):
            assert 'class="topic-index"' in html_text
            assert 'class="topic-chip"' in html_text
        else:
            assert 'class="topic-page"' in html_text
            assert 'class="page-heading"' in html_text


def test_old_redirect_urls_never_enter_sitemap_llms_or_feeds(built_site):
    files = [
        built_site / "sitemap.xml",
        built_site / "llms.txt",
        built_site / "feed.xml",
        built_site / "vi" / "feed.xml",
    ]
    for path in files:
        assert path.is_file(), f"{path.relative_to(built_site)} is missing"
        content = path.read_text(encoding="utf-8")
        for old in OLD_TO_NEW:
            assert old not in content, (
                f"{path.relative_to(built_site)} lists the legacy redirect URL {old}"
            )


def test_new_topic_indexes_and_pillar_pages_are_in_sitemap_with_alternates(built_site):
    sitemap_path = built_site / "sitemap.xml"
    root = ET.fromstring(sitemap_path.read_text(encoding="utf-8"))
    entries = {}
    locs = []
    for url in root.findall(f".//{{{SITEMAP_NS}}}url"):
        loc_el = url.find(f"{{{SITEMAP_NS}}}loc")
        assert loc_el is not None and loc_el.text
        loc = loc_el.text
        locs.append(loc)
        alternates = {}
        for link in url.findall(f"{{{XHTML_NS}}}link"):
            alternates[link.attrib["hreflang"]] = link.attrib["href"]
        entries[loc] = alternates
    assert len(locs) == len(set(locs)), "sitemap has duplicate <loc> entries"

    for en_url, vi_url in TOPIC_PAIRS:
        en_abs = f"{SITE_URL}{en_url}"
        vi_abs = f"{SITE_URL}{vi_url}"
        assert en_abs in entries, f"sitemap missing {en_abs}"
        assert vi_abs in entries, f"sitemap missing {vi_abs}"
        assert locs.count(en_abs) == 1 and locs.count(vi_abs) == 1
        for loc in (en_abs, vi_abs):
            alternates = entries[loc]
            assert alternates.get("en") == en_abs, f"{loc} EN alternate is {alternates}"
            assert alternates.get("vi") == vi_abs, f"{loc} VI alternate is {alternates}"
            assert alternates.get("x-default") == en_abs, (
                f"{loc} x-default must be the EN URL"
            )

    llms = (built_site / "llms.txt").read_text(encoding="utf-8")
    assert f"- {SITE_URL}/topics/:" in llms
    assert f"- {SITE_URL}/vi/topics/:" in llms
    for en_url, vi_url in TOPIC_PAIRS[1:]:
        assert f"- {SITE_URL}{en_url}:" not in llms, (
            f"llms.txt must not list pillar page {en_url}"
        )
        assert f"- {SITE_URL}{vi_url}:" not in llms, (
            f"llms.txt must not list pillar page {vi_url}"
        )
