"""Per-topic descriptions on the topic index pages (#140).

`_data/topic_labels.yml` carries a one-line `description_en` / `description_vi`
per topic; `/topics/` renders the English lines and `/vi/topics/` the Vietnamese
ones next to the chip/count. The wording reuses the individual topic page bodies
(`topics/*.md`, `vi/topics/*.md`), so the static guards pin the two together and
fail on drift.

Static guards (no Ruby) cover the source contract; build guards (need Ruby,
no browser) cover the emitted indexes.
"""

from __future__ import annotations

import re
from pathlib import Path

import pytest
import yaml

REPO_ROOT = Path(__file__).resolve().parents[2]
TOPIC_LABELS = REPO_ROOT / "_data" / "topic_labels.yml"

PILLARS = ["backend-production", "ai-agent", "linux-tooling", "doi-song"]

# Topic page source per pillar and language: (english page, vietnamese page).
TOPIC_PAGES = {
    "backend-production": ("topics/backend-production.md", "vi/topics/backend-production.md"),
    "ai-agent": ("topics/ai-agent.md", "vi/topics/ai-agent.md"),
    "linux-tooling": ("topics/linux-tooling.md", "vi/topics/linux-tooling.md"),
    "doi-song": ("topics/life.md", "vi/topics/doi-song.md"),
}

FRONT_MATTER_RE = re.compile(r"\A---\s*\n(.*?)\n---\s*\n", re.S)

# Phrases unique to one language, so a leak of the other language's copy is
# caught even though technical topics keep English words in both (#129).
EN_ONLY_PHRASES = [
    "running real systems",
    "everyday workflow",
    "lean and fast",
    "Everyday life:",
]
VI_ONLY_PHRASES = [
    "vận hành hệ thống thật",
    "luồng làm việc hằng ngày",
    "gọn và nhanh",
    "Đời sống:",
]


def _read(path):
    return path.read_text(encoding="utf-8")


def _topic_labels():
    assert TOPIC_LABELS.is_file(), "_data/topic_labels.yml is missing"
    return yaml.safe_load(_read(TOPIC_LABELS)) or {}


def _body(path):
    """Markdown body of a topic page with whitespace normalized to one line."""
    text = _read(REPO_ROOT / path)
    match = FRONT_MATTER_RE.match(text)
    body = text[match.end():] if match else text
    return re.sub(r"\s+", " ", body).strip()


# --- static guards (no Ruby, no browser) -----------------------------------


@pytest.mark.static
def test_every_pillar_has_a_one_line_description_per_language():
    labels = _topic_labels()
    assert set(PILLARS) <= set(labels), (
        f"topic_labels.yml lost a pillar: missing {sorted(set(PILLARS) - set(labels))}"
    )
    for key in PILLARS:
        for field in ("description_en", "description_vi"):
            desc = labels[key].get(field)
            assert isinstance(desc, str) and desc.strip(), (
                f"topic_labels.yml[{key}] is missing `{field}`"
            )
            assert "\n" not in desc.strip(), (
                f"topic_labels.yml[{key}][{field}] must be a one-line summary"
            )


@pytest.mark.static
def test_descriptions_reuse_the_topic_page_copy_without_drift():
    """The index wording must match the per-topic page bodies (#140)."""
    labels = _topic_labels()
    for key, (en_page, vi_page) in TOPIC_PAGES.items():
        assert labels[key]["description_en"].strip() == _body(en_page), (
            f"description_en for {key} drifted from {en_page}"
        )
        assert labels[key]["description_vi"].strip() == _body(vi_page), (
            f"description_vi for {key} drifted from {vi_page}"
        )


@pytest.mark.static
def test_topic_indexes_render_descriptions_from_topic_labels_yml():
    en_index = _read(REPO_ROOT / "topics.md")
    assert "description_en" in en_index, (
        "topics.md must render description_en from _data/topic_labels.yml"
    )
    assert "description_vi" not in en_index, (
        "topics.md must not touch the Vietnamese descriptions"
    )
    vi_index = _read(REPO_ROOT / "vi" / "topics.md")
    assert "description_vi" in vi_index, (
        "vi/topics.md must render description_vi from _data/topic_labels.yml"
    )
    assert "description_en" not in vi_index, (
        "vi/topics.md must not touch the English descriptions"
    )


# --- build guards (need Ruby; no browser) -----------------------------------


def _descriptions(html):
    return [
        text.strip()
        for text in re.findall(
            r'<span class="topic-index__desc">(.*?)</span>', html, re.S
        )
    ]


def _published_topics(posts_dir):
    """Canonical topic keys used by published posts in ``posts_dir``."""
    topics = set()
    for path in sorted(posts_dir.glob("*.md")):
        text = path.read_text(encoding="utf-8")
        match = FRONT_MATTER_RE.match(text)
        front_matter = match.group(1) if match else ""
        if re.search(r"^published:\s*false\s*$", front_matter, re.M):
            continue
        inline = re.search(r"^topics:\s*\[(.*?)\]", front_matter, re.M)
        if inline:
            topics.update(
                t.strip().strip("'\"")
                for t in inline.group(1).split(",")
                if t.strip()
            )
    return topics


def _expected_descriptions(lang):
    """Descriptions the index must render: one per published topic that
    declares one in `_data/topic_labels.yml` (#344: the index lists topics
    with posts, not a hardcoded pillar count)."""
    posts_dir = REPO_ROOT / "_vi_posts" if lang == "vi" else REPO_ROOT / "_posts"
    labels = _topic_labels()
    return {
        labels[key][f"description_{lang}"]
        for key in _published_topics(posts_dir)
        if key in labels and labels[key].get(f"description_{lang}")
    }


def test_english_index_lists_the_published_descriptions(built_site):
    html = (built_site / "topics" / "index.html").read_text(encoding="utf-8")
    descs = _descriptions(html)
    expected = _expected_descriptions("en")
    assert len(descs) == len(expected), (
        f"/topics/ must list one description per published topic, got {descs}"
    )
    for desc in expected:
        assert desc in descs, f"/topics/ is missing the description {desc!r}"
    for phrase in VI_ONLY_PHRASES:
        assert phrase not in html, (
            f"/topics/ must not leak Vietnamese copy ({phrase!r})"
        )


def test_vietnamese_index_lists_the_published_descriptions(built_site):
    html = (built_site / "vi" / "topics" / "index.html").read_text(encoding="utf-8")
    descs = _descriptions(html)
    expected = _expected_descriptions("vi")
    assert len(descs) == len(expected), (
        f"/vi/topics/ must list one description per published topic, got {descs}"
    )
    for desc in expected:
        assert desc in descs, (
            f"/vi/topics/ is missing the description {desc!r}"
        )
    for phrase in EN_ONLY_PHRASES:
        assert phrase not in html, (
            f"/vi/topics/ must not leak English copy ({phrase!r})"
        )


def test_topic_index_chips_and_urls_are_unchanged(built_site):
    en_html = (built_site / "topics" / "index.html").read_text(encoding="utf-8")
    for href, label in (
        ("/topics/backend-production/", "Backend Production"),
        ("/topics/ai-agent/", "AI Agent"),
        ("/topics/linux-tooling/", "Linux Tooling"),
        ("/topics/life/", "Life"),
    ):
        assert f'href="{href}"' in en_html, f"/topics/ lost its chip link to {href}"
        assert label in en_html, f"/topics/ lost its chip label {label!r}"
    vi_html = (built_site / "vi" / "topics" / "index.html").read_text(encoding="utf-8")
    for href, label in (
        ("/vi/topics/backend-production/", "Backend Production"),
        ("/vi/topics/ai-agent/", "AI Agent"),
        ("/vi/topics/linux-tooling/", "Linux Tooling"),
        ("/vi/topics/doi-song/", "Đời sống"),
    ):
        assert f'href="{href}"' in vi_html, (
            f"/vi/topics/ lost its chip link to {href}"
        )
        assert label in vi_html, f"/vi/topics/ lost its chip label {label!r}"
