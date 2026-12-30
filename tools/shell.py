# 每一頁共用的外框（表頭、選單、頁尾、語言切換、hreflang）。build-catmap.py 和 build-play.py 都用這支
import html, json, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'content', 'play'))
from games import UI
URL = 'https://pocketjoystudio.com/catmap/'; V = '2026123110'
esc = lambda s: html.escape(s, quote=True)
from opencc import OpenCC
_cc = OpenCC('tw2sp')
FIX = {'莉亚和阿丽莎': '莉亚和阿丽莎', '計算機': '计算机', '信息': '消息'}
def hans(x):
    if isinstance(x, str): return _cc.convert(x).replace('牠', '它')
    if isinstance(x, dict): return {k: hans(v) for k, v in x.items()}
    if isinstance(x, (list, tuple)): return type(x)(hans(v) for v in x)
    return x
UI['zh-hans'] = {**hans(UI['zh']), 'lang': 'zh-Hans', 'loc': 'zh_CN', 'own': '简体中文'}
LANGS = ['zh', 'zh-hans', 'en', 'ja', 'ko']
PRE = {l: '' if l == 'zh' else l + '/' for l in LANGS}
FONT = {'zh': 'Huninn', 'ja': 'Huninn', 'en': 'Huninn', 'ko': 'Huninn&family=Jua', 'zh-hans': 'Huninn&family=ZCOOL+KuaiLe'}
ld_js = lambda x: '<script type="application/ld+json">' + json.dumps(x, ensure_ascii=False).replace('<', '\\u003c') + '</script>'

def page(root, path, title, desc, main, lang='zh', alts=None, ld=(), robots='', og=URL + 'og.jpg?v=2', typ='article', active='', play=False, scripts='', wide=''):
    """path 不含語言前綴；alts = {語言: 路徑（不含前綴）}，有哪些語言版本"""
    U = UI[lang]; full = PRE[lang] + path; up = '../' * full.count('/') or './'; home = up + PRE[lang]
    if lang in ('zh', 'zh-hans'):
        nav = [('map', up, U['map']), ('play', home + 'play/', U['play']), ('articles', up + 'articles/' if lang == 'zh' else home + 'play/#read', U['art'])] + ([('letter', up + 'letter/', '貓咪明信片')] if lang == 'zh' else [])
        foot = [(up, U['foot']), (home + 'play/', U['play'])] + ([(up + 'articles/', '全部文章'), (up + 'letter/', '貓咪明信片'), (up + 'partner/', '合作')] if lang == 'zh' else [])
    else:
        nav = [('home', home, U['play']), ('read', home + '#read', U['art']), ('map', up, U['map'])]; foot = [(up, U['foot']), (home, U['play'])]
    foot += [(up + 'privacy/', U['priv']), ('https://pocketjoystudio.com/', 'Pocket Joy Studio')]
    alts = alts or {}; hl = ''.join(f'<link rel="alternate" hreflang="{UI[l]["lang"].replace("-TW", "")}" href="{URL}{PRE[l]}{p}">\n' for l, p in alts.items())
    if len(alts) > 1: hl += f'<link rel="alternate" hreflang="x-default" href="{URL}{PRE["en"] if "en" in alts else ""}{alts.get("en", alts.get("zh", path))}">\n'
    langs = '<ul class="langs">' + ''.join(f'<li><a href="{up}{PRE[l]}{alts[l]}" lang="{UI[l]["lang"]}" hreflang="{UI[l]["lang"]}"{" aria-current=true" if l == lang else ""}>{UI[l]["own"]}</a></li>' for l in LANGS if l in alts) + '</ul>' if len(alts) > 1 else ''
    out = f'''<!DOCTYPE html>
<html lang="{U['lang']}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>{esc(title)}</title>
<meta name="description" content="{esc(desc)}">
<meta name="robots" content="{robots or 'max-image-preview:large'}">
<link rel="canonical" href="{URL}{full}">
{hl}<link rel="icon" href="{up}../assets/img/favicon.png">
<link rel="manifest" href="{up}games/app-{lang}.webmanifest">
<link rel="apple-touch-icon" href="{up}games/icon-180.png">
<meta property="og:type" content="{typ}">
<meta property="og:site_name" content="{esc(U['site'])}">
<meta property="og:title" content="{esc(title.split('｜莉亞')[0])}">
<meta property="og:description" content="{esc(desc)}">
<meta property="og:image" content="{og}">
<meta property="og:url" content="{URL}{full}">
<meta property="og:locale" content="{U['loc']}">
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#fff3dc">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family={FONT[lang]}&display=swap" rel="stylesheet">
<link rel="stylesheet" href="{up}p.css?v={V}">
{f'<link rel="stylesheet" href="{up}games/play.css?v={V}">' if play else ''}
{chr(10).join(ld_js(x) for x in ld)}
</head>
<body>
<a class="skip" href="#main">{ {'en': 'Skip to content', 'ja': '本文へ', 'ko': '본문으로'}.get(lang, '跳到內文') }</a>
<header class="top"><a class="logo" href="{home if lang not in ('zh', 'zh-hans') else up}"><img src="{up}img/pair.webp?v=2" alt="" width="58" height="40"><span>{esc(U['site'])}</span></a><nav aria-label="{ {'en': 'Main', 'ja': 'メニュー', 'ko': '메뉴'}.get(lang, '主選單') }">{''.join(f'<a href="{h}"{" aria-current=page" if a == active else ""}>{esc(t)}</a>' for a, h, t in nav)}</nav></header>
<main id="main"{wide}>
{main}
</main>
<footer>{langs}<p>{''.join(f'<a href="{h}">{esc(t)}</a>' for h, t in foot)}</p><p>© 2026 Pocket Joy Studio</p></footer>
<script src="{up}p.js?v={V}" defer></script>
{scripts}
</body>
</html>
'''
    d = f'{root}/catmap/{full}'; os.makedirs(d, exist_ok=True); open(d + 'index.html', 'w', encoding='utf-8').write(out); return URL + full

def talk(up, who, name, text):
    a = who == 'a'; return f'<div class="sy{" a" if a else ""}"><img src="{up}games/{"alisa" if a else "liya"}-s.webp" alt="{esc(name)}" width="58" height="58" loading="lazy"><p>{esc(text)}</p></div>'
