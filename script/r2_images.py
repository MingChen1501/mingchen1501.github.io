"""Shared Cloudflare R2 article-image helpers (#439).

Article images are served from a public R2 custom domain using
content-addressed keys:

    images/<sha256>.<ext>             original image bytes
    images/<sha256>-240.webp          generated 240x180 list thumbnail

The local mirror under ``assets/img/`` remains the source of truth for
source files (and generated local thumbnail variants); CI uploads the mirror
to R2. Nothing in this module stores credentials: the uploader reads
``R2_ACCOUNT_ID``, ``R2_BUCKET`` (or ``R2_BUCKET_NAME``),
``R2_ACCESS_KEY_ID``, ``R2_SECRET_ACCESS_KEY`` and
``R2_PUBLIC_BASE_URL`` from the environment.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import subprocess
import sys
import urllib.error
import urllib.request
from pathlib import Path

DEFAULT_PUBLIC_BASE_URL = "https://img.mingchen.id.vn"
DEFAULT_KEY_PREFIX = "images/"
DEFAULT_THUMBNAIL_SUFFIX = "-240.webp"
CACHE_CONTROL = "public, max-age=31536000, immutable"
RASTER_EXTS = (".jpg", ".jpeg", ".png", ".webp", ".gif")
CONTENT_TYPES = {
    ".jpg": "image/jpeg",
    ".jpeg": "image/jpeg",
    ".png": "image/png",
    ".webp": "image/webp",
    ".gif": "image/gif",
}
KEY_RE = re.compile(
    r"^images/([0-9a-f]{64})(-240)?\.(jpg|jpeg|png|webp|gif)$"
)
POST_DIRS = ("_posts", "_vi_posts")
ASSETS_PREFIX = "assets/img/"
THUMBS_PREFIX = "assets/img/thumbs/"


def repo_root() -> Path:
    return Path(__file__).resolve().parent.parent


def _parse_scalar(text: str) -> str:
    value = text.strip()
    if len(value) > 1 and value[0] == value[-1] and value[0] in "\"'":
        value = value[1:-1]
    return value


def load_config(root: Path | str | None = None) -> dict:
    """Read the simple YAML keys in `_data/image_hosts.yml`."""
    root = Path(root) if root is not None else repo_root()
    config = {
        "scheme": "https",
        "public_base_url": DEFAULT_PUBLIC_BASE_URL,
        "object_key_prefix": DEFAULT_KEY_PREFIX,
        "thumbnail_suffix": DEFAULT_THUMBNAIL_SUFFIX,
        "allowed_hosts": [],
        "allowed_path_prefixes": [],
    }
    path = root / "_data" / "image_hosts.yml"
    try:
        lines = path.read_text(encoding="utf-8").splitlines()
    except OSError:
        return config
    key = None
    for line in lines:
        stripped = line.strip()
        if not stripped or stripped.startswith("#"):
            continue
        match = re.match(r"^([A-Za-z_]+):\s*(.*?)\s*$", stripped)
        if match and not line.startswith((" ", "\t")):
            key = match.group(1)
            value = _parse_scalar(match.group(2))
            if key in config and key not in ("allowed_hosts", "allowed_path_prefixes"):
                config[key] = value
            continue
        item = re.match(r"^\s*-\s*(\S+)\s*$", line)
        if item:
            if key == "allowed_hosts":
                config["allowed_hosts"].append(item.group(1))
            elif key in ("allowed_path_prefixes", "attachment_path_prefixes"):
                config["allowed_path_prefixes"].append(item.group(1))
    config["public_base_url"] = config["public_base_url"].rstrip("/")
    prefix = config["object_key_prefix"].strip("/")
    config["object_key_prefix"] = (prefix + "/") if prefix else ""
    return config


def public_base_url(base_url: str | None = None) -> str:
    value = base_url or os.environ.get("R2_PUBLIC_BASE_URL")
    if not value:
        value = load_config()["public_base_url"]
    return value.rstrip("/")


def thumb_suffix() -> str:
    return load_config()["thumbnail_suffix"]


def sha256_file(path: Path | str) -> str:
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _ext(path: Path | str) -> str:
    ext = Path(path).suffix.lower()
    if ext not in RASTER_EXTS:
        raise ValueError(f"unsupported image extension: {path}")
    return ext


def source_key(path: Path | str, prefix: str | None = None) -> str:
    prefix = DEFAULT_KEY_PREFIX if prefix is None else prefix
    ext = _ext(path)
    return f"{prefix}{sha256_file(path)}{ext}"


def thumbnail_key_for_source(source_path: Path | str, prefix: str | None = None) -> str:
    prefix = DEFAULT_KEY_PREFIX if prefix is None else prefix
    ext = _ext(source_path)
    digest = sha256_file(source_path)
    return f"{prefix}{digest}{thumb_suffix()}"


def public_url(key: str, base_url: str | None = None) -> str:
    return f"{public_base_url(base_url)}/{key.lstrip('/')}"


def parse_r2_url(url: str, base_url: str | None = None) -> str | None:
    """Return the object key for an R2 URL on our public host, else None."""
    base = public_base_url(base_url)
    if not url.startswith(base + "/"):
        return None
    key = url[len(base) + 1 :].split("?", 1)[0].split("#", 1)[0]
    return key


def thumbnail_url_for_source_url(url: str, base_url: str | None = None) -> str | None:
    key = parse_r2_url(url, base_url)
    if not key:
        return None
    suffix = thumb_suffix()
    stem, dot, _ext_part = key.rpartition(".")
    if not dot or stem.endswith(suffix.removesuffix(".webp")):
        return url
    return public_url(f"{stem}{suffix}", base_url)


def local_thumb_relpath(source_relpath: str) -> str:
    """Map `assets/img/<slug>/<name>.<ext>` to its local 240 variant."""
    rel = source_relpath.lstrip("/")
    base, _ = os.path.splitext(rel)
    variant = base + thumb_suffix()
    return variant.replace("assets/img/", THUMBS_PREFIX, 1)


def _is_source_image(path: Path) -> bool:
    return path.is_file() and path.suffix.lower() in RASTER_EXTS


def build_local_index(root: Path | str | None = None) -> dict[str, Path]:
    """Map every content-addressed key to its local mirror file.

    Includes source images and the local generated thumbnails that exist.
    """
    root = Path(root) if root is not None else repo_root()
    config = load_config(root)
    prefix = config["object_key_prefix"]
    assets = root / ASSETS_PREFIX
    objects: dict[str, Path] = {}
    if not assets.is_dir():
        return objects
    for path in sorted(assets.rglob("*")):
        if not _is_source_image(path):
            continue
        rel = path.relative_to(root).as_posix()
        if rel.startswith(THUMBS_PREFIX):
            continue
        key = source_key(path, prefix)
        objects[key] = path
        thumb_rel = local_thumb_relpath(rel)
        thumb_path = root / thumb_rel
        if thumb_path.is_file():
            digest = sha256_file(path)
            objects[f"{prefix}{digest}{config['thumbnail_suffix']}"] = thumb_path
    return objects


def local_path_to_key(root: Path, path: Path) -> str:
    config = load_config(root)
    return source_key(path, config["object_key_prefix"])


def local_path_to_url(root: Path, path: Path, base_url: str | None = None) -> str:
    return public_url(local_path_to_key(root, path), base_url)


def resolve_r2_url(url: str, root: Path | str | None = None) -> Path | None:
    root = Path(root) if root is not None else repo_root()
    key = parse_r2_url(url)
    if not key:
        return None
    return build_local_index(root).get(key)


def iter_post_files(root: Path | str | None = None) -> list[Path]:
    root = Path(root) if root is not None else repo_root()
    files: list[Path] = []
    for directory in POST_DIRS:
        directory_path = root / directory
        if directory_path.is_dir():
            files.extend(sorted(directory_path.glob("*.md")))
    return files


def extract_r2_urls(text: str, base_url: str | None = None) -> list[str]:
    base = re.escape(public_base_url(base_url))
    return sorted(set(re.findall(rf"{base}/images/[^\s)\"'<>]+", text)))


def collect_urls(root: Path | str | None = None, built_dir: Path | str | None = None,
                 base_url: str | None = None) -> list[str]:
    root = Path(root) if root is not None else repo_root()
    urls: set[str] = set()
    for post in iter_post_files(root):
        urls.update(extract_r2_urls(post.read_text(encoding="utf-8"), base_url))
    if built_dir is not None:
        built = Path(built_dir)
        if built.is_dir():
            for html in built.rglob("*.html"):
                urls.update(
                    extract_r2_urls(html.read_text(encoding="utf-8", errors="ignore"),
                                    base_url)
                )
    return sorted(urls)


def _git_changed_posts(root: Path, since_ref: str) -> list[Path] | None:
    for rev_range in (f"{since_ref}...HEAD", f"{since_ref}..HEAD"):
        result = subprocess.run(
            ["git", "diff", "--name-only", rev_range, "--", "_posts", "_vi_posts"],
            cwd=str(root),
            capture_output=True,
            text=True,
        )
        if result.returncode == 0:
            return [
                root / name.strip()
                for name in result.stdout.splitlines()
                if name.strip().endswith(".md")
                and (root / name.strip()).is_file()
            ]
    # None means the ref was unavailable (not "no changed posts").
    return None


def select_objects(root: Path, changed_since: str | None = None) -> dict[str, Path]:
    index = build_local_index(root)
    if not changed_since:
        return index
    changed_posts = _git_changed_posts(root, changed_since)
    if changed_posts is None:
        print(
            f"WARNING: cannot diff against {changed_since}; uploading every local object."
        )
        return index
    if not changed_posts:
        return {}
    wanted_keys: set[str] = set()
    for post in changed_posts:
        text = post.read_text(encoding="utf-8")
        for url in extract_r2_urls(text):
            key = parse_r2_url(url)
            if key:
                wanted_keys.add(key)
                if not key.endswith(thumb_suffix()):
                    thumb_key = f"{key.rsplit('.', 1)[0]}{thumb_suffix()}"
                    wanted_keys.add(thumb_key)
        # Also accept a post that still references the local mirror path.
        for match in re.finditer(r"/assets/img/[^\s)\"'<>]+", text):
            rel = match.group(0).lstrip("/")
            local = root / rel
            if _is_source_image(local) and not rel.startswith(THUMBS_PREFIX):
                key = local_path_to_key(root, local)
                wanted_keys.add(key)
                thumb_key = f"{key.rsplit('.', 1)[0]}{thumb_suffix()}"
                wanted_keys.add(thumb_key)
    return {key: index[key] for key in sorted(wanted_keys) if key in index}


def _credentials(required: bool = True) -> dict | None:
    account = os.environ.get("R2_ACCOUNT_ID", "").strip()
    bucket = (os.environ.get("R2_BUCKET") or os.environ.get("R2_BUCKET_NAME") or "").strip()
    key_id = os.environ.get("R2_ACCESS_KEY_ID", "").strip()
    secret = os.environ.get("R2_SECRET_ACCESS_KEY", "").strip()
    missing = [
        name for name, value in (
            ("R2_ACCOUNT_ID", account),
            ("R2_BUCKET", bucket),
            ("R2_ACCESS_KEY_ID", key_id),
            ("R2_SECRET_ACCESS_KEY", secret),
        ) if not value
    ]
    if missing:
        if required:
            raise SystemExit(
                "ERROR: missing R2 credentials/environment: " + ", ".join(missing)
            )
        return None
    return {
        "account": account,
        "bucket": bucket,
        "key_id": key_id,
        "secret": secret,
    }


def _r2_client(creds: dict):
    try:
        import boto3  # type: ignore
        from botocore.config import Config  # type: ignore
    except ImportError as exc:
        raise SystemExit(
            "ERROR: boto3 is required for live R2 upload/verification "
            "(pip install boto3)"
        ) from exc
    return boto3.client(
        "s3",
        endpoint_url=f"https://{creds['account']}.r2.cloudflarestorage.com",
        aws_access_key_id=creds["key_id"],
        aws_secret_access_key=creds["secret"],
        region_name="auto",
        config=Config(signature_version="s3v4"),
    )


def _object_exists(client, bucket: str, key: str) -> bool:
    from botocore.exceptions import ClientError  # type: ignore

    try:
        client.head_object(Bucket=bucket, Key=key)
        return True
    except ClientError as exc:
        code = str(exc.response.get("Error", {}).get("Code", ""))
        if code in ("404", "NoSuchKey", "NotFound"):
            return False
        raise


def upload_objects(root: Path, objects: dict[str, Path], dry_run: bool = False) -> int:
    uploaded = 0
    skipped = 0
    if dry_run:
        for key, path in sorted(objects.items()):
            print(f"would upload {key} <- {path.relative_to(root).as_posix()}")
            uploaded += 1
        print(f"DRY RUN: {uploaded} object(s) would be uploaded.")
        return 0
    creds = _credentials(required=True)
    client = _r2_client(creds)
    bucket = creds["bucket"]
    for key, path in sorted(objects.items()):
        if _object_exists(client, bucket, key):
            skipped += 1
            continue
        ext = Path(key).suffix.lower()
        content_type = CONTENT_TYPES.get(ext, "application/octet-stream")
        client.put_object(
            Bucket=bucket,
            Key=key,
            Body=path.read_bytes(),
            ContentType=content_type,
            CacheControl=CACHE_CONTROL,
        )
        uploaded += 1
        print(f"uploaded {key} ({content_type}, immutable) <- "
              f"{path.relative_to(root).as_posix()}")
    print(f"R2 upload complete: {uploaded} uploaded, {skipped} already present.")
    return 0


def verify_urls(root: Path, urls: list[str], built_dir: Path | None,
                offline: bool = False, base_url: str | None = None) -> int:
    index = build_local_index(root)
    errors: list[str] = []
    for url in urls:
        key = parse_r2_url(url, base_url)
        if not key or not KEY_RE.match(key):
            errors.append(f"INVALID R2 URL/KEY: {url}")
            continue
        if key not in index:
            errors.append(
                f"MISSING LOCAL MIRROR: {key} ({url}) has no matching local "
                "source/thumbnail under assets/img/"
            )
            continue
        if offline:
            continue
        # Cloudflare rejects the default `Python-urllib/x.y` user agent with
        # 403 on the custom domain; identify the oracle explicitly.
        request = urllib.request.Request(
            url,
            method="HEAD",
            headers={"User-Agent": "mingchen-site-r2-oracle/1.0"},
        )
        try:
            with urllib.request.urlopen(request, timeout=20) as response:
                if response.status != 200:
                    errors.append(
                        f"R2 URL UNREACHABLE: {url} (HTTP {response.status})"
                    )
        except urllib.error.HTTPError as exc:
            errors.append(f"R2 URL MISSING: {url} (HTTP {exc.code})")
        except Exception as exc:  # network/TLS/DNS failure
            errors.append(f"R2 URL UNREACHABLE: {url} ({exc})")
    if errors:
        print("R2 image check FAILED:")
        for error in errors:
            print(f"  {error}")
        return 1
    scope = "posts + built site" if built_dir and built_dir.is_dir() else "posts"
    mode = "offline local-mirror parity" if offline else "live R2 existence"
    print(f"OK: {len(urls)} R2 image URL(s) checked ({scope}, {mode}).")
    return 0


def migrate_posts(root: Path, attachment_map: dict[str, str] | None = None,
                  dry_run: bool = False) -> int:
    """Rewrite local `/assets/img/...` and mapped attachment URLs to R2 URLs."""
    config = load_config(root)
    base = public_base_url()
    assets = root / ASSETS_PREFIX
    local_urls: dict[str, str] = {}
    if assets.is_dir():
        for path in sorted(assets.rglob("*")):
            if not _is_source_image(path):
                continue
            rel = path.relative_to(root).as_posix()
            if rel.startswith(THUMBS_PREFIX):
                continue
            key = source_key(path, config["object_key_prefix"])
            local_urls["/" + rel] = public_url(key, base)
    attachment_map = attachment_map or {}
    changed = 0
    for post in iter_post_files(root):
        original = post.read_text(encoding="utf-8")
        text = original
        for old_url, local_rel in attachment_map.items():
            local_path = root / local_rel.lstrip("/")
            if local_path.is_file():
                text = text.replace(old_url, local_path_to_url(root, local_path, base))
        for old_path in sorted(local_urls, key=len, reverse=True):
            text = text.replace(old_path, local_urls[old_path])
        if text != original:
            changed += 1
            if dry_run:
                print(f"would migrate {post.relative_to(root)}")
            else:
                post.write_text(text, encoding="utf-8")
                print(f"migrated {post.relative_to(root)}")
    print(f"{'Would migrate' if dry_run else 'Migrated'} {changed} post file(s).")
    return 0


def main_verify(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Verify every R2-hosted image referenced by the site exists "
        "on R2 and matches the local mirror (#439)."
    )
    parser.add_argument("--root", default=str(repo_root()))
    parser.add_argument("--built-dir", default=None)
    parser.add_argument("--offline", action="store_true")
    parser.add_argument("--base-url", default=None)
    args = parser.parse_args(argv)
    root = Path(args.root).resolve()
    built = Path(args.built_dir).resolve() if args.built_dir else None
    urls = collect_urls(root, built, args.base_url)
    if not urls:
        print("R2 image check FAILED: no R2 image URLs found to verify.")
        return 1
    return verify_urls(root, urls, built, args.offline, args.base_url)


def main(argv: list[str] | None = None) -> int:
    argv = list(sys.argv[1:] if argv is None else argv)
    if not argv or argv[0] in ("-h", "--help"):
        print("usage: script/r2-images {url|key|migrate|upload|verify} ...")
        return 0
    command, rest = argv[0], argv[1:]
    if command == "url":
        parser = argparse.ArgumentParser()
        parser.add_argument("file")
        parser.add_argument("--base-url", default=None)
        args = parser.parse_args(rest)
        print(local_path_to_url(repo_root(), Path(args.file).resolve(), args.base_url))
        return 0
    if command == "key":
        parser = argparse.ArgumentParser()
        parser.add_argument("file")
        args = parser.parse_args(rest)
        print(source_key(Path(args.file).resolve()))
        return 0
    if command == "migrate":
        parser = argparse.ArgumentParser()
        parser.add_argument("--root", default=str(repo_root()))
        parser.add_argument("--attachment-map", default=None,
                            help="JSON file mapping old attachment URLs to local paths")
        parser.add_argument("--dry-run", action="store_true")
        args = parser.parse_args(rest)
        mapping = None
        if args.attachment_map:
            mapping = json.loads(Path(args.attachment_map).read_text(encoding="utf-8"))
        return migrate_posts(Path(args.root).resolve(), mapping, args.dry_run)
    if command == "upload":
        parser = argparse.ArgumentParser()
        parser.add_argument("--root", default=str(repo_root()))
        parser.add_argument("--all", action="store_true")
        parser.add_argument("--changed-since", default=None)
        parser.add_argument("--dry-run", action="store_true")
        args = parser.parse_args(rest)
        root = Path(args.root).resolve()
        since = None if args.all else args.changed_since
        objects = select_objects(root, since)
        if not objects:
            print("No R2 image objects selected for upload.")
            return 0
        return upload_objects(root, objects, args.dry_run)
    if command == "verify":
        return main_verify(rest)
    print(f"ERROR: unknown command {command!r}", file=sys.stderr)
    return 2


if __name__ == "__main__":
    sys.exit(main())
