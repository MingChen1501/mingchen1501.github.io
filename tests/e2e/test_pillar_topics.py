"""Curated pillar topics with a cap and data-driven topic indexes (#344).

Owner decision: the homepage sidebar topic list shows curated pillars only
(`pillar: true` in `_data/topic_labels.yml`), sorted by `order` and capped at
6 with an "All topics" / "Tất cả chủ đề" link to the topic index; the
`/topics/` and `/vi/topics/` indexes are data-driven — every topic with at least
one published post renders (pillars first by `order`, the rest under
"More topics" / "Chủ đề khác" sorted by the localized label), so new topics
arrive without template edits.

Static guards (no Ruby) cover the source contract; build guards (need Ruby,
no browser) cover the emitted indexes and sidebar, including two
throwaway-content builds that prove the index grows with a brand-new topic
and the sidebar cap binds at 6 pillars — the cap build additionally opens
at 375px and 320px phone widths to pin the no-overflow acceptance at the
maximum width.
"""

from __future__ import annotations

import re
import shutil
import subprocess
from pathlib import Path
from urllib.parse import urlparse

import conftest
import pytest
import yaml

import test_stylesheet_cache_version as _csv

REPO_ROOT = Path(__file__).resolve().parents[2]
TOPIC_LABELS = REPO_ROOT / "_data" / "topic_labels.yml"
SIDEBAR_INCLUDE = REPO_ROOT / "_includes" / "site-sidebar.html"
TOPIC_LABEL_PARTIAL = REPO_ROOT / "_includes" / "topic-label.html"
TOPICS_INDEX = REPO_ROOT / "topics.md"
VI_TOPICS_INDEX = REPO_ROOT / "vi" / "topics.md"

PILLAR_ORDER = {
    "backend-production": 1,
    "ai-agent": 2,
    "linux-tooling": 3,
    "doi-song": 4,
}

SIDEBAR_CAP = 6


def _read(path):
    return path.read_text(encoding="utf-8")


def _topic_labels():
    assert TOPIC_LABELS.is_file(), "_data/topic_labels.yml is missing"
    return yaml.safe_load(_read(TOPIC_LABELS)) or {}


# --- static guards (no Ruby, no browser) -----------------------------------


@pytest.mark.static
def test_topic_labels_declares_pillar_and_order_per_topic():
    labels = _topic_labels()
    assert set(PILLAR_ORDER) <= set(labels), (
        f"topic_labels.yml lost a pillar: missing {sorted(set(PILLAR_ORDER) - set(labels))}"
    )
    for key, entry in labels.items():
        assert isinstance(entry.get("pillar"), bool), (
            f"topic_labels.yml[{key}] must declare `pillar: true|false` (#344)"
        )
        assert isinstance(entry.get("order"), int), (
            f"topic_labels.yml[{key}] must declare an integer `order` (#344)"
        )
    # The four existing pillars keep their current presentation order.
    for key, order in PILLAR_ORDER.items():
        assert labels[key]["pillar"] is True, (
            f"topic_labels.yml[{key}] must stay a curated pillar"
        )
        assert labels[key]["order"] == order, (
            f"topic_labels.yml[{key}] must keep order {order}, "
            f"got {labels[key]['order']}"
        )
    # The fields are documented in the file header, not tribal knowledge.
    header = _read(TOPIC_LABELS).split("backend-production:")[0]
    assert "pillar" in header and "order" in header, (
        "_data/topic_labels.yml must document `pillar`/`order` in its header"
    )


@pytest.mark.static
def test_topic_label_partial_returns_curation_metadata():
    partial = _read(TOPIC_LABEL_PARTIAL)
    assert "topic_pillar" in partial, (
        "_includes/topic-label.html must return `topic_pillar` for the sidebar (#344)"
    )
    assert "topic_order" in partial, (
        "_includes/topic-label.html must return `topic_order` for the sidebar (#344)"
    )
    # Unknown keys degrade to non-pillar with the fallback order, so they
    # sort after every pillar and fall back to the localized label.
    assert re.search(r"topic_pillar.*\|\s*default:\s*false", partial), (
        "_includes/topic-label.html must default `topic_pillar` to false"
    )
    assert re.search(r"topic_order.*\|\s*default:\s*999", partial), (
        "_includes/topic-label.html must default `topic_order` to 999"
    )


@pytest.mark.static
def test_sidebar_renders_only_pillars_capped_at_six():
    html = _read(SIDEBAR_INCLUDE)
    # Pillar filter + order sort through the shared partial (the include
    # never reads `site.data.topic_labels` itself, #175).
    assert "topic_pillar == true" in html, (
        "the sidebar must keep only `pillar: true` topics (#344)"
    )
    assert "topic_order" in html, "the sidebar must sort pillars by `order` (#344)"
    assert "site.data.topic_labels" not in html
    assert f"limit: {SIDEBAR_CAP}" in html, (
        f"the sidebar pillar list must cap at {SIDEBAR_CAP} (#344)"
    )
    # The capped list always offers the way out to the full index.
    assert "All topics" in html, (
        'the sidebar must link "All topics" to the topic index (#344)'
    )
    assert "Tất cả chủ đề" in html, (
        'the sidebar must link "Tất cả chủ đề" to the topic index (#344)'
    )
    assert "sidebar-topics__all" in html
    assert "sidebar_topic_base | relative_url" in html
    # Exactly one entry point to the topic index (#378): the trailing footer
    # link. The heading is plain text (still an accessible name), so the
    # duplicate heading link — and its locale strings — are gone.
    assert "sidebar__heading-link" not in html, (
        "the sidebar topics heading must be plain text, not a second topic-index link (#378)"
    )
    assert "sidebar_all_link" not in html, (
        "the removed heading link's locale strings must not linger (#378)"
    )
    assert '<h2 class="sidebar__heading">{{ sidebar_topics_heading }}</h2>' in html, (
        "the sidebar topics heading must keep its accessible name without a link (#378)"
    )


@pytest.mark.static
def test_topic_indexes_are_data_driven_with_more_topics_group():
    for index, heading in (
        (TOPICS_INDEX, "More topics"),
        (VI_TOPICS_INDEX, "Chủ đề khác"),
    ):
        html = _read(index)
        rel = index.relative_to(REPO_ROOT)
        assert "backend-production,ai-agent,linux-tooling,doi-song" not in html, (
            f"{rel} must not hardcode the pillar array (#344)"
        )
        assert 'assign pillars = "' not in html, (
            f"{rel} must not assign a hardcoded pillar list"
        )
        assert "4 topics" not in html and "4 chủ đề" not in html, (
            f"{rel} must not claim a fixed topic count (#344)"
        )
        # Pillars iterate the collections in `order`; the rest follow under
        # the more-topics group sorted by the localized label.
        assert "order" in html
        assert heading in html, (
            f"{rel} must group non-pillar topics under {heading!r} (#344)"
        )
        # The copy promises the curated-first arrangement.
        assert "pillar" in html.lower()


# --- build guards (need Ruby; no browser) -----------------------------------


def _sidebar_topics(html):
    """`(label, href)` of the sidebar topic rows in render order."""
    section = re.search(
        r'<ul class="sidebar-topics">(.*?)</ul>\s*<a class="sidebar-topics__all"',
        html,
        re.S,
    )
    assert section, "the sidebar topic list is missing from the build"
    return re.findall(
        r'<span class="topic-chip">(.*?)</span>.*?'
        r'<a class="sidebar-topic__more" href="([^"]+)"',
        section.group(1),
        re.S,
    )


def _index_groups(html):
    """`(label, href)` per topic-index list in render order, plus headings."""
    lists = re.findall(r'<ul class="topic-index">(.*?)</ul>', html, re.S)
    chips = [
        re.findall(
            r'<a class="topic-chip"[^>]*href="([^"]+)"[^>]*>(.*?)</a>', ul, re.S
        )
        for ul in lists
    ]
    headings = re.findall(
        r'<h2 class="topic-index__subheading">(.*?)</h2>', html, re.S
    )
    return chips, headings


def _expected_pillar_labels(lang):
    labels = _topic_labels()
    field = "vi" if lang == "vi" else "en"
    ordered = sorted(PILLAR_ORDER, key=PILLAR_ORDER.__getitem__)
    return [labels[key][field] for key in ordered]


def test_sidebar_lists_pillars_in_order_with_all_topics_link(built_site):
    for rel, lang, base, all_topics in (
        ("index.html", "en", "/topics/", "All topics"),
        ("vi/index.html", "vi", "/vi/topics/", "Tất cả chủ đề"),
    ):
        html = (built_site / rel).read_text(encoding="utf-8")
        groups = _sidebar_topics(html)
        assert 0 < len(groups) <= SIDEBAR_CAP, (
            f"{rel}: the sidebar must list 1-{SIDEBAR_CAP} pillars, "
            f"got {len(groups)}"
        )
        assert [label for label, _ in groups] == _expected_pillar_labels(lang), (
            f"{rel}: the sidebar must list pillars in `order` "
            f"({[label for label, _ in groups]})"
        )
        for _, href in groups:
            assert href.startswith(base), (
                f"{rel}: sidebar topic link {href} escapes {base}"
            )
        assert f'href="{base}"' in html, (
            f"{rel}: the sidebar must link the topic index at {base}"
        )
        assert all_topics in html, (
            f"{rel}: the sidebar must offer the {all_topics!r} link (#344)"
        )
        # Exactly one topic-index entry point per sidebar (#378): the footer
        # link. The heading is plain text and each pillar row links its own
        # topic page (never the bare index), so only the footer's exact href
        # may match the index URL.
        topics_sections = [
            section
            for section in re.findall(
                r'<section class="sidebar__section">.*?</section>', html, re.S
            )
            if "sidebar-topics" in section
        ]
        assert len(topics_sections) == 1, (
            f"{rel}: the sidebar must render exactly one topics section, "
            f"got {len(topics_sections)}"
        )
        section_html = topics_sections[0]
        assert section_html.count(f'href="{base}"') == 1, (
            f"{rel}: the sidebar must link the topic index exactly once, "
            f"got {section_html.count(f'href=\"{base}\"')} (#378)"
        )
        assert "sidebar__heading-link" not in section_html, (
            f"{rel}: the sidebar topics heading must carry no link (#378)"
        )


def test_topic_indexes_list_pillars_in_order_without_more_group(built_site):
    labels = _topic_labels()
    for rel, lang, base in (
        ("topics/index.html", "en", "/topics/"),
        ("vi/topics/index.html", "vi", "/vi/topics/"),
    ):
        field = "vi" if lang == "vi" else "en"
        slug_field = "slug_vi" if lang == "vi" else "slug_en"
        html = (built_site / rel).read_text(encoding="utf-8")
        chips, headings = _index_groups(html)
        assert headings == [], (
            f"{rel}: with no non-pillar topics the more-topics group must stay "
            f"hidden, got {headings}"
        )
        assert len(chips) == 1, f"{rel}: expected a single pillar list"
        ordered = sorted(PILLAR_ORDER, key=PILLAR_ORDER.__getitem__)
        assert [(label, href) for href, label in chips[0]] == [
            (labels[key][field], f"{base}{labels[key][slug_field]}/")
            for key in ordered
        ], f"{rel}: the index must list pillars in `order` (#344)"


# --- throwaway-content builds: the index grows, the cap binds ------------


def _build_mutated_site(tmp_path, name, mutate):
    """Copy the repo, apply ``mutate(source)``, build it, return the dest."""
    bundle = conftest._bundle()
    if bundle is None:
        pytest.skip("`bundle` not found: this guard rebuilds the site with Ruby")
    source = tmp_path / f"{name}-src"
    destination = tmp_path / f"{name}-site"
    for path in (source, destination):
        if path.exists():
            shutil.rmtree(path)
    shutil.copytree(
        REPO_ROOT,
        source,
        ignore=shutil.ignore_patterns(
            ".git", "_site", ".jekyll-cache", ".sass-cache", ".bundle", "vendor",
            "tests", ".ao", ".opencode", "__pycache__", ".pytest_cache",
        ),
    )
    mutate(source)
    result = subprocess.run(
        [bundle, "exec", "jekyll", "build", "--destination", str(destination)],
        cwd=str(source),
        env=_csv._bundler_env(source),
        capture_output=True,
        text=True,
        timeout=conftest.BUILD_TIMEOUT_S,
    )
    assert result.returncode == 0, (
        f"{name} build failed ({result.returncode})\n"
        f"--- stdout ---\n{result.stdout}\n--- stderr ---\n{result.stderr}"
    )
    return destination


_EN_POST = """---
layout: post
lang: en
ref: {ref}
author: Ming Chen
title: "{title}"
topics: [{topics}]
description: "{title} (throwaway #344 fixture)."
---

Throwaway fixture post for #344: a brand-new topic must reach the topic index
without template edits.
"""

_VI_POST = """---
layout: post
lang: vi
ref: {ref}
date: {date}
author: Ming Chen
title: "{title}"
topics: [{topics}]
description: "{title} (fixture tạm cho #344)."
---

Bài fixture tạm cho #344: chủ đề mới phải xuất hiện trên trang chủ đề mà không
cần sửa template.
"""


def _mutate_new_more_topics(source):
    """Two non-pillar topics whose raw keys sort opposite their labels, plus
    one topic with no data-file entry at all (label/slug fall back to the
    canonical key)."""
    labels_path = source / "_data" / "topic_labels.yml"
    labels = yaml.safe_load(labels_path.read_text(encoding="utf-8"))
    labels["zz-apple"] = {
        "en": "Apple Picking",
        "vi": "Ăn sáng",
        "slug_en": "zz-apple",
        "slug_vi": "zz-apple",
        "description_en": "Apple picking: a non-pillar topic fixture (#344).",
        "description_vi": "Hái táo: fixture chủ đề ngoài pillar (#344).",
        "pillar": False,
        "order": 50,
    }
    labels["aa-zebra"] = {
        "en": "Zebra Crossing",
        "vi": "Đêm muộn",
        "slug_en": "aa-zebra",
        "slug_vi": "aa-zebra",
        "description_en": "Zebra crossings: a non-pillar topic fixture (#344).",
        "description_vi": "Vạch ngựa vằn: fixture chủ đề ngoài pillar (#344).",
        "pillar": False,
        "order": 51,
    }
    labels_path.write_text(
        yaml.safe_dump(labels, allow_unicode=True, sort_keys=False),
        encoding="utf-8",
    )
    (source / "_posts" / "2026-10-20-pillar-fixture-more-topics.md").write_text(
        _EN_POST.format(
            ref="pillar-fixture-more-topics",
            title="Pillar fixture: more topics",
            topics="zz-apple, aa-zebra, mystery-topic",
        ),
        encoding="utf-8",
    )
    (source / "_vi_posts" / "pillar-fixture-more-topics.md").write_text(
        _VI_POST.format(
            ref="pillar-fixture-more-topics",
            date="2026-10-20",
            title="Fixture pillar: chủ đề khác",
            topics="zz-apple, aa-zebra, mystery-topic",
        ),
        encoding="utf-8",
    )


def test_brand_new_topics_reach_the_more_topics_group(tmp_path):
    """A brand-new topic appears on both indexes immediately — under
    "More topics" / "Chủ đề khác", sorted by the localized label (never the
    raw key) — while the sidebar stays pillars-only."""
    destination = _build_mutated_site(tmp_path, "pillar-more", _mutate_new_more_topics)

    en_html = (destination / "topics" / "index.html").read_text(encoding="utf-8")
    en_chips, en_headings = _index_groups(en_html)
    assert en_headings == ["More topics"], (
        f"/topics/ must gain exactly the More topics group, got {en_headings}"
    )
    assert [label for _, label in en_chips[1]] == [
        "Apple Picking",
        "Zebra Crossing",
        "mystery-topic",
    ], "the More topics group must sort by the English label, not the raw key"
    assert "/topics/zz-apple/" in en_html and "/topics/aa-zebra/" in en_html
    assert "/topics/mystery-topic/" in en_html, (
        "a topic with no data-file entry must still render (key fallback)"
    )

    vi_html = (destination / "vi" / "topics" / "index.html").read_text(encoding="utf-8")
    vi_chips, vi_headings = _index_groups(vi_html)
    assert vi_headings == ["Chủ đề khác"], (
        f"/vi/topics/ must gain exactly the Chủ đề khác group, got {vi_headings}"
    )
    vi_labels = [label for _, label in vi_chips[1]]
    assert set(vi_labels) == {"Ăn sáng", "Đêm muộn", "mystery-topic"}, (
        f"the Chủ đề khác group must list the new topics, got {vi_labels}"
    )
    # Label sort, never raw-key sort: `zz-apple` ("Ăn sáng") precedes
    # `aa-zebra` ("Đêm muộn") although the raw key `aa-zebra` sorts first —
    # and Ă < Đ agrees with Vietnamese collation. (Liquid sorts bytes, so
    # the ASCII key fallback lists before the diacritic labels; real topic
    # labels are curated in the data file, where this edge does not arise.)
    assert vi_labels.index("Ăn sáng") < vi_labels.index("Đêm muộn")

    # The sidebar stays pillars-only at the same width.
    for rel, lang in (("index.html", "en"), ("vi/index.html", "vi")):
        groups = _sidebar_topics((destination / rel).read_text(encoding="utf-8"))
        assert [label for label, _ in groups] == _expected_pillar_labels(lang)


def _mutate_seven_pillars(source):
    """Grow the curated list to 7 pillars (orders 5–7), each with a post."""
    labels_path = source / "_data" / "topic_labels.yml"
    labels = yaml.safe_load(labels_path.read_text(encoding="utf-8"))
    for order, key in enumerate(
        ["cap-five", "cap-six", "cap-seven"], start=5
    ):
        labels[key] = {
            "en": f"Cap Fixture {order}",
            "vi": f"Cap Fixture {order}",
            "slug_en": key,
            "slug_vi": key,
            "description_en": f"Cap fixture pillar {order} (#344).",
            "description_vi": f"Pillar fixture giới hạn {order} (#344).",
            "pillar": True,
            "order": order,
        }
    labels_path.write_text(
        yaml.safe_dump(labels, allow_unicode=True, sort_keys=False),
        encoding="utf-8",
    )
    (source / "_posts" / "2026-10-20-pillar-fixture-cap.md").write_text(
        _EN_POST.format(
            ref="pillar-fixture-cap",
            title="Pillar fixture: cap",
            topics="cap-five, cap-six, cap-seven",
        ),
        encoding="utf-8",
    )
    (source / "_vi_posts" / "pillar-fixture-cap.md").write_text(
        _VI_POST.format(
            ref="pillar-fixture-cap",
            date="2026-10-20",
            title="Fixture pillar: giới hạn",
            topics="cap-five, cap-six, cap-seven",
        ),
        encoding="utf-8",
    )


def test_sidebar_cap_binds_at_six_pillars(tmp_path):
    """With 7 curated pillars the sidebar still renders 6 — in `order` —
    while the index lists all 7."""
    destination = _build_mutated_site(tmp_path, "pillar-cap", _mutate_seven_pillars)

    for rel, lang, base in (
        ("index.html", "en", "/topics/"),
        ("vi/index.html", "vi", "/vi/topics/"),
    ):
        groups = _sidebar_topics((destination / rel).read_text(encoding="utf-8"))
        assert len(groups) == SIDEBAR_CAP, (
            f"{rel}: 7 pillars must still render {SIDEBAR_CAP} sidebar rows, "
            f"got {len(groups)}"
        )
        assert "Cap Fixture 7" not in [label for label, _ in groups], (
            f"{rel}: the 7th pillar must not grow the sidebar"
        )
        assert f'href="{base}"' in (destination / rel).read_text(encoding="utf-8")

    en_chips, _ = _index_groups(
        (destination / "topics" / "index.html").read_text(encoding="utf-8")
    )
    assert [label for _, label in en_chips[0]][-3:] == [
        "Cap Fixture 5",
        "Cap Fixture 6",
        "Cap Fixture 7",
    ], "the index must list every pillar in `order`, uncapped"


@pytest.mark.parametrize("width", [375, 320])
def test_capped_sidebar_has_no_overflow_at_phone_widths(tmp_path, browser, width):
    """With 6 sidebar groups neither phone width overflows (#344)."""
    destination = _build_mutated_site(tmp_path, "pillar-overflow", _mutate_seven_pillars)
    with conftest._served(destination) as url:
        origin = urlparse(url).netloc
        context = browser.new_context(viewport={"width": width, "height": 900})
        try:
            page = context.new_page()
            page.route(
                "**/*",
                lambda route: route.continue_()
                if urlparse(route.request.url).netloc == origin
                else route.abort(),
            )
            for path in ("/", "/vi/"):
                response = page.goto(f"{url}{path}", wait_until="load")
                assert response is not None and response.status == 200
                page.wait_for_selector("aside.site-sidebar", state="attached")
                metrics = page.evaluate(
                    "() => ({scrollWidth: document.documentElement.scrollWidth, "
                    "innerWidth: window.innerWidth})"
                )
                assert metrics["scrollWidth"] <= metrics["innerWidth"], (
                    f"{path}: horizontal overflow at {width}px with 6 sidebar "
                    f"groups: {metrics}"
                )
        finally:
            context.close()
