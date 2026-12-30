"""Adds Google-friendly tags to the Tidal Tech website pages and writes robots.txt + sitemap.xml.
Run from the website repo folder. Safe to run again: it replaces its own block each time."""
import json, re, datetime, pathlib
SITE = 'https://tidaltech.co.za'
LOGO = SITE + '/email/tidaltech-emblem.png'
ORG = {
  "@type": "ProfessionalService", "@id": SITE + "/#business",
  "name": "Tidal Tech Solutions", "url": SITE + "/", "logo": LOGO, "image": LOGO,
  "description": "Durban software development company building custom web apps, business websites and booking systems, plus our own products Appointly and Office Buddy.",
  "telephone": "+27815189577", "email": "melissa@tidaltech.co.za",
  "address": {"@type": "PostalAddress", "addressLocality": "Durban", "addressRegion": "KwaZulu-Natal", "addressCountry": "ZA"},
  "areaServed": {"@type": "Country", "name": "South Africa"},
  "openingHoursSpecification": [{"@type": "OpeningHoursSpecification", "dayOfWeek": ["Monday","Tuesday","Wednesday","Thursday","Friday"], "opens": "08:00", "closes": "16:00"}],
  "sameAs": ["https://www.facebook.com/TidalTechSolutionsSA"],
  "knowsAbout": ["Software development", "Web app development", "Website design", "Online booking systems", "Job card software", "Invoicing software"],
}
def app(name, path, desc, cat):
    return {"@type": "SoftwareApplication", "name": name, "url": SITE + path, "description": desc,
            "applicationCategory": cat, "operatingSystem": "Web, Android, iOS",
            "offers": {"@type": "Offer", "price": "499", "priceCurrency": "ZAR", "description": "From R499 per month"},
            "publisher": {"@id": SITE + "/#business"}}
PAGES = {
  'index.html':        ('/',             [ORG, {"@type": "WebSite", "name": "Tidal Tech Solutions", "url": SITE + "/", "publisher": {"@id": SITE + "/#business"}}]),
  'appointly.html':    ('/appointly',    [ORG, app("Appointly", "/appointly", "Online booking system: clients book, move or cancel appointments 24/7 on your own branded booking page, with email confirmations, calendar invites and reminders.", "BusinessApplication")]),
  'office-buddy.html': ('/office-buddy', [ORG, app("Office Buddy", "/office-buddy", "Quotes, job cards, invoices, statements and payment tracking in one app for tradespeople and one-person businesses.", "BusinessApplication")]),
  'contact.html':      ('/contact',      [ORG]),
}
START, END = '<!-- SEO:start -->', '<!-- SEO:end -->'
for fn, (path, graph) in PAGES.items():
    p = pathlib.Path(fn); h = p.read_text(encoding='utf-8')
    h = re.sub(re.escape(START) + r'.*?' + re.escape(END) + r'\n?', '', h, flags=re.S)
    title = re.search(r'<title>(.*?)</title>', h, re.S).group(1).strip()
    desc = re.search(r'<meta name="description" content="([^"]*)"', h).group(1)
    url = SITE + path
    block = f'''{START}
<link rel="canonical" href="{url}"/>
<meta name="robots" content="index, follow"/>
<meta property="og:type" content="website"/>
<meta property="og:site_name" content="Tidal Tech Solutions"/>
<meta property="og:title" content="{title}"/>
<meta property="og:description" content="{desc}"/>
<meta property="og:url" content="{url}"/>
<meta property="og:image" content="{LOGO}"/>
<meta property="og:locale" content="en_ZA"/>
<script type="application/ld+json">{json.dumps({"@context": "https://schema.org", "@graph": graph}, ensure_ascii=False)}</script>
{END}
'''
    h = h.replace('</head>', block + '</head>', 1)
    p.write_text(h, encoding='utf-8')
    print('updated', fn, '->', url)
today = datetime.date.today().isoformat()
urls = [('/', '1.0'), ('/appointly', '0.9'), ('/office-buddy', '0.9'), ('/contact', '0.7')]
sm = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + ''.join(
    f'  <url><loc>{SITE}{u}</loc><lastmod>{today}</lastmod><priority>{pr}</priority></url>\n' for u, pr in urls) + '</urlset>\n'
pathlib.Path('sitemap.xml').write_text(sm)
pathlib.Path('robots.txt').write_text(f'User-agent: *\nAllow: /\nDisallow: /email/\nAllow: /email/*.png\n\nSitemap: {SITE}/sitemap.xml\n')
print('wrote sitemap.xml and robots.txt')
