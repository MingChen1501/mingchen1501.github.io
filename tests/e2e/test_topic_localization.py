"""Localized lifestyle topic (#129).

Owner decision: topic labels/URLs follow the page language. The lifestyle
pillar is `/topics/life/` with label "Life" on English pages and stays
`/vi/topics/doi-song/` with label "Đời sống" on Vietnamese ones; the old
`/tags/doi-song/` redirects permanently to `/topics/life/`. Technical topics
(`backend-production`, `ai-agent`, `linux-tooling`) keep the same slug and
English label in both languages. Post front matter keeps the canonical
`doi-song` key — only display labels and the EN topic-page permalink change.

Static guards (no Ruby) cover the source contract; build guards (need Ruby,
no browser) cover the emitted site.
"""

from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
from pathlib import Path

import pytest
import yaml

REPO_ROOT = Path(__file__).resolve().parents[2]
TOPIC_LABELS = REPO_ROOT / "_data" / "topic_labels.yml"
SITE_URL = "https://mingchen.id.vn"

TECHNICAL_TOPICS = ["backend-production", "ai-agent", "linux-tooling"]
TECHNICAL_LABELS = {
    "backend-production": "Backend Production",
    "ai-agent": "AI Agent",
    "linux-tooling": "Linux Tooling",
}

FRONT_MATTER_RE = re.compile(r"\A---\s*\n(.*?)\n---\s*\n", re.S)


def _read(path):
    return path.read_text(encoding="utf-8")


def _front_matter(path):
    match = FRONT_MATTER_RE.match(_read(path))
    return match.group(1) if match else ""


def _value(block, key):
    match = re.search(rf"^{key}:[ \t]*(.+?)[ \t]*$", block, re.M)
    if not match:
        return None
    value = match.group(1)
    if len(value) > 1 and value[0] == value[-1] and value[0] in "\"'":
        value = value[1:-1]
    return value


def _topic_labels():
    assert TOPIC_LABELS.is_file(), "_data/topic_labels.yml is missing"
    return yaml.safe_load(TOPIC_LABELS.read_text(encoding="utf-8")) or {}


def _file_for(site_dir, url):
    """Map a site URL onto the file that serves it inside the built site."""
    path = url[len(SITE_URL):] if url.startswith(SITE_URL) else url
    if path in ("", "/"):
        return site_dir / "index.html"
    path_clean = path.lstrip("/")
    if path_clean.endswith("/"):
        return site_dir / path_clean / "index.html"
    if (site_dir / path_clean).suffix == "":
        return site_dir / path_clean / "index.html"
    return site_dir / path_clean


def _post_url(path):
    """Built URL of a published post source."""
    if path.parent == REPO_ROOT / "_posts":
        slug = re.sub(r"^\d{4}-\d{2}-\d{2}-", "", path.stem)
        return f"/{path.stem[:10].replace('-', '/')}/{slug}.html"
    date = (_value(_front_matter(path), "date") or "")[:10]
    return f"/vi/{date.replace('-', '/')}/{path.stem}.html"


def _post_topics(front_matter):
    inline = re.search(r"^topics:\s*\[(.*?)\]", front_matter, re.M)
    if inline:
        return [
            t.strip().strip("'\"")
            for t in inline.group(1).split(",")
            if t.strip()
        ]
    block = re.search(r"^topics:\s*\n((?:[ \t]*-[ \t]*.+?\n)+)", front_matter, re.M)
    if block:
        return [
            line.strip()[1:].strip().strip("'\"")
            for line in block.group(1).splitlines()
            if line.strip()
        ]
    return []


def _post_with_topic(posts_dir, topic):
    for path in sorted(posts_dir.glob("*.md")):
        front_matter = _front_matter(path)
        if _value(front_matter, "published") == "false":
            continue
        if topic in _post_topics(front_matter):
            return path
    raise AssertionError(f"no published post with topic {topic!r} in {posts_dir}")


# --- static guards (no Ruby, no browser) -----------------------------------


@pytest.mark.static
def test_topic_labels_is_the_single_source_of_truth():
    labels = _topic_labels()
    assert set(TECHNICAL_TOPICS + ["doi-song"]) <= set(labels), (
        f"topic_labels.yml lost a topic: missing "
        f"{sorted(set(TECHNICAL_TOPICS + ['doi-song']) - set(labels))}"
    )
    for key, entry in labels.items():
        for field in ("en", "vi", "slug_en", "slug_vi"):
            assert entry.get(field), f"topic_labels.yml[{key}] is missing `{field}`"
    # Technical topics keep the same slug and the English label in both.
    for key in TECHNICAL_TOPICS:
        assert labels[key]["en"] == labels[key]["vi"] == TECHNICAL_LABELS[key], (
            f"technical topic {key} must keep its English label in both languages"
        )
        assert labels[key]["slug_en"] == labels[key]["slug_vi"] == key, (
            f"technical topic {key} must keep its slug in both languages"
        )
    # The lifestyle pillar is localized.
    assert labels["doi-song"]["en"] == "Life"
    assert labels["doi-song"]["slug_en"] == "life"
    assert labels["doi-song"]["vi"] == "Đời sống"
    assert labels["doi-song"]["slug_vi"] == "doi-song"


@pytest.mark.static
def test_english_life_page_replaces_doi_song_with_a_redirect():
    assert not (REPO_ROOT / "topics" / "doi-song.md").is_file(), (
        "topics/doi-song.md must go — the English page is topics/life.md"
    )
    life = REPO_ROOT / "topics" / "life.md"
    assert life.is_file(), "topics/life.md is missing"
    front_matter = _front_matter(life)
    assert _value(front_matter, "layout") == "topic"
    assert _value(front_matter, "lang") == "en"
    assert _value(front_matter, "ref") == "topic-doi-song", (
        "the EN page keeps ref topic-doi-song so hreflang still pairs it "
        "with the Vietnamese page"
    )
    assert _value(front_matter, "topic") == "doi-song", (
        "the canonical post topic key stays doi-song"
    )
    assert _value(front_matter, "permalink") == "/topics/life/"
    assert _value(front_matter, "title") == "Topic: Life"
    assert "/tags/doi-song/" in front_matter, (
        "topics/life.md must redirect_from the old /tags/doi-song/"
    )
    assert "/tags/life/" in front_matter, (
        "topics/life.md must redirect_from the old /tags/life/"
    )


@pytest.mark.static
def test_vietnamese_doi_song_page_keeps_slug_with_localized_title():
    page = REPO_ROOT / "vi" / "topics" / "doi-song.md"
    assert page.is_file(), "vi/topics/doi-song.md is missing"
    front_matter = _front_matter(page)
    assert _value(front_matter, "layout") == "topic"
    assert _value(front_matter, "topic") == "doi-song"
    assert _value(front_matter, "ref") == "topic-doi-song"
    assert _value(front_matter, "permalink") == "/vi/topics/doi-song/"
    assert _value(front_matter, "title") == "Chủ đề: Đời sống"


@pytest.mark.static
def test_post_taxonomy_keeps_the_canonical_doi_song_key():
    """Front matter keeps the canonical key: posts still declare `doi-song`,
    never the localized `life` slug."""
    for posts_dir in (REPO_ROOT / "_posts", REPO_ROOT / "_vi_posts"):
        for path in sorted(posts_dir.glob("*.md")):
            front_matter = _front_matter(path)
            if _value(front_matter, "published") == "false":
                continue
            topics = _post_topics(front_matter)
            assert "life" not in topics, (
                f"{path.name} must keep the canonical `doi-song` key, not `life`"
            )


@pytest.mark.static
def test_topic_label_partial_is_the_single_source_of_truth():
    """The label/slug resolution lives once in `_includes/topic-label.html`
    (#175); the three chip/pillar/sidebar call sites go through it instead
    of re-resolving `site.data.topic_labels` themselves."""
    partial = REPO_ROOT / "_includes" / "topic-label.html"
    assert partial.is_file(), "_includes/topic-label.html is missing"
    source = _read(partial)
    assert "site.data.topic_labels" in source, (
        "_includes/topic-label.html must read labels from _data/topic_labels.yml"
    )
    for field in ("en", "vi", "slug_en", "slug_vi"):
        assert field in source, f"_includes/topic-label.html must resolve `{field}`"
    # Unknown keys degrade to the canonical key in both languages.
    assert source.count("default: include.key") >= 4, (
        "_includes/topic-label.html must fall back to the canonical key for "
        "label and slug in both languages"
    )
    for path in (
        REPO_ROOT / "_includes" / "post-topics.html",
        REPO_ROOT / "_layouts" / "topic.html",
        REPO_ROOT / "_includes" / "site-sidebar.html",
    ):
        html = _read(path)
        assert "include topic-label.html" in html, (
            f"{path.relative_to(REPO_ROOT)} must use the shared topic-label partial"
        )
        assert "site.data.topic_labels" not in html, (
            f"{path.relative_to(REPO_ROOT)} must not resolve topic labels itself; "
            "use the shared topic-label partial"
        )


@pytest.mark.static
def test_topic_index_pages_keep_their_direct_label_read():
    """`topics.md`/`vi/topics.md` still read `_data/topic_labels.yml` directly:
    they also need `description_*`, which the shared partial does not return
    (out of scope for #175)."""
    for path in (
        REPO_ROOT / "topics.md",
        REPO_ROOT / "vi" / "topics.md",
    ):
        html = _read(path)
        assert "site.data.topic_labels" in html, (
            f"{path.relative_to(REPO_ROOT)} must read labels from "
            "_data/topic_labels.yml"
        )


# --- build guards (need Ruby; no browser) -----------------------------------


def _bundle():
    """Return the `bundle` executable, or None when Ruby is unavailable."""
    found = shutil.which("bundle")
    if found:
        return found
    for candidate in sorted(Path.home().glob(".gem/ruby/*/bin/bundle")):
        return str(candidate)
    return None


_RENDER_TOPIC_LABELS_RUBY = r"""
require 'json'
require 'liquid'
require 'yaml'
labels = YAML.load_file('_data/topic_labels.yml')
src = File.read('_includes/topic-label.html', encoding: 'utf-8')
tpl = Liquid::Template.parse(src + "\n{{ topic_label }}|{{ topic_slug }}")
results = JSON.parse(STDIN.read).map do |c|
  inc = { 'key' => c['key'] }
  inc['lang'] = c['lang'] if c.key?('lang')
  ctx = {
    'site' => { 'data' => { 'topic_labels' => labels }, 'lang' => c.fetch('site_lang', 'en') },
    'page' => c.key?('page_lang') ? { 'lang' => c['page_lang'] } : {},
    'include' => inc,
  }
  tpl.render!(ctx).lines.last.strip.split('|', 2)
end
puts JSON.generate(results)
"""


def _render_topic_labels(cases):
    """Render the real `_includes/topic-label.html` through Liquid (no full
    build) and return one `(label, slug)` pair per case."""
    bundle = _bundle()
    if bundle is None:
        pytest.skip(
            "`bundle` not found: the guards that need the real site need Ruby + "
            "`bundle install` (CI installs both in .github/workflows/e2e.yml)"
        )
    env = dict(os.environ)
    # `bundle` may have been found in a user gem directory that is not on PATH
    # (common for non-login shells); `bundle exec` needs it to resolve `ruby`.
    env["PATH"] = os.pathsep.join(
        [str(Path(bundle).parent), env.get("PATH", "")]
    ).rstrip(os.pathsep)
    proc = subprocess.run(
        [bundle, "exec", "ruby", "-e", _RENDER_TOPIC_LABELS_RUBY],
        input=json.dumps(cases),
        cwd=str(REPO_ROOT),
        env=env,
        capture_output=True,
        text=True,
        timeout=120,
    )
    assert proc.returncode == 0, (
        "rendering _includes/topic-label.html through Liquid failed\n"
        f"--- stdout ---\n{proc.stdout}\n--- stderr ---\n{proc.stderr}"
    )
    try:
        return [tuple(pair) for pair in json.loads(proc.stdout.strip().splitlines()[-1])]
    except (ValueError, IndexError, TypeError) as exc:
        raise AssertionError(
            "could not parse the Liquid render output as JSON\n"
            f"--- stdout ---\n{proc.stdout}\n--- stderr ---\n{proc.stderr}"
        ) from exc


def test_topic_label_partial_renders_labels_and_falls_back_to_the_key():
    """The shared partial resolves every pillar in both languages and degrades
    unknown keys to the canonical key — the fallback the chips, topic pages and
    sidebar relied on before #175."""
    cases = [
        {"key": "doi-song", "lang": "en"},
        {"key": "doi-song", "lang": "vi"},
        {"key": "backend-production", "lang": "en"},
        {"key": "backend-production", "lang": "vi"},
        {"key": "ai-agent", "lang": "vi"},
        {"key": "linux-tooling", "lang": "en"},
        {"key": "mystery-topic", "lang": "en"},
        {"key": "mystery-topic", "lang": "vi"},
        {"key": "doi-song", "page_lang": "vi"},
        {"key": "doi-song"},
    ]
    assert _render_topic_labels(cases) == [
        ("Life", "life"),
        ("Đời sống", "doi-song"),
        ("Backend Production", "backend-production"),
        ("Backend Production", "backend-production"),
        ("AI Agent", "ai-agent"),
        ("Linux Tooling", "linux-tooling"),
        ("mystery-topic", "mystery-topic"),
        ("mystery-topic", "mystery-topic"),
        ("Đời sống", "doi-song"),
        ("Life", "life"),
    ]


def test_english_life_page_renders_and_old_url_redirects(built_site):
    life = built_site / "topics" / "life" / "index.html"
    assert life.is_file(), "/topics/life/ is missing from the build"
    html = life.read_text(encoding="utf-8")
    assert "http-equiv=\"refresh\"" not in html, "/topics/life/ must be a page, not a redirect"
    assert re.search(r"<h1 class=\"page-heading\">Life</h1>", html), (
        "/topics/life/ must head with the Life label"
    )
    assert "Topic: Life" in html, "/topics/life/ must carry the Life title"
    assert "doi-song" not in re.search(
        r"<h1.*?</h1>", html, re.S
    ).group(0), "the /topics/life/ heading must not leak the canonical key"

    old = built_site / "tags" / "doi-song" / "index.html"
    assert old.is_file(), "old URL /tags/doi-song/ is missing from the build (must redirect)"
    stub = old.read_text(encoding="utf-8")
    assert "http-equiv=\"refresh\"" in stub, (
        "/tags/doi-song/ must emit a redirect stub, not a page"
    )
    assert "/topics/life/" in stub, "/tags/doi-song/ must redirect to /topics/life/"

    old_life = built_site / "tags" / "life" / "index.html"
    assert old_life.is_file(), "old URL /tags/life/ is missing from the build (must redirect)"
    assert "/topics/life/" in old_life.read_text(encoding="utf-8")


def test_vietnamese_doi_song_page_renders_localized_label(built_site):
    page = built_site / "vi" / "topics" / "doi-song" / "index.html"
    assert page.is_file(), "/vi/topics/doi-song/ is missing from the build"
    html = page.read_text(encoding="utf-8")
    assert re.search(r"<h1 class=\"page-heading\">Đời sống</h1>", html), (
        "/vi/topics/doi-song/ must head with the Đời sống label"
    )
    assert "Chủ đề: Đời sống" in html, (
        "/vi/topics/doi-song/ must carry the Vietnamese topic title"
    )


def _chips(html):
    return [
        (text.strip(), href)
        for href, text in re.findall(
            r'<a class="topic-chip"[^>]*href="([^"]+)"[^>]*>(.*?)</a>', html
        )
    ]


def test_post_chips_link_the_topic_page_of_the_current_language(built_site):
    en_post = _post_with_topic(REPO_ROOT / "_posts", "doi-song")
    en_html = _file_for(built_site, _post_url(en_post)).read_text(encoding="utf-8")
    en_chips = dict((href, text) for text, href in _chips(en_html))
    assert en_chips.get("/topics/life/") == "Life", (
        f"the English post must chip Life -> /topics/life/: {_chips(en_html)}"
    )
    assert not any(
        href.startswith("/vi/") for _, href in _chips(en_html)
    ), "English post chips must not jump to /vi/"

    vi_post = _post_with_topic(REPO_ROOT / "_vi_posts", "doi-song")
    vi_html = _file_for(built_site, _post_url(vi_post)).read_text(encoding="utf-8")
    vi_chips = dict((href, text) for text, href in _chips(vi_html))
    assert vi_chips.get("/vi/topics/doi-song/") == "Đời sống", (
        "the Vietnamese post must chip Đời sống -> /vi/topics/doi-song/: "
        f"{_chips(vi_html)}"
    )
    assert not any(
        href.startswith("/topics/") and not href.startswith("/vi/")
        for _, href in _chips(vi_html)
    ), "Vietnamese post chips must not jump to the English topic pages"


def test_topic_hreflang_pairs_english_life_with_vietnamese_doi_song(built_site):
    en_html = (built_site / "topics" / "life" / "index.html").read_text(encoding="utf-8")
    alternates = dict(
        (hreflang, href)
        for hreflang, href in re.findall(
            r'<link rel="alternate" hreflang="([^"]+)" href="([^"]+)"', en_html
        )
    )
    assert alternates.get("en") == f"{SITE_URL}/topics/life/"
    assert alternates.get("vi") == f"{SITE_URL}/vi/topics/doi-song/"
    assert alternates.get("x-default") == f"{SITE_URL}/topics/life/"

    vi_html = (built_site / "vi" / "topics" / "doi-song" / "index.html").read_text(
        encoding="utf-8"
    )
    vi_alternates = dict(
        (hreflang, href)
        for hreflang, href in re.findall(
            r'<link rel="alternate" hreflang="([^"]+)" href="([^"]+)"', vi_html
        )
    )
    assert vi_alternates.get("en") == f"{SITE_URL}/topics/life/"
    assert vi_alternates.get("vi") == f"{SITE_URL}/vi/topics/doi-song/"


def test_sitemap_lists_life_and_not_the_old_url(built_site):
    sitemap = (built_site / "sitemap.xml").read_text(encoding="utf-8")
    assert f"{SITE_URL}/topics/life/" in sitemap, "the sitemap must list /topics/life/"
    assert f"{SITE_URL}/vi/topics/doi-song/" in sitemap, (
        "the sitemap must list /vi/topics/doi-song/"
    )
    locs = re.findall(r"<loc>(.*?)</loc>", sitemap)
    assert f"{SITE_URL}/tags/life/" not in locs
    assert f"{SITE_URL}/tags/doi-song/" not in locs, (
        "the sitemap must not list the old /tags/doi-song/"
    )


def test_technical_topics_are_unchanged_in_both_languages(built_site):
    for key, label in TECHNICAL_LABELS.items():
        for url, heading in (
            (f"/topics/{key}/", label),
            (f"/vi/topics/{key}/", label),
        ):
            built = _file_for(built_site, url)
            assert built.is_file(), f"{url} is missing from the build"
            html = built.read_text(encoding="utf-8")
            assert re.search(
                rf"<h1 class=\"page-heading\">{re.escape(heading)}</h1>", html
            ), f"{url} must head with the English label {label!r}"


def test_feeds_never_list_topic_page_urls(built_site):
    for rel in ("feed.xml", "vi/feed.xml"):
        feed = (built_site / rel).read_text(encoding="utf-8")
        for stale in (
            "/tags/doi-song/",
            "/tags/life/",
            "/topics/life/",
            "/vi/topics/",
        ):
            assert stale not in feed, f"/{rel} lists the topic URL {stale}"
