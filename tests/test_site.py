"""Static contract checks for the portfolio site (Python stdlib only)."""

import re
import unittest
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

SOCIAL_URLS = {
    "github": "https://github.com/Lokianpu",
    "instagram": "https://www.instagram.com/anpuloki?jplx=MWJseGhtb2dybXk1Yg%3D%3D&utm_source=qr",
    "telegram": "https://t.me/loki_look",
}

NAV_LINKS = [
    ("index.html#profile", "profile"),
    ("index.html#about", "short about"),
    ("index.html#stack", "stack"),
    ("index.html#skills", "skills"),
    ("index.html#contacts", "contacts"),
    ("Projects.html", "projects"),
    ("Tools.html", "tools"),
    ("Resources.html", "resources"),
]

HOME_SECTIONS = ["profile", "about", "stack", "skills", "contacts"]
PAGES = ["index.html", "Projects.html", "Tools.html", "Resources.html", "Stack.html"]
EXTERNAL_SCHEMES = ("http://", "https://")
IGNORED_SCHEMES = ("http://", "https://", "mailto:", "tel:", "data:")

CSS_TOKENS = {
    "--bg": "#0f090c",
    "--bg-elev": "#151014",
    "--surface": "#1b1418",
    "--line": "#2e2429",
    "--line-strong": "#43343c",
    "--ink": "#f5eef1",
    "--muted": "#b5a4ac",
    "--faint": "#927f88",
    "--accent": "#8f2d45",
    "--accent-hover": "#a63752",
    "--accent-text": "#e58aa0",
    "--accent-soft": "rgba(229, 138, 160, 0.12)",
    "--dot": "rgba(245, 238, 241, 0.42)",
}


def read(name):
    return (ROOT / name).read_text(encoding="utf-8")


def css():
    return read("STYLE.css")


def collapse(text):
    return re.sub(r"\s+", " ", text).strip()


class Element:
    """Tiny DOM node used by the static test parser."""

    __slots__ = ("tag", "attrs", "children", "parent")

    def __init__(self, tag, attrs, parent=None):
        self.tag = tag
        self.attrs = attrs
        self.children = []
        self.parent = parent

    def text(self):
        parts = []
        for child in self.children:
            if isinstance(child, str):
                parts.append(child)
            else:
                parts.append(child.text())
        return "".join(parts)

    def iter(self):
        yield self
        for child in self.children:
            if isinstance(child, Element):
                yield from child.iter()

    @property
    def child_elements(self):
        return [c for c in self.children if isinstance(c, Element)]

    def has_class(self, name):
        return name in self.attrs.get("class", "").split()

    def find_all(self, tag=None, cls=None, **attrs):
        found = []
        for node in self.iter():
            if node is self:
                continue
            if tag and node.tag != tag:
                continue
            if cls and not node.has_class(cls):
                continue
            if any(node.attrs.get(key) != value for key, value in attrs.items()):
                continue
            found.append(node)
        return found


VOID_TAGS = {
    "area", "base", "br", "col", "embed", "hr", "img", "input",
    "link", "meta", "param", "source", "track", "wbr",
}


class _PageParser(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.root = Element("#document", {})
        self.stack = [self.root]
        self.elements = []
        self.ids = []
        self.links = []
        self.templates = []
        self.script_bodies = []
        self._template_depth = 0

    def handle_starttag(self, tag, attrs):
        tag = tag.lower()
        attr = {name.lower(): ("" if value is None else value) for name, value in attrs}
        el = Element(tag, attr)
        if tag == "template":
            if self._template_depth == 0 and "id" in attr:
                self.templates.append(attr["id"])
            self._template_depth += 1
            self.stack.append(el)
            return
        if self._template_depth > 0:
            if tag not in VOID_TAGS:
                self.stack.append(el)
            return
        parent = self.stack[-1]
        el.parent = parent
        parent.children.append(el)
        self.elements.append((tag, attr))
        if "id" in attr:
            self.ids.append(attr["id"])
        if tag == "a":
            self.links.append((attr.get("href"), attr))
        if tag == "script":
            self.script_bodies.append([])
        if tag not in VOID_TAGS:
            self.stack.append(el)

    def handle_startendtag(self, tag, attrs):
        self.handle_starttag(tag, attrs)
        if tag.lower() not in VOID_TAGS:
            self.handle_endtag(tag)

    def handle_endtag(self, tag):
        tag = tag.lower()
        if tag == "template" and self._template_depth > 0:
            self._template_depth -= 1
        for i in range(len(self.stack) - 1, 0, -1):
            if self.stack[i].tag == tag:
                del self.stack[i:]
                break

    def handle_data(self, data):
        if self._template_depth > 0:
            return
        top = self.stack[-1]
        if top.tag == "script":
            self.script_bodies[-1].append(data)
            return
        if any(el.tag in ("head", "style", "noscript") for el in self.stack):
            return
        top.children.append(data)


class Page:
    """Parsed page view with inert template content removed."""

    def __init__(self, name, parser, raw):
        self.name = name
        self.raw = raw
        self.root = parser.root
        self.elements = parser.elements
        self.ids = parser.ids
        self.links = parser.links
        self.templates = parser.templates
        self.script_bodies = ["".join(parts) for parts in parser.script_bodies]
        self.visible_text = collapse(parser.root.text())

    def has_template(self, template_id):
        pattern = r"<template\b[^>]*\bid\s*=\s*['\"]" + re.escape(template_id) + r"['\"]"
        return re.search(pattern, self.raw, re.I) is not None

    def css(self):
        return css()


def parse(name):
    raw = read(name)
    parser = _PageParser()
    parser.feed(raw)
    parser.close()
    return Page(name, parser, raw)


def links_with_class(page, root, cls):
    """Return (href, collapsed lowercase label) for anchors with cls under root."""
    result = []
    for anchor in root.find_all("a", cls=cls):
        label = collapse(anchor.text()).lower()
        result.append((anchor.attrs.get("href"), label))
    return result


def social_pairs(root):
    """Return [(name, href)] for anchors inside the first .socials wrapper."""
    wrappers = root.find_all(cls="socials")
    if not wrappers:
        return []
    pairs = []
    for anchor in wrappers[0].find_all("a"):
        label = collapse(anchor.text()).lower().replace("\u2197", "").strip()
        pairs.append((label, anchor.attrs.get("href")))
    return pairs


def first_footer_nav(page):
    footers = page.root.find_all("footer", cls="site-footer")
    if not footers:
        return None
    navs = footers[0].find_all("nav")
    return navs[0] if navs else None


def nav_pairs(nav):
    """Return [(collapsed lowercase label, href)] for anchors in nav."""
    pairs = []
    for anchor in nav.find_all("a"):
        label = collapse(anchor.text()).lower().replace("\u2197", "").strip()
        pairs.append((label, anchor.attrs.get("href")))
    return pairs


def local_targets(page):
    """Yield (tag, attr, value) for every live href/src on the page."""
    for node in page.root.iter():
        if node.tag == "#document":
            continue
        for attr in ("href", "src"):
            value = node.attrs.get(attr)
            if value is not None:
                yield node.tag, attr, value


def strip_css_comments(source):
    return re.sub(r"/\*.*?\*/", "", source, flags=re.S)


def brace_block(source, open_index):
    depth = 0
    for index in range(open_index, len(source)):
        char = source[index]
        if char == "{":
            depth += 1
        elif char == "}":
            depth -= 1
            if depth == 0:
                return source[open_index + 1:index]
    raise AssertionError("Unbalanced CSS braces starting at index %d" % open_index)


def css_block(source, selector):
    clean = strip_css_comments(source)
    pattern = re.compile(r"(?:^|\})\s*" + re.escape(selector) + r"\s*\{")
    match = pattern.search(clean)
    if match is None:
        raise AssertionError("CSS rule not found: %s" % selector)
    return brace_block(clean, match.end() - 1)


def css_media_block(source, query):
    clean = strip_css_comments(source)
    pattern = re.compile(
        r"@media\s*\(\s*" + re.escape(query) + r"\s*\)\s*\{"
    )
    match = pattern.search(clean)
    if match is None:
        raise AssertionError("CSS media block not found: %s" % query)
    return brace_block(clean, match.end() - 1)


def js_block(source, open_index):
    depth = 0
    in_string = None
    escaped = False
    index = open_index
    while index < len(source):
        char = source[index]
        if in_string:
            if escaped:
                escaped = False
            elif char == "\\":
                escaped = True
            elif char == in_string:
                in_string = None
        elif char in ("'", '"', "`"):
            in_string = char
        elif char == "{":
            depth += 1
        elif char == "}":
            depth -= 1
            if depth == 0:
                return source[open_index + 1:index]
        index += 1
    raise AssertionError("Unbalanced JS braces starting at index %d" % open_index)


class SiteTask1Tests(unittest.TestCase):
    def test_home_shell_and_links(self):
        page = parse("index.html")
        raw_lower = page.raw.lower()

        html_el = page.root.find_all("html")[0]
        self.assertEqual(html_el.attrs.get("lang"), "en")
        meta = [el for el in page.root.find_all("meta")
                if el.attrs.get("name") == "color-scheme"]
        self.assertTrue(any(el.attrs.get("content") == "dark" for el in meta))

        remote_fonts = [el for el in page.root.find_all("link")
                        if "fonts.googleapis.com" in el.attrs.get("href", "")
                        or "fonts.gstatic.com" in el.attrs.get("href", "")]
        self.assertEqual(remote_fonts, [])
        source = css()
        for family in ("Geist", "Geist Mono", "Source Serif 4"):
            self.assertIn('font-family: "%s";' % family, source)
        for font_file in (
            "geist-latin-wght-normal.woff2",
            "geist-mono-latin-wght-normal.woff2",
            "source-serif-4-latin-opsz-normal.woff2",
        ):
            self.assertIn("resources/fonts/%s" % font_file, source)
            self.assertTrue((ROOT / "resources/fonts" / font_file).is_file())
        for font_file in (
            "geist-latin-ext-wght-normal.woff2",
            "geist-mono-latin-ext-wght-normal.woff2",
            "source-serif-4-latin-ext-opsz-normal.woff2",
        ):
            self.assertNotIn("resources/fonts/%s" % font_file, source)
            self.assertFalse((ROOT / "resources/fonts" / font_file).exists())
        self.assertNotIn("Geist+Pixel", source)
        self.assertNotIn("font-awesome", raw_lower)
        self.assertNotIn("cdnjs", raw_lower)

        h1s = page.root.find_all("h1")
        self.assertEqual(len(h1s), 1)
        self.assertEqual(collapse(h1s[0].text()).lower(), "jansen talento almoete")

        mains = [el for el in page.root.find_all("main") if el.attrs.get("id") == "main"]
        self.assertEqual(len(mains), 1)
        self.assertTrue(mains[0].has_class("page"))
        skip_links = page.root.find_all("a", cls="skip-link")
        self.assertEqual(skip_links, [])

        scripts = page.root.find_all("script")
        external = [s for s in scripts if s.attrs.get("src") == "scripts.js"]
        self.assertEqual(len(external), 1)
        self.assertIn("defer", external[0].attrs)
        inline_with_text = [body for script, body in zip(scripts, page.script_bodies)
                            if not script.attrs.get("src") and body.strip()]
        self.assertEqual(inline_with_text, [])

        section_ids = [el.attrs.get("id")
                       for el in page.root.find_all("section", cls="section")]
        self.assertEqual(section_ids, HOME_SECTIONS)

        sidebars = page.root.find_all("aside", cls="sidebar")
        self.assertEqual(len(sidebars), 1)
        sidebar = sidebars[0]
        self.assertEqual(links_with_class(page, sidebar, "side-link"), NAV_LINKS)
        side_navs = sidebar.find_all("nav", cls="side-nav")
        self.assertEqual(len(side_navs), 1)
        self.assertEqual(side_navs[0].attrs.get("aria-label"), "Primary")
        self.assertEqual(social_pairs(sidebar), list(SOCIAL_URLS.items()))
        for anchor in sidebar.find_all(cls="socials")[0].find_all("a"):
            self.assertIn("\u2197", collapse(anchor.text()))

        toggles = [b for b in page.root.find_all("button")
                   if b.attrs.get("id") == "menuToggle"]
        self.assertEqual(len(toggles), 1)
        toggle = toggles[0]
        self.assertTrue(toggle.has_class("menu-toggle"))
        self.assertEqual(toggle.attrs.get("type"), "button")
        self.assertEqual(toggle.attrs.get("aria-controls"), "mobile-menu")
        self.assertEqual(toggle.attrs.get("aria-expanded"), "false")

        overlays = [el for el in page.root.find_all("div", cls="mobile-menu")
                    if el.attrs.get("id") == "mobile-menu"]
        self.assertEqual(len(overlays), 1)
        overlay = overlays[0]
        self.assertIn("hidden", overlay.attrs)
        self.assertEqual(overlay.attrs.get("role"), "dialog")
        self.assertEqual(overlay.attrs.get("aria-modal"), "true")
        self.assertEqual(overlay.attrs.get("aria-label"), "Site navigation")
        self.assertEqual(links_with_class(page, overlay, "mobile-link"), NAV_LINKS)
        mobile_navs = overlay.find_all("nav", cls="mobile-nav")
        self.assertEqual(len(mobile_navs), 1)
        self.assertEqual(mobile_navs[0].attrs.get("aria-label"), "Mobile primary")
        self.assertEqual(social_pairs(overlay), list(SOCIAL_URLS.items()))

        for href, _attrs in page.links:
            self.assertNotEqual(href, "#")
        self.assertIsNone(re.search(r'href\s*=\s*["\']#["\']', page.raw))

    def test_home_content(self):
        page = parse("index.html")
        text = page.visible_text

        services = [collapse(el.text()) for el in page.root.find_all("li", cls="service-item")]
        self.assertEqual(services, [
            "Tech Support",
            "Web Development",
            "Application Development",
            "System Development",
            "Software Development",
        ])
        self.assertNotIn("Experience", text)
        self.assertNotIn("N/A", text)

        sections = {}
        for section in page.root.find_all("section", cls="section"):
            sid = section.attrs.get("id")
            sections[sid] = section
            self.assertEqual(section.attrs.get("aria-labelledby"), sid + "-title")
            headings = section.find_all("h2")
            self.assertEqual(len(headings), 1, sid)
            self.assertEqual(headings[0].attrs.get("id"), sid + "-title")

        self.assertNotIn("hero", page.ids)
        section_ids = [el.attrs.get("id")
                       for el in page.root.find_all("section", cls="section")]
        self.assertEqual(section_ids[0], "profile")
        headings = {
            sid: collapse(section.find_all("h2")[0].text())
            for sid, section in sections.items()
        }
        self.assertEqual(headings["profile"], "01 \u2014 profile")
        self.assertEqual(headings["about"], "02 \u2014 short about")
        self.assertEqual(headings["stack"], "03 \u2014 stack")
        self.assertEqual(headings["skills"], "04 \u2014 skills")
        self.assertEqual(headings["contacts"], "05 \u2014 contacts")

        profile = sections["profile"]
        profile_text = collapse(profile.text())
        self.assertEqual(
            collapse(profile.find_all("h1")[0].text()).lower(),
            "jansen talento almoete",
        )
        self.assertIn("Developer | Tech Support", profile_text)
        self.assertIn("open for freelance",
                      profile_text)
        profile_links = profile.find_all("a")
        profile_hrefs = [a.attrs.get("href") for a in profile_links]
        self.assertIn("#contacts", profile_hrefs)
        contact_link = profile_links[profile_hrefs.index("#contacts")]
        self.assertFalse(contact_link.attrs["href"].startswith("mailto:"))
        self.assertIn("Projects.html", profile_hrefs)
        for href in SOCIAL_URLS.values():
            self.assertIn(href, profile_hrefs)
        profile_imgs = [img for img in profile.find_all("img")
                        if img.attrs.get("src") == "resources/img/Mypic.jpg"]
        self.assertEqual(len(profile_imgs), 1)
        profile_img = profile_imgs[0]
        self.assertEqual(profile_img.attrs.get("alt"), "Jansen Talento Almoete")
        self.assertEqual(profile_img.attrs.get("width"), "581")
        self.assertEqual(profile_img.attrs.get("height"), "581")
        self.assertEqual(profile_img.attrs.get("decoding"), "async")

        about_copies = page.root.find_all(cls="about-copy")
        self.assertEqual(len(about_copies), 1)
        about_paragraphs = [c for c in about_copies[0].child_elements if c.tag == "p"]
        self.assertEqual(len(about_paragraphs), 2)
        about_text = collapse(about_copies[0].text())
        for needle in ("University of Camarines Norte", "tech enthusiast"):
            self.assertIn(needle, about_text)

        for category in ("TECHNOLOGIES", "TOOLS & PLATFORMS",
                         "TECH SUPPORT SKILLS", "SOFT SKILLS"):
            self.assertIn(category, text)
        skill_items = [
            collapse(li.text())
            for li in sections["stack"].find_all("li")
            + sections["skills"].find_all("li")
        ]
        expected_skills = [
            "Java", "MySQL", "HTML5", "CSS3", "JavaScript",
            "OpenCode", "Visual Studio Code",
            "Figma", "Android Studio", "Git & GitHub",
            "Technical troubleshooting", "OS and software installation",
            "System maintenance", "Hardware repair", "Tech consultant",
            "Real world problem solving", "Team collaboration", "Communication",
            "Quality output", "Project management", "Attention to detail",
        ]
        self.assertEqual(skill_items, expected_skills)
        for spot in ("Java", "MySQL", "Hardware repair", "Attention to detail"):
            self.assertIn(spot, text)

        hrefs = [href for href, _attrs in page.links]
        self.assertIn("mailto:grimconrad07@gmail.com", hrefs)
        self.assertIn("https://t.me/loki_look", hrefs)
        copy_buttons = [b for b in page.root.find_all("button")
                        if b.attrs.get("data-copy") == "grimconrad07@gmail.com"]
        self.assertEqual(len(copy_buttons), 1)
        self.assertEqual(copy_buttons[0].attrs.get("type"), "button")
        live_regions = [el for el in page.root.iter()
                        if el.attrs.get("aria-live") == "polite"]
        self.assertEqual(live_regions, [])
        self.assertEqual(page.root.find_all(cls="copy-status"), [])

        imgs = [img for img in page.root.find_all("img")
                if img.attrs.get("src") == "resources/img/Mypic.jpg"]
        self.assertEqual(len(imgs), 1)
        img = imgs[0]
        self.assertEqual(img.attrs.get("alt"), "Jansen Talento Almoete")
        self.assertEqual(img.attrs.get("width"), "581")
        self.assertEqual(img.attrs.get("height"), "581")
        self.assertEqual(img.attrs.get("decoding"), "async")

        footers = page.root.find_all("footer", cls="site-footer")
        self.assertEqual(len(footers), 1)
        self.assertIn("\u00a9 2026 Jansen Talento Almoete", collapse(footers[0].text()))

    def test_css_tokens_and_legacy_removed(self):
        source = css()
        flat = collapse(source)
        for token, value in CSS_TOKENS.items():
            self.assertIn("%s: %s;" % (token, value), flat)
        self.assertRegex(flat, r"color-scheme:\s*dark")
        self.assertRegex(css_block(source, ".sidebar"), r"overflow-y:\s*auto")
        self.assertRegex(css_block(source, ".socials"), r"margin-top:\s*auto")
        self.assertRegex(css_block(source, ".mobile-menu"), r"overflow-y:\s*auto")
        self.assertRegex(css_block(source, ".mobile-menu[hidden]"), r"display:\s*none")
        self.assertRegex(css_block(source, ".mobile-bar"), r"position:\s*sticky")
        self.assertIn(":focus-visible", source)
        self.assertIn("prefers-reduced-motion: reduce", flat)
        self.assertIn("1024px", source)
        self.assertNotIn(".skip-link", source)
        for legacy in (
            "liquid-glass", "Arial", "#4facfe", "background.jpg",
            "font-awesome", "cdnjs", ".empty-state", ".pill",
            ".pill-accent", ".mono-label", ".sr-only", "--t-hover",
        ):
            self.assertNotIn(legacy, source)

    def test_card_hover_dot_strip_contract(self):
        source = css()
        flat = collapse(source)
        self.assertIn("--hover-dot-column-count: 4;", flat)
        dots = css_block(
            source,
            ".service-item::before,\n.gear-card-copy::before,\n"
            ".project-card::before,\n.resource-link::before",
        )
        self.assertIn("position: absolute", dots)
        self.assertIn("z-index: 0", dots)
        self.assertIn(
            "width: calc(var(--hover-dot-column-count) * 8px)",
            dots,
        )
        self.assertIn("top: 1px", dots)
        self.assertIn("bottom: 1px", dots)
        self.assertNotIn("height:", dots)
        self.assertNotIn("transform:", dots)
        self.assertIn("pointer-events: none", dots)
        self.assertIn(
            "var(--accent-text) 1px, transparent 1.4px",
            dots,
        )
        self.assertIn("background-size: 8px 8px", dots)
        self.assertIn(
            "mask-image: linear-gradient(to right, #000, transparent)",
            dots,
        )

        visible = css_block(
            source,
            ".service-item:hover::before,\n"
            ".gear-card-link:hover .gear-card-copy::before,\n"
            ".gear-card-link:focus-visible .gear-card-copy::before,\n"
            ".gear-card:hover .gear-card-copy::before,\n"
            ".project-card:hover::before,\n"
            ".project-card:focus-within::before,\n"
            ".resource-link:hover::before,\n"
            ".resource-link:focus-visible::before",
        )
        self.assertIn("opacity: 1", visible)
        content = css_block(
            source,
            ".service-content,\n.gear-card-copy > *,\n.gear-card img,\n"
            ".project-card > *,\n.resource-link > *",
        )
        self.assertIn("position: relative", content)
        self.assertIn("z-index: 1", content)
        shadow = css_block(
            source,
            ".service-item:hover .service-content,\n"
            ".gear-card:hover .gear-card-copy > *,\n"
            ".gear-card:hover img,\n"
            ".gear-card-link:focus-visible .gear-card-copy > *,\n"
            ".gear-card-link:focus-visible img,\n"
            ".project-card:hover > *,\n"
            ".project-card:focus-within > *,\n"
            ".resource-link:hover > *,\n"
            ".resource-link:focus-visible > *",
        )
        self.assertIn(
            "filter: drop-shadow(0 1px 2px rgba(0, 0, 0, 0.9))",
            shadow,
        )
        service_hover = css_block(source, ".service-item:hover")
        self.assertNotIn("inset 2px 0 0", service_hover)

    def test_narrow_centered_shell_layout(self):
        source = css()
        flat = collapse(source)
        for token in ("--sidebar-width: 12rem;", "--reading-width: 42rem;",
                      "--shell-max: 70rem;"):
            self.assertIn(token, flat)

        shell = css_block(source, ".site-shell")
        self.assertRegex(shell, r"max-width:\s*var\(--shell-max\)")
        self.assertRegex(shell, r"margin-inline:\s*auto")
        for selector in (".page", ".site-footer"):
            self.assertRegex(
                css_block(source, selector),
                r"max-width:\s*var\(--reading-width\)",
                selector,
            )

        desktop = css_media_block(source, "min-width: 1024px")
        shell_block = css_block(desktop, ".site-shell")
        self.assertRegex(
            shell_block,
            r"grid-template-columns:\s*var\(--sidebar-width\)\s+"
            r"minmax\(0,\s*var\(--reading-width\)\)",
        )
        sidebar = css_block(desktop, ".sidebar")
        self.assertRegex(sidebar, r"position:\s*sticky")
        self.assertRegex(sidebar, r"grid-column:\s*1")
        self.assertRegex(sidebar, r"grid-row:\s*1\s*/\s*span\s*2")
        page_block = css_block(desktop, ".page")
        footer_block = css_block(desktop, ".site-footer")
        for block in (page_block, footer_block):
            self.assertRegex(block, r"grid-column:\s*2")
        self.assertNotRegex(page_block, r"margin-left:\s*max\(")

        self.assertRegex(css_block(source, ".mobile-bar"),
                         r"position:\s*sticky")
        self.assertRegex(css_block(source, ".sidebar"),
                         r"overflow-y:\s*auto")
        self.assertRegex(css_block(source, ".socials"),
                         r"margin-top:\s*auto")
        self.assertRegex(css_block(source, ".mobile-menu"),
                         r"overflow-y:\s*auto")

    def test_profile_portrait_and_welcome(self):
        page = parse("index.html")
        self.assertNotIn("hero", page.ids)
        profiles = [s for s in page.root.find_all("section", cls="section")
                    if s.attrs.get("id") == "profile"]
        self.assertEqual(len(profiles), 1)
        profile_imgs = [img for img in profiles[0].find_all("img")
                        if img.attrs.get("src") == "resources/img/Mypic.jpg"]
        self.assertEqual(len(profile_imgs), 1)

        source = css()
        photo_img = css_block(source, ".profile-photo img")
        self.assertRegex(photo_img, r"border:\s*0(?:\s|;)")
        self.assertNotRegex(photo_img, r"border:\s*1px")
        self.assertRegex(photo_img, r"border-radius:\s*50%")
        self.assertRegex(
            photo_img, r"(?<!-webkit-)mask-image:\s*radial-gradient"
        )
        self.assertRegex(
            photo_img, r"-webkit-mask-image:\s*radial-gradient"
        )
        self.assertNotIn(".profile-photo::before", source)

        photo_block = css_block(source, ".profile-photo")
        self.assertRegex(photo_block, r"width:\s*clamp\(160px")
        welcome_760 = css_block(
            css_media_block(source, "min-width: 760px"), ".profile-welcome"
        )
        self.assertRegex(welcome_760, r"220px")

    def test_reduced_type_scale(self):
        source = css()
        self.assertRegex(css_block(source, "body"), r"font-size:\s*14px")
        about = css_block(source, ".about-copy")
        self.assertRegex(about, r"font-size:\s*15\.5px")
        self.assertRegex(about, r"line-height:\s*1\.7")
        self.assertRegex(css_block(source, ".section-head"),
                         r"font-size:\s*11px")
        self.assertRegex(
            css_block(source, ".group-label"),
            r"font-size:\s*9\.5px",
        )
        for selector in ("#profile h1", ".page-title"):
            block = css_block(source, selector)
            self.assertRegex(block, r"font-size:\s*clamp\([^;]*2\.4rem\)")
        role = css_block(source, ".profile-role")
        self.assertRegex(role, r"font-size:\s*clamp\([^;]*0\.95rem\)")

    def test_overlay_touch_targets_and_shell_geometry(self):
        source = css()
        desktop = css_media_block(source, "min-width: 1024px")
        tablet = css_media_block(source, "min-width: 640px")
        wide = css_media_block(source, "min-width: 760px")
        flat = collapse(source)

        self.assertRegex(
            css_block(source, ".profile-socials a"), r"min-height:\s*44px"
        )
        self.assertRegex(
            css_block(desktop, ".profile-socials a"), r"min-height:\s*36px"
        )

        menu = css_block(source, ".mobile-menu")
        self.assertRegex(
            menu,
            r"var\(--menu-top,\s*var\(--mobile-bar-height\)\)",
        )
        self.assertIn("--menu-top", read("scripts.js"))
        self.assertRegex(
            css_block(tablet, ".mobile-menu"),
            r"padding-inline:\s*calc\(1rem \+ 1px \+ var\(--shell-pad-x\)\)",
        )

        self.assertIn("--shell-pad-x: clamp(1rem, 5vw, 1.25rem);", flat)
        self.assertRegex(
            css_block(tablet, ":root"),
            r"--shell-pad-x:\s*clamp\(1\.25rem, 5vw, 3\.5rem\)",
        )

        shell_640 = collapse(css_block(tablet, ".site-shell"))
        self.assertIn("border: var(--hairline)", shell_640)
        self.assertIn("border-radius: var(--radius-card)", shell_640)
        self.assertIn("min-height: calc(100dvh - 2rem)", shell_640)

        self.assertRegex(
            css_block(desktop, ".site-footer"), r"grid-row:\s*2"
        )
        sidebar = collapse(css_block(desktop, ".sidebar"))
        self.assertIn(
            "top: calc(1rem + 1px + var(--shell-pad-y))", sidebar
        )
        self.assertIn(
            "height: calc(100dvh - 2rem - 2px - var(--shell-pad-y) - 1.75rem)",
            sidebar,
        )
        self.assertIn(
            "max-height: calc(100dvh - 2rem - 2px - var(--shell-pad-y) - 1.75rem)",
            sidebar,
        )

        self.assertRegex(
            css_block(source, "#profile::before"), r"width:\s*min\(24rem, 40%\)"
        )
        self.assertRegex(
            css_block(wide, "#profile::before"), r"width:\s*min\(24rem, 58%\)"
        )

    def test_scripts_contract(self):
        js = read("scripts.js")
        for needle in ("initMobileMenu", "initScrollSpy", "initCopyEmail",
                       "Escape", "aria-expanded", "navigator.clipboard.writeText",
                       "execCommand", "Tab", "resize", "inert", "textContent"):
            self.assertIn(needle, js)
        for section_id in HOME_SECTIONS:
            self.assertRegex(js, r"['\"]%s['\"]" % section_id)
        self.assertNotRegex(js, r"['\"]hero['\"]")

        try_blocks = [js_block(js, match.end() - 1)
                      for match in re.finditer(r"\btry\s*\{", js)]
        self.assertTrue(try_blocks)
        self.assertTrue(any("navigator.clipboard.writeText" in block
                            for block in try_blocks))

        self.assertNotIn("Email copied to clipboard.", js)
        self.assertNotIn("Copy failed", js)
        self.assertNotIn("copy-status", js)
        self.assertRegex(js, r"\.textContent\s*=")
        for legacy in ("carousel", "prevSlide", "nextSlide", "navToggle"):
            self.assertNotIn(legacy, js)
        self.assertEqual(js.count("DOMContentLoaded"), 1)


class SiteTask2Tests(unittest.TestCase):
    def test_projects_cards_inventory(self):
        page = parse("Projects.html")

        h1s = page.root.find_all("h1")
        self.assertEqual(len(h1s), 1)
        self.assertEqual(collapse(h1s[0].text()).lower(), "projects")

        text = page.visible_text
        self.assertIn("Selected apps and games from my public GitHub repositories.",
                      text)
        for needle in ("coming soon", "Percky", "MoniStock", "Live Demo",
                       "Team MoniStock"):
            self.assertNotIn(needle, text)

        self.assertEqual(page.root.find_all(cls="empty-state"), [])
        self.assertEqual(page.root.find_all(cls="carousel"), [])
        self.assertEqual(page.templates, [])
        self.assertEqual(page.root.find_all("img"), [])
        main = page.root.find_all("main")[0]
        self.assertEqual(main.find_all("svg"), [])

        cards = page.root.find_all("article", cls="project-card")
        expected = [
            (
                "web experience",
                "Fireworks",
                "Personalized New Year fireworks show with song selection, shareable links, and two themed finales.",
                ["JavaScript", "Canvas"],
                [
                    ("https://fireworkscoundown.vercel.app/", "demo"),
                    ("https://fireworkscoundown.vercel.app/relatives/?song=1", "family demo"),
                ],
                "Role: Solo developer",
            ),
            (
                "android app",
                "RUNOVA v1.0",
                "Android running app with a calendar dashboard, daily targets, analytics, profile, and settings.",
                ["Java", "Android"],
                [("https://github.com/Lokianpu/RUNOVA-V-1.0", "github repository")],
                "Role: Lead developer",
            ),
            (
                "rhythm game",
                "BandRave",
                "Java Swing rhythm game with local song charts, hold notes, combo scoring, lives, and a leaderboard.",
                ["Java", "Swing"],
                [("https://github.com/Lokianpu/BandRave", "github repository")],
                "Role: Lead developer",
            ),
            (
                "memory game",
                "CAMAH Card Matching Game",
                "Java Swing memory card-matching game with account creation, saved-game loading, difficulty levels, and a leaderboard.",
                ["Java", "Swing"],
                [("https://github.com/Lokianpu/CAMAH-CardMatching", "github repository")],
                "Role: Lead developer",
            ),
        ]
        self.assertEqual(len(cards), len(expected))

        for card, (meta, title, desc, tags, expected_links, role) in zip(cards, expected):
            metas = card.find_all(cls="project-meta")
            self.assertEqual(len(metas), 1)
            self.assertEqual(collapse(metas[0].text()), meta)

            titles = card.find_all(cls="project-title")
            self.assertEqual(len(titles), 1)
            self.assertEqual(collapse(titles[0].text()), title)

            descriptions = card.find_all(cls="project-desc")
            self.assertEqual(len(descriptions), 1)
            self.assertEqual(collapse(descriptions[0].text()), desc)

            roles = card.find_all(cls="project-role")
            self.assertEqual(len(roles), 1)
            self.assertEqual(collapse(roles[0].text()), role)

            tag_items = card.find_all("li", cls="tag")
            self.assertEqual([collapse(tag.text()) for tag in tag_items], tags)

            links = card.find_all("a", cls="project-link")
            self.assertEqual(len(links), len(expected_links))
            for link, (href, label) in zip(links, expected_links):
                self.assertEqual(link.attrs.get("href"), href)
                self.assertEqual(link.attrs.get("target"), "_blank")
                rel = link.attrs.get("rel", "").split()
                self.assertIn("noopener", rel)
                self.assertIn("noreferrer", rel)
                self.assertIn(label, collapse(link.text()).lower())
                arrows = link.find_all(cls="project-link-arrow")
                self.assertEqual(len(arrows), 1)
                self.assertEqual(arrows[0].attrs.get("aria-hidden"), "true")
                self.assertEqual(collapse(arrows[0].text()), "\u2197")

        for href, _attrs in page.links:
            self.assertNotEqual(href, "#")

    def test_projects_card_styles(self):
        source = css()

        grid = css_block(source, ".project-grid")
        self.assertIn("display: grid", grid)
        self.assertRegex(
            grid, r"grid-template-columns:\s*minmax\(0,\s*1fr\)"
        )
        self.assertNotIn("auto-fit", grid)
        self.assertNotIn("justify-content", grid)

        phone = css_media_block(source, "min-width: 360px")
        self.assertRegex(
            phone,
            r"\.project-grid\s*\{\s*"
            r"grid-template-columns:\s*repeat\(2,\s*minmax\(0,\s*1fr\)\)",
        )

        compact = css_media_block(
            source, "min-width: 360px) and (max-width: 479px"
        )
        self.assertRegex(compact, r"\.project-grid\s*\{\s*gap:\s*0\.6rem")
        self.assertRegex(
            compact, r"\.project-card\s*\{\s*padding:\s*0\.75rem"
        )
        self.assertRegex(
            compact, r"\.project-title\s*\{[^}]*font-size:\s*13\.5px"
        )
        self.assertRegex(
            compact, r"\.project-desc\s*\{[^}]*font-size:\s*12px"
        )
        self.assertRegex(
            compact, r"\.project-card \.tag\s*\{[^}]*min-height:\s*24px"
        )

        capped = css_media_block(
            source, "min-width: 480px) and (max-width: 759px"
        )
        self.assertRegex(
            capped,
            r"\.project-grid\s*\{[^}]*"
            r"width:\s*min\(100%,\s*calc\(480px \+ 0\.85rem\)\)",
        )
        self.assertRegex(capped, r"margin-inline:\s*auto")

        medium = css_media_block(source, "min-width: 560px")
        self.assertNotIn(".project-grid", medium)

        wide = css_media_block(source, "min-width: 760px")
        self.assertRegex(
            wide,
            r"\.project-grid\s*\{\s*"
            r"grid-template-columns:\s*repeat\(3,\s*minmax\(0,\s*1fr\)\)",
        )

        card = css_block(source, ".project-card")
        self.assertRegex(card, r"width:\s*100%")
        self.assertRegex(card, r"height:\s*336px")
        self.assertIn("border: var(--hairline)", card)
        self.assertIn("border-radius: var(--radius-medium)", card)
        self.assertIn("background: var(--surface)", card)

        hover = css_block(source, ".project-card:hover,\n.project-card:focus-within")
        self.assertIn("border-color: var(--line-strong)", hover)
        self.assertNotIn("box-shadow: inset 2px 0 0", hover)

        title = css_block(source, ".project-title")
        self.assertIn("transition: color var(--t-micro) ease", title)
        title_hover = css_block(
            source,
            ".project-card:hover .project-title,\n"
            ".project-card:focus-within .project-title",
        )
        self.assertIn("color: var(--accent-text)", title_hover)

        link = css_block(source, ".project-link")
        self.assertIn("text-decoration: none", link)
        self.assertRegex(link, r"min-height:\s*44px")

    def test_projects_shell_and_active_state(self):
        page = parse("Projects.html")

        sidebars = page.root.find_all("aside", cls="sidebar")
        self.assertEqual(len(sidebars), 1)
        sidebar = sidebars[0]
        self.assertEqual(links_with_class(page, sidebar, "side-link"), NAV_LINKS)
        self.assertEqual(social_pairs(sidebar), list(SOCIAL_URLS.items()))

        overlays = [el for el in page.root.find_all("div", cls="mobile-menu")
                    if el.attrs.get("id") == "mobile-menu"]
        self.assertEqual(len(overlays), 1)
        overlay = overlays[0]
        self.assertIn("hidden", overlay.attrs)
        self.assertEqual(links_with_class(page, overlay, "mobile-link"),
                         NAV_LINKS)
        self.assertEqual(social_pairs(overlay), list(SOCIAL_URLS.items()))

        for root, cls in ((sidebar, "side-link"), (overlay, "mobile-link")):
            active = [a for a in root.find_all("a", cls=cls)
                      if a.attrs.get("href") == "Projects.html"]
            self.assertEqual(len(active), 1)
            self.assertEqual(active[0].attrs.get("aria-current"), "page")
            self.assertTrue(active[0].has_class("is-active"))
            for anchor in root.find_all("a", cls=cls):
                href = anchor.attrs.get("href")
                if href != "Projects.html":
                    self.assertNotIn("aria-current", anchor.attrs, href)
                    self.assertFalse(anchor.has_class("is-active"), href)


class SiteTask3Tests(unittest.TestCase):
    def test_tools_showroom_section_labels(self):
        self.assertTrue((ROOT / "Tools.html").is_file())
        page = parse("Tools.html")

        h1s = page.root.find_all("h1")
        self.assertEqual(len(h1s), 1)
        self.assertEqual(collapse(h1s[0].text()).lower(), "tools")

        sections = page.root.find_all(cls="gear-section")
        self.assertEqual(len(sections), 3)

        labels = [collapse(section.find_all("h2")[0].text())
                  for section in sections]
        self.assertEqual(labels, ["Desk Setup", "Everyday Carry", "Audio"])

        descriptions = [collapse(section.find_all("p")[0].text())
                        for section in sections]
        self.assertEqual(len(descriptions), 3)
        self.assertTrue(all(descriptions))

    def test_tools_showroom_photo_inventory(self):
        page = parse("Tools.html")

        cards = page.root.find_all("article", cls="gear-card")
        self.assertEqual(len(cards), 4)

        expected = [
            ("resources/img/macbook-air-m1-rose-gold.jpeg",
             "MacBook Air M1 — Rose Gold, 256GB"),
            ("resources/img/iphone-13-pro-silver.png",
             "iPhone 13 Pro — Silver, 128GB"),
            ("resources/img/north-face-borealis-classic.png",
             "The North Face Borealis Classic"),
            ("resources/img/tangzu-wan-er-sg2-red-lion.jpeg",
             "Tangzu Wan’er SG2 Red Lion Edition"),
        ]

        actual = []
        section_cards = []
        for section in page.root.find_all(cls="gear-section"):
            section_cards.extend(section.find_all("article", cls="gear-card"))
        self.assertEqual(len(section_cards), 4)

        for card in section_cards:
            images = card.find_all("img")
            self.assertEqual(len(images), 1)
            image = images[0]
            src = image.attrs.get("src")
            alt = collapse(image.attrs.get("alt", ""))
            self.assertTrue(alt)
            self.assertRegex(src, r"\.(?:jpe?g|png)$")
            self.assertTrue((ROOT / src).is_file(), src)

            names = card.find_all(cls="gear-name")
            self.assertEqual(len(names), 1)
            label = collapse(names[0].text())

            specs = card.find_all(cls="gear-spec")
            if label == "MacBook Air M1":
                self.assertEqual(len(specs), 1)
                spec = collapse(specs[0].text())
                self.assertEqual(spec, "Rose Gold, 256GB")
            elif label == "iPhone 13 Pro":
                self.assertEqual(len(specs), 1)
                spec = collapse(specs[0].text())
                self.assertEqual(spec, "Silver, 128GB")
            else:
                self.assertEqual(specs, [])
                spec = ""
            actual.append((src, " — ".join(part for part in (label, spec) if part)))

        self.assertEqual(actual, expected)

        expected_urls = {
            "MacBook Air M1": "https://www.apple.com/macbook-air/",
            "iPhone 13 Pro": "https://www.apple.com/iphone/",
            "The North Face Borealis Classic": "https://www.thenorthface.com/",
            "Tangzu Wan’er SG2 Red Lion Edition": "https://tangzu.net/",
        }
        for section in page.root.find_all(cls="gear-section"):
            for card in section.find_all("article", cls="gear-card"):
                self.assertEqual(card.find_all("a"), [])
                parent = card.parent
                self.assertTrue(parent.has_class("gear-card-link"))
                label = collapse(card.find_all(cls="gear-name")[0].text())
                self.assertEqual(parent.attrs.get("href"), expected_urls[label])
                self.assertEqual(parent.attrs.get("target"), "_blank")
                self.assertEqual(parent.attrs.get("rel"), "noopener noreferrer")

    def test_tools_showroom_text_inventory_and_static_styles(self):
        page = parse("Tools.html")

        gear_lists = page.root.find_all(cls="gear-list")
        self.assertEqual(len(gear_lists), 1)
        gear_list = gear_lists[0]

        sections = page.root.find_all(cls="gear-section")
        self.assertTrue(sections)
        last_section = sections[-1]
        self.assertIs(gear_list.parent, last_section.parent)
        siblings = gear_list.parent.child_elements
        self.assertLess(siblings.index(last_section), siblings.index(gear_list))

        groups = gear_list.find_all(cls="gear-list-group")
        self.assertEqual(len(groups), 3)
        titles = [collapse(group.find_all("h3")[0].text())
                  for group in groups]
        self.assertEqual(titles,
                         ["Desk Accessories", "Storage", "Personal Essentials"])

        for group in groups:
            descriptions = group.find_all("p")
            self.assertEqual(len(descriptions), 1)
            self.assertTrue(collapse(descriptions[0].text()))

        text = collapse(gear_list.text())
        for needle in ("laptop stand", "256GB external SSD",
                       "32GB USB drive", "photochromic and anti-radiation glasses"):
            self.assertIn(needle, text)

        section_links = [
            link
            for section in sections
            for link in section.find_all("a")
        ]
        self.assertEqual(len(section_links), 4)
        self.assertTrue(all(link.has_class("gear-card-link") for link in section_links))
        self.assertEqual(gear_list.find_all("a"), [])

        source = page.css()
        grid = css_block(source, ".gear-grid")
        self.assertIn("display: grid", grid)
        self.assertRegex(
            grid, r"grid-template-columns:\s*repeat\(2,\s*minmax\(0,\s*1fr\)\)"
        )
        self.assertNotIn("auto-fit", grid)

        list_grid = css_block(source, ".gear-list")
        self.assertRegex(
            list_grid, r"grid-template-columns:\s*minmax\(0,\s*1fr\)"
        )

        medium = css_media_block(source, "min-width: 420px")
        self.assertRegex(
            medium,
            r"\.gear-list\s*\{\s*"
            r"grid-template-columns:\s*repeat\(2,\s*minmax\(0,\s*1fr\)\)",
        )
        self.assertNotRegex(medium, r"\.gear-grid")

        desktop = css_media_block(source, "min-width: 640px")
        self.assertRegex(
            desktop,
            r"\.gear-grid,\s*\.gear-list\s*\{\s*"
            r"grid-template-columns:\s*repeat\(3,\s*minmax\(0,\s*1fr\)\)",
        )

        stage = css_block(source, ".gear-image-stage")
        self.assertRegex(stage, r"aspect-ratio:\s*1\s*/\s*1")

        image = css_block(page.css(), ".gear-card img")
        self.assertIn("object-fit: contain", image)

        card_hover = css_block(source, ".gear-card:hover")
        self.assertIn("border-color: var(--line-strong)", card_hover)
        self.assertNotIn("box-shadow: inset 2px 0 0", card_hover)
        name_hover = css_block(source, ".gear-card:hover .gear-name")
        self.assertIn("color: var(--accent-text)", name_hover)
        list_item = css_block(source, ".gear-list-group li")
        self.assertNotIn("transition", list_item)

    def test_tools_shell_and_active_state(self):
        page = parse("Tools.html")

        sidebars = page.root.find_all("aside", cls="sidebar")
        self.assertEqual(len(sidebars), 1)
        sidebar = sidebars[0]
        self.assertEqual(links_with_class(page, sidebar, "side-link"), NAV_LINKS)
        self.assertEqual(social_pairs(sidebar), list(SOCIAL_URLS.items()))

        overlays = [el for el in page.root.find_all("div", cls="mobile-menu")
                    if el.attrs.get("id") == "mobile-menu"]
        self.assertEqual(len(overlays), 1)
        overlay = overlays[0]
        self.assertIn("hidden", overlay.attrs)
        self.assertEqual(links_with_class(page, overlay, "mobile-link"),
                         NAV_LINKS)
        self.assertEqual(social_pairs(overlay), list(SOCIAL_URLS.items()))

        for root, cls in ((sidebar, "side-link"), (overlay, "mobile-link")):
            active = [a for a in root.find_all("a", cls=cls)
                      if a.attrs.get("href") == "Tools.html"]
            self.assertEqual(len(active), 1)
            self.assertEqual(active[0].attrs.get("aria-current"), "page")
            self.assertTrue(active[0].has_class("is-active"))
            for anchor in root.find_all("a", cls=cls):
                href = anchor.attrs.get("href")
                if href != "Tools.html":
                    self.assertNotIn("aria-current", anchor.attrs, href)
                    self.assertFalse(anchor.has_class("is-active"), href)


class ResourcePageTests(unittest.TestCase):
    def test_resources_inventory_and_categories(self):
        self.assertTrue((ROOT / "Resources.html").is_file())
        page = parse("Resources.html")

        h1s = page.root.find_all("h1")
        self.assertEqual(len(h1s), 1)
        self.assertEqual(collapse(h1s[0].text()).lower(), "resources")

        expected = [
            (
                "ai-agent-development",
                "AI & Agent Development",
                [
                    (
                        "OpenCode CLI",
                        "https://opencode.ai/docs/",
                        "docs",
                        "Official documentation for the open-source AI coding agent.",
                    ),
                ],
            ),
            (
                "mentors-creators",
                "Mentors & Creators",
                [
                    (
                        "@joshuadablo.com",
                        "https://www.tiktok.com/@joshuadablo.com",
                        "tiktok",
                        "TikTok creator profile.",
                    ),
                    (
                        "Mar Wie (@marwie_ang)",
                        "https://www.tiktok.com/@marwie_ang",
                        "tiktok",
                        "TikTok creator profile.",
                    ),
                    (
                        "@paul_ablaza",
                        "https://www.tiktok.com/@paul_ablaza",
                        "tiktok",
                        "TikTok creator profile.",
                    ),
                    (
                        "Paul Martin Ablaza",
                        "https://www.youtube.com/@paulmartinablaza",
                        "youtube",
                        "YouTube channel for Paul Martin Ablaza.",
                    ),
                ],
            ),
            (
                "tools-platforms",
                "Tools & Platforms",
                [
                    (
                        "OmniRoute",
                        "https://github.com/cheaper-inference/OmniRoute",
                        "github",
                        "Open-source OpenAI-compatible AI gateway with smart routing, quota-aware fallback, caching, and token compression.",
                    ),
                    (
                        "Superpowers",
                        "https://github.com/obra/superpowers",
                        "github",
                        "Agentic skills framework and software development methodology.",
                    ),
                ],
            ),
            (
                "design-ui-ux",
                "Design & UI/UX",
                [
                    (
                        "Material Design 3",
                        "https://m3.material.io/",
                        "design system",
                        "Google's open-source design system with guidelines, styles, and components for user-friendly interfaces.",
                    ),
                    (
                        "Lucide",
                        "https://lucide.dev/",
                        "icons",
                        "Open-source library of consistent, customizable SVG icons.",
                    ),
                    (
                        "Simple Icons",
                        "https://simpleicons.org/?q=g+it",
                        "icons",
                        "Free SVG icons for popular brands.",
                    ),
                    (
                        "SVG Repo — Java Vectors",
                        "https://www.svgrepo.com/vectors/java/multicolor/",
                        "vectors",
                        "Open-licensed multicolor Java SVG icons and vectors.",
                    ),
                    (
                        "Fontsource",
                        "https://fontsource.org/",
                        "fonts",
                        "Browse and self-host open-source web fonts with CSS and npm packages.",
                    ),
                    (
                        "Grainrad",
                        "https://grainrad.com/",
                        "web tool",
                        "WebGPU-powered ASCII, dithering, and retro visual effects.",
                    ),
                    (
                        "Uiverse",
                        "https://uiverse.io/",
                        "ui components",
                        "Open-source collection of community-made CSS and Tailwind UI elements.",
                    ),
                    (
                        "shadcn/ui",
                        "https://ui.shadcn.com/",
                        "ui components",
                        "Accessible, customizable components you copy directly into your app.",
                    ),
                    (
                        "daisyUI",
                        "https://daisyui.com/",
                        "css components",
                        "Tailwind CSS component library with semantic classes and themes.",
                    ),
                    (
                        "Aceternity UI",
                        "https://ui.aceternity.com/",
                        "ui components",
                        "Copy-paste animated and interactive components for modern websites.",
                    ),
                    (
                        "Magic UI",
                        "https://magicui.design/",
                        "ui components",
                        "Open-source animated components and effects for React and Tailwind CSS.",
                    ),
                ],
            ),
            (
                "learning-documentation",
                "Learning & Documentation",
                [
                    (
                        "MDN Web Docs",
                        "https://developer.mozilla.org/en-US/docs/Web",
                        "docs",
                        "Reference documentation for HTML, CSS, JavaScript, and Web APIs.",
                    ),
                ],
            ),
        ]

        sections = page.root.find_all("section", cls="resource-section")
        self.assertEqual(len(sections), 5)
        self.assertEqual([s.attrs.get("id") for s in sections],
                         [sid for sid, _title, _items in expected])

        labels = [collapse(s.find_all("h2")[0].text()) for s in sections]
        for label, (_sid, title, _items) in zip(labels, expected):
            self.assertTrue(label.endswith(title), label)

        total_links = 0
        for section, (sid, _title, items) in zip(sections, expected):
            self.assertTrue(collapse(section.find_all("p")[0].text()))
            grids = section.find_all(cls="resource-grid")
            self.assertEqual(len(grids), 1)
            grid = grids[0]
            self.assertEqual(grid.find_all(cls="resource-empty"), [])
            self.assertEqual(section.find_all(cls="resource-empty"), [])
            self.assertEqual(section.find_all("img"), [])
            self.assertEqual(section.find_all("svg"), [])

            rows = []
            for anchor in grid.find_all("a", cls="resource-link"):
                titles = anchor.find_all(cls="resource-title")
                metas = anchor.find_all(cls="resource-meta")
                descs = anchor.find_all(cls="resource-desc")
                arrows = anchor.find_all(cls="resource-arrow")
                self.assertEqual(len(titles), 1, sid)
                self.assertEqual(len(metas), 1, sid)
                self.assertEqual(len(descs), 1, sid)
                self.assertEqual(len(arrows), 1, sid)
                self.assertEqual(arrows[0].text().strip(), "\u2197", sid)
                self.assertEqual(arrows[0].attrs.get("aria-hidden"), "true", sid)
                self.assertEqual(anchor.attrs.get("target"), "_blank", sid)
                rel = anchor.attrs.get("rel", "").split()
                self.assertIn("noopener", rel, sid)
                self.assertIn("noreferrer", rel, sid)
                rows.append((
                    collapse(titles[0].text()),
                    anchor.attrs.get("href"),
                    collapse(metas[0].text()),
                    collapse(descs[0].text()),
                ))
            self.assertEqual(rows, items, sid)
            self.assertGreaterEqual(len(rows), 1, sid)
            total_links += len(rows)
        self.assertEqual(total_links, 19)
        self.assertEqual(page.root.find_all(cls="resource-empty"), [])

        navs = page.root.find_all("nav", cls="resource-nav")
        self.assertEqual(len(navs), 1)
        anchors = navs[0].find_all("a")
        self.assertEqual([a.attrs.get("href") for a in anchors],
                         ["#" + sid for sid, _title, _items in expected])
        self.assertEqual([collapse(a.text()) for a in anchors],
                         ["ai & agent development", "mentors & creators",
                          "tools & platforms", "design & ui/ux",
                          "learning & documentation"])

    def test_resources_fixed_two_column_grid_and_no_images(self):
        source = css()

        grid = css_block(source, ".resource-grid")
        self.assertIn("display: grid", grid)
        self.assertRegex(
            grid, r"grid-template-columns:\s*minmax\(0,\s*1fr\)"
        )
        self.assertRegex(grid, r"gap:\s*0\s+1rem")
        self.assertNotIn("auto-fit", grid)

        header = css_block(source, ".resource-section-header")
        self.assertIn("border-bottom: var(--hairline-strong)", header)

        heading = css_block(source, ".resource-section-header h2")
        self.assertRegex(heading, r"font-size:\s*10px")
        self.assertIn("text-transform: uppercase", heading)
        self.assertIn("color: var(--faint)", heading)

        row = css_block(source, ".resource-link")
        self.assertIn("border-bottom: var(--hairline)", row)
        self.assertNotIn("border:", row)

        title = css_block(source, ".resource-title")
        self.assertRegex(title, r"font-size:\s*14px")

        desc = css_block(source, ".resource-desc")
        self.assertRegex(desc, r"font-size:\s*12px")

        desktop = css_media_block(source, "min-width: 640px")
        self.assertRegex(
            desktop,
            r"\.resource-grid\s*\{\s*"
            r"grid-template-columns:\s*repeat\(2,\s*minmax\(0,\s*1fr\)\)",
        )

        page = parse("Resources.html")
        self.assertEqual(page.root.find_all("img"), [])
        main = page.root.find_all("main")[0]
        self.assertEqual(main.find_all("svg"), [])

    def test_resources_shell_and_active_state(self):
        page = parse("Resources.html")

        sidebars = page.root.find_all("aside", cls="sidebar")
        self.assertEqual(len(sidebars), 1)
        sidebar = sidebars[0]
        self.assertEqual(links_with_class(page, sidebar, "side-link"),
                         NAV_LINKS)
        self.assertEqual(social_pairs(sidebar), list(SOCIAL_URLS.items()))

        overlays = [el for el in page.root.find_all("div", cls="mobile-menu")
                    if el.attrs.get("id") == "mobile-menu"]
        self.assertEqual(len(overlays), 1)
        overlay = overlays[0]
        self.assertIn("hidden", overlay.attrs)
        self.assertEqual(links_with_class(page, overlay, "mobile-link"),
                         NAV_LINKS)
        self.assertEqual(social_pairs(overlay), list(SOCIAL_URLS.items()))

        for root, cls in ((sidebar, "side-link"), (overlay, "mobile-link")):
            active = [a for a in root.find_all("a", cls=cls)
                      if a.attrs.get("href") == "Resources.html"]
            self.assertEqual(len(active), 1)
            self.assertEqual(active[0].attrs.get("aria-current"), "page")
            self.assertTrue(active[0].has_class("is-active"))
            for anchor in root.find_all("a", cls=cls):
                href = anchor.attrs.get("href")
                if href != "Resources.html":
                    self.assertNotIn("aria-current", anchor.attrs, href)
                    self.assertFalse(anchor.has_class("is-active"), href)


class SiteTask4Tests(unittest.TestCase):
    def test_cross_page_internal_links_and_no_dead_hrefs(self):
        parsed = {name: parse(name) for name in PAGES}

        for name, page in parsed.items():
            local_count = 0
            external_count = 0

            for tag, attr, value in local_targets(page):
                cleaned = value.strip()
                self.assertNotEqual(cleaned, "#", "%s %s[%s]" % (name, tag, attr))
                if cleaned.lower().startswith(IGNORED_SCHEMES):
                    continue

                local_count += 1
                path, _, fragment = cleaned.partition("#")
                path = path.strip()

                if path == "":
                    target_page = page
                else:
                    target = (ROOT / path).resolve()
                    self.assertTrue(
                        target.is_file(),
                        "%s %s[%s]=%r: missing %s" % (name, tag, attr, value, path),
                    )
                    if not fragment:
                        continue
                    self.assertEqual(
                        target.suffix.lower(), ".html",
                        "%s %s[%s]=%r: fragment on non-HTML target"
                        % (name, tag, attr, value),
                    )
                    target_name = target.relative_to(ROOT.resolve()).as_posix()
                    if target_name not in parsed:
                        parsed[target_name] = parse(target_name)
                    target_page = parsed[target_name]

                if fragment:
                    self.assertIn(
                        fragment, target_page.ids,
                        "%s %s[%s]=%r: missing #%s in %s"
                        % (name, tag, attr, value, fragment, target_page.name),
                    )

            self.assertGreater(local_count, 0, name)

            for anchor in page.root.find_all("a"):
                href = (anchor.attrs.get("href") or "").strip()
                if not href.lower().startswith(EXTERNAL_SCHEMES):
                    continue
                external_count += 1
                self.assertEqual(
                    anchor.attrs.get("target"), "_blank",
                    "%s external link missing target=_blank: %s" % (name, href),
                )
                rel = anchor.attrs.get("rel", "").split()
                self.assertIn(
                    "noopener", rel,
                    "%s external link missing rel=noopener: %s" % (name, href),
                )
                self.assertIn(
                    "noreferrer", rel,
                    "%s external link missing rel=noreferrer: %s" % (name, href),
                )

            self.assertGreater(external_count, 0, name)

    def test_cross_page_shared_shell_consistency(self):
        signatures = {}

        for name in PAGES:
            page = parse(name)

            self.assertEqual(
                [el.attrs.get("lang") for el in page.root.find_all("html")],
                ["en"],
                name,
            )

            metas = [el for el in page.root.find_all("meta")
                     if el.attrs.get("name") == "color-scheme"]
            self.assertEqual(len(metas), 1, name)
            self.assertEqual(metas[0].attrs.get("content"), "dark", name)

            remote_fonts = [el for el in page.root.find_all("link")
                            if "fonts.googleapis.com" in el.attrs.get("href", "")
                            or "fonts.gstatic.com" in el.attrs.get("href", "")]
            self.assertEqual(remote_fonts, [], name)
            self.assertNotIn("fonts.googleapis.com", page.raw, name)
            self.assertNotIn("fonts.gstatic.com", page.raw, name)
            self.assertNotIn("font-awesome", page.raw.lower(), name)
            self.assertNotIn("cdnjs", page.raw.lower(), name)

            self.assertEqual(len(page.root.find_all("h1")), 1, name)

            mains = [el for el in page.root.find_all("main")
                     if el.attrs.get("id") == "main"]
            self.assertEqual(len(mains), 1, name)

            skip_links = page.root.find_all("a", cls="skip-link")
            self.assertEqual(skip_links, [], name)

            shells = page.root.find_all("div", cls="site-shell")
            self.assertEqual(len(shells), 1, name)
            shell = shells[0]
            self.assertEqual(
                len(shell.find_all("aside", cls="sidebar")), 1, name
            )
            self.assertEqual(
                len(shell.find_all("header", cls="mobile-bar")), 1, name
            )
            shell_overlays = [
                el for el in shell.find_all("div", cls="mobile-menu")
                if el.attrs.get("id") == "mobile-menu"
            ]
            self.assertEqual(len(shell_overlays), 1, name)
            shell_mains = [
                el for el in shell.find_all("main")
                if el.attrs.get("id") == "main"
            ]
            self.assertEqual(len(shell_mains), 1, name)
            self.assertEqual(
                len(shell.find_all("footer", cls="site-footer")), 1, name
            )
            self.assertNotIn("#hero", page.raw, name)
            self.assertNotIn('id="hero"', page.raw, name)

            sidebars = page.root.find_all("aside", cls="sidebar")
            self.assertEqual(len(sidebars), 1, name)
            sidebar = sidebars[0]

            overlays = [el for el in page.root.find_all("div", cls="mobile-menu")
                        if el.attrs.get("id") == "mobile-menu"]
            self.assertEqual(len(overlays), 1, name)
            overlay = overlays[0]

            footer_nav = first_footer_nav(page)
            self.assertIsNotNone(footer_nav, name)

            scripts = [s for s in page.root.find_all("script")
                       if s.attrs.get("src") == "scripts.js"]
            self.assertEqual(len(scripts), 1, name)
            self.assertIn("defer", scripts[0].attrs, name)

            signatures[name] = {
                "sidebar": links_with_class(page, sidebar, "side-link"),
                "overlay": links_with_class(page, overlay, "mobile-link"),
                "sidebar_socials": social_pairs(sidebar),
                "overlay_socials": social_pairs(overlay),
                "footer_socials": nav_pairs(footer_nav),
            }

        reference = signatures[PAGES[0]]
        expected_socials = list(SOCIAL_URLS.items())
        self.assertEqual(reference["sidebar"], NAV_LINKS)
        self.assertEqual(reference["overlay"], NAV_LINKS)
        self.assertEqual(reference["sidebar_socials"], expected_socials)
        self.assertEqual(reference["overlay_socials"], expected_socials)
        self.assertEqual(reference["footer_socials"], expected_socials)
        for name in PAGES[1:]:
            self.assertEqual(signatures[name], reference, name)

    def test_cross_page_unique_ids(self):
        for name in PAGES:
            page = parse(name)
            duplicates = sorted({i for i in page.ids if page.ids.count(i) > 1})
            self.assertEqual(duplicates, [], "%s duplicate ids: %s" % (name, duplicates))
            self.assertGreater(len(page.ids), 0, name)
        self.assertNotIn("projects-draft", parse("Projects.html").ids)

    def test_accessibility_contract(self):
        for name in PAGES:
            page = parse(name)

            sidebars = page.root.find_all("aside", cls="sidebar")
            self.assertEqual(len(sidebars), 1, name)
            side_navs = sidebars[0].find_all("nav", cls="side-nav")
            self.assertEqual(len(side_navs), 1, name)
            self.assertEqual(side_navs[0].attrs.get("aria-label"), "Primary", name)

            overlays = [el for el in page.root.find_all("div", cls="mobile-menu")
                        if el.attrs.get("id") == "mobile-menu"]
            self.assertEqual(len(overlays), 1, name)
            overlay = overlays[0]
            mobile_navs = overlay.find_all("nav", cls="mobile-nav")
            self.assertEqual(len(mobile_navs), 1, name)
            self.assertEqual(
                mobile_navs[0].attrs.get("aria-label"), "Mobile primary", name
            )

            toggles = [b for b in page.root.find_all("button")
                       if b.attrs.get("id") == "menuToggle"]
            self.assertEqual(len(toggles), 1, name)
            toggle = toggles[0]
            self.assertEqual(toggle.attrs.get("aria-controls"), "mobile-menu", name)
            self.assertEqual(toggle.attrs.get("aria-expanded"), "false", name)

            self.assertEqual(overlay.attrs.get("role"), "dialog", name)
            self.assertEqual(overlay.attrs.get("aria-modal"), "true", name)
            self.assertEqual(
                overlay.attrs.get("aria-label"), "Site navigation", name
            )

            footer_nav = first_footer_nav(page)
            self.assertIsNotNone(footer_nav, name)
            self.assertEqual(
                footer_nav.attrs.get("aria-label"), "Social links", name
            )

            footers = page.root.find_all("footer", cls="site-footer")
            self.assertEqual(len(footers), 1, name)
            self.assertIn(
                "\u00a9 2026 Jansen Talento Almoete",
                collapse(footers[0].text()),
                name,
            )

            live_regions = [el for el in page.root.iter()
                            if el.attrs.get("aria-live") == "polite"]
            self.assertEqual(live_regions, [], name)

        home = parse("index.html")
        sections = home.root.find_all("section", cls="section")
        self.assertEqual([s.attrs.get("id") for s in sections], HOME_SECTIONS)
        for section in sections:
            sid = section.attrs.get("id")
            labelledby = section.attrs.get("aria-labelledby")
            self.assertTrue(labelledby, sid)
            self.assertIn(labelledby, home.ids, sid)
            h2_ids = [h.attrs.get("id") for h in section.find_all("h2")]
            self.assertIn(labelledby, h2_ids, sid)

        source = css()
        self.assertIn(":focus-visible", source)
        focus_block = css_block(source, ":focus-visible")
        self.assertRegex(focus_block, r"outline\s*:")
        self.assertIn("prefers-reduced-motion: reduce", collapse(source))
        reduced = css_media_block(source, "prefers-reduced-motion: reduce")
        self.assertRegex(reduced, r"scroll-behavior\s*:\s*auto")
        self.assertRegex(css_block(source, "html"), r"scroll-behavior\s*:\s*smooth")
        self.assertIn("scroll-margin-top", source)

        js = read("scripts.js")

        guarded_clipboard = False
        for match in re.finditer(r"\btry\s*\{", js):
            block = js_block(js, match.end() - 1)
            if "navigator.clipboard.writeText" in block:
                guarded_clipboard = True
                closing = js.index(block, match.end() - 1) + len(block)
                self.assertRegex(js[closing + 1:], r"^\s*catch\s*\(")
        self.assertTrue(guarded_clipboard, "clipboard write must be in try/catch")

        keydown_match = re.search(
            r"document\.addEventListener\(\s*['\"]keydown['\"]\s*,"
            r"\s*function\s*\([^)]*\)\s*\{",
            js,
        )
        self.assertIsNotNone(keydown_match)
        keydown = js_block(js, keydown_match.end() - 1)
        self.assertRegex(keydown, r"event\.key\s*(?:===|!==)\s*['\"]Tab['\"]")
        self.assertIn("event.shiftKey", keydown)
        self.assertRegex(keydown, r"last\.focus\(\s*\)")
        self.assertRegex(keydown, r"first\.focus\(\s*\)")

        escape_match = re.search(
            r"if\s*\(\s*event\.key\s*===\s*['\"]Escape['\"]\s*\)\s*\{", keydown
        )
        self.assertIsNotNone(escape_match)
        escape_body = js_block(keydown, escape_match.end() - 1)
        self.assertIn("closeMenu", escape_body)

        resize_match = re.search(r"function\s+handleResize\s*\(\s*\)\s*\{", js)
        self.assertIsNotNone(resize_match)
        resize_body = js_block(js, resize_match.end() - 1)
        self.assertIn("closeMenu", resize_body)
        self.assertIn("isOpen", resize_body)
        self.assertRegex(
            js,
            r"window\.addEventListener\(\s*['\"]resize['\"]\s*,\s*handleResize\s*\)",
        )


NAV_ICON_BY_LABEL = {
    "profile": "profile",
    "short about": "short-about",
    "stack": "stack",
    "skills": "skills",
    "contacts": "contact",
    "projects": "projects",
    "tools": "tools",
    "resources": "resources",
}


class NavigationIconTests(unittest.TestCase):
    def test_nav_icons_precede_labels_on_all_pages(self):
        for name in PAGES:
            page = parse(name)
            for cls in ("side-link", "mobile-link"):
                anchors = page.root.find_all("a", cls=cls)
                self.assertEqual(len(anchors), len(NAV_LINKS), (name, cls))
                for anchor in anchors:
                    label = collapse(anchor.text()).lower()
                    self.assertIn(label, NAV_ICON_BY_LABEL, (name, cls))
                    children = anchor.child_elements
                    self.assertTrue(children, (name, cls, label))
                    icon = children[0]
                    self.assertEqual(icon.tag, "span", (name, cls, label))
                    self.assertTrue(icon.has_class("nav-icon"), (name, cls, label))
                    self.assertEqual(
                        icon.attrs.get("data-icon"),
                        NAV_ICON_BY_LABEL[label],
                        (name, cls, label),
                    )
                    self.assertEqual(icon.attrs.get("aria-hidden"), "true")
                    self.assertEqual(len(anchor.find_all("svg")), 0)

    def test_menu_toggle_is_icon_only(self):
        for name in PAGES:
            page = parse(name)
            toggles = [b for b in page.root.find_all("button")
                       if b.attrs.get("id") == "menuToggle"]
            self.assertEqual(len(toggles), 1, name)
            toggle = toggles[0]
            self.assertEqual(collapse(toggle.text()), "", name)
            self.assertEqual(
                toggle.attrs.get("aria-label"), "Open navigation menu", name
            )
            icons = toggle.find_all("span")
            self.assertEqual(len(icons), 1, name)
            self.assertTrue(icons[0].has_class("menu-icon"), name)
            self.assertEqual(icons[0].attrs.get("data-icon"), "menu", name)
            self.assertEqual(icons[0].attrs.get("aria-hidden"), "true", name)
        self.assertNotIn("toggle.textContent", read("scripts.js"))

    def test_local_svg_masks_cover_all_navigation_icons(self):
        masks = {
            "menu": "resources/icons/menu.svg",
            "profile": "resources/icons/profile.svg",
            "short-about": "resources/icons/about.svg",
            "stack": "resources/icons/stack.svg",
            "skills": "resources/icons/skills.svg",
            "contact": "resources/icons/contact.svg",
            "projects": "resources/icons/projects.svg",
            "tools": "resources/icons/tools.svg",
            "resources": "resources/icons/resources.svg",
        }
        source = css()
        for name, path in masks.items():
            selector = ".menu-icon" if name == "menu" else ".nav-icon"
            block = css_block(source, selector + '[data-icon="' + name + '"]')
            escaped_path = re.escape(path)
            self.assertRegex(
                block,
                r"--icon-mask:\s*url\([\"']?" + escaped_path + r"[\"']?\)",
            )
        shared = css_block(source, ".nav-icon,\n.menu-icon")
        self.assertRegex(shared, r"-webkit-mask:\s*var\(--icon-mask\)")
        self.assertRegex(shared, r"mask:\s*var\(--icon-mask\)")
        self.assertIn("background-color: currentColor", shared)

    def test_icon_layout_styles(self):
        source = css()
        side = css_block(source, ".side-link")
        self.assertIn("gap: 0.6rem", side)
        side_icon = css_block(source, ".side-link .nav-icon")
        self.assertRegex(side_icon, r"width:\s*16px")
        self.assertRegex(side_icon, r"height:\s*16px")
        mobile = css_block(source, ".mobile-link")
        self.assertIn("gap: 0.75rem", mobile)
        mobile_icon = css_block(source, ".mobile-link .nav-icon")
        self.assertRegex(mobile_icon, r"width:\s*18px")
        self.assertRegex(mobile_icon, r"height:\s*18px")
        toggle_icon = css_block(source, ".menu-toggle .menu-icon")
        self.assertRegex(toggle_icon, r"width:\s*20px")
        self.assertRegex(toggle_icon, r"height:\s*20px")

    def test_mobile_menu_link_type_size(self):
        mobile = css_block(css(), ".mobile-link")
        self.assertRegex(mobile, r"font-size:\s*14px")
        self.assertRegex(mobile, r"min-height:\s*44px")


SKILL_ICONS = {
    "Java": ["java"],
    "HTML5": ["html5"],
    "CSS3": ["css"],
    "JavaScript": ["javascript"],
    "Next.js": ["nextdotjs"],
    "Tailwind CSS": ["tailwindcss"],
    "Node.js": ["nodedotjs"],
    "MySQL": ["mysql"],
    "PostgreSQL": ["postgresql"],
    "AWS": ["amazonwebservices"],
    "Docker": ["docker"],
    "OpenCode": ["opencode"],
    "GitHub Copilot": ["githubcopilot"],
    "Visual Studio Code": ["visualstudio"],
    "Figma": ["figma"],
    "Android Studio": ["androidstudio"],
    "Git & GitHub": ["git", "github"],
    "OpenAI": ["openai"],
    "Anthropic": ["anthropic"],
    "Hugging Face": ["huggingface"],
    "Claude Code": ["claudecode"],
    "Codex": ["codex"],
    "JetBrains IntelliJ IDEA": ["intellijidea"],
}
DARK_ICON_FILLS = {"#000000", "#444444", "#181717", "#663399"}


class SkillsIconTests(unittest.TestCase):
    def test_skill_icons_precede_labels(self):
        page = parse("index.html")
        sections = {s.attrs.get("id"): s
                    for s in page.root.find_all("section", cls="section")}
        stack_cards = sections["stack"].find_all("article", cls="skill-card")
        self.assertEqual(len(stack_cards), 1)
        groups = stack_cards[0].find_all("div", cls="stack-group")
        self.assertEqual(len(groups), 2)
        for group in groups:
            for item in group.find_all("li"):
                label = collapse(item.text())
                self.assertIn(label, SKILL_ICONS, label)
                children = item.child_elements
                self.assertTrue(children, label)
                wrapper = children[0]
                self.assertTrue(wrapper.has_class("skill-icons"), label)
                self.assertEqual(wrapper.attrs.get("aria-hidden"), "true", label)
                icons = wrapper.find_all("img")
                self.assertEqual(wrapper.find_all("svg"), [], label)
                self.assertEqual(
                    [icon.attrs.get("data-icon") for icon in icons],
                    SKILL_ICONS[label],
                    label,
                )
                for icon in icons:
                    self.assertTrue(icon.has_class("skill-icon"), label)
                    self.assertEqual(icon.attrs.get("aria-hidden"), "true", label)
                    self.assertEqual(icon.attrs.get("alt"), "", label)
                    src = icon.attrs.get("src", "")
                    self.assertTrue(src.startswith("resources/icons/techicon/"), src)
                    self.assertTrue((ROOT / src).is_file(), src)
        skills_cards = sections["skills"].find_all("article", cls="skill-card")
        self.assertEqual(len(skills_cards), 2)
        for card in skills_cards:
            self.assertEqual(card.find_all("svg"), [])

    def test_skill_icon_colors_visible_on_dark_background(self):
        page = parse("index.html")
        stack = [s for s in page.root.find_all("section", cls="section")
                 if s.attrs.get("id") == "stack"][0]
        srcs = {img.attrs.get("src") for img in stack.find_all("img")}
        self.assertTrue(srcs)
        for src in srcs:
            self.assertTrue(src.startswith("resources/icons/techicon/"), src)
            svg = (ROOT / src).read_text(encoding="utf-8").lower()
            for dark in DARK_ICON_FILLS:
                self.assertNotIn(f'fill="{dark}"', svg, src)
            self.assertNotIn('stroke="currentcolor"', svg, src)

    def test_skill_icon_styles(self):
        source = css()
        row = css_block(source, ".skill-list li")
        self.assertIn("display: flex", row)
        self.assertIn("align-items: center", row)
        self.assertIn("gap: 0.6rem", row)
        icons = css_block(source, ".skill-icons")
        self.assertIn("display: inline-flex", icons)
        self.assertIn("gap: 0.3rem", icons)
        icon = css_block(source, ".skill-icon")
        self.assertRegex(icon, r"width:\s*18px")
        self.assertRegex(icon, r"height:\s*18px")


class StackPageTests(unittest.TestCase):
    def test_home_stack_combined_card_and_view_all(self):
        page = parse("index.html")
        stack = [s for s in page.root.find_all("section", cls="section")
                 if s.attrs.get("id") == "stack"][0]
        cards = stack.find_all("article", cls="skill-card")
        self.assertEqual(len(cards), 1)
        self.assertTrue(cards[0].has_class("stack-card"))
        groups = cards[0].find_all("div", cls="stack-group")
        self.assertEqual(len(groups), 2)
        headings = [collapse(g.find_all("h3")[0].text()) for g in groups]
        self.assertEqual(headings, [
            "01 TECHNOLOGIES",
            "02 TOOLS & PLATFORMS",
        ])
        head_rows = stack.find_all("div", cls="section-head-row")
        self.assertEqual(len(head_rows), 1)
        self.assertEqual(len(head_rows[0].find_all("h2")), 1)
        links = head_rows[0].find_all("a", cls="stack-view-all")
        self.assertEqual(len(links), 1)
        self.assertEqual(links[0].attrs.get("href"), "Stack.html")
        self.assertTrue(links[0].has_class("btn-quiet"))
        self.assertEqual(collapse(links[0].text()).lower(), "view all ↗")
        self.assertEqual(cards[0].find_all("a", cls="stack-view-all"), [])

    def test_stack_page_lists_all_stack_items(self):
        home = parse("index.html")
        home_stack = [s for s in home.root.find_all("section", cls="section")
                      if s.attrs.get("id") == "stack"][0]
        expected_items = {collapse(li.text()) for li in home_stack.find_all("li")}

        page = parse("Stack.html")
        h1s = page.root.find_all("h1")
        self.assertEqual(len(h1s), 1)
        self.assertEqual(collapse(h1s[0].text()).lower(), "stack")
        cards = page.root.find_all("section", cls="stack-category")
        self.assertEqual(len(cards), 4)
        self.assertEqual(page.root.find_all("article", cls="skill-card"), [])
        headings = [collapse(card.find_all("h3")[0].text()) for card in cards]
        self.assertEqual(headings, [
            "FRONTEND",
            "BACKEND",
            "DEVOPS & CLOUD",
            "DEVELOPER TOOLS",
        ])
        grouped = [
            {collapse(li.text()) for li in card.find_all("li")}
            for card in cards
        ]
        self.assertEqual(grouped[0], {
            "HTML5", "CSS3", "JavaScript", "Next.js", "Tailwind CSS",
        })
        self.assertEqual(grouped[1], {
            "Java", "Node.js", "MySQL", "PostgreSQL",
        })
        self.assertEqual(grouped[2], {"AWS", "Docker"})
        self.assertEqual(grouped[3], {
            "OpenCode", "GitHub Copilot", "Visual Studio Code",
            "Figma", "Android Studio", "Git & GitHub",
            "OpenAI", "Anthropic", "Hugging Face",
            "Claude Code", "Codex", "JetBrains IntelliJ IDEA",
        })
        actual_items = set().union(*grouped)
        self.assertTrue(expected_items.issubset(actual_items))
        chips = page.root.find_all("li", cls="stack-chip")
        self.assertEqual(len(chips), 23)
        for chip in chips:
            label = collapse(chip.text())
            children = chip.child_elements
            self.assertTrue(children, label)
            wrapper = children[0]
            self.assertTrue(wrapper.has_class("skill-icons"), label)
            self.assertEqual(wrapper.attrs.get("aria-hidden"), "true", label)
            icons = wrapper.find_all("img")
            self.assertEqual(wrapper.find_all("svg"), [], label)
            self.assertEqual(
                [icon.attrs.get("data-icon") for icon in icons],
                SKILL_ICONS[label],
                label,
            )
            for icon in icons:
                self.assertTrue(icon.has_class("skill-icon"), label)
                self.assertEqual(icon.attrs.get("aria-hidden"), "true", label)
                self.assertEqual(icon.attrs.get("alt"), "", label)
                src = icon.attrs.get("src", "")
                self.assertTrue(src.startswith("resources/icons/techicon/"), src)
                self.assertTrue((ROOT / src).is_file(), src)

    def test_stack_layout_styles(self):
        source = css()
        card = css_block(source, ".stack-card")
        self.assertIn("grid-column: 1 / -1", card)
        self.assertIn("width: 100%", card)
        stack_list = css_block(source, "#stack-list")
        self.assertIn("padding-top: clamp(1.5rem, 3vw, 2rem)", stack_list)
        categories = css_block(source, ".stack-category-list")
        self.assertIn("display: grid", categories)
        chips = css_block(source, ".stack-chip-list")
        self.assertIn("display: flex", chips)
        self.assertIn("flex-wrap: wrap", chips)
        chip = css_block(source, ".stack-chip")
        self.assertIn("gap: 0.5rem", chip)
        self.assertIn("min-height: 44px", chip)
        self.assertIn("border-radius: var(--radius-small)", chip)
        groups = css_block(source, ".stack-groups")
        self.assertIn("display: grid", groups)
        self.assertIn("width: 100%", groups)
        self.assertRegex(
            groups,
            r"grid-template-columns:\s*repeat\(2,\s*minmax\(0,\s*1fr\)\)",
        )
        group = css_block(source, ".stack-group")
        self.assertIn("padding-right: 0.85rem", group)
        separator = css_block(source, ".stack-group + .stack-group")
        self.assertIn("border-left: var(--hairline)", separator)
        self.assertIn("padding-left: 0.85rem", separator)
        self.assertNotIn("border-top", separator)
        row = css_block(source, ".section-head-row")
        self.assertIn("display: flex", row)
        self.assertIn("justify-content: space-between", row)
        view_all = css_block(source, ".stack-view-all")
        self.assertIn("white-space: nowrap", view_all)
        self.assertNotIn("flex-direction: column", view_all)
        self.assertNotIn("border", view_all)
        scoped = css_block(source, ".section-head-row .stack-view-all")
        self.assertIn("min-height: 0", scoped)
        self.assertIn("line-height: 1.4", scoped)
        self.assertIn("padding-block: 0", scoped)


if __name__ == "__main__":
    unittest.main()
