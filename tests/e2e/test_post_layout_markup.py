"""Static guard tests for the post-page layout and the topic pages.

Epic #44 ("UX layout: post page with secondary topic column + topic pages"):
#45 adds the two-column post page, #46 adds ``/topics/<topic>/``, #47 reuses
the same chips on the home post list.

Bilingual (#93): English lives in ``_posts``/``topics``/``topics.md`` (``/``,
``/topics/``), Vietnamese in ``_vi_posts``/``vi/topics``/``vi/topics.md``
(``/vi/``, ``/vi/topics/``). Every guard below covers both languages.

These run without a browser and fail fast when the templates drift:

- ``_layouts/post.html`` must keep the two-column structure (main = post,
  secondary = the post's topics) and the comments gating that
  ``tests/e2e`` browser tests rely on.
- ``_includes/post-topics.html`` must link every chip to ``/topics/<topic>/`` on
  English pages and ``/vi/topics/<topic>/`` on Vietnamese ones, and stay the
  single source of the chip markup (the home list may only pass the
  extra-class parameter added for #47).
- ``_layouts/home.html`` must render those chips per list item, after the
  date/title/excerpt, without forking the include.
- Every topic used by a *published* post must have a topic page in its own
  language (``topics/<topic>.md`` / ``vi/topics/<topic>.md``) whose front matter
  declares the same topic and permalink, so a topic chip can never 404.
- ``topics.md`` / ``vi/topics.md`` (the ``/topics/`` / ``/vi/topics/`` indexes) and
  ``_layouts/topic.html`` must stay in sync with those topic pages.
"""

import re
from pathlib import Path

import conftest
import pytest
import yaml

pytestmark = pytest.mark.static

REPO_ROOT = Path(__file__).resolve().parents[2]
POST_LAYOUT = REPO_ROOT / "_layouts" / "post.html"
HOME_LAYOUT = REPO_ROOT / "_layouts" / "home.html"
BASE_LAYOUT = REPO_ROOT / "_layouts" / "base.html"
TOPIC_LAYOUT = REPO_ROOT / "_layouts" / "topic.html"
POST_TOPICS_INCLUDE = REPO_ROOT / "_includes" / "post-topics.html"
POST_CARD_INCLUDE = REPO_ROOT / "_includes" / "post-card.html"
TOPICS_INDEX = REPO_ROOT / "topics.md"
TOPIC_PAGES_DIR = REPO_ROOT / "topics"
VI_TOPICS_INDEX = REPO_ROOT / "vi" / "topics.md"
VI_TOPIC_PAGES_DIR = REPO_ROOT / "vi" / "topics"
POSTS_DIR = REPO_ROOT / "_posts"
VI_POSTS_DIR = REPO_ROOT / "_vi_posts"

PILLARS = ["backend-production", "ai-agent", "linux-tooling", "doi-song"]

TOPIC_LABELS = REPO_ROOT / "_data" / "topic_labels.yml"

FRONT_MATTER_RE = re.compile(r"\A---\s*\n(.*?)\n---\s*\n", re.S)


def _read(path):
    return path.read_text(encoding="utf-8")


def _front_matter(path):
    match = FRONT_MATTER_RE.match(_read(path))
    return match.group(1) if match else ""


def _front_matter_topics(front_matter):
    inline = re.search(r"^topics:\s*\[(.*?)\]", front_matter, re.M)
    if inline:
        return [t.strip().strip("'\"") for t in inline.group(1).split(",") if t.strip()]

    block = re.search(r"^topics:\s*\n((?:[ \t]*-[ \t]*.+?\n)+)", front_matter, re.M)
    if block:
        return [
            line.strip()[1:].strip().strip("'\"")
            for line in block.group(1).splitlines()
            if line.strip()
        ]
    return []


def _published_post_topics(posts_dir):
    """Topic list per published post in ``posts_dir``, as ``(post_name, topics)``."""
    posts = []
    for path in sorted(posts_dir.glob("*.md")):
        front_matter = _front_matter(path)
        if re.search(r"^published:\s*false\s*$", front_matter, re.M):
            continue
        topics = _front_matter_topics(front_matter)
        if topics:
            posts.append((path.name, topics))
    return posts


def _topic_pages(topic_pages_dir):
    return {
        path.stem: _front_matter(path) for path in sorted(topic_pages_dir.glob("*.md"))
    }


def _topic_labels():
    """The single source of truth for topic labels/slugs (#129)."""
    assert TOPIC_LABELS.is_file(), "_data/topic_labels.yml is missing"
    return yaml.safe_load(TOPIC_LABELS.read_text(encoding="utf-8")) or {}


def _canonical_topic_keys(topic_pages_dir):
    """Canonical topic keys served by a topic-page directory (via `topic:`).

    File names are localized URL slugs (#129: `topics/life.md` serves the
    canonical `doi-song` key), so the front matter — not the stem — decides
    which key a page serves.
    """
    keys = set()
    for path in sorted(topic_pages_dir.glob("*.md")):
        match = re.search(r"^topic:\s*(.+?)\s*$", _front_matter(path), re.M)
        if match:
            keys.add(match.group(1))
    return keys


# --- post layout (#45) -----------------------------------------------------


def test_post_layout_is_two_column():
    html = _read(POST_LAYOUT)
    assert 'class="post-layout"' in html
    assert 'class="post-main"' in html
    assert '<aside class="post-sidebar"' in html
    # The post itself stays the main column.
    assert '<div class="post-content e-content" itemprop="articleBody">' in html


def test_post_sidebar_renders_the_posts_topics():
    html = _read(POST_LAYOUT)
    assert "post_topics = page.topics" in html
    assert "include post-topics.html" in html
    # No topics -> no empty sidebar box.
    assert "post_topics.size > 0" in html


def test_post_sidebar_lists_posts_sharing_any_topic():
    html = _read(POST_LAYOUT)
    # #343: the related list is the union over ALL of the post's topics, not
    # the first one — no `primary_topic` / `post_topics.first` may remain.
    assert "primary_topic" not in html
    assert "post_topics.first" not in html
    # Each topic contributes its language's posts; English from `site.posts`,
    # Vietnamese via a nil-safe `site.vi_posts` filter on the loop variable.
    assert "for rel_topic in post_topics" in html
    assert '"rel_post.topics contains rel_topic"' in html
    assert "site.tags[" not in html
    assert "rel_union" in html and "concat" in html
    # Ordering rule (#343): newest first across the union, same-date ties
    # broken by URL, de-duplicated so a two-topic post renders once.
    assert 'sort: "url"' in html
    assert 'sort: "date"' in html
    assert "reverse" in html
    assert "push: rel_post" in html
    assert 'class="related-posts"' in html
    # The current post must not list itself.
    assert "other.url != page.url" in html


def test_post_layout_keeps_comments_outside_the_grid():
    html = _read(POST_LAYOUT)
    aside_end = html.index("</aside>")
    grid_end = html.index("</div>", aside_end)  # closes .post-layout
    comments = html.index("comments_provider = site.comments.provider")
    assert aside_end < grid_end < comments, "comments must stay full width, outside the grid"
    # Comments gating stays intact (also guarded by test_comments_markup.py).
    assert "jekyll.environment == 'production'" in html
    assert "page.comments == false" in html
    assert "include comments.html" in html


def test_base_layout_exposes_the_layout_name_for_styling():
    html = _read(BASE_LAYOUT)
    assert 'class="layout-{{ page.layout | default: ' in html


def test_custom_styles_define_the_two_column_grid():
    scss = conftest.custom_styles_text()
    # Both grid declarations must guard the track with minmax(0, ...): plain
    # `1fr` means minmax(auto, 1fr), so a long unbreakable run can widen the
    # column (and the document) past a 375px viewport on phones.
    assert "grid-template-columns: minmax(0, 1fr) $post-sidebar-width;" in scss
    assert "$post-sidebar-width: 240px;" in scss
    # Single column below the desktop breakpoint.
    assert "grid-template-columns: minmax(0, 1fr);" in scss
    assert "grid-template-columns: 1fr;" not in scss
    # The extra width belongs to the post content wrapper only; a bare
    # `.layout-post .wrapper` also matches the header/footer wrappers.
    assert ".layout-post main .wrapper" in scss
    assert "$two-column-breakpoint: 960px;" in scss
    assert "min-width: $two-column-breakpoint" in scss


# --- topic chips + topic pages (#46) --------------------------------------


def test_post_topics_include_links_every_chip_to_its_topic_page():
    html = _read(POST_TOPICS_INCLUDE)
    assert "include.topics" in html
    assert "topic-chip" in html
    # One base per language (#93): English chips to `/topics/<slug>/`,
    # Vietnamese chips to `/vi/topics/<slug>/`, via a single variable.
    # Labels and slugs resolve per language through the shared
    # `_includes/topic-label.html` partial (#129, #175), so the chip links the
    # topic page of the current language.
    assert "chips_base | append: chip_slug | append: '/'" in html
    assert "chips_base = '/topics/'" in html
    assert "chips_base = '/vi/topics/'" in html
    assert "include topic-label.html" in html
    assert "key=topic" in html
    assert "lang=chips_lang" in html
    assert "site.data.topic_labels" not in html
    assert "chip_label" in html
    assert "relative_url" in html
    assert 'rel=' + '"tag"' not in html


def test_topic_layout_lists_posts_for_page_topic():
    html = _read(TOPIC_LAYOUT)
    assert "topic_name = page.topic" in html
    assert '"topic_post.topics contains topic_name"' in html
    assert "site.tags[" not in html
    assert "site.vi_posts" in html
    assert 'class="post-list"' in html
    # The chips and the back link stay inside the page's language (#93).
    assert "topic_base = '/topics/'" in html
    assert "topic_base = '/vi/topics/'" in html
    assert "topic_base | relative_url" in html
    # The heading and the intro chip read the label/slug for the page's
    # language through the shared `_includes/topic-label.html` partial
    # (#129, #175).
    assert "include topic-label.html" in html
    assert "key=topic_name" in html
    assert "lang=topic_lang" in html
    assert "site.data.topic_labels" not in html
    assert "topic_base | append: topic_slug" in html
    assert "show_topics=false" in html
    assert 'rel=' + '"tag"' not in html


def test_every_published_post_topic_has_a_topic_page():
    for posts_dir, topic_pages_dir in (
        (POSTS_DIR, TOPIC_PAGES_DIR),
        (VI_POSTS_DIR, VI_TOPIC_PAGES_DIR),
    ):
        keys = _canonical_topic_keys(topic_pages_dir)
        for post_name, topics in _published_post_topics(posts_dir):
            for topic in topics:
                assert topic in keys, (
                    f"{post_name} uses topic '{topic}' with no topic page "
                    f"declaring `topic: {topic}` under "
                    f"{topic_pages_dir.relative_to(REPO_ROOT)}/"
                )


def test_published_post_topics_are_declared_in_topic_labels():
    """Post topics must be declared in `_data/topic_labels.yml` (#344): pillars
    and non-pillar topics alike render on the data-driven indexes, so the
    data file — not the pillar list — is the closed world."""
    labels = _topic_labels()
    for posts_dir in (POSTS_DIR, VI_POSTS_DIR):
        for post_name, topics in _published_post_topics(posts_dir):
            assert set(topics) <= set(labels), (
                f"{post_name} uses topics missing from topic_labels.yml: "
                f"{sorted(set(topics) - set(labels))}"
            )


def test_topic_pages_declare_the_matching_topic_and_permalink():
    labels = _topic_labels()
    for topic_pages_dir, slug_key, base in (
        (TOPIC_PAGES_DIR, "slug_en", "/topics/"),
        (VI_TOPIC_PAGES_DIR, "slug_vi", "/vi/topics/"),
    ):
        seen = set()
        for stem, front_matter in _topic_pages(topic_pages_dir).items():
            rel = f"{topic_pages_dir.relative_to(REPO_ROOT)}/{stem}.md"
            topic = re.search(r"^topic:\s*(.+?)\s*$", front_matter, re.M)
            assert topic, f"{rel} must declare a canonical `topic:`"
            key = topic.group(1)
            assert key in labels, f"{rel} serves a topic missing from topic_labels.yml: {key}"
            # Non-pillar topics may ship their own pages too (#344); every
            # page still declares a canonical key from the data file.
            # The permalink is the *localized* slug (#129: `doi-song` lives
            # at `/topics/life/` in English, `/vi/topics/doi-song/` in Vietnamese).
            expected = f"{base}{labels[key][slug_key]}/"
            assert re.search(
                rf"^permalink:\s*{re.escape(expected)}\s*$",
                front_matter,
                re.M,
            ), f"{rel} must declare `permalink: {expected}`"
            assert re.search(r"^layout:\s*topic\s*$", front_matter, re.M)
            seen.add(key)
        assert seen >= set(PILLARS), (
            f"{topic_pages_dir.relative_to(REPO_ROOT)}/ must serve every pillar: "
            f"missing {sorted(set(PILLARS) - seen)}"
        )


def test_topics_index_is_data_driven_not_a_hardcoded_list():
    """The indexes iterate the topic collections (#344): no hardcoded pillar
    array may return, or new topics would never reach the index."""
    for topics_index, topic_pages_dir, base in (
        (TOPICS_INDEX, TOPIC_PAGES_DIR, "/topics/"),
        (VI_TOPICS_INDEX, VI_TOPIC_PAGES_DIR, "/vi/topics/"),
    ):
        index = _read(topics_index)
        rel_index = topics_index.relative_to(REPO_ROOT)

        assert "backend-production,ai-agent,linux-tooling,doi-song" not in index, (
            f"{rel_index} must not hardcode the pillar array (#344)"
        )
        assert 'assign pillars = "' not in index, (
            f"{rel_index} must not assign a hardcoded pillar list"
        )
        # The index still builds chip labels/URLs from the loop variable via
        # `_data/topic_labels.yml` (#129), so canonical keys render as
        # localized slugs.
        assert "site.data.topic_labels" in index
        assert f"'{base}' | append:" in index and "append: '/'" in index
        # Pillars render in `order` first; the rest follow under a "More
        # topics" group sorted by the localized label.
        assert "order" in index
        assert "More topics" in index or "Chủ đề khác" in index
        # Every topic page stays reachable: its canonical key flows through
        # the loop variable into the localized link.
        for key in _canonical_topic_keys(topic_pages_dir):
            assert key in _topic_labels(), (
                f"{rel_index} cannot link {key}: missing from topic_labels.yml"
            )


def test_permalinks_of_generated_topic_pages_are_unique():
    permalinks = []
    for topic_pages_dir in (TOPIC_PAGES_DIR, VI_TOPIC_PAGES_DIR):
        for stem, front_matter in _topic_pages(topic_pages_dir).items():
            match = re.search(r"^permalink:\s*(.+?)\s*$", front_matter, re.M)
            assert match, (
                f"{topic_pages_dir.relative_to(REPO_ROOT)}/{stem}.md "
                "must declare a permalink"
            )
            permalinks.append(match.group(1))
    # One page per topic per language (#344 allows non-pillar pages too, so
    # the count follows the topic-page directories, not the pillar list).
    expected = sum(1 for _ in _topic_pages(TOPIC_PAGES_DIR)) + sum(
        1 for _ in _topic_pages(VI_TOPIC_PAGES_DIR)
    )
    assert len(permalinks) == len(set(permalinks)) == expected


# --- home list chips (#47) -------------------------------------------------


def test_post_topics_include_takes_an_optional_extra_class():
    html = _read(POST_TOPICS_INCLUDE)
    # #47 varies the chips' spacing from the home list, so the include takes a
    # class instead of the layout forking the chip markup.
    assert "extra_class = include.class" in html
    assert 'class="topic-chip-list{% if extra_class != ' in html
    # The chips themselves stay identical for every caller.
    assert '<a class="topic-chip" href="' in html
    assert 'rel=' + '"tag"' not in html


def test_home_list_renders_the_shared_topic_chips():
    # The card lives in the shared include (#293): the home layout only
    # renders it.
    html = _read(HOME_LAYOUT)
    assert "include post-card.html" in html
    # No forked chip markup: the chips come from the shared include.
    assert "include post-topics.html" not in html
    assert 'class="topic-chip"' not in html
    assert "'/topics/' | append" not in html
    card = _read(POST_CARD_INCLUDE)
    assert "include post-topics.html" in card
    assert "topics=include.post.topics" in card
    assert 'class="topic-chip-list--home"' in card


def test_home_list_chips_come_after_the_excerpt_inside_the_item():
    card = _read(POST_CARD_INCLUDE)
    excerpt = card.index("{{ include.post.excerpt }}")
    chips = card.index("include post-topics.html")
    item_end = card.index("</li>")
    # Date/title/excerpt stay where they were; the chips are appended last.
    assert excerpt < chips < item_end
    # The include itself renders nothing without topics, so untopiced posts keep
    # the original spacing.
    assert "chips.size > 0" in _read(POST_TOPICS_INCLUDE)


def test_custom_styles_keep_the_home_chip_variant_to_spacing():
    scss = conftest.custom_styles_text()
    assert "ul.topic-chip-list--home" in scss
    # The variant may only adjust spacing; the chip look is shared with the
    # post sidebar (#45) and the topic pages (#46).
    assert ".topic-chip--home" not in scss
    assert "flex-wrap: wrap" in scss
