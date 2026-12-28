"""Static contract checks for the portfolio site (Python stdlib only)."""

import re
import unittest
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

SOCIAL_URLS = {
    "github": "https://github.com/Lokianpu",
    "facebook": "https://www.facebook.com/share/1AEnC8ebvX/?mibextid=wwXIfr",
    "telegram": "https://t.me/loki_look",
}

NAV_LINKS = [
    ("index.html#profile", "profile"),
    ("index.html#about", "short about"),
    ("index.html#skills", "skills"),
    ("index.html#contacts", "contacts"),
    ("Projects.html", "projects"),
    ("Tools.html", "tools"),
]

HOME_SECTIONS = ["profile", "about", "skills", "contacts"]
PAGES = ["index.html", "Projects.html", "Tools.html"]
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

        font_links = [el for el in page.root.find_all("link")
                      if "fonts.googleapis.com/css" in el.attrs.get("href", "")]
        self.assertEqual(len(font_links), 1)
        font_href = font_links[0].attrs["href"]
        for family in ("Geist", "Geist+Mono", "Source+Serif+4"):
            self.assertIn(family, font_href)
        self.assertNotIn("Geist+Pixel", font_href)
        self.assertNotIn("font-awesome", raw_lower)
        self.assertNotIn("cdnjs", raw_lower)

        h1s = page.root.find_all("h1")
        self.assertEqual(len(h1s), 1)
        self.assertEqual(collapse(h1s[0].text()).lower(), "jansen talento almoete")

        mains = [el for el in page.root.find_all("main") if el.attrs.get("id") == "main"]
        self.assertEqual(len(mains), 1)
        self.assertTrue(mains[0].has_class("page"))
        skip_links = page.root.find_all("a", cls="skip-link")
        self.assertEqual(len(skip_links), 1)
        self.assertEqual(skip_links[0].attrs.get("href"), "#main")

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

        labels = [collapse(el.text()) for el in page.root.find_all("dt")]
        values = [collapse(el.text()) for el in page.root.find_all("dd")]
        facts = dict(zip(labels, values))
        expected_facts = {
            "Location": "Philippines based",
            "Specialization": "Backend, frontend, and tech support",
            "Availability": "Open for freelance projects and tech support",
            "Current Role": "Junior Developer",
        }
        self.assertEqual(len(labels), 4)
        for label, value in expected_facts.items():
            self.assertEqual(facts.get(label), value, label)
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
        self.assertEqual(headings["skills"], "03 \u2014 skills")
        self.assertEqual(headings["contacts"], "04 \u2014 contacts")

        profile = sections["profile"]
        profile_text = collapse(profile.text())
        self.assertEqual(
            collapse(profile.find_all("h1")[0].text()).lower(),
            "jansen talento almoete",
        )
        self.assertIn("Full Stack Developer | Tech Support", profile_text)
        self.assertIn("open for freelance projects and tech support",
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
                        if img.attrs.get("src") == "img/mypic.jpg"]
        self.assertEqual(len(profile_imgs), 1)
        profile_img = profile_imgs[0]
        self.assertEqual(profile_img.attrs.get("alt"), "Jansen Talento Almoete")
        self.assertEqual(profile_img.attrs.get("width"), "1080")
        self.assertEqual(profile_img.attrs.get("height"), "1080")
        self.assertEqual(profile_img.attrs.get("decoding"), "async")

        about_copies = page.root.find_all(cls="about-copy")
        self.assertEqual(len(about_copies), 1)
        about_paragraphs = [c for c in about_copies[0].child_elements if c.tag == "p"]
        self.assertEqual(len(about_paragraphs), 2)
        about_text = collapse(about_copies[0].text())
        for needle in ("University of Camarines Norte", "UX and UI design",
                       "tech support enthusiast"):
            self.assertIn(needle, about_text)

        for category in ("TECHNOLOGIES", "TOOLS & PLATFORMS",
                         "TECH SUPPORT SKILLS", "SOFT SKILLS"):
            self.assertIn(category, text)
        skills = sections["skills"]
        skill_items = [collapse(li.text()) for li in skills.find_all("li")]
        expected_skills = [
            "Java", "HTML5", "CSS3", "JavaScript",
            "Git & GitHub", "Visual Studio Code", "JetBrains IntelliJ",
            "Figma", "Claude AI", "OmniRoute",
            "Technical Troubleshooting", "OS and Software Installation",
            "System Maintenance", "Hardware Repair", "Tech Consultant",
            "Problem Solving", "Team Collaboration", "Communication",
            "Quality Output", "Project Management", "Attention to Detail",
        ]
        self.assertEqual(skill_items, expected_skills)
        for spot in ("Java", "OmniRoute", "Hardware Repair", "Attention to Detail"):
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
        self.assertTrue(live_regions)

        imgs = [img for img in page.root.find_all("img")
                if img.attrs.get("src") == "img/mypic.jpg"]
        self.assertEqual(len(imgs), 1)
        img = imgs[0]
        self.assertEqual(img.attrs.get("alt"), "Jansen Talento Almoete")
        self.assertEqual(img.attrs.get("width"), "1080")
        self.assertEqual(img.attrs.get("height"), "1080")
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
        self.assertTrue(css_block(source, ".skip-link"))
        for legacy in ("liquid-glass", "Arial", "#4facfe",
                       "background.jpg", "font-awesome", "cdnjs"):
            self.assertNotIn(legacy, source)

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
        profile_imgs = profiles[0].find_all("img")
        self.assertEqual(len(profile_imgs), 1)
        self.assertEqual(profile_imgs[0].attrs.get("src"), "img/mypic.jpg")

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
        self.assertRegex(photo_block, r"width:\s*clamp\(140px")
        welcome_760 = css_block(
            css_media_block(source, "min-width: 760px"), ".profile-welcome"
        )
        self.assertRegex(welcome_760, r"190px")

    def test_reduced_type_scale(self):
        source = css()
        self.assertRegex(css_block(source, "body"), r"font-size:\s*14px")
        about = css_block(source, ".about-copy")
        self.assertRegex(about, r"font-size:\s*15\.5px")
        self.assertRegex(about, r"line-height:\s*1\.7")
        self.assertRegex(css_block(source, ".section-head"),
                         r"font-size:\s*11px")
        self.assertRegex(
            css_block(source, ".group-label, .mono-label"),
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

        self.assertIn("Copy failed", js)
        self.assertRegex(js, r"Copy failed\. Email")
        self.assertRegex(js, r"\.textContent\s*=")
        for legacy in ("carousel", "prevSlide", "nextSlide", "navToggle"):
            self.assertNotIn(legacy, js)
        self.assertEqual(js.count("DOMContentLoaded"), 1)


class SiteTask2Tests(unittest.TestCase):
    def test_projects_coming_soon_and_draft_preserved(self):
        page = parse("Projects.html")

        h1s = page.root.find_all("h1")
        self.assertEqual(len(h1s), 1)
        self.assertEqual(collapse(h1s[0].text()).lower(), "projects")

        text = page.visible_text
        self.assertIn("coming soon", text)
        self.assertIn("Selected work is being written up. Check back soon.", text)

        states = page.root.find_all(cls="empty-state")
        self.assertEqual(len(states), 1)
        state = states[0]
        pills = state.find_all(cls="pill")
        self.assertEqual(len(pills), 1)
        self.assertEqual(collapse(pills[0].text()).lower(), "in progress")

        for needle in ("Percky", "MoniStock", "Live Demo", "Code",
                       "Team MoniStock"):
            self.assertNotIn(needle, text)

        self.assertTrue(page.has_template("projects-draft"))
        draft = re.search(
            r"<template\b[^>]*\bid\s*=\s*['\"]projects-draft['\"][^>]*>(.*?)</template>",
            page.raw,
            re.I | re.S,
        )
        self.assertIsNotNone(draft)
        draft_html = draft.group(1)
        for needle in (
            "The Percky's Website",
            "Progress",
            "Team MoniStock",
            'class="project-card"',
            "MoniStock",
            "A Website landing page for a fast food restaurant which Highlights there delicious products.",
            "A system that has a main feature for product/item inventory, and applied GUI with Account and product management.",
            "<span>HTML</span>",
            "<span>CANVA</span>",
            "<span>Javax Swing</span>",
        ):
            self.assertIn(needle, draft_html)

        for href, _attrs in page.links:
            self.assertNotEqual(href, "#")
        live_raw = re.sub(r"<template\b.*?</template>", "", page.raw,
                          flags=re.I | re.S)
        self.assertIsNone(re.search(r'href\s*=\s*["\']#["\']', live_raw))
        self.assertEqual(page.root.find_all(cls="project-card"), [])
        self.assertEqual(page.root.find_all(cls="carousel"), [])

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
    def test_tools_coming_soon_and_categories(self):
        self.assertTrue((ROOT / "Tools.html").is_file())
        page = parse("Tools.html")

        h1s = page.root.find_all("h1")
        self.assertEqual(len(h1s), 1)
        self.assertEqual(collapse(h1s[0].text()).lower(), "tools")

        text = page.visible_text
        self.assertIn("coming soon", text)
        self.assertIn(
            "A catalog of the gear and tools I use as a developer is on the way.",
            text,
        )

        states = page.root.find_all(cls="empty-state")
        self.assertEqual(len(states), 1)
        state = states[0]
        pills = state.find_all(cls="pill")
        self.assertEqual(len(pills), 1)
        self.assertEqual(collapse(pills[0].text()).lower(), "in progress")

        tags = [collapse(el.text()).lower()
                for el in page.root.find_all(cls="tag")]
        self.assertEqual(
            tags, ["laptop", "phone", "audio", "keyboard", "mouse", "cables"]
        )

        for needle in ("MacBook", "iPhone", "ThinkPad", "Keychron", "$"):
            self.assertNotIn(needle, text)

        for href, _attrs in page.links:
            self.assertNotEqual(href, "#")
        self.assertIsNone(re.search(r'href\s*=\s*["\']#["\']', page.raw))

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

            font_links = [el for el in page.root.find_all("link")
                          if "fonts.googleapis.com/css" in el.attrs.get("href", "")]
            self.assertEqual(len(font_links), 1, name)
            font_href = font_links[0].attrs["href"]
            self.assertEqual(font_href.count("family="), 3, name)
            for family in ("Geist", "Geist+Mono", "Source+Serif+4"):
                self.assertIn(family, font_href, name)
            self.assertNotIn("Geist+Pixel", font_href, name)
            self.assertNotIn("font-awesome", page.raw.lower(), name)
            self.assertNotIn("cdnjs", page.raw.lower(), name)

            self.assertEqual(len(page.root.find_all("h1")), 1, name)

            mains = [el for el in page.root.find_all("main")
                     if el.attrs.get("id") == "main"]
            self.assertEqual(len(mains), 1, name)

            skip_links = page.root.find_all("a", cls="skip-link")
            self.assertEqual(len(skip_links), 1, name)
            self.assertEqual(skip_links[0].attrs.get("href"), "#main", name)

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
            self.assertGreaterEqual(len(live_regions), 1, name)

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


if __name__ == "__main__":
    unittest.main()
