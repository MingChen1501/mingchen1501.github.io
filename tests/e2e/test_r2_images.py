"""Guards for #439: Cloudflare R2 article image hosting + migration.

Covers the content-addressed key/URL scheme, local mirror parity, offline
oracle guard, uploader metadata (immutable caching + Content-Type), migration
idempotence, and credential hygiene in the workflow.
"""

import hashlib
import json
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

pytestmark = pytest.mark.static

REPO_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO_ROOT / "script"))
import r2_images  # noqa: E402

CONFIG = REPO_ROOT / "_data" / "image_hosts.yml"
R2_SCRIPT = REPO_ROOT / "script" / "r2-images"
CHECK_SCRIPT = REPO_ROOT / "script" / "check-r2-images"
WORKFLOW = REPO_ROOT / ".github" / "workflows" / "r2-images.yml"


def test_config_declares_r2_host_and_scheme():
    config = r2_images.load_config(REPO_ROOT)
    assert config["public_base_url"] == "https://img.mingchen.id.vn"
    assert config["object_key_prefix"] == "images/"
    assert config["thumbnail_suffix"] == "-240.webp"
    assert "img.mingchen.id.vn" in config["allowed_hosts"]
    assert "/images/" in config["allowed_path_prefixes"]
    assert "github.com" not in config["allowed_hosts"]
    assert R2_SCRIPT.is_file() and R2_SCRIPT.stat().st_mode & 0o111
    assert CHECK_SCRIPT.is_file() and CHECK_SCRIPT.stat().st_mode & 0o111


def test_content_addressed_keys_are_deterministic_and_dedupe(tmp_path):
    one = tmp_path / "a.jpg"
    two = tmp_path / "b.jpg"
    different = tmp_path / "c.jpg"
    one.write_bytes(b"same-image-bytes")
    two.write_bytes(b"same-image-bytes")
    different.write_bytes(b"other-image-bytes")
    digest = hashlib.sha256(b"same-image-bytes").hexdigest()
    assert r2_images.source_key(one) == f"images/{digest}.jpg"
    assert r2_images.source_key(one) == r2_images.source_key(two)
    assert r2_images.source_key(one) != r2_images.source_key(different)
    assert r2_images.thumbnail_key_for_source(one) == f"images/{digest}-240.webp"
    assert (
        r2_images.public_url(r2_images.source_key(one))
        == f"https://img.mingchen.id.vn/images/{digest}.jpg"
    )
    assert (
        r2_images.thumbnail_url_for_source_url(
            f"https://img.mingchen.id.vn/images/{digest}.jpg"
        )
        == f"https://img.mingchen.id.vn/images/{digest}-240.webp"
    )


def test_local_mirror_has_every_referenced_object_and_no_legacy_urls():
    index = r2_images.build_local_index(REPO_ROOT)
    urls = r2_images.collect_urls(REPO_ROOT)
    assert urls, "expected migrated R2 URLs in posts"
    missing = [
        url
        for url in urls
        if r2_images.parse_r2_url(url) not in index
    ]
    assert not missing, "R2 URLs without a local mirror:\n" + "\n".join(missing)
    for post_dir in ("_posts", "_vi_posts"):
        for post in (REPO_ROOT / post_dir).glob("*.md"):
            text = post.read_text(encoding="utf-8")
            assert "user-attachments" not in text, post.name
            assert "github.com/user-attachments" not in text, post.name
            assert "/assets/img/" not in text, (
                f"{post.name} still references local assets; serving URLs must be R2"
            )


def test_migration_rewrites_local_and_attachment_urls_idempotently(tmp_path):
    site = tmp_path / "site"
    (site / "_data").mkdir(parents=True)
    (site / "_posts").mkdir()
    (site / "_vi_posts").mkdir()
    shutil.copy(str(CONFIG), str(site / "_data" / "image_hosts.yml"))
    asset = site / "assets" / "img" / "demo" / "cover.jpg"
    asset.parent.mkdir(parents=True)
    asset.write_bytes(b"cover-bytes")
    post = site / "_posts" / "2026-01-01-demo.md"
    post.write_text(
        "---\nimage: /assets/img/demo/cover.jpg\n---\n\n"
        "![Cover](/assets/img/demo/cover.jpg){: width=\"10\" height=\"10\" }\n"
        "![Old](https://github.com/user-attachments/assets/old){: width=\"10\" height=\"10\" }\n",
        encoding="utf-8",
    )
    mapping = tmp_path / "map.json"
    mapping.write_text(
        json.dumps(
            {
                "https://github.com/user-attachments/assets/old": "assets/img/demo/cover.jpg"
            }
        ),
        encoding="utf-8",
    )
    result = subprocess.run(
        [str(R2_SCRIPT), "migrate", "--root", str(site), "--attachment-map", str(mapping)],
        capture_output=True,
        text=True,
    )
    assert result.returncode == 0, result.stdout + result.stderr
    expected = f"https://img.mingchen.id.vn/images/{hashlib.sha256(b'cover-bytes').hexdigest()}.jpg"
    text = post.read_text(encoding="utf-8")
    assert text.count(expected) == 3
    assert "/assets/img/" not in text
    assert "user-attachments" not in text
    # Running again is a no-op.
    second = subprocess.run(
        [str(R2_SCRIPT), "migrate", "--root", str(site), "--attachment-map", str(mapping)],
        capture_output=True,
        text=True,
    )
    assert second.returncode == 0
    assert "Migrated 0 post file(s)." in second.stdout


def test_offline_oracle_passes_and_catches_missing_mirror(capsys):
    code = r2_images.main_verify(["--root", str(REPO_ROOT), "--offline"])
    output = capsys.readouterr().out
    assert code == 0, output
    assert "offline local-mirror parity" in output
    probe = "https://img.mingchen.id.vn/images/" + ("0" * 64) + ".jpg"
    assert r2_images.verify_urls(REPO_ROOT, [probe], None, offline=True) == 1
    output = capsys.readouterr().out
    assert "MISSING LOCAL MIRROR" in output
    bad = "https://img.mingchen.id.vn/images/not-content-addressed.jpg"
    assert r2_images.verify_urls(REPO_ROOT, [bad], None, offline=True) == 1
    assert "INVALID R2 URL/KEY" in capsys.readouterr().out


def test_upload_sets_immutable_cache_control_and_content_type(monkeypatch):
    root = REPO_ROOT
    key = r2_images.source_key(
        REPO_ROOT / "assets/img/2022-10-27-cach-pha-ca-phe/b1.jpg"
    )
    objects = {key: REPO_ROOT / "assets/img/2022-10-27-cach-pha-ca-phe/b1.jpg"}
    calls = []

    class FakeClient:
        def put_object(self, **kwargs):
            calls.append(kwargs)

    monkeypatch.setenv("R2_ACCOUNT_ID", "acct")
    monkeypatch.setenv("R2_BUCKET", "bucket")
    monkeypatch.setenv("R2_ACCESS_KEY_ID", "id")
    monkeypatch.setenv("R2_SECRET_ACCESS_KEY", "secret")
    monkeypatch.setattr(r2_images, "_r2_client", lambda creds: FakeClient())
    monkeypatch.setattr(r2_images, "_object_exists", lambda client, bucket, key: False)
    assert r2_images.upload_objects(root, objects) == 0
    assert len(calls) == 1
    assert calls[0]["Key"] == key
    assert calls[0]["ContentType"] == "image/jpeg"
    assert calls[0]["CacheControl"] == "public, max-age=31536000, immutable"


def test_changed_upload_selection_includes_derived_thumbnail():
    # All posts are migrated in this tree, so comparing against HEAD~1 or an
    # empty base still selects the references plus their thumbnail objects.
    objects = r2_images.select_objects(REPO_ROOT)
    source = r2_images.source_key(
        REPO_ROOT / "assets/img/2022-10-27-cach-pha-ca-phe/b1.jpg"
    )
    thumb = r2_images.thumbnail_key_for_source(
        REPO_ROOT / "assets/img/2022-10-27-cach-pha-ca-phe/b1.jpg"
    )
    assert source in objects and thumb in objects


def test_workflow_uses_only_github_secrets_and_trusted_prs():
    text = WORKFLOW.read_text(encoding="utf-8")
    assert "secrets.R2_ACCESS_KEY_ID" in text
    assert "secrets.R2_SECRET_ACCESS_KEY" in text
    assert "vars.R2_ACCOUNT_ID" in text
    assert "vars.R2_BUCKET" in text
    assert "vars.R2_PUBLIC_BASE_URL" in text
    assert "pull_request.head.repo.full_name == github.repository" in text
    assert "script/r2-images upload" in text
    assert "script/check-r2-images --built-dir _site" in text
    script_text = (REPO_ROOT / "script" / "r2_images.py").read_text(encoding="utf-8")
    assert "CacheControl=CACHE_CONTROL" in script_text
    assert "ContentType=content_type" in script_text
    # No checked-in credentials: only environment variable names appear.
    for path in (REPO_ROOT / "script" / "r2_images.py", WORKFLOW):
        content = path.read_text(encoding="utf-8")
        for marker in ("AKIA", "-----BEGIN", "r2-secret"):
            assert marker not in content
