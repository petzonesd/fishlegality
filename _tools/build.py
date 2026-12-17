"""Build fishlegality.com into the repo root. Run: python3 -I _tools/build.py (from repo root)."""
import datetime, html, json, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from data import SPECIES, CHECKED, CHECKED_HUMAN, CCR, CFR, CDFW, FGC6400
from states import STATES, CA_KEYS, FEDERAL_KEYS, KEY_INFO, TILES  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = "https://fishlegality.com"
NAME = "Fish Legality"
e = html.escape

STATUS = {
    "restricted": ("Restricted in California", "stamp-ca", "CA restricted"),
    "federal": ("Federally prohibited", "stamp-fed", "Federal"),
    "both": ("Restricted in CA + federal", "stamp-both", "CA + federal"),
    "not-listed": ("Not named in CA restricted list", "stamp-ok", "Not named"),
}

FAMILY = [
    ("Pet Zone Tropical Fish", "https://petzonesd.com"),
    ("Freshwater Guides", "https://freshwaterguides.com"),
    ("Masterscaper", "https://masterscaper.com"),
    ("Discus Guides", "https://discusguides.com"),
    ("Flowerhorn Hobby", "https://flowerhornhobby.com"),
    ("Apistogrammarama", "https://apistogrammarama.com"),
    ("Aquascape Supply", "https://aquascapesupply.co"),
    ("Fish & Coffee", "https://fishandcoffee.com"),
]

FONTS = ('<link rel="preconnect" href="https://fonts.googleapis.com">'
         '<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>'
         '<link href="https://fonts.googleapis.com/css2?family=Fraunces:opsz,wght@9..144,500;9..144,800&family=IBM+Plex+Mono:wght@400;600&family=Source+Sans+3:wght@400;600&display=swap" rel="stylesheet">')


def page(path, title, desc, body, schema, crumbs=None):
    url = SITE + path
    ld = "".join(f'<script type="application/ld+json">{json.dumps(s, ensure_ascii=False)}</script>' for s in schema)
    nav = ('<header class="mast"><a class="brand" href="/">FISH<span>LEGALITY</span></a>'
           '<nav><a href="/states/">States</a><a href="/species/">Species</a><a href="/federal/">Federal</a><a href="/about/">About</a></nav></header>')
    crumb_html = ""
    if crumbs:
        crumb_html = '<p class="crumbs">' + " / ".join(
            f'<a href="{u}">{e(n)}</a>' if u else e(n) for n, u in crumbs) + "</p>"
    fam = " · ".join(f'<a href="{u}">{e(n)}</a>' for n, u in FAMILY)
    foot = (f'<footer><p class="disc"><strong>Not legal advice.</strong> Fish Legality summarizes published regulations for general information. '
            f'Rules change and permits, local ordinances and exceptions vary. Confirm with your state fish and wildlife agency '
            f'(in California, <a href="{CDFW}">CDFW</a>) before buying, selling or moving any animal.</p>'
            f'<p>Last checked against the regulation text: <time datetime="{CHECKED}">{CHECKED_HUMAN}</time>. '
            f'Run by <a href="/about/">Pet Zone Tropical Fish</a>, San Diego, since 2007. Found an error? <a href="/about/#corrections">Tell us</a>.</p>'
            f'<p class="fam">Pet Zone family: {fam}</p></footer>')
    doc = f'''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(title)}</title><meta name="description" content="{e(desc)}"><link rel="canonical" href="{url}">
<meta property="og:type" content="website"><meta property="og:site_name" content="{NAME}"><meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(desc)}"><meta property="og:url" content="{url}">
<meta property="og:image" content="{SITE}/og.png"><meta name="twitter:card" content="summary_large_image"><meta name="twitter:image" content="{SITE}/og.png"><meta name="twitter:title" content="{e(title)}"><meta name="twitter:description" content="{e(desc)}">
<link rel="icon" href="/favicon.ico" sizes="32x32"><link rel="icon" href="/favicon.svg" type="image/svg+xml"><link rel="apple-touch-icon" href="/apple-touch-icon.png"><link rel="manifest" href="/site.webmanifest"><meta name="theme-color" content="#f4efe4">{FONTS}<link rel="stylesheet" href="/style.css">{ld}</head>
<body>{nav}<main>{crumb_html}{body}</main>{foot}</body></html>'''
    out = os.path.join(ROOT, path.strip("/"), "index.html") if path != "/" else os.path.join(ROOT, "index.html")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    open(out, "w").write(doc)
    return url


def faq_schema(faqs):
    return {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
        {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faqs]}


def crumbs_schema(items):
    return {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": i + 1, "name": n, "item": SITE + u} for i, (n, u) in enumerate(items)]}


ORG = {"@type": "Organization", "name": "Pet Zone Tropical Fish (PetZoneSD)", "url": "https://petzonesd.com"}
AUTHOR = {"@type": "Organization", "name": "Pet Zone Tropical Fish (PetZoneSD)", "url": "https://petzonesd.com"}

urls = []

# ---------- species pages ----------
for s in SPECIES:
    label, cls, _ = STATUS[s["status"]]
    path = f"/california/{s['slug']}/"
    verdict_q = s["faqs"][0][0]
    rows = [("Scientific name / taxon", s["taxon"]), ("California (14 CCR §671)", s["ca"])]
    rows.append(("Federal", s["fed"] or "Not on the federal injurious wildlife list (50 CFR §16.13) as of the check date."))
    table = "".join(f"<tr><th>{e(k)}</th><td>{e(v)}</td></tr>" for k, v in rows)
    alts = ""
    if s["alts"]:
        alts = "<h2>Legal alternatives people ask about</h2><ul class=\"alts\">" + "".join(
            f"<li><strong>{e(n)}</strong> — {e(t)}</li>" for n, t in s["alts"]) + "</ul>"
    faqs = "<h2>Questions</h2>" + "".join(f"<details open><summary>{e(q)}</summary><p>{e(a)}</p></details>" for q, a in s["faqs"])
    sources = [("14 CCR §671, restricted species (Cornell LII)", CCR), ("CDFW Restricted Species Permits", CDFW)]
    if s["fed"] and s["status"] == "not-listed":
        sources.append(("50 CFR §16.13, injurious fish, mollusks and crustaceans", CFR))
    elif s["fed"]:
        sources.append(("50 CFR §16.13, injurious fish, mollusks and crustaceans", CFR) if "16.13" in (s["fed"] or "") else
                       ("USAQUA notice on the Asian arowana ESA listing (Amazonas, Feb 2026)", "https://www.amazonasmagazine.com/2026/02/20/alert-usaqua-files-intent-to-sue-after-us-fish-wildlife-service-fails-to-consider-allowing-imports-of-captive-bred-asian-arowana-from-cites-registered-facilities/"))
    sources += s.get("src", [])
    if s["status"] == "not-listed":
        sources.append(("California Fish and Game Code §6400 (release into state waters)", FGC6400))
    src = "<h2>Sources</h2><ul class=\"src\">" + "".join(f'<li><a href="{u}">{e(n)}</a></li>' for n, u in sources) + "</ul>"
    aka = ", ".join(s["aka"])
    note = ""
    if s["status"] == "not-listed":
        note = ('<aside class="note"><strong>"Not named" isn\'t a permit to release.</strong> It is illegal to put any live fish, '
                'aquatic animal or aquatic plant into California waters without CDFW\'s written permission '
                f'(<a href="{FGC6400}">Fish and Game Code §6400</a>). If you can\'t keep it anymore, ask a store or club to rehome it.</aside>')
    body = (f'<article class="sp"><p class="kicker">{e(s["group"])} · California</p>'
            f'<h1>{e(verdict_q)}</h1><div class="verdict"><span class="stamp {cls}">{e(label)}</span>'
            f'<p class="lede">{e(s["summary"])}</p></div>'
            f'<table class="facts">{table}</table>'
            f'<p class="aka"><span>Also searched as:</span> {e(aka)}</p>{note}{alts}{faqs}{src}'
            f'<p class="byline">Compiled by <a href="https://petzonesd.com">Pet Zone Tropical Fish (PetZoneSD)</a>. Checked against the regulation text on <time datetime="{CHECKED}">{CHECKED_HUMAN}</time>.</p></article>')
    title = f"{verdict_q} | {NAME}"
    desc = (s["summary"][:150].rsplit(" ", 1)[0] + "…") if len(s["summary"]) > 155 else s["summary"]
    art = {"@context": "https://schema.org", "@type": "Article", "headline": verdict_q, "about": s["name"],
           "dateModified": CHECKED, "author": AUTHOR, "publisher": ORG, "mainEntityOfPage": SITE + path}
    urls.append(page(path, title, desc, body,
                     [art, faq_schema(s["faqs"]), crumbs_schema([("Home", "/"), ("California", "/california/"), (s["name"], path)])],
                     crumbs=[("Home", "/"), ("California", "/california/"), (s["name"], None)]))

# ---------- shared table ----------
def table_rows(items):
    out = []
    for s in items:
        _, cls, short = STATUS[s["status"]]
        terms = " ".join([s["name"], s["taxon"]] + s["aka"]).lower()
        out.append(f'<tr data-q="{e(terms)}"><td><a href="/california/{s["slug"]}/">{e(s["name"])}</a></td>'
                   f'<td class="tx">{e(s["taxon"])}</td><td><span class="stamp sm {cls}">{e(short)}</span></td></tr>')
    return "".join(out)

SEARCH_JS = """<script>
(function(){var i=document.getElementById('q');if(!i)return;var rows=[].slice.call(document.querySelectorAll('tr[data-q]'));var n=document.getElementById('nores');
function f(){var v=i.value.trim().toLowerCase();var shown=0;rows.forEach(function(r){var m=!v||r.getAttribute('data-q').indexOf(v)>-1;r.hidden=!m;if(m)shown++;});n.hidden=shown>0;}
i.addEventListener('input',f);var p=new URLSearchParams(location.search).get('q');if(p){i.value=p;f();}})();
</script>"""

table = (f'<label class="search" for="q">Search a fish, frog, crayfish or snail</label>'
         f'<input id="q" type="search" placeholder="e.g. axolotl, piranha, blue crayfish" autocomplete="off">'
         f'<table class="list"><thead><tr><th>Animal</th><th class="tx">Taxon</th><th>Status</th></tr></thead><tbody>{table_rows(SPECIES)}</tbody></table>'
         f'<p id="nores" class="nores" hidden>Not on our list. That usually means it is not named in 14 CCR §671, but check the <a href="{CCR}">full regulation</a> or ask CDFW to be sure.</p>')

# ---------- california hub ----------
groups = {}
for s in SPECIES:
    if s["status"] != "not-listed":
        groups.setdefault(s["group"], []).append(s)
notlisted = [s for s in SPECIES if s["status"] == "not-listed"]
ca_body = ('<h1>California restricted aquarium species</h1>'
           '<p class="lede">Everything in 14 CCR §671(c) that an aquarium, pond or paludarium keeper is likely to run into, grouped by type. '
           'Section 671 also covers mammals, birds and reptiles, which this site doesn\'t cover.</p>'
           f'<p>Regulation text: <a href="{CCR}">14 CCR §671</a>. Permits: <a href="{CDFW}">CDFW Restricted Species Permits</a>.</p>' + table + SEARCH_JS)
ca_body += ('<p class="note">Recent change: in October 2025 the Fish and Game Commission adopted an amendment adding the '
            '<a href="/california/zebra-mussel/">Limnoperna, Sinanodonta (pond mussel) and Xenostrobus mussel genera</a> and the European green crab. '
            'Some online copies of the regulation may not show it yet.</p>')
for g, items in groups.items():
    ca_body += f'<h2>{e(g)}</h2><table class="list"><tbody>{table_rows(items)}</tbody></table>'
ca_body += ('<h2>Asked about often, but not named</h2><p>These come up all the time at the counter. None is named in §671 as of the check date, '
            'but releasing any of them into California waters is still illegal.</p>'
            f'<table class="list"><tbody>{table_rows(notlisted)}</tbody></table>')
urls.append(page("/california/", "California restricted aquarium species (14 CCR §671)",
                 "Every aquarium-relevant fish, amphibian, crayfish and snail on California's restricted species list, with citations.",
                 ca_body, [crumbs_schema([("Home", "/"), ("California", "/california/")])],
                 crumbs=[("Home", "/"), ("California", None)]))

# ---------- federal ----------
fed_items = [s for s in SPECIES if s["status"] in ("federal", "both")]
fed_body = ('<h1>Federal rules that apply in every state</h1>'
            '<p class="lede">Two federal laws matter most for aquarium keepers. They apply even where a state has no rule of its own.</p>'
            '<h2>Lacey Act injurious wildlife (50 CFR §16.13)</h2>'
            '<p>Listed animals can\'t be imported or shipped between states without a federal permit. For aquarium and pond keepers, the relevant entries are '
            'the walking catfish family (Clariidae), snakeheads (Channa and Parachanna), silver, bighead, largescale silver and black carp, '
            'crucian and Prussian carp, the Eurasian minnow, stone moroko, roach, Nile perch, Amur sleeper, European perch, zander, wels catfish, '
            'mitten crabs, zebra mussels and the common yabby (Cherax destructor).</p>'
            f'<p>Source: <a href="{CFR}">50 CFR §16.13</a>.</p>'
            '<h2>Endangered Species Act</h2><p>The Asian arowana (Scleropages formosus) has been listed as endangered since 1976. '
            'Import and interstate sale are prohibited, including captive-bred fish from CITES-registered farms.</p>'
            f'<table class="list"><tbody>{table_rows(fed_items)}</tbody></table>')
urls.append(page("/federal/", "Federal aquarium fish bans: Lacey Act and ESA | Fish Legality",
                 "Which aquarium fish and invertebrates are barred nationwide under the Lacey Act injurious wildlife list and the Endangered Species Act.",
                 fed_body, [crumbs_schema([("Home", "/"), ("Federal", "/federal/")])], crumbs=[("Home", "/"), ("Federal", None)]))

# ---------- about ----------
about_body = ('<h1>About Fish Legality</h1>'
              '<p class="lede">Fish Legality is run by <a href="https://petzonesd.com">Pet Zone Tropical Fish</a>, a freshwater aquarium store in San Diego, open since 2007. '
              'We built it because "can I keep this in California?" is one of the questions we get most, and the answer is buried in regulation text.</p>'
              '<h2>Who writes it</h2><p>The Pet Zone Tropical Fish (PetZoneSD) team. Every entry quotes or summarizes the regulation it comes from and links to it. '
              'We sell fish, so we have an interest here: we\'d rather you buy something you can legally keep.</p>'
              '<h2>How entries are checked</h2><p>Each page shows the date it was last compared with the current regulation text. '
              'When a rule changes, we update the page and the date.</p>'
              '<h2 id="corrections">Corrections</h2><p>If something here is wrong or out of date, contact us through <a href="https://petzonesd.com">petzonesd.com</a> '
              'with the page and your source, and we\'ll fix it.</p>'
              '<h2>Not legal advice</h2><p>This site is general information, not legal advice. For a definite answer about a specific animal, contact CDFW.</p>')
urls.append(page("/about/", "About Fish Legality | Run by Pet Zone Tropical Fish, San Diego",
                 "Who runs Fish Legality, how entries are checked against California and federal regulations, and how to report a correction.",
                 about_body, [{"@context": "https://schema.org", "@type": "AboutPage", "name": "About Fish Legality", "publisher": ORG, "author": AUTHOR}],
                 crumbs=[("Home", "/"), ("About", None)]))

# ---------- multi-jurisdiction ----------
ST = {"prohibited": ("Prohibited", "st-no"), "permit": ("Permit only", "st-permit"),
      "not-listed": ("Not named", "st-ok"), "gray": ("Check first", "st-gray")}
COVERED = {"CA": ("California", "/california/")}
for code, d in STATES.items():
    COVERED[code] = (d["name"], f"/{d['slug']}/")
ALLKEYS = {"CA": CA_KEYS}
ALLKEYS.update({c: d["keys"] for c, d in STATES.items()})


def badge(status):
    lab, cls = ST[status]
    return f'<span class="pill {cls}">{lab}</span>'


def tile_map(highlight=None):
    cells = []
    for code, name, c, r in TILES:
        if code in COVERED:
            cls = "tile on" + (" here" if code == highlight else "")
            cells.append(f'<a class="{cls}" style="grid-column:{c+1};grid-row:{r+1}" href="{COVERED[code][1]}" '
                         f'aria-label="{e(name)}: fish rules"><b>{code}</b></a>')
        else:
            cells.append(f'<span class="tile" style="grid-column:{c+1};grid-row:{r+1}" title="{e(name)}: coming soon">{code}</span>')
    return ('<figure class="map"><div class="tiles">' + "".join(cells) + '</div>'
            f'<figcaption><span class="key on"></span> Researched and live ({len(COVERED)}) '
            '<span class="key"></span> Coming soon. Each state is added only after its regulation has been read and cited.</figcaption></figure>')


FISH_SVG = ('<svg class="fishmark" viewBox="0 0 120 60" aria-hidden="true"><path d="M8 30c14-18 44-24 66-8l20-14v44L74 38C52 54 22 48 8 30z" '
            'fill="none" stroke="currentColor" stroke-width="3" stroke-linejoin="round"/><circle cx="28" cy="27" r="3" fill="currentColor"/>'
            '<path d="M44 18c4 8 4 16 0 24" fill="none" stroke="currentColor" stroke-width="2"/></svg>')

# ----- species (cross-jurisdiction) pages -----
species_urls = []
for key, (label, single, ca_url) in KEY_INFO.items():
    rows = []
    counts = {"prohibited": 0, "permit": 0, "not-listed": 0, "gray": 0}
    for code in sorted(ALLKEYS, key=lambda c: COVERED[c][0]):
        st, note = ALLKEYS[code].get(key, (None, ""))
        if not st:
            continue
        counts[st] += 1
        nm, url = COVERED[code]
        rows.append(f'<tr><td><a href="{url}">{e(nm)}</a></td><td>{badge(st)}</td><td>{e(note)}</td></tr>')
    fed = FEDERAL_KEYS.get(key)
    fedhtml = f'<p class="note"><strong>Federal law:</strong> {e(fed)} See <a href="/federal/">federal rules</a>.</p>' if fed else ""
    q = f"Where are {label.lower()} legal in the US?" if not label.lower().startswith("dwarf") else "Where are dwarf crayfish legal in the US?"
    restricted = [COVERED[c][0] for c in ALLKEYS if ALLKEYS[c].get(key, ("",))[0] in ("prohibited", "permit")]
    ans = (f"Of the {len(rows)} jurisdictions researched so far, {label.lower()} are prohibited or permit-only in "
           + (", ".join(restricted) if restricted else "none") + ". Check the table for each state's rule and source.")
    faqs = [(q, ans)]
    for code in ALLKEYS:
        st, note = ALLKEYS[code].get(key, (None, ""))
        if st:
            nm = COVERED[code][0]
            verdict = {"prohibited": "No.", "permit": "Only with a state permit.", "not-listed": "They are not named in the state's restricted list.", "gray": "It's unclear; check with the state agency."}[st]
            faqs.append((f"Are {label.lower()} legal in {nm}?", f"{verdict} {note}".strip()))
    body = (f'<p class="kicker">Species · {len(rows)} jurisdictions</p><h1>{e(q)}</h1>'
            f'<p class="lede">Status of {e(label.lower())} in each state we have researched, with the rule behind it. '
            'States not shown haven\'t been researched yet; we don\'t guess.</p>'
            f'<div class="tally">{badge("prohibited")} {counts["prohibited"]} {badge("permit")} {counts["permit"]} {badge("not-listed")} {counts["not-listed"]} {badge("gray")} {counts["gray"]}</div>'
            f'<table class="list"><thead><tr><th>Jurisdiction</th><th>Status</th><th>Detail</th></tr></thead><tbody>{"".join(rows)}</tbody></table>{fedhtml}'
            + (f'<p>California detail: <a href="{ca_url}">full California page</a>.</p>' if ca_url else "")
            + "<h2>Questions</h2>" + "".join(f"<details><summary>{e(a)}</summary><p>{e(b)}</p></details>" for a, b in faqs[1:]))
    path = f"/species/{key}/"
    species_urls.append(page(path, f"Are {label.lower()} legal? State-by-state | Fish Legality" if len(label) < 22 else f"{label}: legal status by state",
                             f"State-by-state status of {label.lower()}: which US states prohibit them, require a permit, or don't list them, with citations.",
                             body, [faq_schema(faqs), crumbs_schema([("Home", "/"), ("Species", "/species/"), (label, path)])],
                             crumbs=[("Home", "/"), ("Species", "/species/"), (label, None)]))

sp_cards = "".join(f'<a class="card" href="/species/{k}/">{FISH_SVG}<span>{e(v[0])}</span></a>' for k, v in KEY_INFO.items())
species_urls.append(page("/species/", "Aquarium species legality by state | Fish Legality",
                         "The most-asked aquarium animals, with their legal status in every state researched so far.",
                         f'<h1>Species, state by state</h1><p class="lede">Pick an animal to see where it is prohibited, permit-only or not listed.</p><div class="cards">{sp_cards}</div>',
                         [crumbs_schema([("Home", "/"), ("Species", "/species/")])], crumbs=[("Home", "/"), ("Species", None)]))

# ----- state pages -----
state_urls = []
for code, d in STATES.items():
    rows = "".join(f'<tr data-q="{e((g+" "+t).lower())}"><td><strong>{e(g)}</strong><br><span class="tx">{e(t)}</span></td><td>{badge(st)}</td><td>{e(n)}</td></tr>'
                   for g, t, st, n in d["groups"])
    keyrows = "".join(f'<tr><td><a href="/species/{k}/">{e(KEY_INFO[k][0])}</a></td><td>{badge(st)}</td><td>{e(n)}</td></tr>'
                      for k, (st, n) in d["keys"].items())
    src = "".join(f'<li><a href="{u}">{e(l)}</a></li>' for l, u in d["sources"])
    nm = d["name"]
    ck = d.get("checked", CHECKED)
    ck_h = datetime.date.fromisoformat(ck).strftime("%B %-d, %Y")
    faqs = [(f"What fish are illegal to own in {nm}?", d["summary"])]
    for k, (st, n) in d["keys"].items():
        if k in ("axolotl", "piranha", "pacu", "stingray", "redclaw", "mystery-snail", "snakehead"):
            v = {"prohibited": "No.", "permit": "Only with a permit.", "not-listed": "They aren't named in the state's list.", "gray": "It's unclear."}[st]
            faqs.append((f"Are {KEY_INFO[k][0].lower()} legal in {nm}?", f"{v} {n}".strip()))
    body = (f'<p class="kicker">State · {e(d["agency"])}</p><h1>Aquarium fish laws in {e(nm)}</h1>'
            f'<p class="lede">{e(d["summary"])}</p>{tile_map(code)}'
            f'<h2>Most-asked animals in {e(nm)}</h2><table class="list"><thead><tr><th>Animal</th><th>Status</th><th>Detail</th></tr></thead><tbody>{keyrows}</tbody></table>'
            f'<h2>Everything on the {e(nm)} list that matters to aquarium keepers</h2><p>Rule: {e(d["rule"])}.</p>'
            f'<label class="search" for="q">Filter this list</label><input id="q" type="search" placeholder="e.g. snail, catfish" autocomplete="off">'
            f'<table class="list"><thead><tr><th>Group</th><th>Status</th><th>Note</th></tr></thead><tbody>{rows}</tbody></table>'
            '<p id="nores" class="nores" hidden>Nothing in this summary matches. Check the full rule linked below.</p>'
            '<aside class="note"><strong>Release is illegal everywhere.</strong> Every state bars releasing aquarium animals into the wild. Rehome through a store or club instead.</aside>'
            "<h2>Questions</h2>" + "".join(f"<details><summary>{e(a)}</summary><p>{e(b)}</p></details>" for a, b in faqs)
            + f'<h2>Sources</h2><ul class="src">{src}</ul>'
            f'<p class="byline">Compiled by <a href="https://petzonesd.com">Pet Zone Tropical Fish (PetZoneSD)</a>. Checked against the official list on <time datetime="{ck}">{ck_h}</time>.</p>'
            + SEARCH_JS)
    path = f"/{d['slug']}/"
    art = {"@context": "https://schema.org", "@type": "Article", "headline": f"Aquarium fish laws in {nm}", "dateModified": ck,
           "author": AUTHOR, "publisher": ORG, "mainEntityOfPage": SITE + path, "spatialCoverage": {"@type": "State", "name": nm}}
    state_urls.append(page(path, f"Illegal aquarium fish in {nm}: prohibited species list | Fish Legality",
                           f"Which aquarium fish, crayfish and snails are prohibited or permit-only in {nm}, from the {d['agency']} rules, with sources.",
                           body, [art, faq_schema(faqs), crumbs_schema([("Home", "/"), ("States", "/states/"), (nm, path)])],
                           crumbs=[("Home", "/"), ("States", "/states/"), (nm, None)]))

lst = "".join(f'<li><a href="{u}">{e(n)}</a></li>' for c, (n, u) in sorted(COVERED.items(), key=lambda x: x[1][0]))
state_urls.insert(0, page("/states/", "Aquarium fish laws by state | Fish Legality",
                          "A map of US states and territories with their aquarium fish, crayfish and snail restrictions, researched one state at a time.",
                          f'<h1>Aquarium fish laws by state</h1><p class="lede">Tap a highlighted state. We add states only after reading and citing their rules.</p>{tile_map()}<h2>Live now</h2><ul class="cols">{lst}</ul>',
                          [crumbs_schema([("Home", "/"), ("States", "/states/")])], crumbs=[("Home", "/"), ("States", None)]))

# ----- home -----
home_faqs = [
    ("Are axolotls legal in my state?", "It depends on the state. California restricts the whole genus Ambystoma, so axolotls are illegal there without a permit; Texas and Florida don't list them. See the axolotl page for every state researched."),
    ("Are piranhas legal in the US?", "Not in California, Texas or Florida, which all prohibit them. Rules elsewhere vary; see the piranha page for each state researched."),
    ("Which aquarium fish are banned nationwide?", "Federal law bars importing or moving snakeheads and walking catfish across state lines (Lacey Act), and bans import and interstate sale of the Asian arowana (Endangered Species Act)."),
    ("Is this legal advice?", "No. It's a cited summary of published rules. Confirm with your state's fish and wildlife agency before buying or moving an animal."),
]
web = {"@context": "https://schema.org", "@type": "WebSite", "name": NAME, "url": SITE + "/", "publisher": ORG,
       "description": "Which aquarium fish, amphibians and invertebrates are legal or restricted in each US state, with regulation citations."}
dataset = {"@context": "https://schema.org", "@type": "Dataset", "name": "Fish Legality: restricted aquarium species by US jurisdiction",
           "description": "Cited status (prohibited, permit-only, not named) of aquarium fish, amphibians and invertebrates under state and federal rules, starting with California, Texas and Florida.",
           "url": SITE + "/", "creator": ORG, "license": "https://creativecommons.org/licenses/by/4.0/", "dateModified": CHECKED,
           "spatialCoverage": "United States", "isAccessibleForFree": True,
           "distribution": [{"@type": "DataDownload", "encodingFormat": "application/json", "contentUrl": SITE + "/data/california.json"},
                            {"@type": "DataDownload", "encodingFormat": "application/json", "contentUrl": SITE + "/data/states.json"}]}
home_body = (
    '<section class="hero"><div><p class="kicker">Checked ' + e(CHECKED_HUMAN) + ' · every answer cited</p>'
    '<h1>Is that fish legal <em>where you live?</em></h1>'
    '<p class="lede">Piranhas, axolotls, stingrays, crayfish, snails. Plain-English answers for aquarium keepers, '
    'pulled straight from state and federal rules, with a link to the source every time.</p>'
    '<p class="cta"><a class="btn" href="/states/">Pick your state</a> <a class="btn ghost" href="/species/">Look up an animal</a></p></div>'
    f'<div class="heroart">{FISH_SVG}<span class="stamp">Check first</span></div></section>'
    + tile_map() +
    f'<h2>Most-asked animals</h2><div class="cards">{sp_cards}</div>'
    '<section class="legend"><h2>How to read the labels</h2><dl>'
    f'<dt>{badge("prohibited")}</dt><dd>The state bars keeping it without a special permit (usually only for research, zoos or licensed businesses).</dd>'
    f'<dt>{badge("permit")}</dt><dd>Legal only with a state permit, which is often not available for home aquariums.</dd>'
    f'<dt>{badge("not-listed")}</dt><dd>Not named on the state\'s restricted list as of the check date. Release is still illegal.</dd>'
    f'<dt>{badge("gray")}</dt><dd>The rule\'s wording leaves room for doubt. Ask the agency before buying.</dd></dl></section>'
    '<section><h2>Common questions</h2>' + "".join(f"<details><summary>{e(q)}</summary><p>{e(a)}</p></details>" for q, a in home_faqs) + '</section>')
urls.insert(0, page("/", "Is that fish legal in your state? Aquarium species laws | Fish Legality",
                    "State-by-state answers on which aquarium fish, axolotls, crayfish and snails are legal, prohibited or permit-only, with the regulation behind each.",
                    home_body, [web, dataset, faq_schema(home_faqs)]))
urls[1:1] = state_urls + species_urls

os.makedirs(os.path.join(ROOT, "data"), exist_ok=True)
json.dump({"name": NAME, "checked": CHECKED, "license": "CC BY 4.0, attribute fishlegality.com", "federal": FEDERAL_KEYS,
           "jurisdictions": {**{"CA": {"name": "California", "url": SITE + "/california/", "species": {k: {"status": v[0], "note": v[1]} for k, v in CA_KEYS.items()}}},
                             **{c: {"name": d["name"], "url": SITE + f"/{d['slug']}/", "rule": d["rule"], "sources": d["sources"],
                                    "species": {k: {"status": v[0], "note": v[1]} for k, v in d["keys"].items()},
                                    "groups": [dict(group=g, taxa=t, status=st, note=n) for g, t, st, n in d["groups"]]} for c, d in STATES.items()}}},
          open(os.path.join(ROOT, "data", "states.json"), "w"),
          ensure_ascii=False, indent=1)


# ---------- 404, sitemap, robots, llms, CNAME ----------
open(os.path.join(ROOT, "404.html"), "w").write(
    open(os.path.join(ROOT, "index.html")).read().split("<main>")[0] +
    '<main><h1>Page not found</h1><p class="lede">Try the <a href="/">search on the home page</a> or the <a href="/california/">full California list</a>.</p></main></body></html>')
LASTMOD = max([CHECKED] + [d.get("checked", CHECKED) for d in STATES.values()])
sm = "".join(f"<url><loc>{u}</loc><lastmod>{LASTMOD}</lastmod></url>" for u in urls)
open(os.path.join(ROOT, "sitemap.xml"), "w").write(
    f'<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{sm}</urlset>\n')
open(os.path.join(ROOT, "robots.txt"), "w").write("".join(f"User-agent: {b}\nAllow: /\n\n" for b in ["*","Googlebot","Bingbot","GPTBot","OAI-SearchBot","ChatGPT-User","ClaudeBot","Claude-SearchBot","PerplexityBot","Google-Extended","Applebot-Extended"]) + f"Sitemap: {SITE}/sitemap.xml\n")
open(os.path.join(ROOT, "CNAME"), "w").write("fishlegality.com\n")
llms = [f"# {NAME}", "", "> Which aquarium fish, amphibians and invertebrates are legal, prohibited or permit-only in each US state researched (" + ", ".join(["California"] + [d["name"] for d in STATES.values()]) + " so far) and federally (Lacey Act, ESA), "
        f"with the regulation behind each answer. Run by Pet Zone Tropical Fish, San Diego. Last checked {CHECKED}.", "",
        "## Lists", f"- [All states map]({SITE}/states/)", f"- [Species, state by state]({SITE}/species/)"] + [f"- [{d['name']} aquarium fish laws]({SITE}/{d['slug']}/)" for d in STATES.values()] + [f"- [Where are {v[0].lower()} legal?]({SITE}/species/{k}/)" for k, v in KEY_INFO.items()] + [f"- [California restricted aquarium species]({SITE}/california/)", f"- [Machine-readable state data (JSON)]({SITE}/data/states.json)", f"- [Machine-readable data (JSON)]({SITE}/data/california.json)", f"- [Federal rules]({SITE}/federal/)", "", "## Species"]
llms += [f"- [{s['faqs'][0][0]}]({SITE}/california/{s['slug']}/): {STATUS[s['status']][0]}" for s in SPECIES]
llms += ["", "## About", f"- [About and corrections]({SITE}/about/)"]
open(os.path.join(ROOT, "llms.txt"), "w").write("\n".join(llms) + "\n")
os.makedirs(os.path.join(ROOT, "data"), exist_ok=True)
json.dump({"name": NAME, "jurisdiction": "California, USA", "checked": CHECKED, "license": "CC BY 4.0, attribute fishlegality.com",
           "sources": {"ca": CCR, "federal": CFR},
           "entries": [{"slug": s["slug"], "url": f"{SITE}/california/{s['slug']}/", "name": s["name"], "taxon": s["taxon"],
                        "group": s["group"], "status": s["status"], "california": s["ca"], "federal": s["fed"],
                        "also_known_as": s["aka"]} for s in SPECIES]},
          open(os.path.join(ROOT, "data", "california.json"), "w"), ensure_ascii=False, indent=1)
print(f"built {len(urls)} pages")
