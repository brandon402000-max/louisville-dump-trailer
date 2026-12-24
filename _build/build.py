import re, os, shutil, html
SRC = open('/home/claude/louisville-dump-trailer/index.html').read()
OUT = '/home/claude/ldt-site'
shutil.rmtree(OUT, ignore_errors=True); os.makedirs(OUT)
DOMAIN = 'https://louisvilledumptrailer.com'
PHONE_DISP, PHONE_TEL = '(502) 264-8454', '+15022648454'
EMAIL = 'quotes@louisvilledumptrailer.com'

s = SRC
# drop artifact-only pieces
s = re.sub(r'<meta name="claude:search"[^>]*>\n', '', s)
s = re.sub(r'<script type="module">const h=self\.claude.*?</script>\n', '', s, flags=re.S)
# header phone
s = s.replace('<a class="cta" href="#quote">Get my price</a>',
  f'<div class="hdr"><a class="tel" href="tel:{PHONE_TEL}">{PHONE_DISP}</a><a class="cta" href="#quote">Get my price</a></div>')
s = s.replace('.stripe{height:16px', '.hdr{display:flex;gap:14px;align-items:center;flex-wrap:wrap}.top a.tel{color:var(--paper);font-weight:700;text-decoration:none;font-size:18px}\n.stripe{height:16px')
# form -> FormSubmit
s = s.replace('<form id="quoteForm" novalidate>',
  f'<form id="quoteForm" action="https://formsubmit.co/{EMAIL}" method="POST">\n'
  '        <input type="hidden" name="_subject" value="New dump trailer request: __TOWN__">\n'
  '        <input type="hidden" name="_template" value="table">\n'
  '        <input type="hidden" name="_captcha" value="false">\n'
  f'        <input type="hidden" name="_next" value="{DOMAIN}/thanks.html">\n'
  '        <input type="hidden" name="page" value="__PAGE__">\n'
  '        <input type="text" name="_honey" style="display:none" tabindex="-1" autocomplete="off">')
s = s.replace('A local provider calls you back with a price and a drop-off time.',
  f'You get a call back with a price and a drop-off time. Or call {PHONE_DISP}.')
# submit script: simple validation only, then let it post
s = re.sub(r"<script>\ndocument\.getElementById\('quoteForm'\).*?</script>\n", '''<script>
document.getElementById('quoteForm').addEventListener('submit',function(e){
  var need=['fName','fPhone','fTown'].filter(function(id){return !document.getElementById(id).value.trim()});
  if(need.length){e.preventDefault();document.getElementById('formNote').textContent='Add your name, phone and town so a price can be sent back.';document.getElementById(need[0]).focus()}
});
</script>
''', s, flags=re.S)
# footer
s = s.replace('<p><strong>Louisville Dump Trailer</strong></p>',
  f'<p><strong>Louisville Dump Trailer</strong> &middot; <a href="tel:{PHONE_TEL}">{PHONE_DISP}</a></p>')
assert 'formsubmit.co' in s and 'claude.hot' not in s and PHONE_DISP in s and 'Draft preview' not in s

TOWNS = [('Louisville','KY','Jefferson County'),('Jeffersontown','KY','Jefferson County'),('St. Matthews','KY','Jefferson County'),
 ('Shively','KY','Jefferson County'),('Okolona','KY','Jefferson County'),('Fern Creek','KY','Jefferson County'),
 ('Valley Station','KY','Jefferson County'),('Middletown','KY','Jefferson County'),('Shepherdsville','KY','Bullitt County'),
 ('Mt. Washington','KY','Bullitt County'),('La Grange','KY','Oldham County'),('New Albany','IN','Floyd County'),
 ('Jeffersonville','IN','Clark County'),('Clarksville','IN','Clark County'),('Sellersburg','IN','Clark County'),
 ('Floyds Knobs','IN','Floyd County'),('Georgetown','IN','Floyd County'),('Corydon','IN','Harrison County')]
slug = lambda t: 'dump-trailer-rental-' + re.sub(r'[^a-z]+','-',t.lower()).strip('-')

def page(title, desc, h1, lead, path, town_label, prefill=''):
    p = s.replace('<title>Louisville Dump Trailer</title>',
      f'<title>{html.escape(title)}</title>\n<meta name="description" content="{html.escape(desc)}">\n<link rel="canonical" href="{DOMAIN}/{path}">')
    p = p.replace('<h1>Dump trailer <em>dropped in your driveway.</em></h1>', h1)
    p = p.replace('You fill it. It gets hauled off. Serving Louisville and Southern Indiana.', lead)
    p = p.replace('__TOWN__', town_label).replace('__PAGE__', path or 'home')
    if prefill:
        p = p.replace('<input id="fTown" name="town"', f'<input id="fTown" name="town" value="{html.escape(prefill)}"')
    # link town chips
    for t,st,_ in TOWNS:
        p = p.replace(f'<li>{t}</li>', f'<li><a href="/{slug(t)}.html">{t}</a></li>')
    p = p.replace('<div class="brand">Louisville <span>Dump Trailer</span></div>', '<a class="brand" href="/" style="text-decoration:none;color:inherit">Louisville <span>Dump Trailer</span></a>')
    return p

home = page('Louisville Dump Trailer Rental | Dropped Off and Hauled Away',
  'Dump trailer rental in Louisville, KY and Southern Indiana. Dropped in your driveway, you fill it, it gets hauled off. Get a price in 30 seconds.',
  '<h1>Dump trailer <em>dropped in your driveway.</em></h1>',
  'You fill it. It gets hauled off. Serving Louisville and Southern Indiana.', '', 'Louisville area')
open(f'{OUT}/index.html','w').write(home)
urls = ['']
for t,st,county in TOWNS:
    path = slug(t)+'.html'
    p = page(f'Dump Trailer Rental {t}, {st} | Louisville Dump Trailer',
      f'Dump trailer rental in {t}, {st}. Dropped off in {county}, you fill it, it gets hauled away. Get a price in 30 seconds or call {PHONE_DISP}.',
      f'<h1>Dump trailer rental <em>in {t}, {st}.</em></h1>',
      f'Dropped in your driveway in {t}. You fill it. It gets hauled off. Serving all of {county}.',
      path, f'{t}, {st}', f'{t}, {st}')
    open(f'{OUT}/{path}','w').write(p); urls.append(path)

thanks = re.sub(r'<section class="hero">.*?</footer>', f'''<section class="hero"><div class="wrap" style="display:block">
<h1>Got it. <em>Thanks.</em></h1>
<p class="lead" style="max-width:40ch">Your request is in. You will get a call back with a price and a drop-off time. Need it sooner? Call <a href="tel:{PHONE_TEL}">{PHONE_DISP}</a>.</p>
<p style="margin-top:22px"><a href="/">Back to the home page</a></p></div></section>''', home, flags=re.S)
thanks = thanks.replace('<link rel="canonical" href="'+DOMAIN+'/">', '<meta name="robots" content="noindex">')
open(f'{OUT}/thanks.html','w').write(thanks)
open(f'{OUT}/CNAME','w').write('louisvilledumptrailer.com\n')
open(f'{OUT}/robots.txt','w').write(f'User-agent: *\nAllow: /\nSitemap: {DOMAIN}/sitemap.xml\n')
open(f'{OUT}/sitemap.xml','w').write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'+''.join(f'  <url><loc>{DOMAIN}/{u}</loc></url>\n' for u in urls)+'</urlset>\n')
open(f'{OUT}/.nojekyll','w').write('')
print(len(os.listdir(OUT)), 'files')
