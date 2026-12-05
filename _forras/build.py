import os, re, shutil
SRC='/tmp/site/src.html'; OUT='/home/user/site2'
shutil.rmtree(OUT, ignore_errors=True); os.makedirs(OUT+'/img'); os.makedirs(OUT+'/blog')
s=open(SRC,encoding='utf-8').read()
s=s.replace("Ma már szinte kizárólag szintetikus, állati eredetű pézsmát a parfümipar nem használ.","A mai parfümökben szinte kizárólag szintetikus pézsmát használnak, állatit nem.")
for f in ['hero','emeer','yara','shiyaaka']: shutil.copy(f'/tmp/site/{f}.jpg', f'{OUT}/img/{f}.jpg')
css=re.search(r'<style>\n(.*?)</style>',s,re.S).group(1)
blogcss = open('/tmp/build/blog.css',encoding='utf-8').read()
open(OUT+'/style.css','w',encoding='utf-8').write(css+blogcss)
s=s.replace(re.search(r'<style>\n.*?</style>\n',s,re.S).group(0),'<link rel="stylesheet" href="style.css">\n',1)
s=s.replace('IMG_HERO','img/hero.jpg').replace('IMG_EMEER','img/emeer.jpg').replace('IMG_YARA','img/yara.jpg').replace('IMG_SHIY','img/shiyaaka.jpg')
s=s.replace('<a href="#kapcsolat">Kapcsolat</a>','<a href="blog/index.html">Blog</a><a href="#kapcsolat">Kapcsolat</a>',1)
# blog teaser before contact
teaser=open('/tmp/build/teaser.html',encoding='utf-8').read()
s=s.replace('<section class="band contact" id="kapcsolat">',teaser+'<section class="band contact" id="kapcsolat">',1)
open(OUT+'/index.html','w',encoding='utf-8').write(s)
# blog pages share header/footer
nav='''<nav><div class="wrap">
  <a class="brand" href="../index.html"><svg class="logo" viewBox="0 0 64 64" aria-hidden="true"><g fill="none" stroke="#e2c27d" stroke-width="2.6"><rect x="26" y="8" width="12" height="9" rx="2"/><rect x="14" y="19" width="36" height="38" rx="9"/></g><path d="M32 29l2 6 6 2-6 2-2 6-2-6-6-2 6-2z" fill="#e2c27d"/></svg>ParfumHázhoz</a>
  <div class="links"><a href="../index.html#robi">Robi</a><a href="../index.html#mibenmivan">Mi van bennük?</a><a href="index.html">Blog</a><a href="../index.html#kapcsolat">Kapcsolat</a></div>
</div></nav>'''
foot='''<section class="band contact"><div class="wrap">
  <h2>Kipróbálnád?</h2>
  <p class="muted" style="margin-top:18px">Előbb megszagolod, aztán döntesz. Hívj, vagy írj Messengeren, és visszük hozzád.</p>
  <a class="phone" href="tel:+36708574425">+36 70 857 4425</a>
  <div class="cta" style="margin:18px 0 0"><a class="btn ghost" href="https://www.facebook.com/profile.php?id=61596935532780" target="_blank" rel="noopener">Üzenet a Facebook-oldalon</a> <a class="btn" href="https://www.facebook.com/groups/1688618619537478" target="_blank" rel="noopener">Csatlakozz az Illatklubhoz</a></div>
  <p class="area">Budapest (Dél-Buda, a 31-es út és az M0 környéke) és egész Pest megye, hétvégén is.</p>
</div></section>
<footer>© 2026 ParfumHázhoz · A parfümbolt, ami hozzád jön. · <a href="tel:+36708574425">+36 70 857 4425</a> · <a href="https://www.facebook.com/groups/1688618619537478" target="_blank" rel="noopener">Illatklub (Facebook-csoport)</a> · <a href="../jogi.html">Impresszum és adatkezelés</a></footer>'''
def page(title,desc,body):
    return f'''<!DOCTYPE html>
<html lang="hu">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title} · ParfumHázhoz</title>
<meta name="description" content="{desc}">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Playfair+Display:ital,wght@0,500;0,700;1,500&family=Montserrat:wght@400;500;600&display=swap" rel="stylesheet">
<link rel="stylesheet" href="../style.css">
<link rel="icon" href="../favicon.svg" type="image/svg+xml">
<meta name="theme-color" content="#2b0f26">
</head>
<body>
{nav}
{body}
{foot}
</body>
</html>
'''
posts=[]
import json
for fn in sorted(os.listdir('/tmp/build/posts')):
    raw=open('/tmp/build/posts/'+fn,encoding='utf-8').read()
    meta,body=raw.split('\n---\n',1)
    m=json.loads(meta)
    art=f'''<article class="band post"><div class="wrap narrow">
<p class="crumb"><a href="index.html">Blog</a> · {m["date_hu"]} · {m["tag"]}</p>
<h1 class="ptitle">{m["title"]}</h1>
<p class="lede">{m["lede"]}</p>
{body}
</div></article>'''
    open(f'{OUT}/blog/{m["slug"]}.html','w',encoding='utf-8').write(page(m["title"],m["lede"],art))
    posts.append(m)
posts.sort(key=lambda m:m['date'],reverse=True)
cards=''.join(f'<a class="pcard" href="{m["slug"]}.html"><span class="pmeta">{m["date_hu"]} · {m["tag"]}</span><b>{m["title"]}</b><span>{m["lede"]}</span><span class="more">Elolvasom</span></a>' for m in posts)
idx=f'''<header class="band hero blog-hero"><div class="wrap">
<h1>Illatnapló</h1>
<p class="slogan">Hetente egy kis olvasnivaló a parfümök világából.</p>
<p class="sub">Illatanyagok, érdekességek, új illatok a kínálatunkban. Ellenőrzött tényekkel, túlzások nélkül.</p>
</div></header>
<section class="band"><div class="wrap"><div class="plist">{cards}</div></div></section>'''
open(OUT+'/blog/index.html','w',encoding='utf-8').write(page('Illatnapló','Hetente egy kis olvasnivaló a parfümök világából: illatanyagok, érdekességek, új illatok.',idx))
# teaser latest
latest=posts[0]
s=open(OUT+'/index.html',encoding='utf-8').read()
s=s.replace('LATEST_CARD',f'<a class="pcard" href="blog/{latest["slug"]}.html"><span class="pmeta">{latest["date_hu"]} · {latest["tag"]}</span><b>{latest["title"]}</b><span>{latest["lede"]}</span><span class="more">Elolvasom</span></a>')
open(OUT+'/index.html','w',encoding='utf-8').write(s)
# extras
import shutil as _sh
for f in ['favicon.svg','robots.txt','404.html','CNAME','.nojekyll','jogi.html']:
    _sh.copy('/tmp/build/extra/'+f, OUT+'/'+f)
urls=['https://parfumhazhoz.com/','https://parfumhazhoz.com/jogi.html','https://parfumhazhoz.com/blog/index.html']+[f'https://parfumhazhoz.com/blog/{m["slug"]}.html' for m in posts]
open(OUT+'/sitemap.xml','w').write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'+''.join(f'  <url><loc>{u}</loc></url>\n' for u in urls)+'</urlset>\n')
print('posts',len(posts))
