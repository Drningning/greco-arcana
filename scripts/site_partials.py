#!/usr/bin/env python3
"""
Shared site components for Greco Arcana: the "Book a Reading" header menu, the closing
video and reading invitation, and the global footer.

Every page carries these components between HTML comment markers, for example
    <!-- ga:footer --> ... <!-- /ga:footer -->
To change the footer (or the closing section, or the booking menu) on every page,
edit it once in this file. Netlify runs scripts/sync_site.py on every deploy, which
rewrites the marked sections of all hand-written pages; the Occult Archives and
The Solitary Study generators call the same functions for the pages they build.

Standard-library Python only.
"""
import html
import re
import zlib

SITE = "https://grecoarcana.com"
CSS_TAG = '<link rel="stylesheet" href="/assets/css/site-v1.css">'
JS_TAG = '<script src="/assets/js/site-v1.js" defer></script>'

BOOK_URL = "/#pricing"
CONSULT_URL = "/?service=consultation#contact"

# ---------------------------------------------------------------- videos
# Tarot videos used in the closing section, rotated across pages.
# "lecture" is the page on this site for the video; None links to YouTube instead.
VIDEOS = {
    "EgnI9hHyMPw": ("How I Read Tarot Using the Western Esoteric Tradition's Correspondences", "/lectures/how-i-read-tarot-correspondences/"),
    "WxWFyuKFz6Y": ("How Tarot Really Works: Psychic Ability, Intuition, Synchronicity, or Something More", "/lectures/how-tarot-really-works/"),
    "qx1vicGD82Y": ("The Three Point Tarot Spread: A 6-Card Spread for Deep Problem Solving", "/lectures/three-point-tarot-spread/"),
    "jDZAgW9Yuqw": ("A Real Tarot Reading on Power, Choice & Consequences", "/lectures/a-real-tarot-reading-power-choice-consequences/"),
}
ROTATION = ["EgnI9hHyMPw", "WxWFyuKFz6Y", "qx1vicGD82Y", "jDZAgW9Yuqw"]
# The services pages feature a real reading, so visitors can see how one unfolds.
SERVICES_VIDEO = "jDZAgW9Yuqw"

# ---------------------------------------------------------------- towns
TOWNS = {
    "bayonne": ("Bayonne", "Bergen Point, Constable Hook and the surrounding Hudson County communities", True),
    "jersey-city": ("Jersey City", "Downtown, the Heights, Journal Square and the surrounding Hudson County communities", True),
    "hoboken": ("Hoboken", "Castle Point, uptown, downtown and the surrounding Hudson County communities", True),
    "montclair": ("Montclair", "Upper Montclair and the nearby Essex County communities", True),
    "westfield": ("Westfield", "Scotch Plains, Fanwood, Cranford, Clark and the neighboring Union County communities", True),
    "summit": ("Summit", "New Providence, Chatham, Berkeley Heights and Millburn", True),
    "princeton": ("Princeton", "the surrounding Mercer County communities", True),
    "red-bank": ("Red Bank", "Fair Haven, Little Silver, Rumson, Shrewsbury and the surrounding Monmouth County communities", True),
    "asbury-park": ("Asbury Park", "Ocean Grove, Neptune, Bradley Beach, Belmar and the surrounding Monmouth County communities", True),
    "cape-may": ("Cape May", "the Jersey Shore", False),  # served remotely, per the Cape May page
}

ARROW = ('<svg class="arrow" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true">'
         '<line x1="5" y1="12" x2="19" y2="12"/><polyline points="12 5 19 12 12 19"/></svg>')


def e(s):
    return html.escape(str(s), quote=True)


# ---------------------------------------------------------------- header menu
def nav_cta():
    return f'''<!-- ga:book --><div class="ga-book" data-ga-book>
      <a href="{BOOK_URL}" class="nav-cta ga-book-btn" aria-haspopup="true" aria-expanded="false" aria-controls="ga-book-menu">Book a Reading</a>
      <ul class="ga-book-menu" id="ga-book-menu">
        <li><a href="{BOOK_URL}">Book a Reading<span>Hermetic Tarot and Hermetic Praxis readings, booked directly</span></a></li>
        <li><a href="{CONSULT_URL}" data-service="consultation">Schedule a Consultation<span>Complimentary 15-minute consultation for bespoke and ceremonial work</span></a></li>
      </ul>
    </div><!-- /ga:book -->'''


def nav_mobile():
    return (f'<!-- ga:book-mobile --><li class="nav-mobile-only"><a href="{BOOK_URL}">Book a Reading</a></li>'
            f'<li class="nav-mobile-only"><a href="{CONSULT_URL}" data-service="consultation">Schedule a Consultation</a></li><!-- /ga:book-mobile -->')


def st_nav_cta():
    """The same menu in the Silver Temple's own header style."""
    return f'''<!-- ga:book --><div class="st-drop ga-st-book">
        <button type="button">Book a Reading <span class="caret">▾</span></button>
        <div class="st-drop-panel">
          <div class="st-drop-head">Greco Arcana</div>
          <a href="{BOOK_URL}">Book a Reading</a>
          <a href="{CONSULT_URL}">Schedule a Consultation</a>
        </div>
      </div><!-- /ga:book -->'''


# ---------------------------------------------------------------- closing section
def pick_video(path, exclude=()):
    if path.startswith("/services/"):
        if SERVICES_VIDEO not in exclude:
            return SERVICES_VIDEO
    choices = [v for v in ROTATION if v not in exclude] or ROTATION
    return choices[zlib.crc32(path.encode("utf-8")) % len(choices)]


def town_of(path):
    m = re.match(r"^/new-jersey/([a-z-]+)/$", path)
    return TOWNS.get(m.group(1)) if m else None


def closing(path, exclude=(), silver=False):
    vid = pick_video(path, exclude)
    title, lecture = VIDEOS[vid]
    more = (f'<a href="{lecture}">Read the lecture</a>' if lecture
            else f'<a href="https://www.youtube.com/watch?v={vid}" rel="noopener" target="_blank">Watch on YouTube</a>')
    town = town_of(path)
    if town and town[2]:
        name, near, _ = town
        lede = (f"I give private Hermetic Tarot and Hermetic Praxis readings in person in {e(name)} and {e(near)}, "
                f"and bless homes and spaces on site. Clients further afield sit by Zoom or phone.")
    elif town:
        name, near, _ = town
        lede = (f"Clients in {e(name)} and along {e(near)} sit for private Hermetic Tarot and Hermetic Praxis readings by Zoom or phone, "
                f"and consecrated talismans and instruments can be prepared at a distance. In-person work takes place in northern and central New Jersey.")
    else:
        lede = ("The tradition explored on these pages is also a living practice. I give private Hermetic Tarot and Hermetic Praxis readings "
                "in person in New Jersey, and by Zoom or phone anywhere in the world.")
    return f'''<!-- ga:closing --><section class="ga-close{' ga-close--silver' if silver else ''}" aria-labelledby="ga-close-h">
  <div class="container ga-close-grid">
    <div class="ga-close-media">
      <p class="eyebrow ga-close-kick">From the lectures</p>
      <div class="ga-yt" data-yt="{vid}">
        <button type="button" class="ga-yt-play" aria-label="Play video: {e(title)}">
          <img src="https://i.ytimg.com/vi/{vid}/hqdefault.jpg" alt="" loading="lazy" width="480" height="360">
          <span class="ga-yt-icon" aria-hidden="true"><svg viewBox="0 0 68 48"><rect x="1" y="1" width="66" height="46" rx="10"/><path d="M27 15 L46 24 L27 33 Z"/></svg></span>
        </button>
      </div>
      <p class="ga-close-vtitle">{e(title)} <span>· {more}</span></p>
    </div>
    <div class="ga-close-text">
      <p class="eyebrow ga-close-kick">A private reading</p>
      <h2 id="ga-close-h">Sit for a <span class="italic-accent">reading.</span></h2>
      <p>{lede}</p>
      <p class="ga-close-fine">Readings can be booked directly. For bespoke and ceremonial work, such as an altar, a talisman or a blessing, begin with a complimentary 15-minute consultation.</p>
      <div class="ga-close-actions">
        <a href="{BOOK_URL}" class="btn btn-primary">Book a Reading {ARROW}</a>
        <a href="{CONSULT_URL}" class="btn btn-ghost" data-service="consultation">Schedule a Consultation</a>
      </div>
    </div>
  </div>
</section><!-- /ga:closing -->'''


# ---------------------------------------------------------------- footer
BRAND_SVG = ('<svg viewBox="0 0 100 100" fill="none" stroke="currentColor" stroke-width="1.2" aria-hidden="true">'
             '<circle cx="50" cy="50" r="42"/><path d="M50 8 L92 50 L50 92 L8 50 Z"/><path d="M50 8 L50 92 M8 50 L92 50"/>'
             '<circle cx="50" cy="50" r="6" fill="currentColor"/></svg>')

FOOTER = f'''<!-- ga:footer --><footer>
  <div class="container">
    <div class="footer-grid">
      <div>
        <div class="footer-brand">{BRAND_SVG}GRECO ARCANA</div>
        <p>A serious practice in hermetic tarot, ceremonial magic, and spiritual alchemy, rooted in the Western Mystery Tradition and conducted with the discipline that tradition requires.</p>
        <p class="ga-foot-book"><a href="{BOOK_URL}">Book a Reading</a> · <a href="{CONSULT_URL}">Schedule a Consultation</a></p>
      </div>
      <div>
        <h5>Practice</h5>
        <ul>
          <li><a href="/#about">The Practitioner</a></li>
          <li><a href="/services/">Offerings</a></li>
          <li><a href="/#pricing">Pricing</a></li>
          <li><a href="/lectures/">Lectures</a></li>
          <li><a href="/new-jersey/">Hidden New Jersey</a></li>
          <li><a href="/occult-archives/">The Occult Archives</a></li>
          <li><a href="/solitary-study/">The Solitary Study</a></li>
          <li><a href="/silver-temple/">The Silver Temple</a></li>
        </ul>
      </div>
      <div>
        <h5>Readings</h5>
        <ul>
          <li><a href="/services/hermetic-praxis-reading/">Hermetic Praxis</a></li>
          <li><a href="/services/hermetic-tarot-reading/">Comprehensive</a></li>
          <li><a href="/#pricing">Resolution to an Issue</a></li>
          <li><a href="/#pricing">Need a Clear Sign</a></li>
        </ul>
      </div>
      <div>
        <h5>Ceremonial</h5>
        <ul>
          <li><a href="/services/ceremonial-magic/">Blessings &amp; Ceremonial Magic</a></li>
          <li><a href="/services/altar-creation/">Altar Creation</a></li>
          <li><a href="/services/talismans-and-amulets/">Talismans &amp; Amulets</a></li>
          <li><a href="/services/tarot-deck-consecration/">Consecrations</a></li>
          <li><a href="/?service=mentorship#contact">Mentorship</a></li>
        </ul>
      </div>
    </div>
    <div class="footer-bottom">
      <p>© 2026 Greco Arcana · All rights reserved</p>
      <span class="footer-motto">Solve et Coagula</span>
      <p>By Appointment · NJ</p>
    </div>
  </div>
</footer><!-- /ga:footer -->'''


# ---------------------------------------------------------------- applying to a page
def _swap(s, name, new):
    """Replace a marked block if present. Returns (new_html, replaced?)."""
    pat = re.compile(r"<!-- ga:%s -->.*?<!-- /ga:%s -->" % (re.escape(name), re.escape(name)), re.S)
    if pat.search(s):
        return pat.sub(lambda m: new, s, count=1), True
    return s, False


def _add_assets(s):
    if "/assets/css/site-v1.css" not in s:
        s = s.replace("</head>", CSS_TAG + "\n</head>", 1)
    if "/assets/js/site-v1.js" not in s:
        s = s.replace("</body>", JS_TAG + "\n</body>", 1)
    return s


def page_videos(s):
    return set(re.findall(r"(?:youtube(?:-nocookie)?\.com/embed/|youtu\.be/|data-yt=\")([A-Za-z0-9_-]{11})", s))


def apply(s, path):
    """Bring one page up to date with the shared components. Idempotent."""
    is_home = path == "/"
    is_st = path.startswith("/silver-temple/")
    no_close = is_home or path in ("/thank-you.html",)

    # header: Book a Reading menu
    s, done = _swap(s, "book", st_nav_cta() if is_st else nav_cta())
    if not done:
        if is_st:
            s = s.replace("</nav>", "  " + st_nav_cta() + "\n    </nav>", 1)
        else:
            s = re.sub(r'<a href="[^"]*" class="nav-cta">[^<]*</a>', lambda m: nav_cta(), s, count=1)
    if not is_st:
        s, done = _swap(s, "book-mobile", nav_mobile())
        if not done:
            s = re.sub(r'<li class="nav-mobile-only"><a href="[^"]*">Inquire</a></li>', lambda m: nav_mobile(), s, count=1)

    # closing section: replaces the old "Begin the work" band where there is one
    if not no_close:
        own = page_videos(re.sub(r"<!-- ga:closing -->.*?<!-- /ga:closing -->", "", s, flags=re.S))
        block = closing(path, own, silver=is_st)
        s, done = _swap(s, "closing", block)
        if not done:
            s, n = re.subn(r'<section class="page-cta">.*?</section>', lambda m: block, s, count=1, flags=re.S)
            if not n:
                anchor = '<footer class="st-footer">' if is_st else "<footer"
                if "<!-- ga:footer -->" in s:
                    s = s.replace("<!-- ga:footer -->", block + "\n\n<!-- ga:footer -->", 1)
                elif anchor in s:
                    s = s.replace(anchor, block + "\n\n" + anchor, 1)

    # footer (Greco Arcana pages; the Silver Temple keeps its own sub-brand footer)
    if not is_st:
        s, done = _swap(s, "footer", FOOTER)
        if not done:
            s = re.sub(r"<footer>.*?</footer>", lambda m: FOOTER, s, count=1, flags=re.S)

    return _add_assets(s)
