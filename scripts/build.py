"""Build every page of zamanatech.com from one source file.

    python scripts/build.py

Source:   src/site.html  (the full site, edit content here)
          i18n/am.json   (English -> Amharic translations)
Output:   website/*.html, website/am/*.html, website/sitemap.xml

Each page gets its own sections, title, description, canonical URL and
Amharic twin. The build stops and lists any English text without an Amharic
translation, so the two languages can never drift apart.
"""
import html
import json
import re
import sys
from datetime import date
from pathlib import Path
from urllib.parse import quote

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "src" / "site.html"
WEB = ROOT / "website"
SITE = "https://www.zamanatech.com"
VERSION = "20261230"

# ---------------------------------------------------------------------------
# Pages
# ---------------------------------------------------------------------------
# slug: (nav label, <title>, meta description, sections)
PAGES = {
    "": ("Home", "ZamanaTech | Software Development Company in Ethiopia",
         "Software development and digital solutions agency in Wolaita Sodo, Ethiopia: websites, Android & iOS apps, ERP and business systems, SaaS and AI for clients worldwide.",
         # every page's sections, in the same order as the header menu
         ["Hero", "Clients",
          "About", "Expertise", "Why ZamanaTech",            # About
          "Services", "Why a website", "Branding",            # Services
          "Work / Portfolio",                                 # Projects
          "Team", "Approach", "FAQ", "Contact"]),
    "about": ("About", "About ZamanaTech | Technology Company in Wolaita Sodo, Ethiopia",
              "ZamanaTech (Zamana Technologies) is a software and technology company in Wolaita Sodo, South Ethiopia, helping businesses go digital with modern web, mobile and AI solutions.",
              ["About", "Expertise", "Why ZamanaTech"]),
    "services": ("Services", "Web, App & Software Development Services in Ethiopia | ZamanaTech",
                 "Website and web app development, Android & iOS apps, ERP, CRM, booking and business management systems, SaaS, cloud, AI integration and branding in Ethiopia.",
                 ["Services", "Why a website"]),
    "branding": ("Branding & design", "Logo Design & Branding in Ethiopia | ZamanaTech",
                 "Logo design and brand identity for businesses in Wolaita Sodo and across Ethiopia: logos, colors, business cards, stamps, social media kits and brand guidelines.",
                 ["Branding"]),
    "projects": ("Projects", "Projects & Portfolio | ZamanaTech Ethiopia",
             "Websites and platforms built by ZamanaTech for clients in Ethiopia and abroad, including Denver Black Limo, Addis Limo, Lidya Cultural Food and BrokerSodo.",
             ["Work / Portfolio"]),
    "team": ("Team", "Our Team | Software Engineers at ZamanaTech, Ethiopia",
             "Meet the software engineers behind ZamanaTech in Wolaita Sodo, Ethiopia: full-stack, ERP and AI/ML engineers and former Wolaita Liqa School students.",
             ["Team"]),
    "approach": ("Approach", "How We Build Software | ZamanaTech",
                 "How ZamanaTech delivers websites, apps and business systems: discover, strategize, build and evolve, with you involved from the first conversation to launch.",
                 ["Approach"]),
    "faq": ("FAQ", "FAQ: Websites, Apps & Software in Ethiopia | ZamanaTech",
            "Answers about website, app and software development in Ethiopia: services, pricing, timelines, SaaS, Android and iOS apps, support after launch and getting started.",
            ["FAQ"]),
    "contact": ("Contact", "Contact ZamanaTech | Software Company in Wolaita Sodo, Ethiopia",
                "Contact ZamanaTech in Wolaita Sodo, Ethiopia for websites, apps and software. Call or WhatsApp +251 949 685 555 or email zamanatechnologies@gmail.com.",
                ["Contact"]),
}

# Old one-page anchors -> new page URLs (anchors that still exist on a page keep their hash)
LINKS = {
    "#top": "/", "#home": "/", "#about": "/about", "#services": "/services", "#work": "/projects", "#projects": "/projects",
    "#team": "/team", "#approach": "/approach", "#faq": "/faq", "#contact": "/contact",
    "#branding": "/branding", "#why-website": "/services#why-website", "#expertise": "/about#expertise",
}
NAV = ["", "about", "services", "projects", "team", "approach", "faq"]
ORG_ID = SITE + "/#organization"
SERVICES_SCHEMA = [
    ("Website & web application development", "Fast, modern, secure and premium websites and web applications that help businesses grow."),
    ("Business management systems", "ERP, CRM, inventory, HR, booking, hotel and restaurant management systems."),
    ("Mobile app development", "Android and iOS apps, published on Google Play and the App Store."),
    ("SaaS and custom software development", "Subscription platforms and custom software built from idea to launch."),
    ("Cloud, DevOps & deployment", "Hosting, automated deployment, database management and maintenance."),
    ("AI integration", "AI-powered business features, LLM integrations, automation and intelligent workflows."),
    ("Branding & logo design", "Logo design, brand identity, business cards, social media kits and brand guidelines."),
    ("Telegram bots & mini apps", "Automated ordering, support and notifications inside Telegram."),
]
ORGANIZATION = {
    "@type": ["Organization", "ProfessionalService"], "@id": ORG_ID,
    "name": "Zamana Technologies", "alternateName": ["ZamanaTech", "Zamana Tech"],
    "description": "Software development and digital solutions agency in Wolaita Sodo, Ethiopia, building websites, mobile apps, business management systems, SaaS and AI solutions.",
    "slogan": "Innovating Beyond Tomorrow", "foundingDate": "2026",
    "url": SITE + "/", "logo": SITE + "/assets/android-chrome-512x512.png", "image": SITE + "/assets/og-image.png",
    "email": "zamanatechnologies@gmail.com", "telephone": "+251949685555", "priceRange": "$$",
    "address": {"@type": "PostalAddress", "addressLocality": "Wolaita Sodo", "addressRegion": "South Ethiopia Region",
                "addressCountry": "ET"},
    "geo": {"@type": "GeoCoordinates", "latitude": 6.8556, "longitude": 37.7611},
    "areaServed": [{"@type": "City", "name": "Wolaita Sodo"}, {"@type": "AdministrativeArea", "name": "Wolaita Zone"},
                   {"@type": "AdministrativeArea", "name": "South Ethiopia Region"}, {"@type": "Country", "name": "Ethiopia"},
                   {"@type": "Place", "name": "Worldwide"}],
    "knowsAbout": ["Software development", "Web development", "Web application development", "Mobile app development",
                   "Android app development", "iOS app development", "ERP systems", "CRM systems", "Business management systems",
                   "Booking systems", "Hotel management systems", "Restaurant management systems", "School management systems",
                   "SaaS development", "Artificial intelligence", "AI integration", "Machine learning", "Automation",
                   "Cloud computing", "DevOps", "UI/UX design", "Logo design", "Branding", "Digital transformation",
                   "Telegram bots", "Digital Ethiopia 2030"],
    "contactPoint": {"@type": "ContactPoint", "telephone": "+251949685555", "email": "zamanatechnologies@gmail.com",
                     "contactType": "sales", "areaServed": ["ET", "Worldwide"], "availableLanguage": ["English", "Amharic"]},
    "hasOfferCatalog": {"@type": "OfferCatalog", "name": "Software and digital services", "itemListElement": [
        {"@type": "Offer", "itemOffered": {"@type": "Service", "name": n, "description": d}} for n, d in SERVICES_SCHEMA]},
    "sameAs": ["https://www.linkedin.com/company/zamanatech", "https://www.facebook.com/zamanatech",
               "https://www.instagram.com/zamanatech", "https://t.me/zamanatech", "https://www.tiktok.com/@zamanatechnology",
               "https://x.com/zamanatech", "https://github.com/zamanatech"],
}


def ld(data):
    return '<script type="application/ld+json">' + json.dumps(data, ensure_ascii=False) + "</script>"


def page_jsonld(slug, am, page):
    """Structured data for one built page (English or Amharic)."""
    lang = "am" if am else "en"
    graph = []
    if slug in ("", "about", "contact"):
        graph.append(ORGANIZATION)
    if slug == "":
        graph.append({"@type": "WebSite", "@id": SITE + "/#website", "url": url("", am), "name": "ZamanaTech",
                      "alternateName": "Zamana Technologies", "inLanguage": ["en", "am"], "publisher": {"@id": ORG_ID}})
    if slug == "services":
        graph.append({"@type": "ItemList", "name": "ZamanaTech services", "itemListElement": [
            {"@type": "ListItem", "position": i, "item": {"@type": "Service", "name": n, "description": d,
                                                         "provider": {"@id": ORG_ID}, "areaServed": ["Ethiopia", "Worldwide"]}}
            for i, (n, d) in enumerate(SERVICES_SCHEMA, 1)]})
    if slug == "faq":
        qa = re.findall(r'<summary><span>(.*?)</span>.*?</summary>\s*<p>(.*?)</p>', page, re.S)
        graph.append({"@type": "FAQPage", "inLanguage": lang, "mainEntity": [
            {"@type": "Question", "name": html.unescape(re.sub(r"<[^>]+>", "", q)),
             "acceptedAnswer": {"@type": "Answer", "text": html.unescape(re.sub(r"<[^>]+>", "", a))}} for q, a in qa]})
    if slug == "contact":
        graph.append({"@type": "ContactPage", "url": url(slug, am), "inLanguage": lang, "about": {"@id": ORG_ID}})
    return ld({"@context": "https://schema.org", "@graph": graph}) if graph else ""


# ---------------------------------------------------------------------------
# Translation
# ---------------------------------------------------------------------------
KEEP = {
    "ZamanaTech", "ZamanaMenu", "Marota College", "EthioFund", "Denver Black Limo", "Addis Limo",
    "Lidya Cultura", "Bushaashe Garuwa", "Damarios", "Bushaashe Garuwa Lodge", "Denver Black Limo LLC",
    "Marota Film & Software College", "Ashenafi Bancha", "Elsae Arba", "Mebratu Cheka",
    "AB", "EA", "MC", "M", "E", "D", "QR", "Aa", "Manrope", "Inter", "bushaashegaruwa.com", "BrokerSodo", "brokersodo.com", "Lidya Cultural Food", "Lidya Cultural Food Zone & Catering", "Dallas Café & Booth", "denverblacklimo.llc", "marota.tech", "ethiofund.com", "addislimo.com", "lidyaculturalfood.com", "@zamanatech", "@zamanatechnology",
    "www.zamanatech.com", "zamanatechnologies@gmail.com", "Zamana Technologies",
    "{{JSONLD}}", "English", "አማርኛ", "React", "Next.js", "TypeScript", "Node.js", "ASP.NET Core", "PostgreSQL", "ERP", "CRM", "Flutter", "Dart", "Docker", "CI/CD",
}
WA_TEXT = {
    "Hello ZamanaTech, I'd like to talk about a project.": "ሰላም ZamanaTech፣ ስለ አንድ ፕሮጀክት መነጋገር እፈልጋለሁ።",
    "Hello ZamanaTech, I have an idea and I'd like you to create a brand for it.": "ሰላም ZamanaTech፣ አንድ ሐሳብ አለኝ፤ ብራንድ እንድትሠሩልኝ እፈልጋለሁ።",
}
TOKEN = re.compile(r"(<!--.*?-->|<script\b.*?</script>|<style\b.*?</style>|<svg\b.*?</svg>|<[^>]+>)", re.S | re.I)
ATTR = re.compile(r'\b(aria-label|alt|title|placeholder)="([^"]*)"')
META = re.compile(r'(<meta\s+(?:name="(?:description|twitter:title|twitter:description)"|property="og:(?:title|description)")\s+content=")([^"]*)(")')

TR = json.loads((ROOT / "i18n" / "am.json").read_text(encoding="utf-8"))
missing = []


def tr_text(raw):
    key = " ".join(html.unescape(raw).split())
    if not key or not re.search(r"[A-Za-z]", key) or key in KEEP:
        return raw
    if key not in TR:
        missing.append(key)
        return raw
    lead = raw[: len(raw) - len(raw.lstrip())]
    trail = raw[len(raw.rstrip()):]
    return lead + html.escape(TR[key], quote=False) + trail


def to_amharic(page):
    page = META.sub(lambda m: m[1] + tr_text(m[2]) + m[3], page)
    page = re.sub(r'(<meta property="og:image:alt" content=")([^"]*)', lambda m: m[1] + tr_text(m[2]), page, count=1)
    parts = TOKEN.split(page)
    in_card = False
    for i, part in enumerate(parts):
        if i % 2:
            if 'class="bb-card bb-back"' in part:
                in_card = True
            elif 'class="bb-swatches"' in part:
                in_card = False
            if not in_card and not part.startswith(("<meta", "<!--", "<script", "<style", "<svg")):
                parts[i] = ATTR.sub(lambda m: f'{m[1]}="{tr_text(m[2])}"', part)
        elif not in_card:
            parts[i] = tr_text(part)
    page = "".join(parts)
    for en, am in WA_TEXT.items():
        page = page.replace("text=" + quote(en, safe=""), "text=" + quote(am, safe=""))
    page = page.replace('<html lang="en">', '<html lang="am">', 1)
    page = page.replace('<meta property="og:locale" content="en_US">', '<meta property="og:locale" content="am_ET">', 1)
    page = page.replace('<meta property="og:locale:alternate" content="am_ET">', '<meta property="og:locale:alternate" content="en_US">', 1)
    page = page.replace("family=Inter:", "family=Noto+Sans+Ethiopic:wght@400;500;600;700;800&family=Inter:", 1)
    # internal page links -> Amharic pages
    page = re.sub(r'href="/(?=[a-z#"])', 'href="/am/', page)
    page = page.replace('href="/am/"', 'href="/am"')
    page = re.sub(r'href="/am/(assets|styles\.css|main\.js|site\.webmanifest)', r'href="/\1', page)
    return page


# ---------------------------------------------------------------------------
# Assemble
# ---------------------------------------------------------------------------
def url(slug, am=False):
    path = ("/am" if am else "") + ("/" + slug if slug else ("" if am else "/"))
    return SITE + path


def build_page(slug, src, sections):
    label, title, desc, wanted = PAGES[slug]
    head, header, main, tail = src["head"], src["header"], src["main"], src["tail"]

    body = []
    for n, name in enumerate(wanted):
        block = sections[name]
        if slug and n == 0:
            # the page's main section: h2 -> h1, room for the fixed header
            block = re.sub(r'<section class="section ', '<section class="section page-first ', block, count=1)
            block = re.sub(r"<h2\b([^>]*)>(.*?)</h2>", r"<h1\1>\2</h1>", block, count=1, flags=re.S)
            back = ('<div class="back-row"><a class="back-btn" href="/" data-back>'
                    '<svg viewBox="0 0 20 20" aria-hidden="true"><path d="M16 10H5m4-4-4 4 4 4"/></svg>Back</a></div>\n          ')
            block = re.sub(r'(<p class="kicker)', back + r"\1", block, count=1)
        body.append(block)
    page_main = main.replace("{{SECTIONS}}", "".join(body))

    # header: solid on inner pages, active nav item
    hdr = header
    if slug:
        hdr = hdr.replace('<header class="site-header"', '<header class="site-header site-header--solid"', 1)
    for s in NAV:
        href = "/" + s
        cur = ' class="is-active" aria-current="page"' if s == slug else ""
        hdr = hdr.replace(f'<a href="{LINKS["#" + (s or "home")]}">', f'<a href="{href}"{cur}>', 1)

    page = head + hdr + page_main + tail

    # SEO head
    page = re.sub(r"<title>.*?</title>", f"<title>{html.escape(title)}</title>", page, count=1)
    t_attr, d_attr = html.escape(title, quote=True), html.escape(desc, quote=True)
    for prop, val in (('name="description"', d_attr), ('property="og:title"', t_attr), ('property="og:description"', d_attr),
                      ('name="twitter:title"', t_attr), ('name="twitter:description"', d_attr)):
        page = re.sub(r'(<meta ' + prop + r' content=")[^"]*', lambda m, v=val: m.group(1) + v, page, count=1)
    page = page.replace("{{CANONICAL}}", url(slug)).replace("{{EN_URL}}", url(slug)).replace("{{AM_URL}}", url(slug, True))
    page = page.replace("{{LANG_HREF}}", "/am" + ("/" + slug if slug else ""))
    return page


def crumbs_jsonld(slug, am):
    label = PAGES[slug][0]
    names = (TR["Home"], TR[label]) if am else ("Home", label)
    items = [{"@type": "ListItem", "position": 1, "name": names[0], "item": url("", am)},
             {"@type": "ListItem", "position": 2, "name": names[1], "item": url(slug, am)}]
    data = {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": items}
    return '<script type="application/ld+json">' + json.dumps(data, ensure_ascii=False) + "</script>"


def split_source():
    raw = SRC.read_text(encoding="utf-8")
    raw = re.sub(r"(styles\.css|main\.js)\?v=\d+", rf"\1?v={VERSION}", raw)
    for a, b in LINKS.items():
        raw = raw.replace(f'href="{a}"', f'href="{b}"')
    raw = re.sub(r'\b(href|src)="(assets/|styles\.css|main\.js|site\.webmanifest)', r'\1="/\2', raw)
    raw = raw.replace('content="assets/og-image.png"', f'content="{SITE}/assets/og-image.png"')

    head, rest = raw.split("<body>\n", 1)
    head += "<body>\n"
    header, rest = rest.split("  <main id=\"main\">\n", 1)
    main_inner, tail = rest.split("  </main>\n", 1)
    marks = list(re.finditer(r"    <!-- ========== (.+?) ========== -->\n", main_inner))
    sections = {}
    for i, m in enumerate(marks):
        end = marks[i + 1].start() if i + 1 < len(marks) else len(main_inner)
        sections[m[1]] = main_inner[m.start():end].rstrip() + "\n\n"
    return {"head": head, "header": header, "main": '  <main id="main">\n\n{{SECTIONS}}  </main>\n', "tail": tail}, sections


def main():
    src, sections = split_source()
    for slug, (_, _, _, wanted) in PAGES.items():
        unknown = [w for w in wanted if w not in sections]
        if unknown:
            sys.exit(f"Unknown section(s) for /{slug}: {unknown}. Available: {list(sections)}")

    (WEB / "am").mkdir(exist_ok=True)
    built = []
    for slug in PAGES:
        en = build_page(slug, src, sections)
        am = to_amharic(en)
        am = am.replace(f'<link rel="canonical" href="{url(slug)}">', f'<link rel="canonical" href="{url(slug, True)}">')
        am = am.replace(f'<meta property="og:url" content="{url(slug)}">', f'<meta property="og:url" content="{url(slug, True)}">')
        am = am.replace('<a class="lang-switch" href="/am/am', '<a class="lang-switch" href="/am')
        am = re.sub(r'<a class="lang-switch" href="[^"]*" hreflang="am" lang="am" aria-label="[^"]*">አማርኛ</a>',
                    f'<a class="lang-switch" href="/{slug}" hreflang="en" lang="en" aria-label="Switch to English">English</a>', am)
        en = en.replace("{{JSONLD}}", page_jsonld(slug, False, en), 1)
        am = am.replace("{{JSONLD}}", page_jsonld(slug, True, am), 1)
        if slug:  # breadcrumb for Google only, not shown on the page
            en = en.replace("</head>", crumbs_jsonld(slug, False) + "\n</head>", 1)
            am = am.replace("</head>", crumbs_jsonld(slug, True) + "\n</head>", 1)
        name = (slug or "index") + ".html"
        (WEB / name).write_text(en, encoding="utf-8", newline="\n")
        (WEB / "am" / name).write_text(am, encoding="utf-8", newline="\n")
        built.append(slug)

    nf = build_page("contact", src, sections)
    nf = re.sub(r"<main id=\"main\">.*?</main>", """<main id="main">
    <section class="section page-first not-found">
      <div class="container">
        <p class="kicker">404</p>
        <h1>This page could not be found.</h1>
        <p class="section-sub">The link may be old or mistyped. Here is where you can go next.</p>
        <div class="hero-actions"><a href="/" class="btn btn-primary">Go to the homepage</a><a href="/services" class="btn btn-outline-dark">See our services</a><a href="/contact" class="btn btn-outline-dark">Contact us</a></div>
      </div>
    </section>
  </main>""", nf, count=1, flags=re.S)
    nf = re.sub(r"<title>.*?</title>", "<title>Page not found | ZamanaTech</title>", nf, count=1)
    nf = nf.replace('<meta name="robots" content="index, follow, max-image-preview:large, max-snippet:-1">', '<meta name="robots" content="noindex, follow">')
    nf = re.sub(r'\s*<link rel="(?:canonical|alternate)"[^>]*>', "", nf)
    nf = nf.replace("{{JSONLD}}", "")
    nf = re.sub(r'<script type="application/ld\+json">.*?</script>', "", nf, flags=re.S)
    (WEB / "404.html").write_text(nf, encoding="utf-8", newline="\n")

    if missing:
        print("Missing Amharic translations:", file=sys.stderr)
        for item in dict.fromkeys(missing):
            print(" -", item, file=sys.stderr)
        sys.exit(1)

    today = date.today().isoformat()
    rows = []
    for slug in built:
        for am in (False, True):
            rows.append(
                f"  <url>\n    <loc>{url(slug, am)}</loc>\n    <lastmod>{today}</lastmod>\n"
                f'    <xhtml:link rel="alternate" hreflang="en" href="{url(slug)}"/>\n'
                f'    <xhtml:link rel="alternate" hreflang="am" href="{url(slug, True)}"/>\n'
                f"    <priority>{'1.0' if not slug else '0.8'}</priority>\n  </url>")
    (WEB / "sitemap.xml").write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">\n'
        + "\n".join(rows) + "\n</urlset>\n", encoding="utf-8", newline="\n")
    print(f"Built {len(built)} pages x 2 languages, sitemap with {len(rows)} URLs")


if __name__ == "__main__":
    main()
