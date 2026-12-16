"""Build fishlegality.com into the repo root. Run: python3 -I _tools/build.py (from repo root)."""
import html, json, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from data import SPECIES, CHECKED, CHECKED_HUMAN, CCR, CFR, CDFW, FGC6400  # noqa: E402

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
           '<nav><a href="/california/">California list</a><a href="/federal/">Federal</a><a href="/about/">About</a></nav></header>')
    crumb_html = ""
    if crumbs:
        crumb_html = '<p class="crumbs">' + " / ".join(
            f'<a href="{u}">{e(n)}</a>' if u else e(n) for n, u in crumbs) + "</p>"
    fam = " · ".join(f'<a href="{u}">{e(n)}</a>' for n, u in FAMILY)
    foot = (f'<footer><p class="disc"><strong>Not legal advice.</strong> Fish Legality summarizes published regulations for general information. '
            f'Rules change and permits, local ordinances and exceptions vary. Confirm with the '
            f'<a href="{CDFW}">California Department of Fish and Wildlife</a> before buying, selling or moving any animal.</p>'
            f'<p>Last checked against the regulation text: <time datetime="{CHECKED}">{CHECKED_HUMAN}</time>. '
            f'Run by <a href="/about/">Pet Zone Tropical Fish</a>, San Diego, since 2007. Found an error? <a href="/about/#corrections">Tell us</a>.</p>'
            f'<p class="fam">Pet Zone family: {fam}</p></footer>')
    doc = f'''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(title)}</title><meta name="description" content="{e(desc)}"><link rel="canonical" href="{url}">
<meta property="og:type" content="website"><meta property="og:site_name" content="{NAME}"><meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(desc)}"><meta property="og:url" content="{url}">
<meta property="og:image" content="{SITE}/og.png"><meta name="twitter:card" content="summary_large_image"><meta name="twitter:image" content="{SITE}/og.png"><meta name="twitter:title" content="{e(title)}"><meta name="twitter:description" content="{e(desc)}">
<link rel="icon" href="/favicon.svg" type="image/svg+xml">{FONTS}<link rel="stylesheet" href="/style.css">{ld}</head>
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


ORG = {"@type": "Organization", "name": "Pet Zone Tropical Fish", "url": "https://petzonesd.com"}
AUTHOR = {"@type": "Person", "name": "Roger Ma", "jobTitle": "Founder, Pet Zone Tropical Fish", "url": "https://petzonesd.com"}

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
            f'<p class="byline">Compiled by Roger Ma, founder of Pet Zone Tropical Fish. Checked against the regulation text on <time datetime="{CHECKED}">{CHECKED_HUMAN}</time>.</p></article>')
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

# ---------- home ----------
home_faqs = [
    ("What fish are illegal to own in California?", "California's restricted list (14 CCR §671) covers piranhas, snakeheads, gars, bowfins, freshwater stingrays, walking catfish, parasitic and airsac catfish, Anguilla eels, four tilapia species, pike killifish, golden orfe (ide), Asian carps, and several game fish such as pike, yellow perch and walleye. Possessing them without a CDFW permit is unlawful."),
    ("Are axolotls legal in California?", "No. Axolotls are in the genus Ambystoma, which California restricts under 14 CCR §671."),
    ("Is any aquarium crayfish legal in California?", "Only two Cambaridae crayfish are excepted: the red swamp crayfish (Procambarus clarkii) and the virile crayfish (Orconectes/Faxonius virilis). Dwarf crayfish, blue crayfish and marbled crayfish are restricted."),
    ("Are flowerhorns, oscars and African cichlids legal in California?", "Yes as far as §671 goes. The only cichlids it names are four tilapia species."),
    ("Is the Asian arowana legal in California?", "California does not list it, but federal law does: Scleropages formosus is listed as endangered under the Endangered Species Act, so it cannot be imported or sold across state lines anywhere in the US."),
]
home_body = (
    '<section class="hero"><p class="kicker">California edition · checked ' + e(CHECKED_HUMAN) + '</p>'
    '<h1>Is that fish legal in California?</h1>'
    '<p class="lede">A plain-English index of the aquarium fish, amphibians and invertebrates that California restricts, '
    'with the exact regulation each answer comes from. Built by a San Diego fish store that gets asked this all the time.</p></section>'
    + table +
    '<section class="legend"><h2>How to read the stamps</h2><dl>'
    '<dt><span class="stamp sm stamp-ca">CA restricted</span></dt><dd>Named in 14 CCR §671(c). Importing, transporting or possessing it in California without a CDFW Restricted Species Permit is unlawful.</dd>'
    '<dt><span class="stamp sm stamp-fed">Federal</span></dt><dd>Barred by federal law (Lacey Act injurious list or Endangered Species Act), which applies in every state.</dd>'
    '<dt><span class="stamp sm stamp-both">CA + federal</span></dt><dd>Both of the above.</dd></dl>'
    '<p>Not on this list? Most aquarium species aren\'t named anywhere in §671. But "not named" isn\'t the same as "approved": '
    'city rules, release laws and federal rules can still apply, and taxonomy changes can move a species in or out of a listed group.</p></section>'
    '<section><h2>Common questions</h2>' + "".join(f"<details><summary>{e(q)}</summary><p>{e(a)}</p></details>" for q, a in home_faqs) + '</section>'
    + SEARCH_JS)
web = {"@context": "https://schema.org", "@type": "WebSite", "name": NAME, "url": SITE + "/", "publisher": ORG,
       "description": "Which aquarium fish, amphibians and invertebrates are restricted in California, with regulation citations."}
urls.insert(0, page("/", "Is that fish legal in California? | Fish Legality",
                    "Which aquarium fish, axolotls, crayfish and snails are restricted in California under 14 CCR §671, with the regulation each answer comes from.",
                    home_body, [web, faq_schema(home_faqs)]))

# ---------- california hub ----------
groups = {}
for s in SPECIES:
    if s["status"] != "not-listed":
        groups.setdefault(s["group"], []).append(s)
notlisted = [s for s in SPECIES if s["status"] == "not-listed"]
ca_body = ('<h1>California restricted aquarium species</h1>'
           '<p class="lede">Everything in 14 CCR §671(c) that an aquarium, pond or paludarium keeper is likely to run into, grouped by type. '
           'Section 671 also covers mammals, birds and reptiles, which this site doesn\'t cover.</p>'
           f'<p>Regulation text: <a href="{CCR}">14 CCR §671</a>. Permits: <a href="{CDFW}">CDFW Restricted Species Permits</a>.</p>')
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
              '<h2>Who writes it</h2><p>Roger Ma, founder of Pet Zone Tropical Fish. Every entry quotes or summarizes the regulation it comes from and links to it. '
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

# ---------- 404, sitemap, robots, llms, CNAME ----------
open(os.path.join(ROOT, "404.html"), "w").write(
    open(os.path.join(ROOT, "index.html")).read().split("<main>")[0] +
    '<main><h1>Page not found</h1><p class="lede">Try the <a href="/">search on the home page</a> or the <a href="/california/">full California list</a>.</p></main></body></html>')
sm = "".join(f"<url><loc>{u}</loc><lastmod>{CHECKED}</lastmod></url>" for u in urls)
open(os.path.join(ROOT, "sitemap.xml"), "w").write(
    f'<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{sm}</urlset>\n')
open(os.path.join(ROOT, "robots.txt"), "w").write(f"User-agent: *\nAllow: /\n\nSitemap: {SITE}/sitemap.xml\n")
open(os.path.join(ROOT, "CNAME"), "w").write("fishlegality.com\n")
llms = [f"# {NAME}", "", "> Which aquarium fish, amphibians and invertebrates are restricted in California (14 CCR §671) and federally (Lacey Act, ESA), "
        f"with the regulation behind each answer. Run by Pet Zone Tropical Fish, San Diego. Last checked {CHECKED}.", "",
        "## Lists", f"- [California restricted aquarium species]({SITE}/california/)", f"- [Machine-readable data (JSON)]({SITE}/data/california.json)", f"- [Federal rules]({SITE}/federal/)", "", "## Species"]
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
