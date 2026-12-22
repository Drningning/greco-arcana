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
# Lead attribution (town-page source on inquiries, booking-click events). New file name,
# because /assets/js/* is cached for a year.
LEADS_TAG = '<script src="/assets/js/leads-v1.js" defer></script>'

# Newsletter sign-up window (offers The Art of Reading Tarot). site-extras-v1.css also keeps the main menu on one line.
SIGNUP_TAGS = '<link rel="stylesheet" href="/assets/css/site-extras-v1.css">', '<script src="/assets/js/signup-v2.js" defer></script>'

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
    "UL1cvd8XPSU": ("A Short Hermetic Tarot Reading on Zoom (Demonstration)", "/services/hermetic-tarot-reading/#sample-reading"),
}
# The short Zoom demonstration is the default closing video on every page, so each page
# ends by showing what a reading is and how to book one. Pages that already show it
# (the tarot service page, the town pages) fall back to the lecture rotation.
DEMO_VIDEO = "UL1cvd8XPSU"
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
    "cape-may": ("Cape May", "the rest of the Jersey Shore", False),  # served remotely, per the Cape May page
    # Hidden New Jersey, second series (December 2026). False = readings by Zoom or phone.
    "galloway": ("Galloway", "Leeds Point, Smithville and the surrounding Atlantic County communities", False),
    "west-milford": ("West Milford", "the surrounding Passaic County Highlands communities", False),
    "totowa": ("Totowa", "Little Falls, Woodland Park, Wayne and the surrounding Passaic County communities", False),
    "allamuchy": ("Allamuchy", "Independence, Hope, Hackettstown and the surrounding Warren County communities", False),
    "alpine": ("Alpine", "Closter, Tenafly, Cresskill and the surrounding Bergen County communities", True),
    "middletown": ("Middletown", "Port Monmouth, Atlantic Highlands, Keansburg and the surrounding Monmouth County communities", True),
    "flemington": ("Flemington", "Raritan Township, Ringoes and the surrounding Hunterdon County communities", False),
    "clinton": ("Clinton", "Annandale, High Bridge, Lebanon and the surrounding Hunterdon County communities", False),
    "montague": ("Montague", "High Point, Sussex and the surrounding Sussex County communities", False),
}

ARROW = ('<svg class="arrow" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true">'
         '<line x1="5" y1="12" x2="19" y2="12"/><polyline points="12 5 19 12 12 19"/></svg>')


def e(s):
    return html.escape(str(s), quote=True)


# ---------------------------------------------------------------- header menu
def services_menu(path):
    """The "Tarot & Services" dropdown in the main menu."""
    cur = lambda p: ' aria-current="page"' if path == p else ""
    active = " is-active" if path.startswith(("/services/", "/tarot-spreads/")) else ""
    top = "#services" if path == "/" else "/services/"
    return f'''<!-- ga:services --><li class="nav-has-menu{active}"><a href="{top}"{cur("/services/")}>Tarot &amp; Services</a>
        <ul class="nav-submenu">
          <li><a href="/services/hermetic-tarot-reading/"{cur("/services/hermetic-tarot-reading/")}>Tarot Readings<span class="nav-sub-note">Private readings, in person or by Zoom</span></a></li>
          <li><a href="/services/talismans-and-amulets/"{cur("/services/talismans-and-amulets/")}>Amulets &amp; Talismans<span class="nav-sub-note">Made for your case and consecrated</span></a></li>
          <li><a href="/tarot-spreads/"{cur("/tarot-spreads/")}>Learn Tarot Spreads<span class="nav-sub-note">Illustrated layouts to use with your own deck</span></a></li>
        </ul>
      </li><!-- /ga:services -->'''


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
    if DEMO_VIDEO not in exclude:
        return DEMO_VIDEO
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
    demo = vid == DEMO_VIDEO
    kick = "A sample reading" if demo else "From the lectures"
    thumb = "maxresdefault" if demo else "hqdefault"
    more = (f'<a href="{lecture}">{"About this demonstration" if demo else "Read the lecture"}</a>' if lecture
            else f'<a href="https://www.youtube.com/watch?v={vid}" rel="noopener" target="_blank">Watch on YouTube</a>')
    town = town_of(path)
    if town and town[2]:
        name, near, _ = town
        lede = (f"I give private Hermetic Tarot and Hermetic Praxis readings in person in {e(name)} and {e(near)}, "
                f"and bless homes and spaces on site. Clients further afield sit by Zoom or phone.")
    elif town:
        name, near, _ = town
        lede = (f"Clients in {e(name)} and {e(near)} sit for private Hermetic Tarot and Hermetic Praxis readings by Zoom or phone, "
                f"and consecrated talismans and instruments can be prepared at a distance. In-person work takes place in northern and central New Jersey.")
    else:
        lede = ("The tradition explored on these pages is also a living practice. I give private Hermetic Tarot and Hermetic Praxis readings "
                "in person in New Jersey, and by Zoom or phone anywhere in the world.")
    return f'''<!-- ga:closing --><section class="ga-close{' ga-close--silver' if silver else ''}" aria-labelledby="ga-close-h">
  <div class="container ga-close-grid">
    <div class="ga-close-media">
      <p class="eyebrow ga-close-kick">{kick}</p>
      <div class="ga-yt" data-yt="{vid}">
        <button type="button" class="ga-yt-play" aria-label="Play video: {e(title)}">
          <img src="https://i.ytimg.com/vi/{vid}/{thumb}.jpg" onerror="this.onerror=null;this.src='https://i.ytimg.com/vi/{vid}/hqdefault.jpg';" alt="" loading="lazy" width="480" height="360">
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


# ---------------------------------------------------------------- town pages: sample reading
DEMO_NOTE = "I prepared this scenario for the demonstration. In a typical Zoom reading, we talk through your question and the cards together."


def town_demo(path, with_button=True):
    """The short reading demonstration, placed on each town page just above its tarot section."""
    town = town_of(path)
    name = town[0] if town else "New Jersey"
    btn = (f'\n      <p style="margin:1.6rem 0 0;"><a href="{BOOK_URL}" class="btn btn-primary" data-book="town-demo" '
           f'style="display:inline-flex;align-items:center;gap:0.75rem;white-space:nowrap;color:var(--ink-deep);border:1px solid var(--gold);">Book a Reading {ARROW}</a></p>') if with_button else ""
    return f'''<!-- ga:town-demo --><div class="ga-demo" style="margin:3.5rem 0 0;padding:2.4rem 0 0;border-top:1px solid rgba(201,169,110,0.18);">
      <span class="eyebrow" style="display:block;margin-bottom:0.8rem;">A sample reading</span>
      <h3 style="margin:0 0 1rem;">Watch a Short Hermetic Tarot Reading</h3>
      <p>Not sure what a reading feels like? In this short Zoom demonstration, I use five cards from the French Masonic Tarot to explore a career decision. Readings for {e(name)} clients follow the same pattern, live and in conversation.</p>
      <div class="ga-yt" data-yt="{DEMO_VIDEO}" style="margin:1.4rem 0 0;">
        <button type="button" class="ga-yt-play" aria-label="Play video: {e(VIDEOS[DEMO_VIDEO][0])}">
          <img src="https://i.ytimg.com/vi/{DEMO_VIDEO}/maxresdefault.jpg" onerror="this.onerror=null;this.src='https://i.ytimg.com/vi/{DEMO_VIDEO}/hqdefault.jpg';" alt="" loading="lazy" width="1280" height="720">
          <span class="ga-yt-icon" aria-hidden="true"><svg viewBox="0 0 68 48"><rect x="1" y="1" width="66" height="46" rx="10"/><path d="M27 15 L46 24 L27 33 Z"/></svg></span>
        </button>
      </div>
      <p style="margin-top:0.8rem;font-family:var(--serif-italic);font-style:italic;font-size:0.98rem;color:var(--vellum-aged);">{DEMO_NOTE}</p>{btn}
    </div><!-- /ga:town-demo -->'''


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
          <li><a href="/services/">Tarot &amp; Services</a></li>
          <li><a href="/tarot-spreads/">Learn Tarot Spreads</a></li>
          <li><a href="/newsletter/">Free Tarot Handbook</a></li>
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
          <li><a href="/services/hermetic-tarot-reading/">Hermetic Tarot</a></li>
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
    if "/assets/js/leads-v1.js" not in s:
        s = s.replace("</body>", LEADS_TAG + "\n</body>", 1)
    if "/assets/css/site-extras-v1.css" not in s:
        s = s.replace("</head>", SIGNUP_TAGS[0] + "\n</head>", 1)
    s = s.replace("/assets/js/signup-v1.js", "/assets/js/signup-v2.js")
    if "/assets/js/signup-v2.js" not in s:
        s = s.replace("</body>", SIGNUP_TAGS[1] + "\n</body>", 1)
    return s


def page_videos(s):
    return set(re.findall(r"(?:youtube(?:-nocookie)?\.com/embed/|youtu\.be/|data-yt=\")([A-Za-z0-9_-]{11})", s))


def apply(s, path):
    """Bring one page up to date with the shared components. Idempotent."""
    is_home = path == "/"
    is_st = path.startswith("/silver-temple/")
    no_close = is_home or path in ("/thank-you.html", "/newsletter/", "/newsletter/thank-you/")

    # header: Tarot & Services dropdown (replaces the former "Offerings" link)
    if not is_st:
        s, done = _swap(s, "services", services_menu(path))
        if not done:
            s = re.sub(r'<li(?: class="is-active")?><a href="(?:/services/|#services)"[^>]*>Offerings</a></li>',
                       lambda m: services_menu(path), s, count=1)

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

    # town pages: the sample reading sits just above the tarot section (h2 id="tarot-readings")
    if town_of(path):
        old = re.search(r"<!-- ga:town-demo -->.*?<!-- /ga:town-demo -->", s, re.S)
        keep_btn = not (old and 'data-book="town-demo"' not in old.group(0))
        block = town_demo(path, with_button=keep_btn)
        s, done = _swap(s, "town-demo", block)
        if not done and '<h2 id="tarot-readings"' in s:
            s = s.replace('<h2 id="tarot-readings"', block + '\n\n    <h2 id="tarot-readings"', 1)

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
