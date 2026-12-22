#!/usr/bin/env python3
"""
Build "Learn Tarot Spreads" (/tarot-spreads/) and the newsletter pages (/newsletter/).

    python3 scripts/build_spreads.py

The words and card positions of every spread live in scripts/spreads/spreads.json; the
diagrams are the vector drawings in assets/img/spreads/, taken unaltered from the Greco
Arcana Tarot Handbook. Run this by hand after editing either, then upload the pages it
writes. It is not part of the Netlify build: the shared menu, closing section and footer
on these pages are kept current by sync_site.py like any other page.
Standard-library Python only.
"""
import json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build_archives as BA
from build_archives import e, head, crumbs, crumbs_ld, SITE

HERE = os.path.dirname(os.path.abspath(__file__))
S = json.load(open(os.path.join(HERE, "spreads", "spreads.json"), encoding="utf-8"))
B = "/tarot-spreads/"
IMG = "/assets/img/spreads/"
CSS = ["/assets/css/main.css", "/assets/css/nav-v2.css", "/assets/css/spreads-v2.css"]
JS = ["/assets/js/spreads-v2.js"]
WORDS = {2: "Two", 3: "Three", 4: "Four", 5: "Five", 6: "Six", 7: "Seven", 10: "Ten"}
DECKS = {
    "rota": ("Rota Mundi deck", "Spreads for the Rota Mundi deck",
             "Five original layouts. You sort the deck into piles and count down to each card."),
    "hermetic": ("Hermetic tarot decks", "Spreads for Hermetic tarot decks",
                 "Five original layouts for the Magical Tarot of the Golden Dawn, Thoth and The Hermetic Tarot, read through planets, signs and elements."),
    "any": ("Any tarot deck", "Spreads for any tarot deck",
            "Shuffle all 78 cards and draw from the top. This section includes traditional layouts and new variations on published reading exercises."),
}
TUT = B + "getting-started/"
TABS = [("Getting started", TUT), ("Spreads", B), ("One-card draws", B + "daily-draw/"), ("How to count", B + "counting-key/"),
        ("Card placement", B + "card-placement/"), ("Planetary key", B + "planetary-key/"),
        ("The 36 decans", B + "decans/"), ("Vary the draw", B + "vary-the-draw/")]
A = lambda href, t: f'<a href="{B}{href}">{t}</a>'
XREF = [("See page 2.", f"See {A('counting-key/#cycle', 'how to cycle a pile')}."),
        ("See page 10 for the decans.", f"See {A('decans/', 'the 36 decans')}."),
        ("See pages 9–10 for the trump lists.", f"See the {A('planetary-key/', 'planetary')} and {A('decans/', 'zodiac')} trump lists."),
        ("Try the linked draw below.", f"Try {A('vary-the-draw/#linked-draw', 'the linked draw')}.")]


def rich(t):
    t = e(t).replace("&#x27;", "'")
    for a, b in XREF:
        t = t.replace(a, b)
    assert not re.search(r"\bpages? \d", t), t
    return t


def subnav(cur):
    lis = "".join(f'<li><a href="{p}"{" aria-current=" + chr(34) + "page" + chr(34) if p == cur or (p == TUT and cur.startswith(TUT)) else ""}>{n}</a></li>' for n, p in TABS)
    return f'<nav class="ts-subnav" aria-label="Tarot spreads"><div class="container"><ul>{lis}</ul></div></nav>'


def build(path, title, desc, body, trail, ld=(), robots=None, tabs=True, img=None):
    items = [("Greco Arcana", "/")] + trail
    h = head(title, desc, path, "/og-image.jpg", jsonld=[crumbs_ld(items)] + list(ld), css=CSS, robots=robots)
    BA.write(path, BA.page(h, (subnav(path) if tabs else "") + body.replace("{{crumbs}}", crumbs(items)), active="offerings", js=JS))


def n_cards(s):
    return len(s["positions"])


def alt(s):
    return f'Layout diagram for {s["title"]}: where to place each of the {n_cards(s)} cards'


def lead(s):
    return s.get("question") or s["summary"]


def card(s, h="h3"):
    return (f'<li class="ts-card" data-deck="{s["deck"]}"><a href="{B}{s["slug"]}/">'
            f'<span class="ts-cloth"><img src="{IMG}{s["slug"]}.svg" alt="" width="{s["w"]}" height="{s["h"]}"></span>'
            f'<{h}>{e(s["title"])}</{h}><p class="ts-n">{n_cards(s)} cards</p><p>{e(lead(s))}</p></a></li>')


MANUAL = '''<aside class="ts-manual"><div><h2>Keep the handbook beside your deck</h2>
<p>All of these spreads are in <cite>The Art of Reading Tarot</cite>, a 30-page PDF you can print. It comes free with my monthly newsletter.</p></div>
<a class="ts-btn" href="/newsletter/" data-ga-signup>Get the free handbook</a></aside>'''


# ---------------------------------------------------------------- hub
PICK = [("any", "the-celtic-cross", "Rider-Waite, Marseille or any other 78-card deck"),
        ("rota", "the-philosophers-stone", "Daniel E. Loeb’s Rota Mundi"),
        ("hermetic", "the-two-ambassadors", "Golden Dawn, Thoth or The Hermetic Tarot")]


def picker(base=""):
    """The three deck choices. Plain links to each group; spreads-v2.js turns them into a switch."""
    lis = ""
    for d, img, note in PICK:
        x = next(s for s in S if s["slug"] == img)
        lis += (f'<li><a href="{base}#{d}" data-deck-link="{d}"><span class="ts-cloth"><img src="{IMG}{img}.svg" alt="" width="{x["w"]}" height="{x["h"]}"></span>'
                f'<span><strong>{DECKS[d][0]}</strong><span>{note}</span></span></a></li>')
    return f'<ul class="ts-decks">{lis}</ul>'


def slugify(t):
    return re.sub(r"[^a-z0-9]+", "-", t.lower().replace("’", "")).strip("-")


def one_card(name, q):
    return (f'<li class="ts-card"><a href="{B}daily-draw/#{slugify(name)}"><span class="ts-cloth"><img src="{IMG}daily-draw.svg" alt="" width="75" height="118"></span>'
            f'<h4>{name}</h4><p>{q}</p></a></li>')


def hub():
    groups = ""
    for d, _, _ in PICK:
        _, title, text = DECKS[d]
        mine = [s for s in S if s["deck"] == d]
        if d == "any":
            inner = f'<h3 class="ts-size">One card</h3><ul class="ts-grid ts-grid--ones">{"".join(one_card(a, q) for a, q in DAILY)}</ul>'
            for n in sorted({n_cards(s) for s in mine}):
                inner += f'<h3 class="ts-size">{WORDS[n]} cards</h3><ul class="ts-grid">{"".join(card(s, "h4") for s in mine if n_cards(s) == n)}</ul>'
        else:
            inner = f'<ul class="ts-grid">{"".join(card(s) for s in mine)}</ul>'
        groups += f'<section class="ts-group" id="{d}" data-deck-group aria-labelledby="h-{d}"><h2 id="h-{d}">{title}</h2><p class="ts-group-lead">{text}</p>{inner}</section>'
    body = f'''
<header class="ts-hero"><div class="container">
  <div><h1>Learn Tarot Spreads</h1><p class="ts-lead">Pick your deck, then choose a spread from the pictures.</p></div>
  <p class="ts-begin"><span>New to this?</span><a class="ts-btn" href="{TUT}">Start the tutorial</a></p>
</div></header>
<div class="ts-body"><div class="container">
  <nav aria-label="Choose your deck">{picker()}</nav>
  {groups}
  <section class="ts-group" id="reference"><h2>Reference guide</h2><p class="ts-group-lead">The keys behind the Rota Mundi and Hermetic spreads.</p>
  <div class="ts-paper"><ul class="ts-refs">
    <li>{A("counting-key/", "The counting key")}<span>How to count down a pile, with a calculator for your personal numbers</span></li>
    <li>{A("card-placement/", "How cards work together")}<span>What it means when cards pair, fan, cross or cover</span></li>
    <li>{A("planetary-key/", "The planetary key")}<span>The seven planetary trumps and how they fare in each sign</span></li>
    <li>{A("decans/", "The 36 decans")}<span>The sign and planet behind each numbered card</span></li>
    <li>{A("vary-the-draw/", "Two ways to vary the draw")}<span>Let one card choose the next, or find a reading’s underlying theme</span></li>
  </ul></div></section>
  {MANUAL}
</div></div>'''
    ld = {"@context": "https://schema.org", "@type": "ItemList", "name": "Tarot spreads", "numberOfItems": len(S), "itemListElement": [
        {"@type": "ListItem", "position": i + 1, "name": s["title"], "url": SITE + B + s["slug"] + "/"} for i, s in enumerate(S)]}
    build(B, "Learn Tarot Spreads: Illustrated Layouts | Greco Arcana",
          "Free illustrated tarot spreads from one card to ten, including the Celtic Cross, Tree of Life and original Hermetic layouts. Pick your deck and choose from the pictures.",
          body, [("Learn Tarot Spreads", B)], [ld])


# ---------------------------------------------------------------- one spread
ANCHOR = [("Outer", "personal"), ("Soul", "personal"), ("Destiny", "personal"), ("Life Lesson", "personal"), ("Date", "personal")]


def split_position(s, p):
    """-> (name, question, where-the-card-comes-from html)"""
    if s["deck"] == "any":
        a, _, b = p[1].partition(" · ")
        return (a, b, "") if b else ("", a, "")
    _, name, pile, take = p
    name = name.replace(" • ", ", ")
    count, _, q = take.partition(" · ")
    if not q:
        return name, take, f"{pile} pile"
    if pile == "Fixed":
        return name, q, f"The {count}, set aside in advance"
    c = e(count).replace("&#x27;", "'")
    for w, a in ANCHOR:
        if w in count:
            c = A(f"counting-key/#{a}", c)
            break
    else:
        if not count.isdigit():
            c = f'<a href="#note">{c}</a>'
    return name, q, f"{pile} pile, count {c}"


def spread(i, s):
    n = n_cards(s)
    peers = [x for x in S if x["deck"] == s["deck"]]
    k = peers.index(s)
    prev, nxt = peers[k - 1] if k else None, peers[k + 1] if k + 1 < len(peers) else None
    if s["deck"] == "any":
        prep = "<p>Keep all 78 cards in one pile. Shuffle the full deck and draw from the top. Read the cards in the order shown.</p>"
        foot = ""
        if n == 10:
            foot = ("This reading uses the whole deck, including Courts and Aces. No separate significator is needed." if s["slug"] in ("the-celtic-cross", "the-tree-of-life")
                    else f"Optional: after reading the entire layout, {A('vary-the-draw/#theme', 'calculate the underlying theme')}.")
        elif s["slug"] == "the-turning-wheel":
            foot = "The linked draw is optional and suits this spread in particular."
        note = foot
    else:
        ps = "".join(f"<li>{e(p)}</li>" for p in s["piles"])
        prep = (f'<p>{e(s["deckline"])}</p><ol class="ts-piles">{ps}</ol>' + "".join(f"<p>{rich(r)}</p>" for r in s["rule"]) +
                f'<p class="ts-aside">New to counting? Read {A("counting-key/", "the counting key")} first.</p>')
        note = rich(s["note"])
    rows = ""
    for p in s["positions"]:
        name, q, src = split_position(s, p)
        rows += (f'<li><span class="ts-disc">{p[0]}</span><div>' + (f"<h3>{e(name)}</h3>" if name else "") +
                 f'<p class="{"" if name else "ts-solo"}">{e(q)}</p>' + (f'<p class="ts-src">{src}</p>' if src else "") + "</div></li>")
    tail = (f'<section><h2>Bring it together</h2><p>{rich(s["together"])}</p></section>' if s.get("together") else "")
    tail += f'<p class="ts-note" id="note">{note}</p>' if note else ""
    more = [peers[(k + j) % len(peers)] for j in range(1, 5)]
    pager = '<nav class="ts-pager" aria-label="More spreads">' + (
        f'<a rel="prev" href="{B}{prev["slug"]}/"><span>Previous</span>{e(prev["title"])}</a>' if prev else "<span></span>") + (
        f'<a rel="next" href="{B}{nxt["slug"]}/"><span>Next</span>{e(nxt["title"])}</a>' if nxt else "<span></span>") + "</nav>"
    trad = f'<div><dt>Tradition</dt><dd>{e(s["tradition"]).replace(" · ", ", ")}</dd></div>' if s.get("tradition") else ""
    body = f'''
<article class="ts-spread"><div class="container">
  {{{{crumbs}}}}
  <div class="ts-layout">
    <header><h1>{e(s["title"])}</h1><p class="ts-question">{e(lead(s))}</p></header>
    <figure class="ts-figure"><span class="ts-cloth"><img src="{IMG}{s["slug"]}.svg" alt="{e(alt(s))}" width="{s["w"]}" height="{s["h"]}" fetchpriority="high"></span>
      <figcaption>Lay the cards in number order. {A("card-placement/", "How touching cards work together")}</figcaption></figure>
    <div class="ts-text">
      <dl class="ts-facts"><div><dt>Cards</dt><dd>{n}</dd></div><div><dt>Best deck</dt><dd>{DECKS[s["deck"]][0]}</dd></div>{trad}</dl>
      <section><h2>Prepare the deck</h2>{prep}</section>
      <section><h2>The positions</h2><ol class="ts-positions">{rows}</ol></section>
      <section><h2>Reflect on the reading</h2><p>{rich(s["reflect"])}</p></section>
      {tail}
    </div>
  </div>
  {pager}
  <section class="ts-more"><h2>More {DECKS[s["deck"]][1][0].lower() + DECKS[s["deck"]][1][1:]}</h2><ul class="ts-grid">{"".join(card(x) for x in more)}</ul></section>
  {MANUAL}
</div></article>'''
    name = re.sub(r"^The ", "", s["title"]) if s["title"] in ("The Celtic Cross", "The Horseshoe", "The Tree of Life", "The Four Elements") else s["title"]
    title = f"{name} Tarot Spread: {n} Card Layout"
    desc = f'{lead(s)} A {n}-card tarot spread with a layout diagram and every position explained.'
    build(B + s["slug"] + "/", title + (" | Greco Arcana" if len(title) < 50 else ""), desc, body,
          [("Learn Tarot Spreads", B), (s["title"], B + s["slug"] + "/")],
          [{"@context": "https://schema.org", "@type": "Article", "headline": title, "description": desc, "url": SITE + B + s["slug"] + "/",
            "image": SITE + IMG + s["slug"] + ".svg", "author": BA.person_ld() if callable(BA.person_ld) else BA.person_ld,
            "publisher": BA.publisher_ld() if callable(BA.publisher_ld) else BA.publisher_ld, "inLanguage": "en"}])


# ---------------------------------------------------------------- reference pages
def ref(slug, h1, sub, content, title, desc):
    body = f'''<article class="ts-spread ts-ref"><div class="container">{{{{crumbs}}}}
<header><h1>{h1}</h1><p class="ts-question">{sub}</p></header><div class="ts-text">{content}</div>{MANUAL}</div></article>'''
    build(B + slug + "/", title, desc, body, [("Learn Tarot Spreads", B), (h1, B + slug + "/")])


def table(cap, headrow, rows, cls=""):
    th = "".join(f'<th scope="col">{h}</th>' for h in headrow)
    tr = "".join(f'<tr{c}><th scope="row">{r[0]}</th>' + "".join(f"<td>{x}</td>" for x in r[1:]) + "</tr>" for c, r in rows)
    return f'<div class="ts-table {cls}" tabindex="0" role="region" aria-label="{cap}"><table><thead><tr>{th}</tr></thead><tbody>{tr}</tbody></table></div>'


DAILY = [("The Daily Oracle", "What significant circumstance am I likely to encounter today?"), ("The Governing Force", "What force is governing my experience today?"),
         ("The Divine Counsel", "What would my Higher Self have me understand today?"), ("The Mirror", "What aspect of myself am I currently failing to recognize?"),
         ("The Mystery", "What spiritual mystery is revealing itself through my ordinary life today?"), ("The Magical Will", "Where should I direct my Will today to achieve the greatest effect?"),
         ("The Initiate’s Trial", "What must I overcome within myself today to advance spiritually?"), ("The Virtue", "What quality must I consciously embody today?"),
         ("The Hidden Influence", "What unseen influence is affecting my circumstances today?"), ("The Opportunity", "What opportunity might I overlook today?"),
         ("The Warning", "What should I exercise particular caution around today?"), ("The Evening Examination", "What was the deeper lesson of today’s experiences?")]


CALC = '''<form class="ts-calc" data-calc hidden><h2>Work out your numbers</h2><p>The sums are done on this page. Nothing you type is sent or saved.</p>
<label for="tc-name">Full birth name</label><input id="tc-name" type="text" autocomplete="off" spellcheck="false">
<div data-y hidden><p>Is each Y a vowel or a consonant in this name?</p><div class="ts-ys" data-ys></div></div>
<label for="tc-date">Birth date</label><input id="tc-date" type="date" autocomplete="off">
<dl class="ts-results" aria-live="polite"><div><dt>Soul</dt><dd data-r="soul"></dd></div><div><dt>Outer</dt><dd data-r="outer"></dd></div><div><dt>Destiny</dt><dd data-r="destiny"></dd></div><div><dt>Life Lesson</dt><dd data-r="life"></dd></div></dl></form>'''


def references():
    ref("daily-draw", "One-card draws", "Keep all 78 cards in one pile. Choose one question, shuffle and draw the top card.",
        '<p class="ts-pick" data-pick hidden><button type="button" class="ts-btn">Choose a question for me</button></p><ol class="ts-dailies">' +
        "".join(f'<li id="{slugify(a)}"><img class="ts-tile" src="{IMG}daily-draw.svg" alt="" width="75" height="118"><div><h2>{a}</h2><p>{q}</p></div></li>' for a, q in DAILY) +
        "</ol><p class=\"ts-note\">Choose one detail in the picture that helps you answer the question. At day’s end, write down a moment that confirmed or challenged your first impression.</p>",
        "Daily Tarot Card Draw: 12 One-Card Questions | Greco Arcana", "Draw one tarot card a day with a clear question. Twelve one-card tarot questions for any deck, from the Daily Oracle to the Evening Examination.")

    nums = "".join(f"<li><b>{i}</b><span>{' '.join(l)}</span></li>" for i, l in enumerate(["AJS", "BKT", "CLU", "DMV", "ENW", "FOX", "GPY", "HQZ", "IR"], 1))
    ref("counting-key", "The counting key", "A number tells you where to stop. The layout tells you where to put the card.", f'''
<ol class="ts-steps">
<li><h2>Start with fresh piles for each reading</h2><p>Read {A("card-placement/", "the placement key")}. Use the printed suit, rank or reference table for your edition. Set aside every card outside the listed piles. Start upright. Shuffle and cut each pile once. Write the question and all variable counts before you see a card.</p></li>
<li><h2>Count from the next available card</h2><p>Count 5 means burn four face down and lay the fifth in the numbered space. Keep a separate discard stack for each pile. Resume at the next card when you return to it. Leave burns out unless the page says to cycle the pile. Never return a revealed card.</p></li>
<li id="cycle"><h2>Cycle small piles</h2><p>Only where marked, slide each skipped card under its own pile immediately. Keep counting across the end. For a count of 9 from four cards, rotate eight times and take the next card. A count of 1 always takes the top card. Read each face before covering it.</p></li>
<li id="personal"><h2>Find your personal counts</h2><p>Use the full birth name. Match each letter to its number in the table. Count Y as a vowel when it carries a vowel sound. Decide ambiguous letters in advance. Reduce each personal result to 1–9 by adding digits repeatedly, including master numbers for dealing only.</p>
<ul class="ts-letters">{nums}</ul>
<dl class="ts-defs"><div><dt>Soul</dt><dd>Vowels only. Use for inward desire or devotion.</dd></div><div><dt>Outer</dt><dd>Consonants only. Use for the face others meet.</dd></div>
<div><dt>Destiny</dt><dd>All letters. Use for a capacity you can put to work.</dd></div><div><dt>Life Lesson</dt><dd>Birth month + day + digits of birth year. Use for recurring lessons.</dd></div>
<div><dt>Date</dt><dd>Sum all digits of the specified date. Use for a particular occasion.</dd></div></dl></li></ol>
''' + CALC + '''
<section><h2>Example: Arthur Edward Waite, 2 October 1857</h2><p>Soul 25 → 7. Outer 57 → 12 → 3. Destiny 82 → 10 → 1. Life Lesson 10 + 2 + 21 = 33 → 6. Fixed ritual counts such as 10, 12 or 22 stay whole.</p></section>
<section id="sources"><h2>Source notes</h2><p>Faith Javane and Dusty Bunker, <cite>Numerology and the Divine Triangle</cite>, chapters 1–2, for the personal numbers. Dion Fortune, <cite>The Mystical Qabalah</cite>, chapters 3–4 and 8–10, for symbolic relationships and the Four Worlds. Golden Dawn <cite>Book T</cite> for the decans. Traditional seven-planet rulerships and exaltations inform the sign tests.</p>
<p>Greco Arcana devised the ten Rota Mundi and Hermetic layouts, counts and reading rules. The Rota Mundi suit choices draw on Daniel E. Loeb’s deck as discussed by Benebell Wen. The Serpent is a ten-station review using the trumps, not a traversal of all 22 paths. Gold marks cards to revisit. Numbers show deal order.</p></section>''',
        "Tarot Counting Key and Personal Number Calculator | Greco Arcana", "How to count down a pile of tarot cards, with the letter table and a calculator for your Soul, Outer, Destiny and Life Lesson numbers.")

    pl = [("A pair", "compare", "Leave a gap. Ask where the two can act independently. If either could disappear without changing the other, keep them apart.", "Two cards side by side with a gap"),
          ("A fan", "qualify", "The front card changes how you understand the one behind it. For instance, generosity paired with fear might describe giving because you’re afraid to disappoint someone.", "Two cards fanned, the second over the first"),
          ("A crossing", "apply pressure", "Turn 2 across the body of 1. It acts directly on 1. Lift it to name the original impulse. Replace it to show what gets checked, sharpened or redirected.", "One card laid sideways across another"),
          ("A gate", "set a condition", "Leave air above and below the sideways card. Ask what has to happen for the top card to lead to the bottom one. Here the condition applies to the passage between stages.", "A sideways card between an upper and a lower card"),
          ("An offspring", "derive", "Let 3 cover both inner corners. Say what it inherits from each parent. If your conclusion would work with either parent missing, read the pair again.", "A third card covering the inner corners of two others"),
          ("A fork", "distinguish", "Two lower cards share one source. Hold the source steady and ask how each branch develops it differently. Never treat the branches as successive events.", "Two lower cards branching from one above")]
    ref("card-placement", "How cards work together", "Deal in number order. The later card goes on top wherever the cards touch.",
        '<ul class="ts-place">' + "".join(f'<li><img src="{IMG}place-{i}.svg" alt="{al}" width="126" height="88"><div><h2>{a}: {b}</h2><p>{t}</p></div></li>' for i, (a, b, t, al) in enumerate(pl, 1)) +
        '</ul><p class="ts-note">The diamond marks the top on full diagrams. Turn sideways cards clockwise. Gold marks a point to revisit. These are conventions for this guide. A sideways card has a job, independent of reversals.</p>',
        "How Tarot Cards Work Together in a Spread | Greco Arcana", "What it means when tarot cards sit side by side, fan, cross or cover one another. Six card placements explained with diagrams.")

    P = [r.split("|") for r in """Sun|Sun|Leo|Aries|Aquarius|Libra
High Priestess|Moon|Cancer|Taurus|Capricorn|Scorpio
Magician|Mercury|Gemini, Virgo|Virgo|Sagittarius, Pisces|Pisces
Empress|Venus|Taurus, Libra|Pisces|Scorpio, Aries|Virgo
Tower|Mars|Aries, Scorpio|Capricorn|Libra, Taurus|Cancer
Wheel of Fortune|Jupiter|Sagittarius, Pisces|Cancer|Gemini, Virgo|Capricorn
World / Universe|Saturn|Capricorn, Aquarius|Libra|Cancer, Leo|Aries""".split("\n")]
    ref("planetary-key", "The planetary key", "First identify the planet. Then ask how it fares in the sign it has entered.", f'''
<section><h2>Three working piles</h2><dl class="ts-defs"><div><dt>Planets</dt><dd>Seven planetary trumps, listed below.</dd></div><div><dt>Zodiac</dt><dd>Twelve zodiacal trumps, listed with {A("decans/", "the decans")}.</dd></div><div><dt>Decans</dt><dd>Thirty-six decans, the Twos through Tens.</dd></div></dl>
<p>Set aside the four Aces, all Courts, Fool, Hanged Man and Judgement. Use only the piles named on each page.</p></section>
<section><h2>Essential condition by sign</h2>{table("Essential condition by sign", ["Planetary trump", "Planet", "Domicile", "Exaltation", "Detriment", "Fall"], [("", r) for r in P])}
<p>Domicile gives a planet its own tools. Exaltation gives it prominence. Detriment puts it on unfamiliar terms. Fall can undercut its confidence or standing. A blank result means no major condition here. Record both labels for Mercury in Virgo or Pisces.</p></section>
<section><h2>Two readings of a decan</h2><p>First read the planet assigned to the card in its printed sign. Then, where asked, test the separate planetary trump in that same sign. The first describes local conditions. The second shows how the visitor might perform there. A repeated planet adds emphasis.</p></section>
<section><h2>Elemental compatibility</h2><p>Use the sign or suit. Fire = Wands, Water = Cups, Air = Swords, Earth = Pentacles. Same elements intensify. Fire with Air and Water with Earth support. Fire with Water and Air with Earth oppose. Fire with Earth and Air with Water are neutral here. Give a planetary trump its host sign for the test. Never compare a sign to itself as extra evidence.</p></section>
<section><h2>Worked pair: Empress and Two of Wands</h2><p>Two of Wands is Mars in Aries, at home. Venus from the Empress is in detriment there. Direct action comes easily, diplomacy takes effort. Try a clear proposal followed by a real invitation to revise it.</p></section>''',
        "Planetary Dignities in Tarot: The Planetary Key | Greco Arcana", "The seven planetary trumps of the tarot with their domicile, exaltation, detriment and fall, and how to read elemental compatibility between cards.")

    D = [r.split("|") for r in """Aries, Wands|Emperor|2 Mars|3 Sun|4 Venus
Leo, Wands|Strength|5 Saturn|6 Jupiter|7 Mars
Sagittarius, Wands|Temperance|8 Mercury|9 Moon|10 Saturn
Cancer, Cups|Chariot|2 Venus|3 Mercury|4 Moon
Scorpio, Cups|Death|5 Mars|6 Sun|7 Venus
Pisces, Cups|Moon|8 Saturn|9 Jupiter|10 Mars
Libra, Swords|Justice|2 Moon|3 Saturn|4 Jupiter
Aquarius, Swords|Star|5 Venus|6 Mercury|7 Moon
Gemini, Swords|Lovers|8 Jupiter|9 Mars|10 Sun
Capricorn, Pentacles|Devil|2 Jupiter|3 Mars|4 Sun
Taurus, Pentacles|Hierophant|5 Mercury|6 Moon|7 Saturn
Virgo, Pentacles|Hermit|8 Sun|9 Venus|10 Mercury""".split("\n")]
    ref("decans", "The 36 decans", "Read the sign from the row and the ruling planet from the numbered card.", f'''
<section><p>Each row runs from the first ten degrees of a sign to the last ten.</p>{table("The 36 decans", ["Sign and suit", "Zodiac trump", "0°–10°", "10°–20°", "20°–30°"], [(f' class="el-{r[0].split(", ")[1].lower()}"', r) for r in D])}</section>
<section><h2>The Moon is a sign card</h2><p>The Moon trump belongs to Pisces. The High Priestess carries the planet Moon. Strength and Justice follow their signs even if the deck numbers them differently. Use the planetary and zodiacal glyphs to settle variant card titles.</p></section>
<section><h2>Day ruler counts</h2><p>Use weekday order beginning on Sunday. These are dealing counts for this guide. For a dated question use the local calendar day of the event.</p>
<ol class="ts-days"><li>Sun</li><li>Moon</li><li>Mars</li><li>Mercury</li><li>Jupiter</li><li>Venus</li><li>Saturn</li></ol></section>
<section><h2>Scope of the reading</h2><p>These symbolic comparisons use no live sky positions. Reserve triplicity, bounds and electional timing for a chart.</p></section>''',
        "The 36 Decans of the Tarot: Signs and Planets | Greco Arcana", "A table of the 36 decans of the tarot minor arcana: the zodiac sign, zodiac trump and ruling planet for every Two through Ten.")

    ref("vary-the-draw", "Two ways to vary the draw", "One pile of 78 cards. Choose your method before you shuffle.", '''
<section id="linked-draw"><h2>Let one card choose the next</h2><p>Draw the first card normally. Its value tells you where to stop for the next card. Move every skipped card to the bottom of the pile face down. Leave each selected card on the table.</p>
<h3>Which number do I use?</h3><p>Aces and all Courts count as 1. Twos through Tens count as printed. Use the conventional Major Arcana number, not a Qabalistic path number. Count the Fool as 1 for dealing. For values over 10, add the digits until the answer is 10 or less.</p>
<h3>Example</h3><p>Three of Cups means skip two and take the third. If that is the Sun, XIX gives 1 + 9 = 10. Skip nine and take the tenth. A Queen then tells you to take the very next card.</p></section>
<section id="theme"><h2>Find the underlying theme</h2><p>After reading the whole spread, add only the Major Arcana. The Fool is 0 here. Use the numbers in your deck’s sequence, including its order for Strength and Justice. If the sum exceeds 21, add the digits and repeat only while it exceeds 21.</p>
<h3>Example</h3><p>The Hermit IX, the Sun XIX and Justice XI total 39. Add 3 + 9 to get 12, the Hanged Man. Where would a change in perspective alter your reading? Look up that card without drawing again.</p>
<h3>Special cases</h3><p>If no Majors appear, skip this step. If one appears, use that card. A total of zero points to the Fool.</p></section>
<p class="ts-note">These optional rules are Greco Arcana variations. Use the linked count for the ''' + A("the-turning-wheel/", "Turning Wheel") + ''' or the theme after any multi-card reading.</p>''',
        "Linked Draws and Underlying Themes in Tarot | Greco Arcana", "Two optional ways to vary a tarot draw: let one card choose the next, or add the Major Arcana to find the underlying theme of a reading.")


# ---------------------------------------------------------------- the Getting Started Tutorial
def fig(slug, altx=None):
    x = next(s for s in S if s["slug"] == slug)
    return f'<span class="ts-cloth"><img src="{IMG}{slug}.svg" alt="{e(altx or alt(x))}" width="{x["w"]}" height="{x["h"]}"></span>'


ONE = f'<span class="ts-cloth ts-one"><img src="{IMG}daily-draw.svg" alt="A single tarot card, numbered 1" width="75" height="118"></span>'
COUNT5 = ('<div class="ts-count5" role="img" aria-label="Four cards face down in a row, then the fifth card face up">' +
          '<span></span>' * 4 + f'<img src="{IMG}daily-draw.svg" alt="" width="75" height="118"></div>')


def steps():
    kinds = "".join(f'<li><img src="{IMG}place-{i}.svg" alt="" width="126" height="88"><div><h2>{a}</h2><p>{t}</p></div></li>' for i, (a, t) in enumerate([
        ("Side by side", "Read each card separately, then compare them."),
        ("Fanned", "The front card changes how you understand the one behind it."),
        ("Crossing", "The sideways card acts on the one beneath. Lift it to see what was there first."),
        ("A gate", "Something has to happen before the top card can lead to the bottom one."),
        ("Covering two", "The third card grows out of both. Say what it takes from each."),
        ("A fork", "Two cards share one source. Ask how each develops it differently.")], 1))
    return [
        ("", "What a tarot spread does", fig("past-present-future"), """
<p>A tarot spread is a plan for laying out cards. Each place in the plan asks a question, and the card you put there helps you answer it.</p>
<p>In the spread shown here, place 1 asks what brought you here. Place 2 asks what is happening now. Place 3 asks where you’re heading if you continue. The same card would say something different in each place.</p>
<p>This tutorial takes you from a single card to choosing a spread of your own. Have your deck beside you and lay the cards as you go.</p>"""),
        ("your-deck", "Know which deck you have", None, """
<p>Every spread on this site is made for one of three kinds of deck.</p>
<ul class="ts-kinds">
<li>""" + fig("the-celtic-cross", "The Celtic Cross") + """<div><h2>Any tarot deck</h2><p>These spreads use all 78 cards in one pile. If you’re new, or not sure what you have, start here.</p></div></li>
<li>""" + fig("the-philosophers-stone", "The Philosopher’s Stone") + """<div><h2>Rota Mundi deck</h2><p>You sort the deck into piles and count down to each card.</p></div></li>
<li>""" + fig("the-two-ambassadors", "The Two Ambassadors") + """<div><h2>Hermetic tarot decks</h2><p>For the Magical Tarot of the Golden Dawn, Thoth and The Hermetic Tarot. You also read the planet and sign that belong to each card.</p></div></li></ul>
<p>Whichever you have, the next four steps apply to you.</p>"""),
        ("the-diagram", "Read the diagram", fig("me-event-advice"), """
<p>Every spread has a picture like this one. It tells you four things.</p>
<dl class="ts-defs"><div><dt>Numbers</dt><dd>The order to lay the cards. Start at 1.</dd></div>
<div><dt>Overlaps</dt><dd>Where cards touch, the later card goes on top.</dd></div>
<div><dt>Diamond</dt><dd>The top of the card. When a card lies sideways, turn it clockwise.</dd></div>
<div><dt>Gold card</dt><dd>A point to come back to before you finish.</dd></div></dl>
<p>Here you would lay card 1 on the left, card 2 on the right, then card 3 sideways across card 2.</p>"""),
        ("first-card", "Draw your first card", ONE, """
<p>Begin with one card and one question.</p>
<ol class="ts-do"><li>Keep all 78 cards in one pile, face down.</li><li>Ask: <em>What quality must I consciously embody today?</em></li><li>Shuffle, then turn over the top card.</li>
<li>Find one detail in the picture that helps you answer the question.</li></ol>
<p>At the end of the day, write down a moment that confirmed or challenged your first impression. When you want a different question, there are """ + A("daily-draw/", "twelve one-card draws") + """ to choose from.</p>"""),
        ("three-cards", "Lay three cards together", fig("past-present-future"), """
<p>Now try a spread. Think of a specific event, shuffle the full deck and draw three cards from the top. Lay them from left to right.</p>
<ol class="ts-positions"><li><span class="ts-disc">1</span><div><p class="ts-solo">What brought me here?</p></div></li><li><span class="ts-disc">2</span><div><p class="ts-solo">What is happening now?</p></div></li><li><span class="ts-disc">3</span><div><p class="ts-solo">Where is this heading if I continue?</p></div></li></ol>
<p>Read each card in its place first. Then read them together. What changed between the first two cards? If that change continues, does the third card make sense? Name one choice you have today that could change the direction.</p>"""),
        ("touching-cards", "Notice how cards touch", None, f"""
<p>The way two cards meet is part of the reading. There are six arrangements to know.</p><ul class="ts-place ts-place--two">{kinds}</ul>
<p>You can look these up at any time under {A("card-placement/", "Card placement")}.</p>
<p class="ts-branch"><strong>Reading with any tarot deck?</strong> That’s everything you need. <a href="{TUT}choose/">Go and choose your spread</a>. The next three steps are for the Rota Mundi and Hermetic spreads.</p>"""),
        ("counting", "Sort the deck and count", COUNT5, """
<p>The Rota Mundi and Hermetic spreads don’t draw from the top of the whole deck. Each spread tells you which cards to separate into piles, and how far to count into each pile.</p>
<ol class="ts-do"><li>Make the piles the spread lists. Set every other card aside.</li><li>Shuffle and cut each pile once.</li><li>Count from the top. A count of 5 means put four cards aside face down and lay the fifth in the spread.</li>
<li>When you return to a pile, carry on from the next card.</li></ol>
<p>Some small piles are marked to cycle. There, slide each skipped card under its own pile and keep counting.</p>"""),
        ("your-numbers", "Find your personal numbers", None, """
<p>Some counts come from your own name and birth date. A spread might ask you to count your Soul number into the Cups, for example. Work yours out once and keep them with your deck.</p>
""" + CALC + """
<dl class="ts-defs"><div><dt>Soul</dt><dd>The vowels in your name. Inward desire or devotion.</dd></div><div><dt>Outer</dt><dd>The consonants. The face others meet.</dd></div><div><dt>Destiny</dt><dd>All the letters. A capacity you can put to work.</dd></div><div><dt>Life Lesson</dt><dd>Your birth date. Recurring lessons.</dd></div></dl>
<p>To work them out by hand, see """ + A("counting-key/", "the counting key") + """.</p>"""),
        ("planets-and-signs", "Read the planets and signs", fig("the-two-ambassadors"), f"""
<p>This step is for the Hermetic spreads. In these decks, every card from Two to Ten belongs to a planet in a sign. The Two of Wands, for instance, is Mars in Aries.</p>
<ol class="ts-do"><li>Look up your card’s planet and sign in {A("decans/", "the 36 decans")}.</li><li>Check how that planet fares in that sign with {A("planetary-key/", "the planetary key")}. Mars is at home in Aries, so it has its own tools there.</li>
<li>Compare the elements of two cards. Fire supports Air and Water supports Earth. Fire opposes Water and Air opposes Earth.</li></ol>
<p>You don’t need to memorize any of this. Keep both pages open while you read.</p>"""),
        ("choose", "Choose your spread", None, f"""
<p>You’re ready. Pick your deck to see its spreads, then choose the picture that suits what you want to look at.</p>{picker(B)}
<p>Each spread’s page shows the diagram, how to prepare the deck and what every place asks. If you’re reading with any tarot deck, {A("past-present-future/", "Past, Present, Future")} is a good one to repeat until it feels natural.</p>"""),
    ]


def tutorial():
    st = steps()
    url = lambda i: TUT + (st[i][0] + "/" if st[i][0] else "")
    for i, (slug, h1, f, text) in enumerate(st):
        last = i == len(st) - 1
        dots = "".join(f'<li{" class=" + chr(34) + "done" + chr(34) if k < i else ""}><a href="{url(k)}"{" aria-current=" + chr(34) + "step" + chr(34) if k == i else ""} title="{e(x[1])}"><span class="ts-sr">Step {k + 1}: {e(x[1])}</span></a></li>' for k, x in enumerate(st))
        back = f'<a class="ts-back" rel="prev" href="{url(i - 1)}">Back</a>' if i else "<span></span>"
        nxt = "" if last else f'<a class="ts-btn" rel="next" href="{url(i + 1)}">{"Begin" if not i else "Next"}: {st[i + 1][1][0].lower() + st[i + 1][1][1:]}</a>'
        body = f'''<article class="ts-spread ts-tut"><div class="container">
<div class="ts-prog"><p>Getting Started Tutorial, step {i + 1} of {len(st)}</p><ol>{dots}</ol>{"" if last else f'<a href="{B}">Skip to the spreads</a>'}</div>
<div class="ts-tut-grid{"" if f else " ts-tut-wide"}">{f'<div class="ts-tut-fig">{f}</div>' if f else ""}<div class="ts-text"><h1>{h1}</h1>{text}</div></div>
<nav class="ts-tut-nav" aria-label="Tutorial">{back}{nxt}</nav></div></article>'''
        trail = [("Learn Tarot Spreads", B), ("Getting Started Tutorial", TUT)] + ([(h1, url(i))] if i else [])
        t = "How to Read Tarot Spreads: Getting Started Tutorial" if not i else f"{h1}: Tarot Tutorial, Step {i + 1}"
        build(url(i), t, "A step-by-step tarot spread tutorial for beginners, from drawing one card to choosing a spread for your deck." if not i else
              f"Step {i + 1} of the Greco Arcana tarot tutorial: {h1[0].lower() + h1[1:]}.", body, trail)


# ---------------------------------------------------------------- newsletter
def newsletter():
    body = f'''<article class="ts-spread ts-news"><div class="container">{{{{crumbs}}}}
<div class="ts-news-grid"><div><h1>The Art of Reading Tarot, free to download</h1>
<p class="ts-question">My illustrated handbook, with every spread on this site in a 30-page PDF you can print and keep beside your deck.</p>
<form name="newsletter" method="POST" action="/newsletter/thank-you/" data-netlify="true" data-netlify-honeypot="bot-field" class="ga-su-form">
<input type="hidden" name="form-name" value="newsletter"><input type="hidden" name="subject" value="New newsletter signup on grecoarcana.com"><input type="hidden" name="source_page" value="/newsletter/">
<p hidden><label>Leave this empty <input name="bot-field" tabindex="-1" autocomplete="off"></label></p>
<label for="nl-email">Email address</label><div class="ga-su-row"><input id="nl-email" type="email" name="email" required autocomplete="email"><button type="submit">Get the handbook</button></div></form>
<h2>What happens to your email</h2><p>I use it to send you my monthly newsletter, and for nothing else. I don’t sell your information to anyone. Every newsletter will tell you how to unsubscribe, and you can do it at any time.</p></div>
<img class="ts-cover" src="{IMG}art-of-reading-tarot-cover.webp" alt="Cover of The Art of Reading Tarot: An Illustrated Handbook of Tarot Spreads, Correspondences and Divinatory Methods, by Joseph Greco" width="720" height="932"></div></div></article>'''
    build("/newsletter/", "The Art of Reading Tarot: Free PDF Handbook | Greco Arcana", "Download The Art of Reading Tarot, a free illustrated handbook of tarot spreads by Joseph Greco, when you join the monthly newsletter. Unsubscribe at any time.",
          body, [("Free tarot handbook", "/newsletter/")], tabs=False)
    body = '''<article class="ts-spread ts-news"><div class="container">{{crumbs}}<header><h1>Your handbook is ready</h1>
<p class="ts-question">Thank you for joining. The PDF is 30 pages and prints on letter paper.</p></header>
<p><a class="ts-btn" href="/downloads/the-art-of-reading-tarot.pdf" download>Download the handbook</a></p>
<p class="ts-after">Or <a href="/tarot-spreads/">choose a spread on the site</a>.</p></div></article>'''
    build("/newsletter/thank-you/", "Your Tarot Handbook | Greco Arcana", "Download The Art of Reading Tarot.", body,
          [("Free tarot handbook", "/newsletter/"), ("Download", "/newsletter/thank-you/")], robots="noindex", tabs=False)


if __name__ == "__main__":
    hub()
    for i, s in enumerate(S):
        spread(i, s)
    references()
    tutorial()
    newsletter()
    print(f"Tarot spreads: {len(S)} spreads the tutorial and the guides written.")
