#!/usr/bin/env python3
"""
Bring every hand-written page up to date with the shared components in
scripts/site_partials.py (the Book a Reading menu, the closing video and reading
invitation, the global footer), and keep page-level structured data current.

    python3 scripts/sync_site.py

Runs first in the Netlify build. It only rewrites the marked sections of each page,
so running it again changes nothing. Standard-library Python only.
"""
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import site_partials as P

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKIP_DIRS = {"_src", "scripts", "assets", ".git", "node_modules"}
SKIP_PATHS = {"/services/banishing-rituals/"}  # a redirect stub, kept only for old links

COUNTIES = {"bayonne": "Hudson", "jersey-city": "Hudson", "hoboken": "Hudson", "montclair": "Essex", "westfield": "Union",
            "summit": "Union", "princeton": "Mercer", "red-bank": "Monmouth", "asbury-park": "Monmouth", "cape-may": "Cape May",
            "galloway": "Atlantic", "west-milford": "Passaic", "totowa": "Passaic", "allamuchy": "Warren", "alpine": "Bergen",
            "middletown": "Monmouth", "flemington": "Hunterdon", "clinton": "Hunterdon", "montague": "Sussex"}

PERSON = {"@type": "Person", "@id": P.SITE + "/#joseph-greco", "name": "Joseph Greco", "url": P.SITE + "/#about"}
PUBLISHER = {"@type": "Organization", "@id": P.SITE + "/#business", "name": "Greco Arcana", "url": P.SITE + "/"}


def url_path(rel):
    rel = rel.replace(os.sep, "/")
    if rel == "index.html":
        return "/"
    if rel.endswith("/index.html"):
        return "/" + rel[: -len("index.html")]
    return "/" + rel


def pages():
    for dp, dn, fn in os.walk(ROOT):
        dn[:] = [d for d in dn if d not in SKIP_DIRS]
        for f in fn:
            if f.endswith(".html"):
                full = os.path.join(dp, f)
                yield full, url_path(os.path.relpath(full, ROOT))


def sitemap_dates():
    try:
        xml = open(os.path.join(ROOT, "sitemap.xml"), encoding="utf-8").read()
    except FileNotFoundError:
        return {}
    return {m.group(1).replace(P.SITE, ""): m.group(2)
            for m in re.finditer(r"<loc>([^<]+)</loc>\s*<lastmod>([^<]+)</lastmod>", xml)}


def text_of(pattern, s):
    m = re.search(pattern, s, re.S)
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", m.group(1))).strip() if m else None


def schema_for(path, s, dates):
    """Extra structured data for essays and town pages (between ga:schema markers)."""
    town = re.match(r"^/new-jersey/([a-z-]+)/$", path)
    essay = path.startswith("/silver-temple/library/") and not path.endswith("/index.html")
    if not (town or essay):
        return None
    headline = text_of(r"<h1[^>]*>(.*?)</h1>", s)
    desc = (re.search(r'<meta name="description" content="([^"]*)"', s) or [None, None])[1]
    if not headline:
        return None
    graph = []
    art = {"@type": "Article", "headline": headline[:110], "url": P.SITE + path, "mainEntityOfPage": P.SITE + path,
           "author": PERSON, "publisher": PUBLISHER, "inLanguage": "en"}
    if desc:
        art["description"] = desc
    if path in dates:
        art["dateModified"] = dates[path]
    if town:
        slug = town.group(1)
        name = P.TOWNS[slug][0]
        art["about"] = {"@type": "City", "name": f"{name}, NJ"}
        if P.TOWNS[slug][2]:
            area = [{"@type": "City", "name": f"{name}, NJ"},
                    {"@type": "AdministrativeArea", "name": f"{COUNTIES[slug]} County, New Jersey"},
                    {"@type": "Place", "name": "Worldwide by Zoom and phone"}]
        else:
            area = [{"@type": "City", "name": f"{name}, NJ"}, {"@type": "Place", "name": "Worldwide by Zoom and phone"}]
        graph.append({"@type": "ProfessionalService", "@id": P.SITE + "/#business", "name": "Greco Arcana", "url": P.SITE + "/",
                      "image": P.SITE + "/og-image.jpg", "areaServed": area,
                      "serviceType": ["Hermetic Tarot Reading", "Hermetic Praxis Reading", "Blessings of Homes and Spaces", "Ceremonial Magic", "Talismans and Amulets"]})
    graph.insert(0, art)
    data = {"@context": "https://schema.org", "@graph": graph}
    return '<!-- ga:schema --><script type="application/ld+json">' + json.dumps(data, ensure_ascii=False) + "</script><!-- /ga:schema -->"


def canonical(path, s):
    if 'rel="canonical"' in s:
        return s
    return s.replace("</title>", '</title>\n<link rel="canonical" href="' + P.SITE + path + '">', 1)


def sync_one(full, path, dates):
    with open(full, encoding="utf-8") as f:
        s = f.read()
    if path in SKIP_PATHS or "<body" not in s:
        return False
    new = P.apply(s, path)
    if path.startswith("/silver-temple/"):
        new = canonical(path, new)
    block = schema_for(path, new, dates)
    if block:
        new, done = P._swap(new, "schema", block)
        if not done:
            new = new.replace("</head>", block + "\n</head>", 1)
    if new != s:
        with open(full, "w", encoding="utf-8") as f:
            f.write(new)
        return True
    return False


def main():
    dates = sitemap_dates()
    changed = total = 0
    for full, path in pages():
        total += 1
        changed += sync_one(full, path, dates)
    print(f"Shared components: {changed} of {total} pages updated.")


if __name__ == "__main__":
    main()
