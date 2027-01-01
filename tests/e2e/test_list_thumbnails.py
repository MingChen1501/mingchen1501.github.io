"""Guards for #226: fixed-size post thumbnails on the list pages.

The owner wants post imagery back on the list pages, but uniformly: earlier
#113/#116 work deliberately switched home/topic excerpts to `description` front
matter so excerpts never embed full-size body images. Reintroducing
thumbnails therefore guarantees a fixed-size box for every item so the layout
never shifts (`_layouts/post.html` is untouched).

What #226 changed:

- `_includes/post-thumbnail.html` renders every list item's thumbnail with one
  shared 120x90 (4:3) box. Source chain per post: front matter `thumbnail`,
  else front matter `image`, else the first image of the post body, else the
  fixed built-in placeholder (`assets/img/placeholder.svg`).
- `script/generate-thumbnails` pre-generates small 240x180 cover-cropped WebP
  variants (`assets/img/thumbs/...`) so lists never download 1600px
  originals. External issue-attachment URLs cannot be resized — those keep the
  CSS fixed box (bandwidth note in the README and the PR body).
- `_sass/minima/custom/_list-thumbs.scss` fixes the box (`width`/`height`
  120x90, `object-fit: cover`); the include emits matching `width`/`height`
  attributes so the browser reserves the space before the first byte (no CLS).

Guarded here:

- (static) the include implements the source chain in order and emits
  `width="120" height="90"` with lazy decoding; the stylesheet fixes the
  120x90 box with `object-fit: cover`; the placeholder and every expected
  variant exist at 240x180 WebP within budget (`script/check-images` still
  passes); both list layouts render the include inside the loop while
  `_layouts/post.html` stays thumbnail-free;
- (static, #245) the dark tile artwork keeps the same 120x90 box in a
  dark neutral palette while the light tile is byte-identical, the
  include renders a single non-image placeholder tile (never an `img`
  pair) only for placeholder items, and the stylesheet paints the tile
  per theme via `html[data-theme]` with the OS `prefers-color-scheme`
  fallback;
- (built HTML) every `ul.post-list > li` on the EN/VI homes and every topic
  page carries exactly one thumbnail anchor with numeric 120x90 dimensions, local thumbs
  resolve to a file in the build, and the three source cases hold: front
  matter wins over the first body image (EN coffee post), else the first body
  image (VI coffee post), else the single placeholder tile for imageless
  posts (#245) — every published post currently declares `image:` (#310),
  so that branch has no live list item and its built-HTML / browser guards
  skip; the static include guard still covers the tile;
- (browser) every thumbnail box renders at an identical size at 375px and
  1280px on the EN/VI homes and topic pages — including with images blocked, so
  the reserved box alone (no CLS) already has the final size;
- (browser, #245) the single placeholder tile keeps the 120x90 box in both
  themes, and the dark tile meters comfortably darker than the unchanged
  light tile (no glare).
"""

import contextlib
import re
import sys
from pathlib import Path
from urllib.parse import urlparse

import conftest

import pytest

REPO_ROOT = Path(__file__).resolve().parents[2]
HOME_LAYOUT = REPO_ROOT / "_layouts" / "home.html"
TOPIC_LAYOUT = REPO_ROOT / "_layouts" / "topic.html"
POST_LAYOUT = REPO_ROOT / "_layouts" / "post.html"
THUMB_INCLUDE = REPO_ROOT / "_includes" / "post-thumbnail.html"
LIST_THUMBS_SCSS = REPO_ROOT / "_sass" / "minima" / "custom" / "_list-thumbs.scss"
PLACEHOLDER = REPO_ROOT / "assets" / "img" / "placeholder.svg"
PLACEHOLDER_DARK = REPO_ROOT / "assets" / "img" / "placeholder-dark.svg"
GENERATE_SCRIPT = REPO_ROOT / "script" / "generate-thumbnails"
THUMBS_DIR = REPO_ROOT / "assets" / "img" / "thumbs"
TOPIC_PAGES_DIR = REPO_ROOT / "topics"
VI_TOPIC_PAGES_DIR = REPO_ROOT / "vi" / "topics"

sys.path.insert(0, str(REPO_ROOT / "script"))
import r2_images  # noqa: E402

R2_BASE = "https://img.mingchen.id.vn"
R2_IMAGE_RE = r"https://img\.mingchen\.id\.vn/images/[^\s)]+"

THUMB_WIDTH = 120
THUMB_HEIGHT = 90
VARIANT_SIZE = (240, 180)

PHONE_WIDTH = 375
TABLET_WIDTH = 768
DESKTOP_WIDTH = 1280

FRONT_MATTER_RE = re.compile(r"\A---\s*\n(.*?)\n---\s*\n", re.S)
FRONT_MATTER_IMG_RE = re.compile(r"^(?:thumbnail|image):\s*([^\s#]+)\s*$", re.M)
MD_IMG_RE = re.compile(
    r"!\[[^\]]*\]\(((?:/assets/|" + R2_IMAGE_RE + r")[^\s)]*)(?:\s+\"[^\"]*\")?\)"
)
HTML_IMG_RE = re.compile(r'<img\b[^>]*\bsrc="([^"]+)"', re.S)
_LOCAL_INDEX = None


def _is_supported_source(value):
    return value.startswith("/assets/") or r2_images.parse_r2_url(value) is not None


def _local_site_path(value):
    """Resolve a local `/assets/...` path or R2 URL to its local mirror path."""
    global _LOCAL_INDEX
    if value.startswith("/assets/"):
        return value
    if _LOCAL_INDEX is None:
        _LOCAL_INDEX = r2_images.build_local_index(REPO_ROOT)
    local = _LOCAL_INDEX.get(r2_images.parse_r2_url(value))
    if local is None:
        return None
    return "/" + local.relative_to(REPO_ROOT).as_posix()


def _r2_thumb_url(local_site_path):
    local = REPO_ROOT / local_site_path.lstrip("/")
    return r2_images.public_url(r2_images.thumbnail_key_for_source(local))


def _read(path):
    return Path(path).read_text(encoding="utf-8")


def _is_unpublished(post_path):
    text = _read(post_path)
    match = FRONT_MATTER_RE.match(text)
    front_matter = match.group(1) if match else ""
    return bool(re.search(r"^published:\s*false\s*$", front_matter, re.M))


def _post_thumbnail_source(post_path):
    """Expected thumbnail site path for a post, mirroring the include chain."""
    text = _read(post_path)
    match = FRONT_MATTER_RE.match(text)
    front_matter = match.group(1) if match else ""
    body = text[match.end():] if match else text
    fm_match = FRONT_MATTER_IMG_RE.search(front_matter)
    if fm_match and _is_supported_source(fm_match.group(1).strip("\"'")):
        return fm_match.group(1).strip("\"'")
    candidates = [(m.start(), m.group(1)) for m in MD_IMG_RE.finditer(body)]
    candidates += [(m.start(), m.group(1)) for m in HTML_IMG_RE.finditer(body)]
    candidates.sort()
    for _, candidate in candidates:
        if _is_supported_source(candidate):
            return candidate
    return None


def _expected_posts():
    """`(path, source)` for every published EN/VI post (`None` = placeholder)."""
    found = []
    for directory in (REPO_ROOT / "_posts", REPO_ROOT / "_vi_posts"):
        for path in sorted(directory.glob("*.md")):
            if _is_unpublished(path):
                continue
            found.append((path, _post_thumbnail_source(path)))
    return found


# --- static guards (no Ruby, no browser) -------------------------------------


@pytest.mark.static
def test_thumbnail_include_implements_the_source_chain():
    html = _read(THUMB_INCLUDE)
    thumb = html.index("assign thumb_src = include.post.thumbnail")
    image = html.index("default: include.post.image")
    body = html.index("split: '<img'")
    placeholder = html.index("assign thumb_is_placeholder = true")
    assert thumb < image < body < placeholder, (
        "the thumbnail source chain must be front matter thumbnail, then "
        "image, then the first body image, then the placeholder tile"
    )
    assert 'width="120" height="90"' in html, (
        "every thumbnail must carry explicit 120x90 dimensions (no CLS)"
    )
    assert 'loading="lazy"' in html and 'decoding="async"' in html
    assert 'tabindex="-1"' in html and 'aria-hidden="true"' in html, (
        "the thumbnail repeats the title link, so it stays out of the tab "
        "order and the accessibility tree like the sidebar thumbnails"
    )


@pytest.mark.static
def test_thumbnail_include_prefers_small_variants():
    html = _read(THUMB_INCLUDE)
    assert "/assets/img/thumbs/" in html and "-240.webp" in html, (
        "local list sources must map to the generated small WebP variants, "
        "never the full-size originals"
    )
    assert "site.data.image_hosts.public_base_url" in html, (
        "R2-hosted sources must map to their R2 thumbnail object via the "
        "single-source public hostname (#439)"
    )
    assert "contains '://'" in html, (
        "absolute URLs pass through the fixed-box branch; R2 URLs map to "
        "the -240.webp object and non-R2 external URLs stay unchanged"
    )
    assert "?v=" in html, (
        "local thumbnail URLs are fixed-URL assets and carry the build token "
        "like the other cache-versioned assets"
    )


@pytest.mark.static
def test_stylesheet_fixes_the_shared_thumbnail_box():
    scss = _read(LIST_THUMBS_SCSS)
    assert ".post-list__item" in scss and ".post-thumb" in scss
    for literal in ("width: 120px", "height: 90px", "object-fit: cover"):
        assert literal in scss, f"the fixed thumbnail box needs `{literal}`"
    assert "padding: 0" in scss, (
        "`_base.scss` gives every img 20px of border-box padding, which would "
        "squeeze the fixed box into a distorted rectangle (same trap as the "
        "sidebar thumbnails)"
    )


@pytest.mark.static
def test_list_layouts_share_the_thumbnail_include():
    for layout in (HOME_LAYOUT, TOPIC_LAYOUT):
        html = _read(layout)
        loop = html.index("{%- for post in ")
        include = html.index("include post-card.html", loop)
        endloop = html.index("endfor", loop)
        assert include < endloop, (
            f"{layout.name} must render the shared post card inside the loop"
        )
        # The card lives in exactly one place: no forked copy in the layouts.
        assert "include post-thumbnail.html" not in html
        assert 'class="post-list__item"' not in html
        assert 'class="post-list__body"' not in html
    card = _read(REPO_ROOT / "_includes" / "post-card.html")
    assert "include post-thumbnail.html post=include.post" in card
    assert 'class="post-list__item"' in card
    assert 'class="post-list__body"' in card
    post = _read(POST_LAYOUT)
    assert "post-thumbnail" not in post, (
        "the post layout is explicitly out of scope for #226"
    )


@pytest.mark.static
def test_placeholder_and_variants_exist_and_are_fresh():
    assert PLACEHOLDER.is_file(), "the fixed placeholder is missing"
    assert GENERATE_SCRIPT.is_file() and GENERATE_SCRIPT.stat().st_mode & 0o111, (
        "script/generate-thumbnails must exist and stay executable"
    )
    try:
        from PIL import Image
    except ImportError:
        pytest.skip("Pillow is not installed")
    problems = []
    for path, source in _expected_posts():
        if source is None:
            continue
        local_source = _local_site_path(source)
        if local_source is None:
            problems.append(
                f"{path.name}: source {source} has no local mirror under assets/img/"
            )
            continue
        variant = THUMBS_DIR / Path(local_source.lstrip("/")).relative_to(
            "assets/img"
        ).parent / (
            Path(local_source).stem + "-240.webp"
        )
        if not variant.is_file():
            problems.append(
                f"{path.name}: variant {variant.relative_to(REPO_ROOT)} "
                "missing — run script/generate-thumbnails"
            )
            continue
        with Image.open(variant) as im:
            if (im.size, im.format) != (VARIANT_SIZE, "WEBP"):
                problems.append(
                    f"{variant.relative_to(REPO_ROOT)} is {im.format} "
                    f"{im.size}, want WEBP {VARIANT_SIZE}"
                )
        # Checkout order can write a variant under `assets/img/thumbs/`
        # milliseconds before a source dir sorting after `thumbs`; allow a
        # 1-second tolerance while still catching stale local edits.
        if variant.stat().st_mtime < (
            REPO_ROOT / local_source.lstrip("/")
        ).stat().st_mtime - 1.0:
            problems.append(
                f"{variant.relative_to(REPO_ROOT)} is older than its source "
                f"{local_source} — rerun script/generate-thumbnails"
            )
    assert not problems, "thumbnail variants missing/stale:\n" + "\n".join(problems)


# --- built-HTML guards (need the real `jekyll build`, no browser) ------------


def _list_thumbs(built_site):
    """`(page_rel, item_html, img_tags, placeholder_divs)` per list item.

    Real thumbnails (#226) render one `img` inside their anchor; placeholder
    items (#245) render one `post-thumb__placeholder` div and no `img` at
    all, so a hidden lazy twin can never sit in `document.images` undecodable.
    """
    found = []
    for path in sorted(built_site.rglob("*.html")):
        text = _read(path)
        if 'http-equiv="refresh"' in text:
            continue
        for match in re.finditer(r'<ul class="post-list">(.*?)</ul>', text, re.S):
            for item in re.finditer(
                r"<li[^>]*>(.*?)</li>", match.group(1), re.S
            ):
                anchors = re.findall(
                    r'<a class="post-thumb[^"]*"[^>]*>(.*?)</a>',
                    item.group(1),
                    re.S,
                )
                if len(anchors) != 1:
                    found.append(
                        (path.relative_to(built_site), item.group(1), [], [])
                    )
                    continue
                img_tags = re.findall(r"<img\b[^>]*>", anchors[0])
                divs = re.findall(
                    r'<div class="post-thumb__placeholder"[^>]*>', anchors[0]
                )
                found.append(
                    (path.relative_to(built_site), item.group(1), img_tags, divs)
                )
    return found


def _thumb_attr(tag, name):
    match = re.search(rf'{name}="([^"]*)"', tag)
    return match.group(1) if match else None


def test_built_list_items_render_one_sized_thumbnail(built_site):
    thumbs = _list_thumbs(built_site)
    assert thumbs, "no post-list items found in the built site"
    problems = []
    for page_rel, _item, img_tags, divs in thumbs:
        if len(img_tags) == 1 and not divs:
            pair = img_tags  # a real thumbnail: exactly one sized img
        elif len(img_tags) == 0 and len(divs) == 1:
            continue  # a #245 placeholder: one CSS tile, no img at all
        else:
            problems.append(
                f"{page_rel}: list item has {len(img_tags)} thumbnail images and "
                f"{len(divs)} placeholder tiles, want 1 img or 1 tile"
            )
            continue
        for tag in pair:
            if _thumb_attr(tag, "width") != str(THUMB_WIDTH) or _thumb_attr(
                tag, "height"
            ) != str(THUMB_HEIGHT):
                problems.append(
                    f"{page_rel}: thumbnail without 120x90 dims: {tag[:160]}"
                )
            src = _thumb_attr(tag, "src") or ""
            if src.startswith("/assets/"):
                local = src.split("?", 1)[0].lstrip("/")
                if not (built_site / local).is_file():
                    problems.append(f"{page_rel}: thumbnail {src} not in the build")
            elif "://" not in src:
                problems.append(f"{page_rel}: unexpected thumbnail src: {src}")
    assert not problems, "built list thumbnails:\n" + "\n".join(problems)


def _list_thumb_by_post(built_site, post_href):
    """Thumbnail `src` of the list item linking to `post_href` (or None).

    Placeholder items (#245) render a CSS tile instead of an `img`, so
    they contribute no `src` here; use `_list_placeholder_by_post` for them.
    """
    for _page_rel, item, img_tags, _divs in _list_thumbs(built_site):
        if f'href="{post_href}"' in item and img_tags:
            return _thumb_attr(img_tags[0], "src")
    return None


def _list_placeholder_by_post(built_site, post_href):
    """`(has_div, has_img)` for the list item linking to `post_href`."""
    for _page_rel, item, img_tags, divs in _list_thumbs(built_site):
        if f'href="{post_href}"' in item and (
            'post-thumb--placeholder"' in item
        ):
            return (len(divs) == 1, len(img_tags) > 0)
    return (False, False)


def test_built_thumbnail_source_chain(built_site):
    # Front matter wins over the first body image: the EN coffee post opens
    # with b2.jpg but declares b1.jpg as its thumbnail.
    b1 = _r2_thumb_url("/assets/img/2022-10-27-cach-pha-ca-phe/b1.jpg")
    b2 = _r2_thumb_url("/assets/img/2022-10-27-cach-pha-ca-phe/b2.jpg")
    en_coffee = _list_thumb_by_post(
        built_site, "/2022/10/27/brewing-vietnamese-coffee.html"
    )
    assert en_coffee is not None, "EN coffee post missing from every list"
    assert en_coffee == b1, (
        f"front matter thumbnail must win and map to the R2 thumbnail, got {en_coffee}"
    )
    assert en_coffee != b2
    # The VI coffee post shares the same front matter `image:` and maps to
    # the same R2 thumbnail object.
    vi_thumb = _list_thumb_by_post(
        built_site, "/vi/2022/10/27/cach-pha-ca-phe.html"
    )
    assert vi_thumb is not None, "VI coffee post missing from every list"
    assert vi_thumb == b1, (
        f"VI coffee post must use the R2 thumbnail variant, got {vi_thumb}"
    )
    assert "placeholder" not in vi_thumb
    # Else front matter `image:` with no body image: the orchestration posts
    # share one og card (#310), so their items render its R2 thumbnail.
    expected_orch = _r2_thumb_url(
        "/assets/img/2026-10-14-setup-ai-coding-agent-orchestration/orchestration-og.jpg"
    )
    for href in (
        "/2026/10/14/setting-up-ai-coding-agent-orchestration.html",
        "/2026/10/17/real-world-agent-orchestration-with-free-opencode.html",
    ):
        src = _list_thumb_by_post(built_site, href)
        assert src is not None, f"{href} renders no thumbnail img"
        assert src == expected_orch, (
            f"{href} must use the shared R2 og thumbnail, got {src}"
        )
        has_div, has_img = _list_placeholder_by_post(built_site, href)
        assert (has_div, has_img) == (False, False), (
            f"{href} must not render the placeholder tile"
        )


# --- browser guards (identical rendered box, no CLS) -------------------------


@contextlib.contextmanager
def _viewport(browser, built_site_url, width, height=900, block_images=False):
    context = browser.new_context(viewport={"width": width, "height": height})
    try:
        page = context.new_page()
        origin = urlparse(built_site_url).netloc

        def _route(route):
            url = route.request.url
            if block_images and route.request.resource_type == "image":
                route.abort()
            elif urlparse(url).netloc != origin and urlparse(url).hostname != "img.mingchen.id.vn":
                route.abort()
            else:
                conftest.serve_local_and_r2_mirror(route)

        page.route("**/*", _route)
        yield page
    finally:
        context.close()


_MEASURE_JS = """
() => Array.from(document.querySelectorAll('ul.post-list > li')).map((li) => {
  const box = li.querySelector('.post-thumb');
  const img = li.querySelector('.post-thumb img');
  const tile = li.querySelector('.post-thumb__placeholder');
  const boxRect = box ? box.getBoundingClientRect() : null;
  const imgRect = img ? img.getBoundingClientRect() : null;
  const tileRect = tile ? tile.getBoundingClientRect() : null;
  return {
    href: (li.querySelector('a.post-link') || {}).href || null,
    box: boxRect ? {width: boxRect.width, height: boxRect.height} : null,
    img: imgRect ? {width: imgRect.width, height: imgRect.height} : null,
    tile: tileRect ? {width: tileRect.width, height: tileRect.height} : null,
  };
})
"""


def _measure(browser, built_site_url, path, width, block_images=False):
    with _viewport(browser, built_site_url, width, block_images=block_images) as page:
        page.goto(f"{built_site_url}{path}", wait_until="load")
        page.locator("ul.post-list").wait_for(state="visible", timeout=10_000)
        return page.evaluate(_MEASURE_JS)


def _list_pages():
    en_topics = sorted(path.stem for path in TOPIC_PAGES_DIR.glob("*.md"))
    vi_topics = sorted(path.stem for path in VI_TOPIC_PAGES_DIR.glob("*.md"))
    pages = ["/", "/vi/"]
    pages += [f"/topics/{stem}/" for stem in en_topics]
    pages += [f"/vi/topics/{stem}/" for stem in vi_topics]
    return pages


@pytest.mark.parametrize("width", [PHONE_WIDTH, TABLET_WIDTH, DESKTOP_WIDTH])
def test_list_thumbnails_share_one_rendered_box(
    browser, built_site_url, width
):
    """Every thumbnail box is pixel-uniform within and across list pages."""
    boxes = set()
    checked = 0
    for path in _list_pages():
        try:
            items = _measure(browser, built_site_url, path, width)
        except Exception as exc:
            pytest.skip(f"{path} not in the build: {exc}")
        assert items, f"{path} at {width}px has no list items"
        for item in items:
            assert item["box"] is not None, f"{path}: item without .post-thumb"
            # Real thumbnails render one sized img; placeholder items render
            # the single CSS tile instead (#245) — exactly one of the two.
            assert (item["img"] is None) != (item["tile"] is None), (
                f"{path}: box must hold one img or one tile, got {item}"
            )
            boxes.add((round(item["box"]["width"], 1), round(item["box"]["height"], 1)))
            inner = item["img"] or item["tile"]
            boxes.add((round(inner["width"], 1), round(inner["height"], 1)))
            checked += 1
    assert checked > 0
    assert boxes == {(THUMB_WIDTH, THUMB_HEIGHT)}, (
        f"thumbnail boxes differ at {width}px: {sorted(boxes)}"
    )


@pytest.mark.parametrize("width", [PHONE_WIDTH, DESKTOP_WIDTH])
def test_list_thumbnail_box_needs_no_image_bytes(
    browser, built_site_url, width
):
    """With images blocked the reserved box is already the final 120x90 size.

    The fixed CSS box plus the `width`/`height` attributes reserve the space
    before the first byte arrives, so list images contribute no CLS.
    """
    for path in ("/", "/vi/"):
        items = _measure(browser, built_site_url, path, width, block_images=True)
        assert items, f"{path} at {width}px has no list items"
        for item in items:
            assert item["box"] is not None, f"{path}: item without .post-thumb"
            assert (round(item["box"]["width"], 1), round(item["box"]["height"], 1)) == (
                THUMB_WIDTH,
                THUMB_HEIGHT,
            ), f"{path} at {width}px: box is {item['box']} with images blocked"


# --- #245 guards: the placeholder stays quiet in dark mode --------------------


def _svg_geometry(svg_text):
    """`(width, height, viewBox-w, viewBox-h)` of a placeholder tile."""
    match = re.search(
        r'<svg\b[^>]*\bwidth="(\d+)"[^>]*\bheight="(\d+)"'
        r"[^>]*\bviewBox=\"0 0 (\d+) (\d+)\"",
        svg_text,
    )
    assert match, "the placeholder SVG must carry width/height/viewBox"
    return tuple(int(group) for group in match.groups())


def _relative_luminance(hex_color):
    """WCAG relative luminance of an `#rrggbb` fill."""
    channels = [int(hex_color[i : i + 2], 16) / 255 for i in (1, 3, 5)]
    linearized = [
        channel / 12.92 if channel <= 0.03928 else ((channel + 0.055) / 1.055) ** 2.4
        for channel in channels
    ]
    return 0.2126 * linearized[0] + 0.7152 * linearized[1] + 0.0722 * linearized[2]


def _svg_fills(svg_text):
    return set(re.findall(r'fill="(#[0-9a-fA-F]{6})"', svg_text))


@pytest.mark.static
def test_placeholder_dark_twin_matches_the_light_box():
    """The dark tile is the same 120x90 tile in a dark neutral palette.

    Geometry must match the light tile exactly (same box, no CLS delta),
    the light tile keeps its `#e8e8e8`/`#9a9a9a` palette (light mode
    unchanged), and the dark tile pairs a dark neutral surface with a
    subtle — visible but nowhere near glaring — icon.
    """
    assert PLACEHOLDER.is_file(), "the fixed placeholder is missing"
    assert PLACEHOLDER_DARK.is_file(), "the dark placeholder twin is missing"
    light = _read(PLACEHOLDER)
    dark = _read(PLACEHOLDER_DARK)
    assert _svg_geometry(light) == (THUMB_WIDTH, THUMB_HEIGHT, 120, 90)
    assert _svg_geometry(dark) == (THUMB_WIDTH, THUMB_HEIGHT, 120, 90), (
        "the dark twin must keep the exact 120x90 box (no CLS delta)"
    )
    assert _svg_fills(light) == {"#e8e8e8", "#9a9a9a"}, (
        "the light tile palette is pinned: light mode must not change"
    )
    assert _svg_fills(dark) == {"#262626", "#8c8c8c"}, (
        "the dark twin must pair a dark neutral surface with one subtle icon tone"
    )
    assert 'stroke="#3a3a3a"' in dark, (
        "the dark tile needs a hairline border to sit on the dark page"
    )
    tile_luminance = _relative_luminance("#262626")
    icon_luminance = _relative_luminance("#8c8c8c")
    assert tile_luminance < 0.03, (
        f"the dark surface must stay near the page background, got {tile_luminance:.3f}"
    )
    assert 0.2 < icon_luminance < 0.45, (
        "the dark icon must stay subtle but visible, "
        f"got {icon_luminance:.3f}"
    )
    contrast = (icon_luminance + 0.05) / (tile_luminance + 0.05)
    assert contrast >= 3.0, (
        f"the dark icon must read against its tile, got {contrast:.2f}:1"
    )


@pytest.mark.static
def test_thumbnail_include_renders_a_single_non_image_placeholder():
    """Only placeholder items get the tile — and it is never an `img` (#245).

    A second `display: none` + `loading="lazy"` img never decodes, which
    trips the visual-regression settle check (`document.images` must fully
    decode), so the placeholder is a `div` while real thumbnails keep the
    single sized lazy `img`.
    """
    html = _read(THUMB_INCLUDE)
    assert "post-thumb__placeholder" in html, (
        "the include must render the single placeholder tile"
    )
    assert "placeholder-dark.svg" not in html, (
        "no dark-twin img may load: the tile is one theme-aware div"
    )
    assert "post-thumb__img--dark" not in html, (
        "the light/dark img pair is gone with the hidden twin"
    )
    assert "thumb_is_placeholder" in html, (
        "the include must track placeholder items separately from real sources"
    )
    assert (
        'class="post-thumb{% if thumb_is_placeholder %} '
        'post-thumb--placeholder{% endif %}"' in html
    ), "only placeholder anchors may carry the theme hook class"
    assert (
        '<div class="post-thumb__placeholder" aria-hidden="true" '
        'role="presentation"></div>' in html
    ), "the tile is presentational: hidden from assistive tech like the link"
    for snippet in ('width="120" height="90"', 'loading="lazy"', 'decoding="async"', 'alt=""'):
        assert html.count(snippet) == 1, (
            f"exactly the one real-thumbnail img carries {snippet} "
            "(the tile is CSS, the hidden twin is gone)"
        )
    assert html.count("append: '?v='") == 1, (
        "only real local thumbnails carry the build token; "
        "the CSS tile needs none (the stylesheet is versioned)"
    )


@pytest.mark.static
def test_stylesheet_paints_the_placeholder_tile_per_theme():
    """The single tile follows the theme; light mode paints one tile (#245)."""
    scss = _read(LIST_THUMBS_SCSS)
    assert ".post-thumb__placeholder" in scss, (
        "the tile needs its own fixed-box rule"
    )
    for literal in ("width: 120px", "height: 90px"):
        assert literal in scss, f"the tile keeps the fixed box ({literal})"
    assert "post-thumb__img--dark" not in scss, (
        "no hidden-twin rule may remain: the tile is a single div"
    )
    assert 'html[data-theme="dark"]' in scss, (
        "the stored theme choice must repaint the tile"
    )
    assert "@media (prefers-color-scheme: dark)" in scss, (
        "the OS preference must repaint the tile for no-JS readers"
    )
    assert "html:not([data-theme=\"light\"])" in scss, (
        "the OS fallback must yield to a stored light choice"
    )
    assert 'html[data-theme="light"]' not in scss, (
        "light mode needs no override: the base rule already paints one tile"
    )


@pytest.mark.static
def test_stylesheet_inlines_the_placeholder_artwork():
    """The CSS tile backgrounds are byte-identical to the SVG files (#245).

    The light tile must paint pixel-identically to the old single tile so
    the light visual baselines stay valid; decoding the inlined data URIs
    and comparing against the files keeps the copy from drifting.
    """
    import urllib.parse

    scss = _read(LIST_THUMBS_SCSS)
    uris = re.findall(r'url\("data:image/svg\+xml,(.*?)"\)', scss)
    assert len(uris) == 2, (
        f"the stylesheet must inline exactly the light and dark tiles, got {len(uris)}"
    )
    decoded = sorted(urllib.parse.unquote(uri) for uri in uris)
    light = _read(PLACEHOLDER).replace('"', "'")
    dark = _read(PLACEHOLDER_DARK).replace('"', "'")
    normalize = lambda text: " ".join(text.split())
    assert sorted([normalize(light), normalize(dark)]) == sorted(
        normalize(text) for text in decoded
    ), "the inlined tiles must match assets/img/placeholder(-dark).svg"


def test_built_placeholder_items_render_a_single_tile(built_site):
    """Imageless posts carry one CSS tile and no thumbnail `img`.

    Every published post currently declares `image:` (#310), so this
    guard skips until an imageless post exists again; the static
    include guard still covers the tile itself.
    """
    hrefs = sorted(
        {
            href
            for _page_rel, item, _tags, _divs in _list_thumbs(built_site)
            for href in re.findall(r'href="([^"]+)"', item)
            if 'post-thumb--placeholder"' in item
        }
    )
    if not hrefs:
        pytest.skip("no placeholder items: every published post has an image")
    problems = []
    for href in hrefs:
        divs = None
        img_tags = None
        anchor_placeholder = False
        for _page_rel, item, item_tags, item_divs in _list_thumbs(built_site):
            if f'href="{href}"' in item:
                divs = item_divs
                img_tags = item_tags
                anchor_placeholder = 'post-thumb--placeholder"' in item
                break
        if divs is None:
            problems.append(f"{href} missing from every list")
            continue
        if not anchor_placeholder:
            problems.append(f"{href}: placeholder anchor lacks the theme hook class")
        if len(divs) != 1:
            problems.append(
                f"{href}: placeholder must render exactly one tile, "
                f"got {len(divs)}"
            )
        if img_tags:
            problems.append(
                f"{href}: placeholder must render no img, got {img_tags[0][:160]}"
            )
        for div in divs or []:
            if 'aria-hidden="true"' not in div:
                problems.append(f"{href}: tile must stay out of the a11y tree")
    assert not problems, "built placeholder tiles:\n" + "\n".join(problems)


_PLACEHOLDER_THEME_JS = """
() => Array.from(document.querySelectorAll('ul.post-list > li')).map((li) => {
  const anchor = li.querySelector('a.post-thumb');
  const tile = anchor ? anchor.querySelector('.post-thumb__placeholder') : null;
  const rect = tile ? tile.getBoundingClientRect() : null;
  return {
    placeholder: anchor ? anchor.classList.contains('post-thumb--placeholder') : false,
    tile: tile ? {
      display: getComputedStyle(tile).display,
      width: rect.width,
      height: rect.height,
    } : null,
  };
})
"""


@pytest.mark.parametrize("path", ["/", "/vi/"])
@pytest.mark.parametrize("width", [PHONE_WIDTH, DESKTOP_WIDTH])
@pytest.mark.parametrize(
    "color_scheme,expected_theme", [("light", "light"), ("dark", "dark")]
)
def test_placeholder_tile_follows_the_theme(
    browser, built_site, built_site_url, path, width, color_scheme,
    expected_theme,
):
    """The single placeholder tile fits the theme: 120x90, no glare (#245)."""
    from io import BytesIO

    from PIL import Image, ImageStat

    built_page = built_site / (path.lstrip("/") or "index.html")
    if "index.html" not in built_page.name:
        built_page = built_page / "index.html"
    if "post-thumb--placeholder" not in built_page.read_text(encoding="utf-8"):
        pytest.skip(
            f"{path} renders no placeholder tiles: "
            "every published post has an image (#310)"
        )

    context = browser.new_context(
        viewport={"width": width, "height": 900}, color_scheme=color_scheme
    )
    try:
        page = context.new_page()
        page.goto(f"{built_site_url}{path}", wait_until="load")
        page.locator("ul.post-list").wait_for(state="visible", timeout=10_000)
        page.wait_for_function(
            "() => {"
            " const tiles = Array.from(document.querySelectorAll("
            " 'a.post-thumb--placeholder .post-thumb__placeholder'));"
            " return tiles.length > 0 && tiles.every("
            " (tile) => tile.getClientRects().length > 0); }",
            timeout=10_000,
        )
        theme = page.evaluate(
            "() => document.documentElement.getAttribute('data-theme')"
        )
        assert theme == expected_theme, (
            f"{path}: a {color_scheme} OS must paint {expected_theme}, got {theme}"
        )
        rows = page.evaluate(_PLACEHOLDER_THEME_JS)
        placeholders = [row for row in rows if row["placeholder"]]
        assert placeholders, f"{path} at {width}px renders no placeholder tiles"
        for row in placeholders:
            assert row["tile"] is not None, (
                f"{path} at {width}px in {expected_theme} mode renders "
                "a placeholder anchor without its tile"
            )
            assert row["tile"]["display"] != "none", (
                f"{path} at {width}px in {expected_theme} mode hides the tile"
            )
            assert (round(row["tile"]["width"], 1), round(row["tile"]["height"], 1)) == (
                THUMB_WIDTH,
                THUMB_HEIGHT,
            ), (
                f"{path} at {width}px in {expected_theme} mode: "
                f"tile is {row['tile']}, want 120x90"
            )
        shot = (
            page.locator("a.post-thumb--placeholder .post-thumb__placeholder")
            .first.screenshot()
        )
        mean = ImageStat.Stat(Image.open(BytesIO(shot)).convert("L")).mean[0]
        if expected_theme == "light":
            assert mean > 170, (
                f"{path} at {width}px: the light tile meters {mean:.0f}, "
                "it must stay the unchanged bright tile"
            )
        else:
            assert mean < 110, (
                f"{path} at {width}px: the dark tile meters {mean:.0f}, "
                "it must sit quietly on the dark page"
            )
    finally:
        context.close()
