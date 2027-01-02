"""Guards for #141: every tap target is at least 24x24 CSS px (WCAG 2.2 SC 2.5.8).

A 360px audit measured the topic chips, pager links, social icons, language
pill and the opened mobile menu already at or above the minimum, so they are
pinned here without touching their styles. The sidebar links, TOC entries,
topic back-link, footer email link and desktop nav items fell short and were
lifted with `min-height` in `_sass/minima/custom/_tap-targets.scss` (#174) — CSS-only, no
markup restructuring, font sizes/margins/columns untouched.

Guarded here:

- the stylesheet carries a 24px minimum for each previously-small control,
  the opened mobile panel keeps its own padding, and the already-compliant
  controls keep the sizing that makes them pass (static);
- at 360px every interactive target on `/`, `/vi/`, a post page (with TOC)
  and a topic page (EN + VI) measures >= 24px in both dimensions: chips,
  pager, social icons, lang switcher, opened mobile menu items, sidebar
  titles / topic-post links / "view all" links, the phone FAB (JS path) or
  the inline TOC summary + entries (no-JS fallback), topic back-link and
  footer email (browser);
- at desktop width the nav items measure >= 24px tall (browser).

The browser guards use the session's shared `built_site`/`built_site_url`
fixtures from `conftest.py` (one `bundle exec jekyll build` for the whole
suite, served once over loopback HTTP). Third-party requests are aborted —
the local `style.css` fully defines the layout.
"""

import contextlib
import re
from pathlib import Path
from urllib.parse import urlparse

import conftest
import pytest

REPO_ROOT = Path(__file__).resolve().parents[2]
LAYOUT_SCSS = REPO_ROOT / "_sass" / "minima" / "_layout.scss"
TOPIC_PAGES_DIR = REPO_ROOT / "topics"
VI_TOPIC_PAGES_DIR = REPO_ROOT / "vi" / "topics"

PHONE_WIDTH = 360
DESKTOP_WIDTH = 1280

TOPIC_PAGE = f"/topics/{sorted(path.stem for path in TOPIC_PAGES_DIR.glob('*.md'))[0]}/"
VI_TOPIC_PAGE = f"/vi/topics/{sorted(path.stem for path in VI_TOPIC_PAGES_DIR.glob('*.md'))[0]}/"

# Controls the #141 audit found below 24px, each lifted with `min-height`.
# (The desktop nav items are the exception: font-dependent inline height, so
# `inline-block` + `min-height` scoped to desktop widths, pinned by
# `test_desktop_nav_items_meet_the_minimum_...` below.)
FIXED_SELECTORS = [
    ".sidebar-post__title",
    ".sidebar-topic__posts a",
    ".sidebar-topic__more",
    ".post-toc__summary",
    ".post-toc__item a",
    ".topic-page__back a",
    ".contact-list .u-email",
    # The minimum is pinned on the link itself, independent of the glyph
    # inside (inline SVG since #254, icon font before it).
    ".social-media-list a",
]

# The inline boxes among them also need `inline-block`, or the height cannot
# apply (and `min-width`, so a short label cannot shrink the other axis).
INLINE_FIXED_SELECTORS = [
    ".sidebar-topic__posts a",
    ".post-toc__item a",
    ".topic-page__back a",
    ".contact-list .u-email",
]

# Already at or above 24px in both dimensions before #141: pinned, untouched.
ALREADY_COMPLIANT = {
    "the pager keeps its 45px minimum": (
        LAYOUT_SCSS,
        r"\.pagination\s*\{[^}]*li\s*\{[^}]*min-width:\s*45px;[^}]*min-height:\s*45px;",
    ),
    "the social icons keep their 45px minimum": (
        LAYOUT_SCSS,
        r"\.social-media-list\s*\{[^}]*li\s*\{[^}]*min-width:\s*45px;[^}]*min-height:\s*45px;",
    ),
    "the language pill keeps its 44px minimum": (
        conftest.custom_styles_text(),
        r"\.lang-switcher\s*\{[^}]*min-width:\s*44px;[^}]*min-height:\s*44px;",
    ),
    "the mobile toggle keeps its 36px box": (
        LAYOUT_SCSS,
        r"\.nav-toggle\s*\{[^}]*width:\s*36px;[^}]*height:\s*36px;",
    ),
    "the chips keep the padding and line-height that clear 24px": (
        conftest.custom_styles_text(),
        r"\.topic-chip\s*\{[^}]*padding:\s*2px 10px;[^}]*line-height:\s*1\.6;",
    ),
}


def _read(path):
    return path.read_text(encoding="utf-8")


def _blocks(scss, selector):
    """All declaration blocks for `selector` (flat rules, no nesting).

    The #141 minima live together in the tap-targets partial (#174),
    while some selectors keep an earlier base rule — every block counts, since
    the cascade merges them.
    """
    matches = re.finditer(re.escape(selector) + r"\s*\{([^}]*)\}", scss)
    found = [match.group(1) for match in matches]
    assert found, f"{selector} has no rule in the custom styles"
    return found


# --- static guards (no Ruby, no browser) -----------------------------------


@pytest.mark.static
@pytest.mark.parametrize("selector", FIXED_SELECTORS, ids=lambda s: s)
def test_small_controls_carry_a_24px_minimum(selector):
    blocks = _blocks(conftest.custom_styles_text(), selector)
    assert any("min-height: $tap-target-minimum;" in block for block in blocks), (
        f"{selector} must keep `min-height: $tap-target-minimum` (24px, #141)"
    )
    if selector in INLINE_FIXED_SELECTORS:
        assert any("display: inline-block;" in block for block in blocks), (
            f"{selector} is an inline box: it needs `inline-block` for the "
            "minimum height to apply (#141)"
        )
        assert any("min-width: $tap-target-minimum;" in block for block in blocks), (
            f"{selector} must also keep `min-width: $tap-target-minimum` so a short label "
            "cannot shrink the other axis (#141)"
        )


@pytest.mark.static
def test_desktop_nav_items_meet_the_minimum_without_touching_the_mobile_panel():
    """Inline nav height follows the available fonts (22px with local fonts,
    19px on CI runners), so neither padding nor inheritance can guarantee the
    minimum — and plain `inline-block` would take the 54px header strut.
    Desktop items pin a 24px line box of their own plus `min-height`, scoped
    above the mobile breakpoint so the panel keeps its block rows and
    `5px 10px` padding.
    """
    scss = conftest.custom_styles_text()
    match = re.search(
        r"@media screen and \(min-width:[^)]*\)\s*\{\s*"
        r"\.site-nav \.nav-item\s*\{([^}]*)\}",
        scss,
    )
    assert match, (
        "desktop nav items must carry the minimum inside a min-width query"
    )
    block = match.group(1)
    assert "display: inline-block;" in block
    assert "line-height: $tap-target-minimum;" in block
    assert "min-width: $tap-target-minimum;" in block
    assert "min-height: $tap-target-minimum;" in block
    # Above the mobile breakpoint: the collapsible panel (max-width) can
    # never meet this rule, so its block rows are untouched.
    assert "$on-medium + 1px" in scss
    # The opened mobile panel keeps its roomy rows.
    assert "padding: 5px 10px;" in _read(LAYOUT_SCSS)


@pytest.mark.static
@pytest.mark.parametrize("note", sorted(ALREADY_COMPLIANT), ids=lambda s: s)
def test_already_compliant_controls_keep_their_sizing(note):
    source, pattern = ALREADY_COMPLIANT[note]
    # Entries are either a file to read or the concatenated custom styles (#174).
    text = _read(source) if isinstance(source, Path) else source
    label = source.name if isinstance(source, Path) else "custom styles"
    assert re.search(pattern, text, re.S), (
        f"{note} ({label})"
    )


# --- browser guards (need Ruby + a browser) ---------------------------------


def _toc_post_url(built_site):
    """URL of a built post page that renders TOC entries (deterministic)."""
    for path in sorted(built_site.rglob("*.html")):
        try:
            text = path.read_text(encoding="utf-8")
        except OSError:
            continue
        if "post-toc__item" not in text:
            continue
        relative = path.relative_to(built_site).as_posix()
        if path.name == "index.html":
            return "/" + relative[: -len("index.html")]
        return "/" + relative
    raise AssertionError("no built post page renders TOC entries")


_MEASURE_JS = """
(selectors) => {
  const out = {};
  for (const selector of selectors) {
    out[selector] = Array.from(document.querySelectorAll(selector))
      .map((el) => {
        const box = el.getBoundingClientRect();
        return {w: box.width, h: box.height,
                text: (el.textContent || '').trim().slice(0, 40)};
      })
      .filter((entry) => entry.w > 0 && entry.h > 0);
  }
  return out;
}
"""

# Selectors that must render (non-empty) on each page under test. The pager
# only exists on the paginated English home; the TOC only on long posts; the
# back link only on topic pages; the sidebar only on list pages.
LIST_PAGE_SELECTORS = [
    "a.topic-chip",
    ".social-media-list a",
    "a.lang-switcher",
    ".site-nav .nav-item",
    "a.sidebar-post__title",
    ".sidebar-topic__posts a",
    "a.sidebar-topic__more",
    ".contact-list .u-email",
]

POST_PAGE_SELECTORS = [
    "a.topic-chip",
    ".social-media-list a",
    "a.lang-switcher",
    ".site-nav .nav-item",
    # Phone FAB (#383): on the JS path the inline mount (summary + entries)
    # goes away entirely — the script hides it behind `html.toc-fab-on` and
    # moves its nav into the shut sheet — so the floating button is the ToC
    # target to measure here. The no-JS fallback keeps the inline list; it
    # is covered by `test_post_page_toc_without_javascript` below, and the
    # 24px SCSS minimum on the summary stays pinned by the static guard
    # above. Sheet rows only render measurably once the sheet opens, so
    # they belong to the sheet tests in `test_toc_spy.py`, not here.
    ".toc-fab",
    ".contact-list .u-email",
]

# No-JS fallback selectors (#383): with scripts disabled the FAB never
# reveals (it ships `hidden`) and the inline collapsed ToC stays the
# usable target, so both the summary and every entry must clear 24px.
NO_JS_TOC_SELECTORS = [
    ".post-toc__summary",
    ".post-toc__item a",
]


@contextlib.contextmanager
def _viewport(browser, built_site_url, width, height=800):
    """A context of the given width with third-party requests blocked."""
    context = browser.new_context(viewport={"width": width, "height": height})
    try:
        page = context.new_page()
        origin = urlparse(built_site_url).netloc
        page.route(
            "**/*",
            lambda route: route.continue_()
            if urlparse(route.request.url).netloc == origin
            else route.abort(),
        )
        yield page
    finally:
        context.close()


def _open(page, built_site_url, path):
    response = page.goto(f"{built_site_url}{path}", wait_until="load")
    assert response is not None and response.status == 200, (
        f"{path} did not load (status {response.status if response else 'none'})"
    )
    page.wait_for_selector(".site-nav", state="attached", timeout=10_000)
    return page


def _open_collapsed_rows(page):
    """Reveal the topic rows' links so their targets can be measured too."""
    page.evaluate(
        "() => document.querySelectorAll('details.sidebar-topic__group')"
        ".forEach((group) => { group.open = true; })"
    )


def _open_mobile_menu(page):
    page.locator(".nav-toggle").click()


def _assert_targets(measured, path, width, extra=()):
    required = set(measured) | set(extra)
    for selector, entries in measured.items():
        if selector in required:
            assert entries, (
                f"{path} at {width}px: no visible target for {selector}"
            )
        for entry in entries:
            assert entry["w"] >= 24 and entry["h"] >= 24, (
                f"{path} at {width}px: {selector} {entry['text']!r} measures "
                f"{entry['w']:.1f}x{entry['h']:.1f}, below the 24px minimum"
            )


@pytest.mark.parametrize(
    "path, selectors, extra",
    [
        ("/", LIST_PAGE_SELECTORS, (".pagination a",)),
        ("/vi/", LIST_PAGE_SELECTORS, ()),
        (TOPIC_PAGE, [*LIST_PAGE_SELECTORS, ".topic-page__back a"], ()),
        (VI_TOPIC_PAGE, [*LIST_PAGE_SELECTORS, ".topic-page__back a"], ()),
    ],
)
def test_list_page_targets_meet_the_minimum_at_360px(
    path, selectors, extra, built_site_url, browser,
):
    with _viewport(browser, built_site_url, PHONE_WIDTH) as page:
        _open(page, built_site_url, path)
        _open_collapsed_rows(page)
        _open_mobile_menu(page)
        measured = page.evaluate(_MEASURE_JS, selectors + list(extra))
        _assert_targets(measured, path, PHONE_WIDTH, extra)


def test_post_page_targets_meet_the_minimum_at_360px(
    built_site, built_site_url, browser,
):
    """JS path: the FAB replaces the inline ToC, so measure the FAB (#383)."""
    path = _toc_post_url(built_site)
    with _viewport(browser, built_site_url, PHONE_WIDTH) as page:
        _open(page, built_site_url, path)
        # The FAB reveals asynchronously (deferred scroll-spy): wait for the
        # handoff flag so the button has its 48px box before measuring.
        page.wait_for_function(
            "document.documentElement.classList.contains('toc-fab-on')",
            timeout=10_000,
        )
        _open_mobile_menu(page)
        measured = page.evaluate(_MEASURE_JS, POST_PAGE_SELECTORS)
        _assert_targets(measured, path, PHONE_WIDTH)
        fab = measured[".toc-fab"][0]
        assert fab["w"] >= 44 and fab["h"] >= 44, (
            f"{path} at {PHONE_WIDTH}px: the ToC button measures "
            f"{fab['w']:.1f}x{fab['h']:.1f}, below the 44px preferred size "
            "(#383)"
        )


def test_post_page_toc_stays_tappable_without_javascript(
    built_site, built_site_url, browser,
):
    """No-JS fallback: the inline ToC stays visible and tappable (#383).

    With scripts disabled the FAB never reveals and the inline collapsed
    ToC from #382 stays the usable target, so the summary and every entry
    must render and clear the 24px minimum here. (The JS path moves that
    nav into the shut sheet, so it is measured as the FAB above instead.)
    """
    path = _toc_post_url(built_site)
    context = browser.new_context(
        viewport={"width": PHONE_WIDTH, "height": 800},
        java_script_enabled=False,
    )
    try:
        page = context.new_page()
        origin = urlparse(built_site_url).netloc
        page.route(
            "**/*",
            lambda route: route.continue_()
            if urlparse(route.request.url).netloc == origin
            else route.abort(),
        )
        _open(page, built_site_url, path)
        assert page.locator(".toc-fab").is_hidden(), (
            f"{path}: the FAB must stay hidden without JS (#383)"
        )
        assert page.locator(".toc-sheet").is_hidden(), (
            f"{path}: the sheet must stay hidden without JS (#383)"
        )
        measured = page.evaluate(_MEASURE_JS, NO_JS_TOC_SELECTORS)
        _assert_targets(measured, path, PHONE_WIDTH)
    finally:
        context.close()


def test_desktop_nav_items_meet_the_minimum(built_site_url, browser):
    """Desktop keeps its design; the items just clear 24px tall (#141)."""
    with _viewport(browser, built_site_url, DESKTOP_WIDTH) as page:
        _open(page, built_site_url, "/")
        assert page.locator(".nav-toggle").is_hidden()
        measured = page.evaluate(_MEASURE_JS, [".site-nav .nav-item"])
        _assert_targets(measured, "/", DESKTOP_WIDTH)
