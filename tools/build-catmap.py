#!/usr/bin/env python3
# 把貓咪地圖的文章做成一篇一頁：python3 tools/build-catmap.py ../pocketjoystudio-site
# 讀 content/letters/（明信片網頁版）、catmap/articles.json（內文）和 articles-meta.js（標題、分類、說明、地點），寫 catmap/<文章>/、articles/、letter/、letter/<期>/、partner/、privacy/，更新 sitemap.xml。
# OPEN 是查證過、開放給 Google 的文章；其他的先放 noindex，查完一篇就加進來再跑一次。
import json, re, sys, os, html
from datetime import date
ROOT = sys.argv[1].rstrip('/'); C = ROOT + '/catmap'; URL = 'https://pocketjoystudio.com/catmap/'; TODAY = date.today().isoformat()
OPEN = {k: '2026-12-30' for k in ['houtong-cat-village', 'japan-cat-spots', 'tashirojima-cat-island', 'cat-days-around-the-world', 'cat-litter-types',
        'night-shift-feeder', 'renting-with-cats', 'new-cat-checklist', 'ragdoll-cat', 'british-shorthair',
        'cat-care-when-traveling', 'maneki-neko-legend', 'mixed-breed-cats', 'cat-scratcher-guide']}
OPEN.update({   # 之後開放或大改的文章，一篇一行：'文章代號': '日期'（日期會寫進網站地圖）
})
LET = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'content', 'letters')   # 寄過的明信片網頁版：1.html、2.html…，第一行註解是「地點|標題|文章代號」
A = json.load(open(C + '/articles.json', encoding='utf-8'))
ms = open(C + '/articles-meta.js', encoding='utf-8').read(); D = json.JSONDecoder()
META = D.raw_decode(ms[ms.index('ART_META=') + 9:])[0]; SPOTS = D.raw_decode(ms[ms.index('SPOTS=') + 6:])[0]
w = open(C + '/world.js', encoding='utf-8').read(); BREEDS = D.raw_decode(w[w.index('BREEDS=') + 7:])[0]
data = open(C + '/data.js', encoding='utf-8').read()
# 重寫過的文章在 content/zh/<文章>.html：第一行「標題|說明|分類|分鐘」，L> 是莉亞說話、A> 是阿麗莎說話。先編進 articles.json 和 articles-meta.js，地圖也會一起更新
ZH = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'content', 'zh')
def bubble(m): a = m.group(1) == 'A'; return f'<div class="sy{" a" if a else ""}"><img src="games/{"alisa" if a else "liya"}-s.webp" alt="{"阿麗莎" if a else "莉亞"}" width="58" height="58" loading="lazy"><p>{m.group(2)}</p></div>'
for f in sorted(os.listdir(ZH)):
    t = open(f'{ZH}/{f}', encoding='utf-8').read(); m = re.match(r'<!--\s*(.*?)\|(.*?)\|(\w+)\|(\d+)\s*-->\n', t); k = f[:-5]
    A[k] = re.sub(r'^([LA])> (.*)$', bubble, t[m.end():].strip(), flags=re.M); META[k] = [m.group(1), m.group(3), m.group(2), int(m.group(4))]
json.dump(A, open(C + '/articles.json', 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
_i = ms.index('ART_META=') + 9; _n = D.raw_decode(ms[_i:])[1]; open(C + '/articles-meta.js', 'w', encoding='utf-8').write(ms[:_i] + json.dumps(META, ensure_ascii=False, separators=(',', ':')) + ms[_i + _n:])
CAT = {'places': '貓咪景點', 'supplies': '養貓好物', 'life': '養貓日常', 'breeds': '貓咪品種', 'stories': '故事與傳說'}
has = lambda n: n and os.path.exists(f'{C}/img/{n}.webp')
ART, ONMAP = {}, set()
for k, s in SPOTS.items(): ART[k] = s[3]; ONMAP.add(k)
for m in re.finditer(r"^\['([\w-]+)',.*?'([\w-]+)','([\w-]+)'\],?$", data, re.M):
    if m.group(3) in META: ART.setdefault(m.group(3), m.group(2)); ONMAP.add(m.group(3))
for b in BREEDS:
    if b[6]: ART.setdefault(b[6], b[7])
ART.update({'ragdoll-cat': 'boat', 'cat-litter-types': 'la_litter', 'cat-days-around-the-world': 'catday' if has('s_catday') else 'hero', 'night-shift-feeder': 'night' if has('s_night') else 'catcafe', 'renting-with-cats': 'taiwan', 'new-cat-checklist': 'la_box', 'british-shorthair': 'la_british', 'mixed-breed-cats': 'la_street', 'japan-cat-spots': 'gotokuji',
            'cat-care-when-traveling': 'la_trip', 'maneki-neko-legend': 'asakusa', 'mixed-breed-cats': 'la_street', 'cat-scratcher-guide': 'la_scratch'})
sc = lambda n: 's_' + n if has('s_' + n) else n          # 有畫成場景的地方就用場景
_m = open(f'{C}/map.js', encoding='utf-8').read(); _l = ' '.join(sorted(f[2:-5] for f in os.listdir(f'{C}/img') if f.startswith('s_')))   # 地圖也要知道哪些地方有場景
open(f'{C}/map.js', 'w', encoding='utf-8').write(re.sub(r"const SCN=new Set\('[^']*'", f"const SCN=new Set('{_l}'", _m))
full = lambda n: ' full' if n.startswith(('s_', 'g_')) else ''
art = lambda k: sc(ART[k]) if has(ART.get(k)) or has('s_' + (ART.get(k) or '')) else 'pair'
esc = lambda s: html.escape(s, quote=True)

def h1(t):
    m = re.match(r'(.+?)(：|？)(.+)', t)
    if not m: return esc(t)
    return esc(m[1]) + ('？' if m[2] == '？' else '<span class="vh">：</span>') + f'<small>{esc(m[3])}</small>'

def size(n):
    from PIL import Image
    return Image.open(f'{C}/img/{n}.webp').size

def body(k):
    s = A[k]
    s = re.sub(r'<(/?)h4>', r'<\1h3>', s.replace('<h3>', '<h2>').replace('</h3>', '</h2>')) if '<h3>' in s else s
    s = re.sub(r'<a href="#" data-art="([\w-]+)">', r'<a href="../\1/">', s).replace('src="img/', 'src="../img/').replace('src="games/', 'src="../games/')
    s = re.sub(r'href="(pet|cat-age|passport)/"', r'href="../\1/"', s)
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

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import shell
from shell import hans, PRE, esc, talk
json.dump(list(OPEN), open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'open.json'), 'w'))
WORLD = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'content', 'world')
import widgets, passport as PP, games as GM
WID = {**widgets.W, 'zh-hans': hans(widgets.W['zh'])}
def scripts(s, up, l='zh'):   # 文章裡有 data-w 的才載入小互動
    ks = re.findall(r'data-w="(\w+)"', s)
    if not ks: return ''
    t = {'up': up, 'alisa': PP.T['zh']['alisa'], 'w': {k: WID[l][k] for k in ks}}
    return '<script type="application/json" id="t">' + json.dumps(hans(t) if l == 'zh-hans' else t, ensure_ascii=False, separators=(',', ':')).replace('<', '\\u003c') + '</script>' + ''.join(f'<script src="{up}games/{x}.js?v={shell.V}" defer></script>' for x in ('play', 'w'))
def also(up):   # 文章底下的遊戲入口
    im = lambda n: f'<img src="{up}{n}" alt="" loading="lazy">'
    return f'<h2>休息一下，玩一個</h2><ul class="list">' + ''.join(f'<li><a href="{up}{p}"><span class="im">{im(i)}</span><b>{t}</b><small>{d}</small></a></li>' for p, i, t, d in [('where/', 'img/g_post.webp?v=2', '她們今天在哪裡？', '每天一題，看圖猜國家'), ('can-cats-eat/', 'img/g_eat.webp?v=2', '貓可以吃這個嗎？', '打字就查得到'), ('choir/', 'img/la_choir.webp?v=2', '貓咪合唱團', '寄一張喵喵唱的生日卡'), ('work-cat/', 'img/g_work.webp?v=2', '你上班是哪一種貓？', '八題，領一張貓咪員工證')]) + '</ul>'
APPS = {   # 文章代號: (圖示, 連結, 一句話, 說明)。只放真的用得到的那一個
    'night-shift-feeder': ('meowshift', 'https://meowshift.pocketjoystudio.com/?from=catmap', '鬧鐘跟著班表走，上大夜那天，早上不會亂叫你。', '「喵的，又要上班了」是我們做的班表 App。前七天完整功能免費體驗，不用先付款。'),
    'new-cat-checklist': ('remindcat', 'https://remindcat.pocketjoystudio.com/?from=catmap', '打疫苗、驅蟲、買貓砂的日子，讓它提醒你。', '「喵！別忘了！」是我們做的提醒 App。'),
}
def appcard(k):
    if k not in APPS: return ''
    i, h, b, t = APPS[k]; return f'<a class="app wk" href="{h}" target="_blank" rel="noopener" data-e="app"><img src="../../assets/icons/{i}.webp" alt="" width="54" height="54" loading="lazy"><span><b>{b}</b><small>{t}</small><u>看看這個 App</u></span></a>'
def alts(k): return {'zh': f'{k}/', **({'zh-hans': f'{k}/'} if k in OPEN else {}), **{l: f'{k}/' for l in ('en', 'ja', 'ko') if os.path.exists(f'{WORLD}/{l}/{k}.html')}}
def page(path, title, desc, main, ld=(), robots='', og=URL + 'og.jpg?v=2', typ='article', up='../', active='', play=False, alts=None, scripts=''):
    shell.page(ROOT, path, title, desc, main, 'zh', alts, ld, robots, og, typ, active, play, scripts)

def signup(up, frm, h='每週一張貓咪明信片', see=True):
    return f'''<section class="post" aria-labelledby="lt"><div class="pt"><h2 id="lt">{h}</h2><p>莉亞寫信，阿麗莎蓋章。一個有貓的地方、一個貓故事，一週最多一封。{f' <a href="{up}letter/1/">先看第 1 張</a>' if see else ""}</p>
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
<div class="hero{full(i)}"><img src="../img/{i}.webp?v=2" alt="{esc('插畫：莉亞和阿麗莎' if not i.startswith(('br_', 'la_')) else '插畫：' + re.split('[：？]|個性', title)[0])}" width="{W}" height="{H}" fetchpriority="high">{mapb}</div>
{tocs}
<article>
{s}
</article>
{appcard(k)}
<div class="share"><span>傳給也愛貓的人</span><a class="btn" href="https://social-plugins.line.me/lineit/share?url={u}%3Ffrom%3Dline" target="_blank" rel="noopener" data-e="share">LINE</a><a class="btn" href="https://www.facebook.com/sharer/sharer.php?u={u}%3Ffrom%3Dfacebook" target="_blank" rel="noopener" data-e="share">Facebook</a><a class="btn" href="https://www.threads.com/intent/post?text={esc(title.split('：')[0])}%20{u}%3Ffrom%3Dthreads" target="_blank" rel="noopener" data-e="share">Threads</a><button class="btn" data-copy="{u}">複製連結</button></div>
{signup('../', k)}
<h2 class="rl">接著看</h2><ul class="list">{''.join(card(x, '../') for x in rel)}</ul>'''
    main = main.replace('<h2 class="rl">接著看</h2>', also('../') + '<h2 class="rl">接著看</h2>')
    page(f'{k}/', f'{title}｜莉亞和阿麗莎的世界地圖', desc, main, ld, '' if ok else 'noindex', og, play=True, alts=alts(k) if ok else None, scripts=scripts(s, '../'))
    if ok:   # 簡體版：同一篇轉字，連到簡體有的頁，其他連回繁體
        m2 = re.sub(r'<section class="post".*?</section>', '', main, flags=re.S); keep = set(OPEN) | {'passport', 'pet', 'cat-age', 'play', 'work-cat', 'where', 'can-cats-eat', 'choir'}
        m2 = re.sub(r'(href|src)="\.\./([^"]*)"', lambda m: m.group(0) if m.group(1) == 'href' and m.group(2).split('/')[0] in keep else f'{m.group(1)}="../../{m.group(2)}"', m2).replace(u, f'{URL}zh-hans/{k}/')
        shell.page(ROOT, f'{k}/', hans(f'{title}｜莉亞和阿麗莎的世界地圖'), hans(desc), hans(m2), 'zh-hans', alts(k), [{**ld[0], 'headline': hans(title), 'description': hans(desc), 'inLanguage': 'zh-Hans', 'mainEntityOfPage': f'{URL}zh-hans/{k}/'}], '', og, 'article', 'articles', True, scripts(s, '../../', 'zh-hans'))

groups = f'<h2>剛查證更新</h2><ul class="list">{"".join(card(k, "../") for k in OPEN)}</ul>' + ''.join(f'<h2 id="{c}">{n}</h2><ul class="names">{"".join(f"""<li><a href="../{k}/">{esc(META[k][0])}</a></li>""" for k in META if META[k][1] == c)}</ul>' for c, n in CAT.items())
page('articles/', '貓咪文章總覽：景點、品種、養貓日常和貓故事｜莉亞和阿麗莎的世界地圖', f'{len(META)} 篇貓咪文章：猴硐、日本貓島、貓砂怎麼選、租屋養貓、布偶和英短，還有世界各地的貓故事。', f'<h1>貓咪文章</h1><p class="lead">想出門看貓、想養貓、想聽故事，都在這裡。</p>{groups}{signup("../", "articles")}', typ='website', active='articles')
LETTERS = sorted((int(f[:-5]) for f in os.listdir(LET) if f[:-5].isdigit()), reverse=True)
def letter(n):
    t = open(f'{LET}/{n}.html', encoding='utf-8').read(); m = re.match(r'<!--\s*(.*?)\|(.*?)\|(.*?)\s*-->\n', t); return m.group(1), m.group(2), m.group(3), t[m.end():]
def sheet(n, up):
    w, t, k, _ = letter(n); i = art(k); W, H = size(i)
    return f'<li><a class="pc" href="{up}letter/{n}/"><span class="im"><img src="{up}img/{i}.webp?v=2" alt="" width="{W}" height="{H}" loading="lazy"></span><span class="tx"><small>第 {n} 張・{w}</small><b>{esc(t)}</b><u>翻過來看</u></span></a></li>'
page('letter/', '每週一張貓咪明信片｜莉亞和阿麗莎的世界地圖', '一週最多一封信：一個有貓的地方、一個貓故事、一張莉亞和阿麗莎的插畫。', f'''<h1 id="h">每週一張貓咪明信片</h1><p class="lead" id="ld">每封信有三樣東西：一個有貓的地方、一個你可能沒聽過的貓故事，還有一張莉亞和阿麗莎的插畫。</p>
<div id="ask"><div class="hero full"><img src="../img/g_mail.webp?v=2" alt="莉亞踮腳把信投進紅色郵筒，阿麗莎抱著一疊信坐在旁邊" width="900" height="619" fetchpriority="high"></div>{signup("../", "letter", "貼好郵票了，就差地址", False)}
<h2>明信片長這樣</h2><ul class="pcs">{"".join(sheet(n, "../") for n in LETTERS)}</ul>
<h2>訂之前想問的</h2><article><h3>會不會一直寄？</h3><p>不會。一週最多一封，沒東西好寫的那週就不寄。</p><h3>會有廣告嗎？</h3><p>現在沒有。以後有店家合作，會在旁邊寫「合作」，一封最多一個。</p><h3>怎麼取消？</h3><p>每封信最下面都有，按兩下就好，不用登入。</p></article></div>
<div id="act" hidden><button class="btn go big"></button><p class="says" role="status"></p></div>''', typ='website', active='letter')
for n in LETTERS:
    w, t, k, b = letter(n); i = art(k); W, H = size(i)
    page(f'letter/{n}/', f'{t}｜貓咪明信片第 {n} 張', f'第 {n} 張貓咪明信片，從{w}寄出。', f'''<p class="bc"><a href="../">貓咪明信片</a><span>›</span>第 {n} 張</p><h1>{esc(t)}</h1><p class="mt">從{w}寄出</p>
<div class="hero{full(i)}"><img src="../../img/{i}.webp?v=2" alt="插畫：莉亞和阿麗莎" width="{W}" height="{H}" fetchpriority="high"></div><article>{b}</article>{signup("../../", f"letter-{n}", "下一張直接寄給你", False)}''', og=f'{URL}og/{k}.jpg', up='../../', active='letter')
page('partner/', '跟莉亞和阿麗莎合作｜莉亞和阿麗莎的世界地圖', '有跟貓有關的店、品牌或景點？放上世界地圖、寫進貓咪明信片，或給讀者一組優惠。', f'''<h1>跟莉亞和阿麗莎合作</h1><p class="lead">你有跟貓有關的店、品牌或景點，想讓喜歡貓的人看到，就寫給我們。</p>
<article><h2>可以怎麼合作</h2>
<ul class="cards"><li><b>放上地圖</b><span>貓咖啡廳、貓旅宿、貓景點。給我們地址、營業時間和照片。</span></li><li><b>明信片裡的一段</b><span>每週寄給訂閱的人，一封最多放一個合作。</span></li><li><b>文章裡的一段</b><span>貓砂、貓抓板、餵食器、帶貓出門，放在跟你有關的那一篇。</span></li><li><b>給讀者的優惠</b><span>一組優惠碼或專屬連結，有賣出再算。</span></li></ul>
<h2>先跟你說清楚</h2>
<ul><li>這個網站 2026 年 12 月底才開張，來的人還不多。想看數字就問，我們給當時真正的數字。</li><li>合作的內容一定會寫「合作」，放在看得到的地方。</li><li>缺點也會寫。付了錢也不會改掉查證過的內容。</li><li>不接活體買賣、沒有根據的療效，和會傷到貓的東西。</li></ul>
<h2 id="write">寫給我們</h2></article>
<form class="ask" id="partner" novalidate><label>店名或品牌<input name="name" autocomplete="organization" maxlength="80" required></label><label>你的信箱<input name="email" type="email" autocomplete="email" inputmode="email" maxlength="200" required></label><label>網站或粉專（可以不填）<input name="url" maxlength="200" inputmode="url"></label><label>想怎麼合作<textarea name="text" rows="5" maxlength="1500" required></textarea></label><input name="website" tabindex="-1" autocomplete="off" class="hp" aria-hidden="true"><button class="btn go big">送出</button><p class="says" role="status">我們會回信到你填的信箱。</p></form>''', typ='website', og=URL + 'og.jpg?v=2')
priv = '''<h1>隱私權</h1><p class="lead">適用於貓咪世界地圖和這裡的文章、測驗、明信片。2026 年 12 月 30 日更新。</p><article>
<h2>你只是來逛</h2><p>我們只數次數：哪一天、哪一頁、從哪個網站點過來。沒有 cookie，不記你的 IP，也不知道你是誰。</p>
<h2>收藏和旅行護照</h2><p>只存在你自己的瀏覽器裡，我們看不到。在地圖左邊按「清除收藏和紀錄」就會刪掉。遊戲裡填的名字和最好成績也一樣，只留在你的手機上，分享圖也是在你的手機上畫的。</p>
<h2>訂貓咪明信片</h2><p>我們會存你的信箱、從哪一頁訂的、什麼時候確認，只用來寄明信片，不賣也不給別人。寄信用 Resend，名單放在 Supabase，兩家的伺服器都在國外。</p><p>每封信最下面都有取消連結，按了就不再寄。想連信箱一起刪掉，回信跟我們說就可以，你也可以要求查看或更正。</p>
<h2>寫合作信給我們</h2><p>我們會存你填的店名、信箱、網址和內容，只用來回信談合作。不想留了，回信說一聲就刪。</p>
<h2>連到別的網站</h2><p>文章會連到資料來源、照片出處和社群平台，那些網站有自己的規定。頁面的字型從 Google Fonts 載入，部分照片從 Wikimedia Commons 載入。</p>
<h2>聯絡我們</h2><p>由台灣的 Pocket Joy Studio 經營。有問題直接回覆任何一封明信片，或到 <a href="https://www.facebook.com/103532625202712" target="_blank" rel="noopener">Facebook 粉專</a>留言。</p></article>'''
page('privacy/', '隱私權｜莉亞和阿麗莎的世界地圖', '貓咪世界地圖怎麼處理你的資料：只數次數，不用 cookie；訂閱的信箱只用來寄明信片。', priv, typ='website')

sm = open(ROOT + '/sitemap.xml', encoding='utf-8').read(); sm = re.sub(r'  <url><loc>https://pocketjoystudio\.com/catmap/.*?</url>\n', '', sm)
rows = [(URL, TODAY), (URL + 'articles/', TODAY), (URL + 'letter/', TODAY)] + [(f'{URL}letter/{n}/', TODAY) for n in LETTERS] + [(URL + 'partner/', TODAY)] + [(f'{URL}{k}/', d) for k, d in OPEN.items()]
open(ROOT + '/sitemap.xml', 'w', encoding='utf-8').write(sm.replace('</urlset>', ''.join(f'  <url><loc>{u}</loc><lastmod>{d}</lastmod></url>\n' for u, d in rows) + '</urlset>'))
print(len(META), 'pages,', len(OPEN), 'open,', len(ONMAP), 'on map; no own art:', [k for k in META if art(k) == 'pair'])
