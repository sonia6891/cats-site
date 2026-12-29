#!/usr/bin/env python3
# 做「來玩」的每一頁：貓咪護照（含十二本結果頁）、摸貓挑戰、貓齡換算、各語言首頁和各語言文章。
#   python3 tools/build-play.py ../pocketjoystudio-site     （先跑 build-catmap.py 再跑這支；會接著補 sitemap.xml）
# 文字在 content/play/*.py，各語言文章在 content/world/<語言>/<文章>.html，遊戲程式在網站的 catmap/games/。
import json, os, re, sys
from datetime import date
ROOT = sys.argv[1].rstrip('/'); C = ROOT + '/catmap'; TODAY = date.today().isoformat(); HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); from shell import *; import passport as P, games as GM, widgets as WG
from PIL import Image
for D in (P.T, GM.PET, GM.AGE): D['zh-hans'] = hans(D['zh'])
size = lambda n: Image.open(f'{C}/img/{n}.webp').size
WORLD = f'{HERE}/../content/world'; have = lambda l, s: os.path.exists(f'{WORLD}/{l}/{s}.html')
OPEN = json.load(open(HERE + '/open.json')); made = []
def pic(up, n, extra=''): W, H = size(n); return f'<img src="{up}img/{n}.webp?v=2" alt="" width="{W}" height="{H}"{extra}>'
def data(t): return '<script type="application/json" id="t">' + json.dumps(t, ensure_ascii=False, separators=(',', ':')).replace('<', '\\u003c') + '</script>'
def js(up, *f): return ''.join(f'<script src="{up}games/{x}.js?v={V}" defer></script>' for x in ('play',) + f)
def ogp(k): return f'{URL}og/play/{k}.jpg' if os.path.exists(f'{C}/og/play/{k}.jpg') else URL + 'og.jpg?v=2'
def app(l, up): t = GM.AGE[l]['app']; return f'<a class="app" href="https://remindcat.pocketjoystudio.com/?from=catmap" target="_blank" rel="noopener" data-e="app"><img src="{up}../assets/icons/remindcat.webp" alt="" width="54" height="54" loading="lazy"><span>{esc(t)}</span></a>'
GAMES = [('passport/', 'sukjong', lambda l: P.T[l]['title']), ('pet/', None, lambda l: GM.PET[l]['title']), ('cat-age/', 'tl_sleeve', lambda l: GM.AGE[l]['title'])]
def games(l, up, skip=''):
    o = ''
    for p, n, t in GAMES:
        if p == skip: continue
        a, _, b = t(l).replace(': ', '：', 1).partition('：'); im = pic(up, n, ' loading="lazy"') if n else f'<img src="{up}games/alisa.webp" alt="" width="426" height="662" loading="lazy">'
        o += f'<li><a href="{up}{PRE[l]}{p}"><span class="im">{im}</span><b>{esc(a)}</b>{f"<small>{esc(b)}</small>" if b else ""}</a></li>'
    return f'<ul class="list">{o}</ul>'
for l in LANGS:
    U, T, up = UI[l], P.T[l], '../' * (1 + PRE[l].count('/')); alts = {x: 'passport/' for x in LANGS}; w = f' class="g"'
    cats = {k: dict(c=T['r'][k][0], j=T['r'][k][1], t=T['r'][k][2], d=T['r'][k][3], ban=T['r'][k][5], im=v[0], v=v[1], b=GM.BIAS[k], best=v[2], clash=v[3]) for k, v in P.CATS.items()}
    keep = {k: T[k] for k in ('friend', 'step', 'says', 'stamping', 'pass_', 'name', 'anon', 'nat', 'job', 'ban', 'granted', 'copied', 'hi', 'mid', 'lo', 'sharetext', 'h1')}
    def card(k, up2, lab=''): return f'<li><a href="{up2}{PRE[l]}passport/{k}/"><span class="im">{pic(up2, P.CATS[k][0], " loading=lazy")}</span><small>{esc(lab or cats[k]["c"])}</small><b>{esc(cats[k]["j"])}</b></a></li>'
    main = f'''<h1>{esc(T['h1'])}</h1><p class="lead">{esc(T['lead'])}</p>
<div class="desk" id="desk"><span class="sg" aria-hidden="true">{esc(T['pass_'])}</span><img src="{up}games/alisa.webp" alt="{esc(T['alisa'])}" width="426" height="662"><span class="bub" role="status">{esc(T['says'][1])}</span></div>
<div class="q" id="card"><div class="in"><p class="friend" id="friend" hidden></p><label>{esc(T['nick'])}<input type="text" id="nick" maxlength="16" autocomplete="off"></label><button class="btn go big" id="start">{esc(T['start'])}</button></div></div>
<h2>{esc(T['all'])}</h2><p>{esc(T['allp'])}</p><ul class="who">{''.join(card(k, up) for k in cats)}</ul>
<h2>{esc(U['more'])}</h2>{games(l, up, 'passport/')}'''
    ld = [{'@context': 'https://schema.org', '@type': 'Quiz', 'name': T['title'], 'description': T['desc'], 'inLanguage': U['lang'], 'url': f'{URL}{PRE[l]}passport/', 'isAccessibleForFree': True}]
    made.append(page(ROOT, 'passport/', T['title'], T['desc'], main, l, alts, ld, og=ogp(f'passport-{l}'), typ='website', active='play' if l[:2] == 'zh' else 'home', play=True, wide=w, scripts=data({**keep, 'cats': cats, 'q': T['q'], 'pts': P.PTS}) + js(up, 'passport')))
    up3 = up + '../'
    for k, (im, v, best, clash, art) in P.CATS.items():
        c, j, tag, d, ok, ban, fact, li, al = T['r'][k]
        st = f'{up3}{PRE[l]}{art}/' if l == 'zh' or have(l, art) or (l == 'zh-hans' and art in OPEN) else ''   # 有這個語言的文章才放連結
        main = f'''<h1 class="vh">{esc(T['rtitle'].format(j=j, c=c))}</h1>
<div class="pp"><div class="bar"><span>{esc(T['pass_'])}</span><span aria-hidden="true">🐾</span></div><div class="top2"><div class="ph">{pic(up3, im)}</div><dl><div><dt>{esc(T['name'])}</dt><dd id="nm">{esc(T['anon'])}</dd></div><div><dt>{esc(T['nat'])}</dt><dd>{esc(c)}</dd></div><div><dt>{esc(T['job'])}</dt><dd>{esc(j)}</dd></div></dl></div>
<p class="tag">{esc(tag)}</p><p class="ds">{esc(d)}</p><dl class="two"><div><dt>{esc(T['ok'])}</dt><dd>{esc(ok)}</dd></div><div><dt>{esc(T['ban'])}</dt><dd>{esc(ban)}</dd></div></dl><div class="st" aria-hidden="true">{esc(T['granted'])}<small>🐾 CAT</small></div></div>
{talk(up3, 'l', T['liya'], li)}{talk(up3, 'a', T['alisa'], al)}
<div class="vs" id="vs" hidden><p class="n">{esc(T['fit'])}</p><b></b><p class="x"></p><p class="m"></p></div>
<div class="acts" id="mineA" hidden><button class="btn go" id="save">{esc(T['save'])}</button><button class="btn" id="send">{esc(T['send'])}</button><a class="btn" href="../">{esc(T['again'])}</a></div>
<div class="acts" id="youA"><a class="btn go big" href="../?with={k}">{esc(T['you'])}</a></div>
<section class="fact"><h2>{esc(T['real'])}</h2><p>{esc(fact)}</p><a class="btn" href="{up3}#@{art}" data-e="to_map">{esc(T['onmap'])}</a>{f'<a class="btn" href="{st}">{esc(T["story"])}</a>' if st else ''}</section>
<ul class="who two2">{card(best, up3, T['best'])}{card(clash, up3, T['clash'])}</ul>
<h2>{esc(U['more'])}</h2>{games(l, up3, 'passport/')}'''
        made.append(page(ROOT, f'passport/{k}/', T['rtitle'].format(j=j, c=c) + (f'｜{T["h1"]}' if l != 'en' else ''), f'{tag} {d}'[:150], main, l, {x: f'passport/{k}/' for x in LANGS}, og=ogp(f'{k}-{l}'), active='play' if l[:2] == 'zh' else 'home', play=True, wide=w,
                         scripts=data({**keep, 'cats': cats, 'me': k, 'al': al, 'alisa': T['alisa'], 'up': up3, 'path': PRE[l] + 'passport'}) + js(up3, 'passport')))
    T = GM.PET[l]; keepp = {k: T[k] for k in T if k not in ('title', 'desc', 'why', 'whyt', 'src')}
    main = f'''<h1 id="h1">{esc(T['h1'])}</h1><p class="lead" id="ld">{esc(T['lead'])}</p>
<div class="yard" id="yard"><div class="rug"></div><div class="cat" id="cat" data-m="calm" role="img" aria-label="{esc(P.T[l]['alisa'])}"></div><div class="sec"><span id="sec" aria-live="off">0.0</span><small>{esc(T['sec'])}</small></div><div class="bst" id="bst"></div><div class="tip" id="tip" role="status"></div>
<svg class="claw" viewBox="0 0 400 540" preserveAspectRatio="none" fill="none" stroke="#c23f32" stroke-width="13" stroke-linecap="round" aria-hidden="true"><path d="M120 90q40 180 20 350"/><path d="M200 70q46 190 26 390"/><path d="M284 90q40 180 16 340"/></svg><button class="btn go big go" id="go">{esc(T['start'])}</button></div>
<div class="mini"><button class="btn" id="snd" aria-pressed="false">🔇 {esc(T['snd'])}</button><button class="btn" id="swap">{esc(T['swap'])}</button></div>
<div class="end" id="end" hidden role="status"><p id="endt"></p><b id="endb"></b><p id="endd"></p><div class="acts"><button class="btn go" id="send">{esc(T['send'])}</button><button class="btn" id="save">{esc(T['save'])}</button></div></div>
<section class="why"><h2>{esc(T['why'])}</h2>{''.join(f'<p>{esc(x)}</p>' for x in T['whyt'])}<p class="mt">{esc(T['src'])}: <a target="_blank" rel="noopener" href="https://agris.fao.org/search/zh/records/65debad20f3e94b9e5d0b2ca">Ellis et al., 2015</a>, <a target="_blank" rel="noopener" href="https://gwern.net/doc/cat/psychology/2002-soennichsen.pdf">Soennichsen &amp; Chamove, 2002</a>, <a target="_blank" rel="noopener" href="https://www.ntu.ac.uk/news/articles/2021/07/let-cats-decide-when-to-be-petted-to-avoid-them-becoming-hostile-and-increase-their-affection,-study-suggests">Nottingham Trent University, 2021</a></p></section>
<h2>{esc(U['more'])}</h2>{games(l, up, 'pet/')}'''
    made.append(page(ROOT, 'pet/', T['title'], T['desc'], main, l, {x: 'pet/' for x in LANGS}, [{'@context': 'https://schema.org', '@type': 'VideoGame', 'name': T['title'], 'description': T['desc'], 'inLanguage': U['lang'], 'gamePlatform': 'Web browser', 'applicationCategory': 'Game', 'operatingSystem': 'Any', 'offers': {'@type': 'Offer', 'price': 0, 'priceCurrency': 'USD'}}], og=ogp(f'pet-{l}'), typ='website', active='play' if l[:2] == 'zh' else 'home', play=True, wide=w, scripts=data({**keepp, 'up': up, 'path': PRE[l] + 'pet'}) + js(up, 'pet')))
    T = GM.AGE[l]; hum = lambda y: 15 if y == 1 else 24 + 4 * (y - 2)
    main = f'''<h1>{esc(T['h1'])}</h1><p class="lead">{esc(T['lead'])}</p>
<div class="age"><div class="pic"><img id="pic" src="{up}img/tl_jump.webp?v=2" alt=""></div><p class="big" id="big" aria-live="polite"></p><p class="stg"><b id="stb"></b><span id="std"></span></p>
<div class="rg"><label for="ag">{esc(T['slider'])}<output id="ago" for="ag"></output></label><input type="range" id="ag" min="1" max="44" value="25"></div>
<div class="rg"><label for="aw">{esc(T['away'])}<output id="awo" for="aw"></output></label><input type="range" id="aw" min="0" max="16" value="9"></div>
<div id="feelb"><p class="feel"><b id="feel"></b><br><span id="f2">{esc(T['feel2'])}</span></p></div>
<div class="in" style="margin-top:14px"><label>{esc(T['nm'])}<input type="text" id="nick" maxlength="14" autocomplete="off"></label></div><div class="acts"><button class="btn go" id="save">{esc(T['save'])}</button><button class="btn" id="send">{esc(T['send'])}</button></div></div>
{talk(up, 'l', P.T[l]['liya'], '').replace('<p></p>', '<p id="sl"></p>')}{talk(up, 'a', P.T[l]['alisa'], '').replace('<p></p>', '<p id="sa"></p>')}
{app(l, up)}
<article><h2>{esc(T['table'])}</h2><div class="tb"><table><thead><tr><th>{esc(T['c1'])}</th><th>{esc(T['c2'])}</th><th>{esc(T['c1'])}</th><th>{esc(T['c2'])}</th></tr></thead><tbody>{''.join(f"<tr><td>{T['yr'].format(x=i)}</td><td>{T['yr'].format(x=hum(i))}</td><td>{T['yr'].format(x=i + 10)}</td><td>{T['yr'].format(x=hum(i + 10))}</td></tr>" for i in range(1, 11))}</tbody></table></div>
{''.join(f'<h3>{esc(q)}</h3><p>{esc(a)}</p>' for q, a in T['faq'])}<p class="mt">{esc(T['src'])} <a target="_blank" rel="noopener" href="https://www.avma.org/javma-news/2021-04-15/aaha-aafp-update-feline-life-stage-guidelines">AAHA/AAFP 2021</a></p></article>
<h2>{esc(U['more'])}</h2>{games(l, up, 'cat-age/')}'''
    made.append(page(ROOT, 'cat-age/', T['title'], T['desc'], main, l, {x: 'cat-age/' for x in LANGS}, [{'@context': 'https://schema.org', '@type': 'WebApplication', 'name': T['title'], 'description': T['desc'], 'inLanguage': U['lang'], 'applicationCategory': 'UtilitiesApplication', 'operatingSystem': 'Any', 'offers': {'@type': 'Offer', 'price': 0, 'priceCurrency': 'USD'}}], og=ogp(f'cat-age-{l}'), typ='website', active='play' if l[:2] == 'zh' else 'home', play=True, wide=w,
                     scripts=data({**{k: T[k] for k in ('it', 'y', 'm', 'big', 'hr', 'feel', 'day', 'hour', 'half', 'st', 'shot', 'copied')}, 'lang': l, 'liya': P.T[l]['liya'], 'alisa': P.T[l]['alisa'], 'pics': ['tl_longbox', 'tl_jump', 'tl_storyteller', 'tl_sleeve'], 'up': up, 'path': PRE[l] + 'cat-age'}) + js(up, 'age')))

# 各語言文章：第一行註解「標題|說明|插圖」
def world(l):
    d = f'{WORLD}/{l}'; return sorted(f[:-5] for f in os.listdir(d) if f.endswith('.html')) if os.path.isdir(d) else []
ORDER = ['houtong-cat-village', 'tashirojima-cat-island', 'cat-days-around-the-world', 'maneki-neko-legend']
def arts(l): return [s for s in ORDER if s in world(l)]
def langs_of(s): return {'zh': s + '/', **({'zh-hans': s + '/'} if s in OPEN else {}), **{x: s + '/' for x in ('en', 'ja', 'ko') if have(x, s)}}
def head(l, s): t = open(f'{WORLD}/{l}/{s}.html', encoding='utf-8').read(); m = re.match(r'<!--\s*(.*?)\|(.*?)\|(.*?)\s*-->\n', t); return m.group(1), m.group(2), m.group(3), t[m.end():]
def acard(l, x, up): h = head(l, x); return f'<li><a href="{up}{PRE[l]}{x}/"><span class="im">{pic(up, h[2], " loading=lazy")}</span><b>{esc(h[0])}</b></a></li>'
def talks(s, up, l): return re.sub(r'^([LA])> (.*)$', lambda m: talk(up, m.group(1).lower(), P.T[l]['liya' if m.group(1) == 'L' else 'alisa'], m.group(2)), s, flags=re.M)
for l in ('en', 'ja', 'ko'):
    for s in arts(l):
        t, d, im, b = head(l, s); up = '../../'; W, H = size(im); a, _, c = t.replace(': ', '：', 1).partition('：')
        ld = [{'@context': 'https://schema.org', '@type': 'Article', 'headline': t, 'description': d, 'inLanguage': UI[l]['lang'], 'datePublished': '2026-12-30', 'dateModified': TODAY, 'image': f'{URL}og/{s}.jpg', 'mainEntityOfPage': f'{URL}{PRE[l]}{s}/', 'author': {'@type': 'Organization', 'name': 'Pocket Joy Studio', 'url': 'https://pocketjoystudio.com/'}, 'publisher': {'@type': 'Organization', 'name': 'Pocket Joy Studio', 'url': 'https://pocketjoystudio.com/'}}]
        main = f'''<h1>{esc(a)}{f'<span class="vh">: </span><small>{esc(c)}</small>' if c else ''}</h1><p class="lead">{esc(d)}</p>
<div class="hero"><img src="{up}img/{im}.webp?v=2" alt="" width="{W}" height="{H}" fetchpriority="high"><a class="btn go" href="{up}{'#@' + s if s in [v[4] for v in P.CATS.values()] else ''}" data-e="to_map">{esc(P.T[l]['onmap'] if s in [v[4] for v in P.CATS.values()] else UI[l]['map'])}</a></div>
<article>
{talks(b, up, l)}
</article>
<h2>{esc(UI[l]['more'])}</h2>{games(l, up)}
<h2>{esc(UI[l]['read'])}</h2><ul class="list">{''.join(acard(l, x, up) for x in arts(l) if x != s)}</ul>'''
        ks = re.findall(r'data-w="(\w+)"', b); sc = data({'up': up, 'alisa': P.T[l]['alisa'], 'w': {k: WG.W[l][k] for k in ks}}) + js(up, 'w') if ks else ''
        made.append(page(ROOT, s + '/', t, d, main, l, langs_of(s), ld, og=ogp(f'{s}-{l}'), active='read', play=True, scripts=sc))
    U = UI[l]; up = '../'
    main = f'''<h1>{esc(U['h1'])}</h1><p class="lead">{esc(U['lead'])}</p>{games(l, up)}
<a class="sheetmap" href="../"><img src="../../assets/img/catmap-s.webp?v=2" alt="{esc(U['map'])}" width="720" height="393" loading="lazy"><span class="btn go">{esc(U['map'])}</span></a><p class="mt">{esc(U['mapnote'])}</p>
<h2 id="read">{esc(U['read'])}</h2><ul class="list">{''.join(acard(l, x, up) for x in arts(l))}</ul>
<h2>{esc(P.T[l]['all'])}</h2><p>{esc(P.T[l]['allp'])}</p><ul class="who">{''.join(f'<li><a href="{up}{PRE[l]}passport/{k}/"><span class="im">{pic(up, P.CATS[k][0], " loading=lazy")}</span><small>{esc(P.T[l]["r"][k][0])}</small><b>{esc(P.T[l]["r"][k][1])}</b></a></li>' for k in P.CATS)}</ul>'''
    made.append(page(ROOT, '', U['title'], U['lead'], main, l, {x: '' for x in ('zh', 'en', 'ja', 'ko')}, og=ogp(f'passport-{l}'), typ='website', active='home', play=True))
def zcard(l, k, up):
    h = open(f'{HERE}/../content/zh/{k}.html', encoding='utf-8').readline(); t = re.match(r'<!--\s*(.*?)\|', h).group(1); im = re.search(r'<div class="hero"><img src="\.\./img/([\w-]+)\.webp', open(f'{C}/{k}/index.html', encoding='utf-8').read()).group(1)
    return f'<li><a href="{up}{PRE[l]}{k}/"><span class="im">{pic(up, im, " loading=lazy")}</span><b>{esc(hans(t) if l == "zh-hans" else t)}</b></a></li>'
for l in ('zh', 'zh-hans'):
    U, up = UI[l], '../' * (1 + PRE[l].count('/'))
    made.append(page(ROOT, 'play/', U['title'] + '｜' + U['site'], U['lead'] + P.T[l]['desc'], f'<h1>{esc(U["h1"])}</h1><p class="lead">{esc(U["lead"])}</p>{games(l, up)}<h2 id="read">{esc(hans('文章裡也可以玩')) if l == 'zh-hans' else '文章裡也可以玩'}</h2><ul class="list">{''.join(zcard(l, k, up) for k in ['houtong-cat-village', 'night-shift-feeder', 'maneki-neko-legend', 'cat-days-around-the-world'] + ([k for k in OPEN if k not in ('houtong-cat-village', 'night-shift-feeder', 'maneki-neko-legend', 'cat-days-around-the-world')] if l == 'zh-hans' else []))}</ul>', l, {x: 'play/' for x in ('zh', 'zh-hans')}, og=ogp(f'passport-{l}'), typ='website', active='play', play=True))
sm = open(ROOT + '/sitemap.xml', encoding='utf-8').read(); sm = re.sub(r'  <url><loc>https://pocketjoystudio\.com/catmap/(?:(?:en|ja|ko|zh-hans)/|passport/|pet/|cat-age/|play/).*?</url>\n', '', sm)
made += [f'{URL}zh-hans/{k}/' for k in OPEN if os.path.exists(f'{C}/zh-hans/{k}/index.html')]
open(ROOT + '/sitemap.xml', 'w', encoding='utf-8').write(sm.replace('</urlset>', ''.join(f'  <url><loc>{u}</loc><lastmod>{TODAY}</lastmod></url>\n' for u in dict.fromkeys(made)) + '</urlset>')); print(len(set(made)), 'pages')
