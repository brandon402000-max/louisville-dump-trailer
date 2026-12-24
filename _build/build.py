"""Builds the Louisville Dump Trailer site into OUT from template.html."""
import re, os, sys, json, html

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, '..')
T = open(os.path.join(HERE, 'template.html')).read()
DOMAIN = 'https://louisvilledumptrailer.com'
PHONE_DISP, PHONE_TEL = '(502) 264-8454', '+15022648454'

TOWNS = [('Louisville','KY','Jefferson County'),('Jeffersontown','KY','Jefferson County'),('St. Matthews','KY','Jefferson County'),
 ('Shively','KY','Jefferson County'),('Okolona','KY','Jefferson County'),('Fern Creek','KY','Jefferson County'),
 ('Valley Station','KY','Jefferson County'),('Middletown','KY','Jefferson County'),('Shepherdsville','KY','Bullitt County'),
 ('Mt. Washington','KY','Bullitt County'),('La Grange','KY','Oldham County'),('New Albany','IN','Floyd County'),
 ('Jeffersonville','IN','Clark County'),('Clarksville','IN','Clark County'),('Sellersburg','IN','Clark County'),
 ('Floyds Knobs','IN','Floyd County'),('Georgetown','IN','Floyd County'),('Corydon','IN','Harrison County')]
slug = lambda t: 'dump-trailer-rental-' + re.sub(r'[^a-z]+', '-', t.lower()).strip('-')

FAQ = [
 ('What can not go in the trailer?', 'Paint, solvents and chemicals, tires, batteries, propane tanks, fuel, asbestos and medical waste. Landfills turn these away. Ask on the call where to take them.'),
 ('Will it hurt my driveway?', 'A trailer sits on rubber tires, not steel rails, so it is easier on concrete and asphalt than a roll-off dumpster.'),
 ('Can I load concrete, dirt or rock?', 'Yes, but heavy material has a weight limit, so the trailer can not be filled to the top. A typical trailer takes about 3 yards of gravel or broken concrete, or 3 to 4 yards of dirt. Say what you are loading when you ask for a price and the quote will match the load.'),
 ('How long can I keep it?', 'Tell us how many days you need when you ask for your price. The rental length is set before drop-off, so there are no surprises.'),
 ('Do I need a permit?', 'Not on your own driveway or lot. If it has to sit on the street, your city may require a permit, so ask before drop-off.'),
]
faq_html = '\n'.join(f'        <div><h3>{html.escape(q)}</h3><p>{html.escape(a)}</p></div>' for q, a in FAQ)
towns_html = '      ' + ''.join(f'<li><a href="/{slug(t)}.html">{t}</a></li>' for t, _, _ in TOWNS)

def jsonld(area):
    return json.dumps([
      {"@context": "https://schema.org", "@type": "Service", "serviceType": "Dump trailer rental",
       "name": "Louisville Dump Trailer", "url": DOMAIN + "/",
       "provider": {"@type": "Organization", "name": "Louisville Dump Trailer", "telephone": PHONE_TEL, "url": DOMAIN + "/"},
       "areaServed": area},
      {"@context": "https://schema.org", "@type": "FAQPage",
       "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in FAQ]},
    ], separators=(',', ':'))

def page(title, desc, h1, lead, path, town_label, prefill, area, head_extra=None):
    p = T
    rep = {'{{TITLE}}': html.escape(title), '{{DESC}}': html.escape(desc),
           '{{HEAD_EXTRA}}': head_extra if head_extra is not None else f'<link rel="canonical" href="{DOMAIN}/{path}">',
           '{{H1}}': h1, '{{LEAD}}': lead, '{{TOWN_LABEL}}': html.escape(town_label), '{{PAGE}}': path or 'home',
           '{{PREFILL}}': html.escape(prefill), '{{FAQ_HTML}}': faq_html, '{{TOWNS_HTML}}': towns_html, '{{JSONLD}}': jsonld(area)}
    for k, v in rep.items():
        p = p.replace(k, v)
    assert '{{' not in p, re.findall(r'\{\{\w+\}\}', p)
    return p

all_area = [f'{t}, {s}' for t, s, _ in TOWNS]
home = page('Louisville Dump Trailer Rental | Dropped Off and Hauled Away',
  f'Dump trailer rental in Louisville, KY and Southern Indiana. Dropped in your driveway, you fill it, it gets hauled off. Call or text {PHONE_DISP} for a price.',
  '<h1>Dump trailer <em>dropped in your driveway.</em></h1>',
  'You fill it. It gets hauled off. Serving Louisville and Southern Indiana.', '', 'Louisville area', '', all_area)
open(f'{OUT}/index.html', 'w').write(home)
urls = ['']
for t, st, county in TOWNS:
    path = slug(t) + '.html'
    open(f'{OUT}/{path}', 'w').write(page(
      f'Dump Trailer Rental {t}, {st} | Louisville Dump Trailer',
      f'Dump trailer rental in {t}, {st}. Dropped off in {county}, you fill it, it gets hauled away. Call or text {PHONE_DISP} for a price.',
      f'<h1>Dump trailer rental <em>in {t}, {st}.</em></h1>',
      f'Dropped in your driveway in {t}. You fill it. It gets hauled off. Serving all of {county}.',
      path, f'{t}, {st}', f'{t}, {st}', [f'{t}, {st}', f'{county}, {st}']))
    urls.append(path)

thanks = page('Request received | Louisville Dump Trailer', 'Your dump trailer request is in.',
  '<h1>Got it. <em>Thanks.</em></h1>',
  f'Your request is in. You will get a call back with a price and a drop-off time. Need it sooner? Call or text <a href="tel:{PHONE_TEL}">{PHONE_DISP}</a>.',
  'thanks.html', 'thanks', '', all_area, head_extra='<meta name="robots" content="noindex">')
thanks = re.sub(r'<div class="h-form">.*?</div>\n    <div class="h-points">.*?</svg>\n    </div>', '<div class="h-points"><p><a href="/">Back to the home page</a></p></div>', thanks, flags=re.S)
thanks = re.sub(r'<script>\ndocument\.getElementById\(\'quoteForm\'\).*?</script>\n', '', thanks, flags=re.S)
thanks = thanks.replace('href="#quote"', 'href="/#quote"')
open(f'{OUT}/thanks.html', 'w').write(thanks)

notfound = thanks.replace('Request received | Louisville Dump Trailer', 'Page not found | Louisville Dump Trailer') \
  .replace('<h1>Got it. <em>Thanks.</em></h1>', '<h1>That page <em>is not here.</em></h1>') \
  .replace('Your request is in. You will get a call back with a price and a drop-off time. Need it sooner? Call', 'The link may be old. Head back to the home page, or call')
open(f'{OUT}/404.html', 'w').write(notfound)

open(f'{OUT}/CNAME', 'w').write('louisvilledumptrailer.com\n')
open(f'{OUT}/robots.txt', 'w').write(f'User-agent: *\nAllow: /\nSitemap: {DOMAIN}/sitemap.xml\n')
open(f'{OUT}/sitemap.xml', 'w').write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + ''.join(f'  <url><loc>{DOMAIN}/{u}</loc></url>\n' for u in urls) + '</urlset>\n')
open(f'{OUT}/.nojekyll', 'w').write('')
open(f'{OUT}/google8c56d00538b4f3ac.html', 'w').write('google-site-verification: google8c56d00538b4f3ac.html')  # Google Search Console ownership file, keep
open(f'{OUT}/favicon.svg', 'w').write('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64"><rect width="64" height="64" rx="8" fill="#17181A"/><rect x="8" y="22" width="40" height="16" fill="#F5B700"/><path d="M48 36h10" stroke="#F5B700" stroke-width="4" stroke-linecap="round"/><circle cx="22" cy="44" r="6" fill="#F5B700"/><circle cx="36" cy="44" r="6" fill="#F5B700"/></svg>\n')
print('built', len(urls) + 2, 'pages')
open(f'{OUT}/7c1e5a0b9d3f4e6a8b2c4d6e8f0a1b3c.txt', 'w').write('7c1e5a0b9d3f4e6a8b2c4d6e8f0a1b3c')  # IndexNow key file for Bing, keep
