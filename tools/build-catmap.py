#!/usr/bin/env python3
# 把貓咪地圖的文章做成一篇一頁：python3 tools/build-catmap.py ../pocketjoystudio-site
# 讀 catmap/articles.json（內文）和 articles-meta.js（標題、分類、說明、地點），寫 catmap/<文章>/、articles/、letter/、privacy/，更新 sitemap.xml。
# OPEN 是查證過、開放給 Google 的文章；其他的先放 noindex，查完一篇就加進來再跑一次。
import json, re, sys, os, html
from datetime import date
ROOT = sys.argv[1].rstrip('/'); C = ROOT + '/catmap'; URL = 'https://pocketjoystudio.com/catmap/'; TODAY = date.today().isoformat()
OPEN = {k: '2026-12-30' for k in ['houtong-cat-village', 'japan-cat-spots', 'tashirojima-cat-island', 'cat-days-around-the-world', 'cat-litter-types',
        'night-shift-feeder', 'renting-with-cats', 'new-cat-checklist', 'ragdoll-cat', 'british-shorthair']}
V = '2026123002'
A = json.load(open(C + '/articles.json', encoding='utf-8'))
ms = open(C + '/articles-meta.js', encoding='utf-8').read(); D = json.JSONDecoder()
META = D.raw_decode(ms[ms.index('ART_META=') + 9:])[0]; SPOTS = D.raw_decode(ms[ms.index('SPOTS=') + 6:])[0]
w = open(C + '/world.js', encoding='utf-8').read(); BREEDS = D.raw_decode(w[w.index('BREEDS=') + 7:])[0]
data = open(C + '/data.js', encoding='utf-8').read()
CAT = {'places': '貓咪景點', 'supplies': '養貓好物', 'life': '養貓日常', 'breeds': '貓咪品種', 'stories': '故事與傳說'}
has = lambda n: n and os.path.exists(f'{C}/img/{n}.webp')
ART, ONMAP = {}, set()
for k, s in SPOTS.items(): ART[k] = s[3]; ONMAP.add(k)
for m in re.finditer(r"^\['([\w-]+)',.*?'([\w-]+)','([\w-]+)'\],?$", data, re.M):
    if m.group(3) in META: ART.setdefault(m.group(3), m.group(2)); ONMAP.add(m.group(3))
for b in BREEDS:
    if b[6]: ART.setdefault(b[6], b[7])
ART.update({'ragdoll-cat': 'liya', 'cat-litter-types': 'liya', 'cat-days-around-the-world': 'hero', 'night-shift-feeder': 'catcafe', 'renting-with-cats': 'taiwan', 'new-cat-checklist': 'boat', 'japan-cat-spots': 'gotokuji'})
art = lambda k: ART[k] if has(ART.get(k)) else 'pair'
esc = lambda s: html.escape(s, quote=True)

def h1(t):
    a, m, b = t.partition('：'); return esc(a) + (f'<span class="vh">：</span><small>{esc(b)}</small>' if b else '')

def size(n):
    from PIL import Image
    return Image.open(f'{C}/img/{n}.webp').size

def body(k):
    s = A[k]
    s = re.sub(r'<(/?)h4>', r'<\1h3>', s.replace('<h3>', '<h2>').replace('</h3>', '</h2>')) if '<h3>' in s else s
    s = re.sub(r'<a href="#" data-art="([\w-]+)">', r'<a href="../\1/">', s).replace('src="img/', 'src="../img/')
    s = re.sub(r'<div><div></div>', '<div>', s)
    s = re.sub(r'<div>\s*(?=<div><h3>)', '<div class="cmp">', s)
    s = re.sub(r'<ul>\s*(?=<li><b>[^<]*</b><span>)', '<ul class="cards">', s)
    s = re.sub(r'<ol>\s*(?=<li><b>)', '<ol class="steps">', s)
    s = re.sub(r'<table>', '<div class="tb"><table>', s).replace('</table>', '</table></div>')
    s = re.sub(r'<p><strong>(Q：.*?)</strong>\s*(.*?)</p>', r'<h3>\1</h3><p>\2</p>', s, flags=re.S)
    qs = re.findall(r'<h2>Q\d+：', s)
    if qs: s = s.replace(qs[0], '<h2>大家常問</h2>\n' + qs[0], 1); s = re.sub(r'<h2>Q\d+：(.*?)</h2>', r'<h3>\1</h3>', s)
    s = re.sub(r'<h3>Q：', '<h3>', s)
    toc, n = [], [0]
    def h(m):
        n[0] += 1; toc.append((f's{n[0]}', re.sub('<[^>]+>', '', m.group(1)))); return f'<h2 id="s{n[0]}">{m.group(1)}</h2>'
    s = re.sub(r'<h2>(.*?)</h2>', h, s)
    s = re.sub(r'\n{2,}', '\n', s)
    return s, [t for t in toc if not re.match(r'Q\d', t[1]) and t[1] != '資料來源']

def page(path, title, desc, main, ld=(), robots='', og=URL + 'og.jpg?v=2', typ='article', up='../', active=''):
    nav = ''.join(f'<a href="{up}{h}"{" aria-current=page" if a == active else ""}>{t}</a>' for a, h, t in [('map', '', '打開地圖'), ('articles', 'articles/', '文章'), ('letter', 'letter/', '貓咪明信片')])
    out = f'''<!DOCTYPE html>
<html lang="zh-Hant-TW">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>{esc(title)}</title>
<meta name="description" content="{esc(desc)}">
{f'<meta name="robots" content="{robots}">' if robots else '<meta name="robots" content="max-image-preview:large">'}
<link rel="canonical" href="{URL}{path}">
<link rel="icon" href="{up}../assets/img/favicon.png">
<meta property="og:type" content="{typ}">
<meta property="og:site_name" content="莉亞和阿麗莎的世界地圖">
<meta property="og:title" content="{esc(title.split('｜')[0])}">
<meta property="og:description" content="{esc(desc)}">
<meta property="og:image" content="{og}">
<meta property="og:url" content="{URL}{path}">
<meta property="og:locale" content="zh_TW">
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#fff3dc">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Huninn&display=swap" rel="stylesheet">
<link rel="stylesheet" href="{up}p.css?v={V}">
{chr(10).join('<script type="application/ld+json">' + json.dumps(x, ensure_ascii=False).replace('<', chr(92) + 'u003c') + '</script>' for x in ld)}
</head>
<body>
<a class="skip" href="#main">跳到內文</a>
<header class="top"><a class="logo" href="{up}"><img src="{up}img/pair.webp?v=2" alt="" width="58" height="40"><span>莉亞和阿麗莎的世界地圖</span></a><nav aria-label="主選單">{nav}</nav></header>
<main id="main">
{main}
</main>
<footer><p><a href="{up}">世界地圖</a><a href="{up}articles/">全部文章</a><a href="{up}letter/">貓咪明信片</a><a href="{up}privacy/">隱私權</a><a href="https://pocketjoystudio.com/">Pocket Joy Studio</a></p><p>© 2026 Pocket Joy Studio</p></footer>
<script src="{up}p.js?v={V}" defer></script>
</body>
</html>
'''
    d = f'{C}/{path}'; os.makedirs(d, exist_ok=True); open(d + 'index.html', 'w', encoding='utf-8').write(out)

def signup(up, frm, h='每週一張貓咪明信片'):
    return f'''<section class="post" aria-labelledby="lt"><div class="pt"><h2 id="lt">{h}</h2><p>莉亞寫信，阿麗莎蓋章。一個有貓的地方、一個貓故事，一週最多一封。</p>
<form class="sub" data-from="{frm}" novalidate><label for="em">寄到哪個信箱</label><div><input id="em" name="email" type="email" autocomplete="email" inputmode="email" placeholder="you@example.com" required><button>寄給我</button></div><input name="website" tabindex="-1" autocomplete="off" class="hp" aria-hidden="true"><p class="says" role="status">隨時可以取消。<a href="{up}privacy/">信箱怎麼用</a></p></form></div><div class="stamp"><img src="{up}img/pair.webp?v=2" alt="" width="120" height="83" loading="lazy"><span>貓咪郵局</span></div></section>'''

def card(k, up):
    i = art(k); W, H = size(i)
    return f'<li><a href="{up}{k}/"><span class="im"><img src="{up}img/{i}.webp?v=2" alt="" width="{W}" height="{H}" loading="lazy"></span><b>{esc(META[k][0])}</b><small>{CAT[META[k][1]]}・{META[k][3]} 分鐘</small></a></li>'

for k, (title, cat, desc, mins) in META.items():
    s, toc = body(k); i = art(k); W, H = size(i); ok = k in OPEN; u = f'{URL}{k}/'
    same = [x for x in META if x != k and META[x][1] == cat]; rel = [x for x in same if x in OPEN] + [x for x in OPEN if x != k and x not in same] + same
    rel = list(dict.fromkeys(rel))[:4]
    mapb = f'<a class="btn go" href="../#@{k}" data-e="to_map">在地圖上看</a>' if k in ONMAP else ('<a class="btn go" href="../#!quiz" data-e="to_map">玩猜貓測驗</a>' if cat == 'breeds' else '<a class="btn go" href="../" data-e="to_map">打開貓咪地圖</a>')
    og = f'{URL}og/{k}.jpg' if os.path.exists(f'{C}/og/{k}.jpg') else URL + 'og.jpg?v=2'
    ld = [{'@context': 'https://schema.org', '@type': 'Article', 'headline': title, 'description': desc, 'inLanguage': 'zh-Hant-TW', 'datePublished': '2026-12-24', 'dateModified': OPEN.get(k, '2026-12-24'), 'image': og, 'mainEntityOfPage': u,
           'author': {'@type': 'Organization', 'name': '這群喵在幹嘛？', 'url': URL}, 'publisher': {'@type': 'Organization', 'name': 'Pocket Joy Studio', 'url': 'https://pocketjoystudio.com/'}},
          {'@context': 'https://schema.org', '@type': 'BreadcrumbList', 'itemListElement': [{'@type': 'ListItem', 'position': 1, 'name': '世界地圖', 'item': URL}, {'@type': 'ListItem', 'position': 2, 'name': '文章', 'item': URL + 'articles/'}, {'@type': 'ListItem', 'position': 3, 'name': title, 'item': u}]}]
    tocs = f'<details class="toc"{" open" if len(toc) > 5 else ""}><summary>這篇在講什麼</summary><ol>' + ''.join(f'<li><a href="#{a}">{t}</a></li>' for a, t in toc) + '</ol></details>' if len(toc) > 3 else ''
    main = f'''<p class="bc"><a href="../">世界地圖</a><span>›</span><a href="../articles/#{cat}">{CAT[cat]}</a></p>
<h1>{h1(title)}</h1>
<p class="lead">{esc(desc)}</p>
<p class="mt">{mins} 分鐘讀完{f'・{int(OPEN[k][:4])} 年 {int(OPEN[k][5:7])} 月 {int(OPEN[k][8:])} 日查證更新' if ok else ''}</p>
<div class="hero"><img src="../img/{i}.webp?v=2" alt="{esc('插畫：莉亞和阿麗莎' if not i.startswith('br_') else '插畫：' + title.split('個性')[0])}" width="{W}" height="{H}" fetchpriority="high">{mapb}</div>
{tocs}
<article>
{s}
</article>
<div class="share"><span>傳給也愛貓的人</span><a class="btn" href="https://social-plugins.line.me/lineit/share?url={u}%3Ffrom%3Dline" target="_blank" rel="noopener" data-e="share">LINE</a><a class="btn" href="https://www.facebook.com/sharer/sharer.php?u={u}%3Ffrom%3Dfacebook" target="_blank" rel="noopener" data-e="share">Facebook</a><a class="btn" href="https://www.threads.com/intent/post?text={esc(title.split('：')[0])}%20{u}%3Ffrom%3Dthreads" target="_blank" rel="noopener" data-e="share">Threads</a><button class="btn" data-copy="{u}">複製連結</button></div>
{signup('../', k)}
<h2 class="rl">接著看</h2><ul class="list">{''.join(card(x, '../') for x in rel)}</ul>'''
    page(f'{k}/', f'{title}｜莉亞和阿麗莎的世界地圖', desc, main, ld, '' if ok else 'noindex', og)

groups = f'<h2>剛查證更新</h2><ul class="list">{"".join(card(k, "../") for k in OPEN)}</ul>' + ''.join(f'<h2 id="{c}">{n}</h2><ul class="names">{"".join(f"""<li><a href="../{k}/">{esc(META[k][0])}</a></li>""" for k in META if META[k][1] == c)}</ul>' for c, n in CAT.items())
page('articles/', '貓咪文章總覽：景點、品種、養貓日常和貓故事｜莉亞和阿麗莎的世界地圖', f'{len(META)} 篇貓咪文章：猴硐、日本貓島、貓砂怎麼選、租屋養貓、布偶和英短，還有世界各地的貓故事。', f'<h1>貓咪文章</h1><p class="lead">想出門看貓、想養貓、想聽故事，都在這裡。</p>{groups}{signup("../", "articles")}', typ='website', active='articles')
page('letter/', '每週一張貓咪明信片｜莉亞和阿麗莎的世界地圖', '一週最多一封信：一個有貓的地方、一個貓故事、一張莉亞和阿麗莎的插畫。', f'<h1 id="h">每週一張貓咪明信片</h1><p class="lead" id="ld">每封信有三樣東西：一個有貓的地方、一個你可能沒聽過的貓故事，還有一張莉亞和阿麗莎的插畫。</p><div id="ask">{signup("../", "letter", "貼好郵票了，就差地址")}</div><div id="act" hidden><button class="btn go big"></button><p class="says" role="status"></p></div>', typ='website', active='letter')
priv = '''<h1>隱私權</h1><p class="lead">適用於貓咪世界地圖和這裡的文章、測驗、明信片。2026 年 12 月 30 日更新。</p><article>
<h2>你只是來逛</h2><p>我們只數次數：哪一天、哪一頁、從哪個網站點過來。沒有 cookie，不記你的 IP，也不知道你是誰。</p>
<h2>收藏和旅行護照</h2><p>只存在你自己的瀏覽器裡，我們看不到。在地圖左邊按「清除收藏和紀錄」就會刪掉。</p>
<h2>訂貓咪明信片</h2><p>我們會存你的信箱、從哪一頁訂的、什麼時候確認，只用來寄明信片，不賣也不給別人。寄信用 Resend，名單放在 Supabase，兩家的伺服器都在國外。</p><p>每封信最下面都有取消連結，按了就不再寄。想連信箱一起刪掉，回信跟我們說就可以，你也可以要求查看或更正。</p>
<h2>連到別的網站</h2><p>文章會連到資料來源、照片出處和社群平台，那些網站有自己的規定。頁面的字型從 Google Fonts 載入，部分照片從 Wikimedia Commons 載入。</p>
<h2>聯絡我們</h2><p>由台灣的 Pocket Joy Studio 經營。有問題直接回覆任何一封明信片，或到 <a href="https://www.facebook.com/103532625202712" target="_blank" rel="noopener">Facebook 粉專</a>留言。</p></article>'''
page('privacy/', '隱私權｜莉亞和阿麗莎的世界地圖', '貓咪世界地圖怎麼處理你的資料：只數次數，不用 cookie；訂閱的信箱只用來寄明信片。', priv, typ='website')

sm = open(ROOT + '/sitemap.xml', encoding='utf-8').read(); sm = re.sub(r'  <url><loc>https://pocketjoystudio\.com/catmap/.*?</url>\n', '', sm)
rows = [(URL, TODAY), (URL + 'articles/', TODAY), (URL + 'letter/', TODAY)] + [(f'{URL}{k}/', d) for k, d in OPEN.items()]
open(ROOT + '/sitemap.xml', 'w', encoding='utf-8').write(sm.replace('</urlset>', ''.join(f'  <url><loc>{u}</loc><lastmod>{d}</lastmod></url>\n' for u, d in rows) + '</urlset>'))
print(len(META), 'pages,', len(OPEN), 'open,', len(ONMAP), 'on map; no own art:', [k for k in META if art(k) == 'pair'])
