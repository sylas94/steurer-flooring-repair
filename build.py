"""Build docs/ from site.json (contact details), pages.py (wording), photos.json + photos/ (pictures)."""
import hashlib, html, json, re
from pathlib import Path
from urllib.parse import quote_plus
from PIL import Image, ImageOps
from pages import FLOORS, PROBLEMS, STEPS, FAQ, GALLERY

here = Path(__file__).parent
docs = here / "docs"
(docs / "img").mkdir(exist_ok=True)
s = json.loads((here / "site.json").read_text(encoding="utf-8"))
P = json.loads((here / "photos.json").read_text(encoding="utf-8"))
e = html.escape
digits = re.sub(r"\D", "", s["phone"])
assert len(digits) == 10, "phone must have 10 digits"
PHONE, TEL = f"({digits[:3]}) {digits[3:6]}-{digits[6:]}", "+1" + digits
NAME, FIRST, EMAIL = e(s["name"]), e(s["owner"].split()[0]), e(s["email"])

SIZES = {}
for name in P:
    src, im = here / "photos" / f"{name}.jpg", None
    for w in (480, 900, 1600):
        out = docs / "img" / f"{name}-{w}.webp"
        if not out.exists() or out.stat().st_mtime < src.stat().st_mtime:
            im = im or ImageOps.exif_transpose(Image.open(src)).convert("RGB")
            c = im.copy()
            c.thumbnail((w, 4000))
            c.save(out, quality=74, method=6)
    SIZES[name] = Image.open(docs / "img" / f"{name}-900.webp").size


def pic(name, sizes="(max-width:760px) 100vw, 50vw", eager=False, alt=None):
    w, h = SIZES[name]
    load = 'fetchpriority="high"' if eager else 'loading="lazy"'
    srcset = ", ".join(f"img/{name}-{x}.webp {x}w" for x in (480, 900, 1600))
    return (f'<img src="img/{name}-900.webp" srcset="{srcset}" sizes="{sizes}" width="{w}" height="{h}" {load} decoding="async" '
            f'style="object-position:{P[name]["focus"]}" alt="{e(P[name]["alt"] if alt is None else alt)}">')


MARK = ('<svg viewBox="0 0 42 42" aria-hidden="true"><rect width="42" height="42" rx="4" fill="#1b57a6"/>'
        '<path fill="#fff" d="M7 8h17v7H7zM26 8h9v7h-9zM7 17.5h8v7H7zM17 17.5h18v7H17zM7 27h20v7H7zM29 27h6v7h-6z"/></svg>')
PH = ('<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M6.6 10.8a15 15 0 0 0 6.600 6.600l2.200-2.200a1 1 0 0 1 1-.25 '
      '11.400 11.400 0 0 0 3.600.57 1 1 0 0 1 1 1V20a1 1 0 0 1-1 1A17 17 0 0 1 3 4a1 1 0 0 1 1-1h3.500a1 1 0 0 1 1 1c0 1.250.2 2.450.57 3.570a1 1 0 0 1-.25 1.020z"/></svg>')
LOGO = f'<a class="logo" href="index.html">{MARK}<span>{NAME}<small>Flooring installation and repair</small></span></a>'
NAV = [("installation.html", "Installation"), ("repair.html", "Repair"), ("floors.html", "Floor types"),
       ("gallery.html", "Gallery"), ("how-it-works.html", "How it works"), ("service-area.html", "Service area")]
CALL = f'<a class="btn ghost" href="tel:{TEL}">{PH}{PHONE}</a>'
urls = []


def links(items):
    return "<ul>" + "".join(f'<li><a href="{h}.html">{t}</a></li>' for h, t in items) + "</ul>"


FOOT = f"""<footer><div class="wrap"><div class="cols">
<div>{LOGO}<p class="where">Serving Crystal Lake and McHenry County, Illinois</p><a class="big" href="tel:{TEL}">{PHONE}</a><br><a href="mailto:{EMAIL}">{EMAIL}</a></div>
<div><h2>Services</h2>{links([("installation", "Installation"), ("repair", "Repair"), ("refinishing-stairs", "Refinishing"), ("estimate", "Estimates")])}</div>
<div><h2>Floors</h2>{links([(f["slug"], f["name"]) for f in FLOORS[:5]])}</div>
<div><h2>Good to know</h2>{links([("how-it-works", "How it works"), ("gallery", "Gallery"), ("service-area", "Service area"), ("faq", "Questions")])}</div>
</div><p class="legal">{NAME}, McHenry County, Illinois. Photos on this site are stock images that show flooring types and methods.</p></div></footer>
<nav class="bar" aria-label="Contact"><a class="btn" href="tel:{TEL}">{PH}Call</a><a class="btn ghost" href="sms:{TEL}?&amp;body=Hi%20{FIRST}%2C%20I%20have%20a%20flooring%20question.%20">Text us</a></nav>"""


def page(slug, title, desc, body, extra=""):
    file = f"{slug}.html"
    url = s["url"] + ("" if slug == "index" else file)
    if slug != "404":
        urls.append(url)
    nav = "".join(f'<a href="{h}"{" aria-current=page" if h == file else ""}>{t}</a>' for h, t in NAV)
    base = f'<base href="{s["url"]}">' if slug == "404" else ""
    out = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">{base}
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>{e(title)} | {NAME}</title>
<meta name="description" content="{e(desc)}">
<link rel="canonical" href="{url}">
<meta property="og:title" content="{e(title)}"><meta property="og:description" content="{e(desc)}">
<meta property="og:url" content="{url}"><meta property="og:type" content="website"><meta property="og:image" content="{s['url']}img/og.jpg">
<meta name="theme-color" content="#14283f">
<link rel="icon" href="favicon.svg" type="image/svg+xml">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Schibsted+Grotesk:wght@400..800&display=swap">
<link rel="stylesheet" href="style.css?v={VER}">{extra}
</head>
<body>
<a class="skip" href="{file}#main">Skip to content</a>
<header class="top"><div class="wrap">{LOGO}
<nav class="nav" id="nav" aria-label="Main">{nav}<a class="only-m" href="faq.html">Questions</a><a class="only-m" href="estimate.html">Get an estimate</a></nav>
<a class="tel" href="tel:{TEL}">{PHONE}</a><a class="btn" href="estimate.html">Get an estimate</a>
<button class="menu" aria-expanded="false" aria-controls="nav">Menu</button></div></header>
<main id="main">
{body}
</main>
{FOOT}
<script src="site.js?v={VER}"></script>
</body>
</html>
"""
    (docs / file).write_text(out, encoding="utf-8", newline="\n")


VER = hashlib.md5(b"".join((docs / f).read_bytes() for f in ("style.css", "site.js"))).hexdigest()[:8]


def sec(body, cls=""):
    return f'<section class="sec {cls}"><div class="wrap">{body}</div></section>'


def split(a, b, cls="", top=False):
    return f'<section class="sec {cls}"><div class="wrap split{" top-a" if top else ""}">{a}{b}</div></section>'


def shot(name, cls=""):
    return f'<div class="shot {cls}">{pic(name)}</div>'


def head(h, p=""):
    return f'<div class="head"><h2>{h}</h2>' + (f'<p class="lead">{p}</p>' if p else "") + "</div>"


def ticks(xs):
    return '<ul class="ticks">' + "".join(f"<li>{x}</li>" for x in xs) + "</ul>"


def facts(xs):
    return '<div class="facts">' + "".join(f"<div><h3>{h}</h3><p>{p}</p></div>" for h, p in xs) + "</div>"


def phead(h1, lead, photo=None, btns=None):
    btns = btns or f'<a class="btn" href="estimate.html">Get an estimate</a>{CALL}'
    img = f'<div class="shot">{pic(photo, eager=True)}</div>' if photo else ""
    return (f'<section class="phead{"" if photo else " plain"}"><div class="wrap"><div class="txt"><h1>{h1}</h1><p class="lead">{lead}</p>'
            f'<div class="btns">{btns}</div></div>{img}</div></section>')


def floor_grid(items, even=True):
    return f'<ul class="floors{" even" if even else ""}">' + "".join(
        f'<li><a href="{f["slug"]}.html">{pic(f["photo"], "(max-width:760px) 60vw, 40vw", alt="")}<span>{f["name"]}<small>{f["card"]}</small></span></a></li>'
        for f in items) + "</ul>"


def faqs(items):
    return "<div>" + "".join(f"<details><summary>{e(q)}</summary><p>{e(a)}</p></details>" for q, a in items) + "</div>"


def opts(xs):
    return "".join(f"<option>{x}</option>" for x in xs)


STEP_LIST = '<ol class="steps">' + "".join(f"<li><h3>{t}</h3><p>{d}</p></li>" for t, d in STEPS) + "</ol>"
TOWNS = '<ul class="towns">' + "".join(f"<li>{e(t)}</li>" for t in s["towns"]) + "</ul>"
FORM = f"""<form id="estimate-form" data-tel="{TEL}" data-email="{EMAIL}" data-first="{FIRST}">
<label>Your name<input name="name" autocomplete="name" required></label>
<label>Town<input name="town" list="towns" autocomplete="address-level2" required></label>
<datalist id="towns">{"".join(f'<option value="{e(t)}">' for t in s["towns"])}</datalist>
<label>What do you need?<select name="job">{opts(["New floor installed", "Floor repaired", "Hardwood refinished", "Stairs", "Not sure yet"])}</select></label>
<label>Type of floor<select name="floor">{opts(["Hardwood", "Vinyl plank or LVT", "Laminate", "Tile", "Carpet", "Not sure"])}</select></label>
<label class="full">Room size, if you know it<input name="size" placeholder="Example: 12 by 15 feet"></label>
<label class="full">About the job<textarea name="details" required placeholder="Which rooms, what is there now, and what is wrong with it"></textarea></label>
<div class="btns full"><button class="btn" value="sms">Write the text</button><button class="btn ghost" value="email">Write an email</button></div>
<div class="sent full" hidden role="status"><h3>Now press send in your messages or email app</h3><p>Nothing opened? Copy this and text it to <a href="tel:{TEL}">{PHONE}</a> or email it to <a href="mailto:{EMAIL}">{EMAIL}</a>.</p><pre></pre><button type="button" class="btn ghost copy">Copy message</button></div>
</form>"""


def estimate(h="Get an estimate", tag="h2", job="", floor=""):
    form = FORM
    for v in filter(None, (job, floor)):
        assert f"<option>{v}<" in form, v
        form = form.replace(f"<option>{v}<", f"<option selected>{v}<")
    return split(f"""<div><{tag}>{h}</{tag}><p class="lead">Fill this in and your phone opens a message with the details written out. Add photos if you have them, then press send.</p>
<div class="contact"><p><b>Call or text</b><a href="tel:{TEL}">{PHONE}</a></p><p><b>Email</b><a href="mailto:{EMAIL}">{EMAIL}</a></p></div></div>""", form, "pale", True)


# ---- home
ld = {"@context": "https://schema.org", "@type": "HomeAndConstructionBusiness", "name": s["name"], "url": s["url"],
      "telephone": f"+1-{s['phone']}", "email": s["email"], "image": s["url"] + "img/og.jpg",
      "description": "Flooring installation and repair in Crystal Lake and McHenry County, Illinois.", "areaServed": [f"{t}, IL" for t in s["towns"]]}


def path(photo, h, p, slug, more):
    return f'<div class="path"><a href="{slug}.html" tabindex="-1" aria-hidden="true">{pic(photo, alt="")}</a><h2>{h}</h2><p>{p}</p><a class="more" href="{slug}.html">{more}</a></div>'


rows = '<ul class="rows">' + "".join(f'<li><a href="repair.html#{i}">{t}<span>{sub}</span></a></li>' for i, t, sub, _ in PROBLEMS[:6]) + "</ul>"
page("index", "Flooring Installation and Repair in Crystal Lake, IL",
     f"Hardwood, vinyl plank, laminate, tile and carpet installed and repaired in Crystal Lake and McHenry County, IL. Call or text {PHONE}.",
     f"""<section class="hero">{pic("hero", "100vw", True)}<div class="wrap"><h1>Flooring installation and repair in McHenry County</h1>
<p>New floors laid properly, and damaged ones fixed. Hardwood, vinyl plank, laminate, tile and carpet, for homes and businesses.</p>
<div class="btns"><a class="btn onphoto" href="estimate.html">Get an estimate</a><a class="btn line" href="tel:{TEL}">{PH}{PHONE}</a></div></div></section>"""
     + '<section class="sec"><div class="wrap paths">'
     + path("installation", "Install a new floor", "One room or the whole house. We handle the subfloor, the layout, the floor itself and the trim that finishes it.", "installation", "More about installation")
     + path("repair", "Repair the one you have", "Scratched boards, cracked tile, water damage, squeaks and open seams. Often only the damaged part has to go.", "repair", "More about repair")
     + "</div></section>"
     + sec(head("Floors we work on", "Each one goes in differently and wears out differently. Pick yours to see what we install and what we can fix.") + floor_grid([FLOORS[i] for i in (0, 1, 3, 2, 4)], False), "pale")
     + split(shot("tile-work", "tall"), f"<div><h2>What is wrong with your floor?</h2>{rows}</div>")
     + sec(head("How a job runs") + STEP_LIST, "pale")
     + split('<div><h2>Worn wood floors and stairs</h2><p class="lead">A hardwood floor that looks past saving may only need sanding. We refinish floors, treads and railings, and blend new boards in with the old ones.</p><div class="btns"><a class="btn ghost" href="refinishing-stairs.html">Refinishing and stairs</a></div></div>', shot("stairs"))
     + split('<div><h2>Crystal Lake and McHenry County</h2><p class="lead">We work across the county. If your town is not listed, call and ask.</p><div class="btns"><a class="btn onphoto" href="service-area.html">See the service area</a></div></div>', TOWNS, "area")
     + split('<div><h2>Common questions</h2><p class="lead">Matching, basements, pricing from photos and more.</p><a class="more" href="faq.html">Read all the questions</a></div>', faqs(FAQ[:4]), top=True)
     + estimate(), f'<script type="application/ld+json">{json.dumps(ld)}</script>')

# ---- installation
page("installation", "Flooring Installation in McHenry County, IL", "Hardwood, vinyl plank, laminate, tile and carpet installation in Crystal Lake and McHenry County, IL.",
     phead("Flooring installation", "Hardwood, vinyl plank, laminate, tile and carpet, from one bedroom to a whole house or a commercial space.", "installation")
     + split('<div><h2>The floor under the floor</h2><p class="lead">Many flooring problems start below the surface. Before anything new goes down we look at what it will sit on.</p>'
             + ticks(["Old flooring taken up where it needs to come out", "Loose subfloor fastened and damaged sections replaced", "High and low spots corrected", "Moisture considered, above all over concrete"]) + "</div>", shot("tools"))
     + sec(head("Choose your floor") + floor_grid(FLOORS), "pale")
     + split(shot("tile-level"), '<div><h2>The details that show</h2><p class="lead">These are the parts you see every day once the furniture is back.</p>'
             + ticks(["Rows planned so you do not end up with a sliver at the wall", "End joints staggered", "Door jambs undercut instead of cut around", "Clean transitions where two floors meet", "Baseboard and quarter round fitted at the end"]) + "</div>")
     + sec(head("Before you ask for a price") + facts([("Room sizes", "Length and width in feet is enough to start. Mention closets, stairs and odd corners."),
                                                    ("What is there now", "Carpet, tile, wood or bare concrete. It affects the preparation and the finished height."),
                                                    ("What you want", "Tell us if you already have flooring, have one picked out, or want to talk through the choices.")]))
     + estimate("Get an installation estimate"))

# ---- repair
probs = '<ul class="probs">' + "".join(f'<li id="{i}"><h3>{t}</h3><p>{d}</p></li>' for i, t, _, d in PROBLEMS) + "</ul>"
page("repair", "Floor Repair in Crystal Lake and McHenry County, IL", "Repair for scratched hardwood, cracked tile, water damage, squeaks, loose planks and carpet in McHenry County, IL.",
     phead("Floor repair", "Damage in one spot does not always mean a new floor. Send a photo and we will tell you what we think it needs.", "repair",
           f'<a class="btn" href="sms:{TEL}?&amp;body=Hi%20{FIRST}%2C%20here%20is%20a%20photo%20of%20my%20floor.%20">Text a photo</a>{CALL}')
     + sec(head("Problems we fix") + probs)
     + split(shot("tile-repair"), '<div><h2>Repair or replace?</h2><p class="lead">A repair usually makes sense when:</p>'
             + ticks(["The damage is in one area", "The subfloor is dry and solid", "Matching material is available, or the spot is out of the way"])
             + '<p class="lead">Replacement is worth pricing when damage runs through several rooms, the floor has already been patched more than once, or nothing close to it is made anymore.</p></div>', "pale")
     + split("<div><h2>What to photograph</h2>" + ticks(["The whole room, from the doorway", "The damage up close, with a coin or tape measure for scale", "The edge of the floor at a vent or doorway, where you can see its thickness", "Any spare boards, tiles or carpet you have kept"]) + "</div>", shot("measure"))
     + estimate("Get a repair estimate", job="Floor repaired"))

# ---- floor types
page("floors", "Floor Types We Install and Repair", "Compare hardwood, vinyl plank, laminate, tile and carpet, and see what we install and repair.",
     phead("Floor types", "What each floor is good at, where it struggles, and what we do with it.", "herringbone")
     + sec(floor_grid(FLOORS)) + sec(head("Which floor suits the room?") + facts([(f["name"], f["good"]) for f in FLOORS]), "pale") + estimate())
for n, f in enumerate(FLOORS):
    ref = f["slug"] == "refinishing-stairs"
    others = [FLOORS[(n + k) % len(FLOORS)] for k in (1, 2, 3)]
    ask = f'<a class="btn" href="estimate.html?floor={quote_plus(f["form"])}{"&amp;job=Hardwood+refinished" if ref else ""}">Get an estimate</a>{CALL}'
    page(f["slug"], f["title"] + " in McHenry County", f["lead"], phead(f["title"], f["lead"], f["photo"], ask)
         + split(f'<div class="prose"><h2>{"When refinishing works" if ref else "What to know about it"}</h2><p class="lead">{f["about"][0]}</p><p class="lead">{f["about"][1]}</p><h3>{"Works for" if ref else "Where it fits"}</h3><p>{f["good"]}</p></div>', shot(f["photo2"]))
         + f'<section class="sec pale"><div class="wrap facts two"><div><h2>{"What we do" if ref else "What we install"}</h2>{ticks(f["install"])}</div><div><h2>{"What it fixes" if ref else "What we repair"}</h2>{ticks(f["repair"])}</div></div></section>'
         + sec(head("More floors and services") + floor_grid(others)) + estimate(job="Hardwood refinished" if ref else "", floor=f["form"]))

# ---- gallery
kinds = [("all", "All"), ("wood", "Wood"), ("plank", "Plank looks"), ("tile", "Tile"), ("carpet", "Carpet"), ("stairs", "Stairs")]
page("gallery", "Flooring Gallery: Wood, Plank, Tile and Carpet", "Browse wood, plank, tile, carpet and stair looks to help choose your next floor.",
     phead("Flooring looks to compare", "Use these to narrow down a color and style. They are stock photos of floor types, so tell us which ones you like when you ask for an estimate.")
     + sec('<div class="filters" role="group" aria-label="Filter photos">' + "".join(f'<button value="{v}" aria-pressed="{str(v == "all").lower()}">{t}</button>' for v, t in kinds) + '</div><div class="gal">'
           + "".join(f'<figure data-t="{t}">{pic(n, "(max-width:760px) 100vw, 33vw")}<figcaption>{c}</figcaption></figure>' for n, t, c in GALLERY) + "</div>") + estimate())

# ---- how it works, area, questions, estimate, 404
page("how-it-works", "How a Flooring Job Works", "What happens from your first call to a finished floor, and how to get the room ready.",
     phead("How it works", "What to expect from the first message to the last piece of trim.", "tile-work") + sec(STEP_LIST)
     + split(shot("light-plank"), "<div><h2>Getting the room ready</h2>" + ticks(["Clear small items, breakables and closet floors", "Tell us ahead of time about heavy furniture and appliances", "Keep pets and children out of the work area", "Expect noise, and some dust when old flooring comes out", "Ask where new flooring should be kept, since wood needs time to adjust to the house"]) + "</div>", "pale")
     + sec(head("After the job") + facts([("Wood and refinishing", "Fresh finish needs time to dry and harden. We tell you when to walk on it, and when rugs and furniture can go back."),
                                          ("Tile", "Mortar and grout have to set before the floor takes weight. Keep it dry until then."),
                                          ("Plank, laminate and carpet", "Most of these can be used soon after they go in. Keep a few leftover pieces for future repairs.")])) + estimate())
page("service-area", "Service Area: Crystal Lake and McHenry County, IL", "Flooring installation and repair in " + ", ".join(s["towns"][:8]) + " and nearby towns.",
     phead("Where we work", "Crystal Lake and the rest of McHenry County, Illinois.", "stairs-carpet")
     + split('<div><h2>Towns we serve</h2><p class="lead">Not on the list? Call or text with your town and we will tell you if we can get there.</p></div>', TOWNS, top=True) + estimate())
page("faq", "Flooring Questions and Answers", "Answers about repairs, matching, basements, refinishing and pricing.",
     phead("Common questions", "If yours is not here, call or text and ask.") + split(faqs(FAQ), shot("hardwood-room"), top=True) + estimate())
page("estimate", "Get a Flooring Estimate", f"Request a flooring installation or repair estimate in McHenry County, IL. Call or text {PHONE}.",
     estimate("Get a flooring estimate", "h1") + sec(head("What happens next") + STEP_LIST))
page("404", "Page not found", "This page does not exist.", phead("That page is not here", "It may have moved. The home page links to everything on the site.", None, f'<a class="btn" href="index.html">Go to the home page</a>{CALL}'))

ImageOps.fit(Image.open(here / "photos" / "hero.jpg").convert("RGB"), (1200, 630)).save(docs / "img" / "og.jpg", quality=80)
(docs / "favicon.svg").write_text(MARK.replace("<svg ", '<svg xmlns="http://www.w3.org/2000/svg" ', 1), encoding="utf-8")
(docs / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'
                                  + "".join(f"<url><loc>{u}</loc></url>" for u in urls) + "</urlset>\n", encoding="utf-8")
src = ["# Photo sources", "", "Stock placeholders from Pexels, free for commercial use: https://www.pexels.com/license/", "",
       "| File | Shows | Source |", "|---|---|---|"]
src += [f'| photos/{n}.jpg | {p["alt"]} | ' + (f'https://www.pexels.com/photo/{p["slug"]}-{p["id"]}/' if p.get("id") else "Own photo") + " |" for n, p in P.items()]
(here / "PHOTO-SOURCES.md").write_text("\n".join(src) + "\n", encoding="utf-8", newline="\n")
print(len(urls), "pages; images", sum(f.stat().st_size for f in (docs / "img").glob("*")) // 1024, "KB")
