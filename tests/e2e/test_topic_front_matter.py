"""Static guard for the `topics:` post front-matter contract (#444, FR-11/FR-15).

Owns the authored-content contract from ADR-006 §1/§6:
- every source post in `_posts/` (12, including the unpublished sample
  `2016-05-19-codeblocks-ahoy.md`) and `_vi_posts/` (11, including the
  wedding pair) declares `topics:` and never the legacy `tags:` key;
- `topics:` is a YAML sequence of 1-4 unique, canonical **pillar** keys
  (`entry.pillar is True` in `_data/topic_labels.yml`; a non-pillar label
  key is rejected);
- migration keeps every post's existing topic values unchanged (e.g.
  `doi-song`, never the localized `life` slug);
- invalid forms (scalar, empty, duplicate, unknown, non-pillar, >4, legacy
  key) fail validation; and no post carries a second taxonomy key.

Runs without Ruby or a browser; prose mentions in post bodies are ignored.
"""

from __future__ import annotations

import re
from pathlib import Path

import pytest
import yaml

REPO_ROOT = Path(__file__).resolve().parents[2]
POSTS_DIR = REPO_ROOT / "_posts"
VI_POSTS_DIR = REPO_ROOT / "_vi_posts"
TOPIC_LABELS = REPO_ROOT / "_data" / "topic_labels.yml"

PILLARS = ("backend-production", "ai-agent", "linux-tooling", "doi-song")

FRONT_MATTER_RE = re.compile(r"\A---\s*\n(.*?)\n---\s*\n", re.S)

# Every migrated source post's expected `topics:` values (key-only migration:
# these are the pre-rename values, unchanged byte-for-byte).
EXPECTED_TOPICS = {
    "_posts/2016-05-19-codeblocks-ahoy.md": ["backend-production"],
    "_posts/2022-10-27-brewing-vietnamese-coffee.md": ["doi-song"],
    "_posts/2022-12-25-explaining-the-internet.md": ["backend-production"],
    "_posts/2023-01-31-my-tet-holiday-2023.md": ["doi-song"],
    "_posts/2026-01-01-switching-from-windows-11-to-fedora.md": ["linux-tooling"],
    "_posts/2026-10-14-setting-up-ai-coding-agent-orchestration.md": ["ai-agent"],
    "_posts/2026-10-17-real-world-agent-orchestration-with-free-opencode.md": ["ai-agent"],
    "_posts/2026-10-20-lessons-opencode-subscription-multiple-coding-agents.md": ["ai-agent"],
    "_posts/2026-10-20-two-weeks-running-ai-agent-team-blog.md": ["ai-agent"],
    "_posts/2026-10-22-back-to-linux-fundamentals.md": ["linux-tooling"],
    "_posts/2026-10-22-life-around-a-shrimp-pond.md": ["doi-song"],
    "_posts/2026-12-23-tran-trung-wedding.md": ["doi-song"],
    "_vi_posts/agent-orchestration-opencode-free.md": ["ai-agent"],
    "_vi_posts/bai-hoc-mua-opencode-subscription-chay-nhieu-coding-agent.md": ["ai-agent"],
    "_vi_posts/cach-pha-ca-phe.md": ["doi-song"],
    "_vi_posts/cuoc-song-quanh-ao-tom.md": ["doi-song"],
    "_vi_posts/dam-cuoi-tran-trung-tu-hom-ap-rap-den-phong-karaoke.md": ["doi-song"],
    "_vi_posts/gioi-thieu-ve-internet.md": ["backend-production"],
    "_vi_posts/hai-tuan-van-hanh-blog-cung-ai-agent-team.md": ["ai-agent"],
    "_vi_posts/migrate-windows-11-to-fedora.md": ["linux-tooling"],
    "_vi_posts/quay-lai-linux-can-ban.md": ["linux-tooling"],
    "_vi_posts/setup-ai-coding-agent-orchestration.md": ["ai-agent"],
    "_vi_posts/tet-nguyen-dan-quy-mao-2023-cua-toi.md": ["doi-song"],
}


def _post_sources():
    """Every post source in both collections, sorted by repo-relative path."""
    return sorted(
        list(POSTS_DIR.glob("*.md")) + list(VI_POSTS_DIR.glob("*.md")),
        key=lambda path: path.relative_to(REPO_ROOT).as_posix(),
    )


def _front_matter_text(path):
    match = FRONT_MATTER_RE.match(path.read_text(encoding="utf-8"))
    assert match, f"{path.relative_to(REPO_ROOT)} has no front matter"
    return match.group(1)


def _front_matter(path):
    data = yaml.safe_load(_front_matter_text(path))
    assert isinstance(data, dict), f"{path.relative_to(REPO_ROOT)} front matter is not a mapping"
    return data


def _pillar_keys(labels=None):
    labels = labels if labels is not None else yaml.safe_load(
        TOPIC_LABELS.read_text(encoding="utf-8")
    ) or {}
    return {
        key for key, entry in labels.items()
        if isinstance(entry, dict) and entry.get("pillar") is True
    }


def validate_post_front_matter(data, pillar_keys):
    """Validate one post front-matter mapping; return a list of error strings."""
    errors = []
    if "tags" in data:
        errors.append("legacy `tags:` key is present")
    if "topics" not in data:
        errors.append("missing `topics:` key")
        return errors
    topics = data["topics"]
    if not isinstance(topics, list):
        errors.append(f"`topics:` must be a YAML list, got {type(topics).__name__}")
        return errors
    if not topics:
        errors.append("`topics:` must not be empty")
        return errors
    if len(topics) > 4:
        errors.append(f"`topics:` may have at most 4 keys, got {len(topics)}")
    if any(not isinstance(topic, str) or not topic.strip() for topic in topics):
        errors.append("`topics:` entries must be non-empty strings")
    if len(set(topics)) != len(topics):
        errors.append("`topics:` entries must be unique")
    unknown = [topic for topic in topics if topic not in pillar_keys]
    if unknown:
        errors.append(f"`topics:` has non-pillar/unknown keys: {unknown}")
    return errors


@pytest.mark.static
def test_every_post_in_both_collections_uses_topics_without_tags():
    sources = _post_sources()
    en = sorted(POSTS_DIR.glob("*.md"))
    vi = sorted(VI_POSTS_DIR.glob("*.md"))
    assert len(en) == 12, f"expected 12 _posts/ sources, found {len(en)}"
    assert len(vi) == 11, f"expected 11 _vi_posts/ sources, found {len(vi)}"
    assert len(sources) == 23
    required = {
        "_posts/2016-05-19-codeblocks-ahoy.md",
        "_posts/2026-12-23-tran-trung-wedding.md",
        "_vi_posts/dam-cuoi-tran-trung-tu-hom-ap-rap-den-phong-karaoke.md",
    }
    rels = {path.relative_to(REPO_ROOT).as_posix() for path in sources}
    assert required <= rels, f"missing migration sources: {sorted(required - rels)}"

    for path in sources:
        rel = path.relative_to(REPO_ROOT).as_posix()
        data = _front_matter(path)
        assert "topics" in data, f"{rel} must declare `topics:`"
        assert "tags" not in data, f"{rel} still declares the legacy `tags:` key"
        assert data["topics"], f"{rel} has an empty `topics:` list"


@pytest.mark.static
def test_topics_are_1_to_4_unique_pillar_keys():
    labels = yaml.safe_load(TOPIC_LABELS.read_text(encoding="utf-8")) or {}
    pillars = _pillar_keys(labels)
    assert set(PILLARS) <= pillars, (
        f"topic_labels.yml missing canonical pillars: {sorted(set(PILLARS) - pillars)}"
    )
    for path in _post_sources():
        rel = path.relative_to(REPO_ROOT).as_posix()
        topics = _front_matter(path).get("topics")
        assert isinstance(topics, list) and 1 <= len(topics) <= 4, (
            f"{rel} must have 1-4 topics, got {topics!r}"
        )
        assert len(set(topics)) == len(topics), f"{rel} has duplicate topics: {topics}"
        assert set(topics) <= pillars, (
            f"{rel} uses non-pillar/unknown keys: {sorted(set(topics) - pillars)}"
        )


@pytest.mark.static
def test_migration_preserves_existing_topic_values():
    actual = {
        path.relative_to(REPO_ROOT).as_posix(): _front_matter(path).get("topics")
        for path in _post_sources()
    }
    assert actual == EXPECTED_TOPICS, (
        "post topic values changed during migration; only the key moves to "
        f"`topics:`:\n{actual}"
    )
    # The wedding pair and the unpublished sample are explicitly part of the
    # migration contract (ADR-006 §1).
    assert actual["_posts/2026-12-23-tran-trung-wedding.md"] == ["doi-song"]
    assert actual["_vi_posts/dam-cuoi-tran-trung-tu-hom-ap-rap-den-phong-karaoke.md"] == ["doi-song"]
    assert actual["_posts/2016-05-19-codeblocks-ahoy.md"] == ["backend-production"]


@pytest.mark.static
def test_topics_validator_rejects_invalid_forms():
    labels = yaml.safe_load(TOPIC_LABELS.read_text(encoding="utf-8")) or {}
    pillars = _pillar_keys(labels)
    assert not validate_post_front_matter({"topics": ["ai-agent"]}, pillars)
    assert not validate_post_front_matter({"topics": ["ai-agent", "linux-tooling"]}, pillars)

    invalid_forms = {
        "scalar": {"topics": "ai-agent"},
        "empty list": {"topics": []},
        "duplicate": {"topics": ["ai-agent", "ai-agent"]},
        "unknown": {"topics": ["unknown-topic"]},
        "legacy only": {"tags": ["ai-agent"]},
        "legacy alongside topics": {"topics": ["ai-agent"], "tags": ["ai-agent"]},
        "more than 4": {
            "topics": ["a", "b", "c", "d", "e"],
        },
    }
    for name, data in invalid_forms.items():
        keys = {"a", "b", "c", "d", "e"} if name == "more than 4" else pillars
        errors = validate_post_front_matter(data, keys)
        assert errors, f"invalid form {name!r} was accepted: {data}"

    # A label key with `pillar: false` is rejected even though it exists in
    # the data file (ADR-006 §1/§6 precision note).
    synthetic = dict(labels)
    synthetic["granular-tag"] = {
        "en": "Granular",
        "vi": "Granular",
        "slug_en": "granular-tag",
        "slug_vi": "granular-tag",
        "description_en": "Non-pillar label key.",
        "description_vi": "Non-pillar label key.",
        "pillar": False,
        "order": 50,
    }
    synthetic_pillars = _pillar_keys(synthetic)
    assert "granular-tag" in synthetic and "granular-tag" not in synthetic_pillars
    errors = validate_post_front_matter({"topics": ["granular-tag"]}, synthetic_pillars)
    assert errors, "a non-pillar label key must be rejected"


@pytest.mark.static
def test_no_secondary_taxonomy_front_matter_key():
    forbidden = {"tag", "tags", "category", "categories"}
    for path in _post_sources():
        rel = path.relative_to(REPO_ROOT).as_posix()
        data = _front_matter(path)
        present = forbidden & set(data)
        assert not present, (
            f"{rel} declares a second/legacy taxonomy front-matter key: {sorted(present)}"
        )
