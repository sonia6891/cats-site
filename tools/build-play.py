#!/usr/bin/env python3
# 做「來玩」的每一頁：貓咪護照（含十二本結果頁）、摸貓挑戰、貓齡換算、各語言首頁和各語言文章。
#   python3 tools/build-play.py ../pocketjoystudio-site     （先跑 build-catmap.py 再跑這支；會接著補 sitemap.xml）
# 文字在 content/play/*.py，各語言文章在 content/world/<語言>/<文章>.html，遊戲程式在網站的 catmap/games/。
import json, os, re, sys
from datetime import date
ROOT = sys.argv[1].rstrip('/'); C = ROOT + '/catmap'; TODAY = date.today().isoformat(); HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); from shell import *; import passport as P, games as GM, widgets as WG, where as WH, choir as CH, eat as EA, names as NM, trip as TR, work as WK
from PIL import Image
NN = {l: len({x for g in t['L'] for x in g[3]}) for l, t in NM.T.items()}; NN['zh-hans'] = NN['zh']
for D in (P.T, GM.PET, GM.AGE, WH.T, CH.T, EA.T, NM.T, TR.T, TR.OPT, WK.T): D['zh-hans'] = hans(D['zh'])
for l in NM.T: NM.T[l] = {**NM.T[l], 'title': NM.T[l]['title'].replace('{n}', str(NN[l]))}
for l in EA.T: EA.T[l] = {**EA.T[l], 'title': EA.T[l]['title'].replace('{n}', str(len(EA.ROWS)))}
col = lambda row, i, l: hans(row[i]) if l == 'zh-hans' else row[i]   # 簡體用繁體那一欄轉
size = lambda n: Image.open(f'{C}/img/{n}.webp').size
WORLD = f'{HERE}/../content/world'; have = lambda l, s: os.path.exists(f'{WORLD}/{l}/{s}.html')
OPEN = json.load(open(HERE + '/open.json')); made = []
scn = lambda n: 's_' + n if os.path.exists(f'{C}/img/s_{n}.webp') else n
def pic(up, n, extra=''): W, H = size(n); return f'<img src="{up}img/{n}.webp?v=2" alt="" width="{W}" height="{H}"{extra}>'
def data(t): return '<script type="application/json" id="t">' + json.dumps(t, ensure_ascii=False, separators=(',', ':')).replace('<', '\\u003c') + '</script>'
def js(up, *f): return ''.join(f'<script src="{up}games/{x}.js?v={V}" defer></script>' for x in ('play',) + f)
def ogp(k): return f'{URL}og/play/{k}.jpg?v=3' if os.path.exists(f'{C}/og/play/{k}.jpg') else URL + 'og.jpg?v=2'
def app(l, up): t = GM.AGE[l]['app']; return f'<a class="app" href="https://remindcat.pocketjoystudio.com/?from=catmap" target="_blank" rel="noopener" data-e="app"><img src="{up}../assets/icons/remindcat.webp" alt="" width="54" height="54" loading="lazy"><span>{esc(t)}</span></a>'
GAMES = [('trip/', 'g_trip', lambda l: TR.T[l]['title']), ('where/', 'g_post', lambda l: WH.T[l]['title']), ('choir/', 'la_choir', lambda l: CH.T[l]['title']), ('work-cat/', 'g_work', lambda l: WK.T[l]['title']), ('passport/', 'g_pass', lambda l: P.T[l]['title']), ('can-cats-eat/', 'g_eat', lambda l: EA.T[l]['title']), ('pet/', 's_petme', lambda l: GM.PET[l]['title']), ('cat-names/', 'g_name', lambda l: NM.T[l]['title']), ('cat-age/', 's_age', lambda l: GM.AGE[l]['title'])]
# 新年前後才出現的入口（p.js 看日期決定要不要打開）
def nyb(l, up): W, H = size('g_ny'); return f'<a class="nyb" hidden href="{up}{PRE[l]}choir/"><img src="{up}img/g_ny.webp" alt="" width="{W}" height="{H}"><b>{esc(CH.T[l]["seas"]["ny"]["h"])}</b></a>'
def games(l, up, skip=''):
    o = ''
    for p, n, t in GAMES:
        if p == skip: continue
        m = re.match(r'(.+?)(?:：|: |(？)|(\?) )(.+)', t(l)); a, b = (m[1] + (m[2] or m[3] or ''), m[4]) if m else (t(l), ''); im = pic(up, n, ' loading="lazy"') if n else f'<img src="{up}games/alisa.webp" alt="" width="426" height="662" loading="lazy">'
        o += f'<li><a href="{up}{PRE[l]}{p}"><span class="im">{im}</span><b>{esc(a)}</b>{f"<small>{esc(b)}</small>" if b else ""}</a></li>'
    return f'<ul class="list{" gm" if not skip else ""}">{o}</ul>'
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
        page(ROOT, f'passport/{k}/', T['rtitle'].format(j=j, c=c) + (f'｜{T["h1"]}' if l != 'en' else ''), f'{tag} {d}'[:150], main, l, {x: f'passport/{k}/' for x in LANGS}, og=ogp(f'{k}-{l}'), robots='noindex,follow', active='play' if l[:2] == 'zh' else 'home', play=True, wide=w,
                         scripts=data({**keep, 'cats': cats, 'me': k, 'al': al, 'alisa': T['alisa'], 'up': up3, 'path': PRE[l] + 'passport'}) + js(up3, 'passport'))   # 結果頁給人分享用，不給搜尋引擎收，讓它先收重要的頁
    # 你上班是哪一種貓？跟護照同一套程式，結果頁接到「喵的，又要上班了」
    T = WK.T[l]; alts = {x: 'work-cat/' for x in LANGS}; shift = 'https://meowshift.pocketjoystudio.com/' + {'en': 'en/', 'ja': 'ja/', 'ko': 'ko/'}.get(l, '') + '?from=catmap'
    wc = {k: dict(c=T['r'][k][0], j=T['r'][k][1], t=T['r'][k][2], d=T['r'][k][3], ban=T['r'][k][5], im=v[0], v=v[1], b=WK.BIAS[k], best=v[2], clash=v[3]) for k, v in WK.CATS.items()}
    keepw = {**{k: T[k] for k in keep}, 'file': 'cat-badge-'}
    def wcard(k, up2, lab=''): return f'<li><a href="{up2}{PRE[l]}work-cat/{k}/"><span class="im sq">{pic(up2, WK.CATS[k][0], " loading=lazy")}</span><small>{esc(lab or wc[k]["c"])}</small><b>{esc(wc[k]["j"])}</b></a></li>'
    main = f'''<h1>{esc(T['h1'])}</h1><p class="lead">{esc(T['lead'])}</p>
<div class="desk" id="desk"><span class="sg" aria-hidden="true">{esc(T['pass_'])}</span><img src="{up}games/alisa.webp" alt="{esc(T['alisa'])}" width="426" height="662"><span class="bub" role="status">{esc(T['says'][1])}</span></div>
<div class="q" id="card"><div class="in"><p class="friend" id="friend" hidden></p><label>{esc(T['nick'])}<input type="text" id="nick" maxlength="16" autocomplete="off"></label><button class="btn go big" id="start">{esc(T['start'])}</button></div></div>
<h2>{esc(T['all'])}</h2><p>{esc(T['allp'])}</p><ul class="who">{''.join(wcard(k, up) for k in wc)}</ul>
<h2>{esc(U['more'])}</h2>{games(l, up, 'work-cat/')}'''
    ld = [{'@context': 'https://schema.org', '@type': 'Quiz', 'name': T['title'], 'description': T['desc'], 'inLanguage': U['lang'], 'url': f'{URL}{PRE[l]}work-cat/', 'isAccessibleForFree': True}]
    made.append(page(ROOT, 'work-cat/', T['title'], T['desc'], main, l, alts, ld, og=ogp(f'work-{l}'), typ='website', active='play' if l[:2] == 'zh' else 'home', play=True, wide=w, scripts=data({**keepw, 'cats': wc, 'q': T['q'], 'pts': WK.PTS}) + js(up, 'passport')))
    for k, (im, v, best, clash) in WK.CATS.items():
        c, j, tag, d, ok, ban, use, li, al = T['r'][k]
        main = f'''<h1 class="vh">{esc(T['rtitle'].format(j=j, c=c))}</h1>
<div class="pp wk"><div class="bar"><span>{esc(T['pass_'])}</span><span aria-hidden="true">🐾</span></div><div class="top2"><div class="ph">{pic(up3, im)}</div><dl><div><dt>{esc(T['name'])}</dt><dd id="nm">{esc(T['anon'])}</dd></div><div><dt>{esc(T['nat'])}</dt><dd>{esc(c)}</dd></div><div><dt>{esc(T['job'])}</dt><dd>{esc(j)}</dd></div></dl></div>
<p class="tag">{esc(tag)}</p><p class="ds">{esc(d)}</p><dl class="two"><div><dt>{esc(T['ok'])}</dt><dd>{esc(ok)}</dd></div><div><dt>{esc(T['ban'])}</dt><dd>{esc(ban)}</dd></div></dl><div class="st" aria-hidden="true">{esc(T['granted'])}<small>🐾 CAT</small></div></div>
{talk(up3, 'l', T['liya'], li)}{talk(up3, 'a', T['alisa'], al)}
<div class="vs" id="vs" hidden><p class="n">{esc(T['fit'])}</p><b></b><p class="x"></p><p class="m"></p></div>
<div class="acts" id="mineA" hidden><button class="btn go" id="save">{esc(T['save'])}</button><button class="btn" id="send">{esc(T['send'])}</button><a class="btn" href="../">{esc(T['again'])}</a></div>
<div class="acts" id="youA"><a class="btn go big" href="../?with={k}">{esc(T['you'])}</a></div>
<a class="app wk" href="{shift}" target="_blank" rel="noopener" data-e="app"><img src="{up3}../assets/icons/meowshift.webp" alt="" width="54" height="54" loading="lazy"><span><small>{esc(T['app'])}</small><b>{esc(use)}</b><small>{esc(T['appb'])}</small><u>{esc(T['appgo'])}</u></span></a>
<ul class="who two2">{wcard(best, up3, T['best'])}{wcard(clash, up3, T['clash'])}</ul>
<h2>{esc(U['more'])}</h2>{games(l, up3, 'work-cat/')}'''
        page(ROOT, f'work-cat/{k}/', T['rtitle'].format(j=j, c=c) + (f'｜{T["h1"]}' if l != 'en' else ''), f'{tag} {d}'[:150], main, l, {x: f'work-cat/{k}/' for x in LANGS}, og=ogp(f'work-{k}-{l}'), robots='noindex,follow', active='play' if l[:2] == 'zh' else 'home', play=True, wide=w,
                         scripts=data({**keepw, 'cats': wc, 'me': k, 'al': al, 'alisa': T['alisa'], 'up': up3, 'path': PRE[l] + 'work-cat'}) + js(up3, 'passport'))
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
<div class="age"><div class="pic"><img id="pic" src="{up}img/la_age1.webp?v=2" alt=""></div><p class="big" id="big" aria-live="polite"></p><p class="stg"><b id="stb"></b><span id="std"></span></p>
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
                     scripts=data({**{k: T[k] for k in ('it', 'y', 'm', 'big', 'hr', 'feel', 'day', 'hour', 'half', 'st', 'shot', 'copied')}, 'lang': l, 'liya': P.T[l]['liya'], 'alisa': P.T[l]['alisa'], 'pics': ['la_age0', 'la_age1', 'la_age2', 'la_age3'], 'up': up, 'path': PRE[l] + 'cat-age'}) + js(up, 'age')))

# 每日謎題、合唱團、能不能吃、名字
APP = lambda t, l, ty='VideoGame', cat='Game': [{'@context': 'https://schema.org', '@type': ty, 'name': t['title'], 'description': t['desc'], 'inLanguage': UI[l]['lang'], 'applicationCategory': cat, 'operatingSystem': 'Any', 'offers': {'@type': 'Offer', 'price': 0, 'priceCurrency': 'USD'}, **({'gamePlatform': 'Web browser'} if ty == 'VideoGame' else {})}]
def faq(items): return ''.join(f'<h3>{esc(q)}</h3><p>{esc(a)}</p>' for q, a in items)
def two(up, l, a, b): return talk(up, 'l', P.T[l]['liya'], a) + talk(up, 'a', P.T[l]['alisa'], b)
CHK = ('alisa', 'liya', 'cat', 'to', 'you', 'need', 'fr', 'open', 'replay', 'msg', 'seas', 'cardtx', 'rec', 'stop', 'recing', 'got', 'nothing', 'tunetx', 'friendt', 'copied')
SIGHTS = {m[0][3:]: (float(m[1]), float(m[2])) for m in re.findall(r'\["(lm_\w+)","[^"]*","\w+",(-?[\d.]+),(-?[\d.]+),', open(f'{C}/world.js', encoding='utf-8').read())}
for l in LANGS:
    U, up, b = UI[l], '../' * (1 + PRE[l].count('/')), 'zh' if l == 'zh-hans' else l; act = 'play' if l[:2] == 'zh' else 'home'; every = lambda p: {x: p for x in LANGS}
    T, i = WH.T[l], WH.IDX[b]; rows = {p[0]: p for p in WH.PLACES}
    ctry = {k: [v[1], v[2], v[3], col(v, 4 + i, l), v[5]] for k, v in WH.CTRY.items()}
    places = [[k, rows[k][1], col(rows[k], 2 + i * 2, l), col(rows[k], 3 + i * 2, l), *SIGHTS[k]] for k in WH.order()]
    main = f'''<h1 id="h1">{esc(T['h1'])}</h1><p class="lead">{esc(T['lead'])}</p>
<div class="wh two"><div><div class="hd"><span id="no"></span><span id="left" aria-live="polite"></span></div><div class="card6" role="img" aria-label="{esc(T['h1'])}">{'<div class="tl"><i></i><canvas></canvas></div>' * 6}<div class="pals" id="pals" aria-hidden="true"><img src="{up}games/liya.webp" alt="" width="556" height="662"><img src="{up}games/alisa.webp" alt="" width="426" height="662"></div></div>{talk(up, 'l', P.T[l]['liya'], '').replace('<p></p>', '<p id="sl" role="status"></p>')}{talk(up, 'a', P.T[l]['alisa'], '').replace('<p></p>', '<p id="sa" role="status"></p>')}</div>
<div><ol class="gs" id="gs"></ol>
<div class="pickr" id="ask"><input type="search" id="q" placeholder="{esc(T['ph'])}" aria-label="{esc(T['ph'])}" autocomplete="off" enterkeyhint="done"><div class="ct" id="ct">{''.join(f'<button type="button" data-c="{k}">{esc(v)}</button>' for k, v in T['cont'].items())}</div><div class="ch" id="ch"></div><button class="btn go" id="go" type="button"></button></div>
<div class="ansr" id="end" hidden><p class="k">{esc(T['ans'])}</p><h2 id="an"></h2><p class="c" id="ac"></p><p class="f" id="af"></p><div class="acts"><button class="btn go" id="share">{esc(T['share'])}</button><button class="btn" id="again"></button></div>
<div id="stats"><dl class="stt">{''.join(f'<div><dt>{esc(T[t])}</dt><dd id="s_{k}">0</dd></div>' for k, t in (('p', 'played'), ('w', 'wins'), ('s', 'streak'), ('b', 'best')))}</dl><p class="k" style="margin-top:14px">{esc(T['dist'])}</p><ol class="dst" id="dist"></ol></div><p class="cd2" id="cd"></p><p style="margin:8px 0 0"><a id="am" href="{up}" data-e="to_map"></a></p></div>
<div class="mini2"><canvas id="mini" width="1440" height="640"></canvas><small>{esc(T['mapcredit'])}</small></div></div></div>
<section class="why"><h2>{esc(T['how'])}</h2><ul>{''.join(f'<li>{esc(x)}</li>' for x in T['hows'])}</ul>{faq([(q, a.replace('{n}', str(len(places)))) for q, a in T['faq']])}</section>
<h2>{esc(U['more'])}</h2>{games(l, up, 'where/')}'''
    made.append(page(ROOT, 'where/', T['title'], T['desc'], main, l, every('where/'), APP(T, l), og=ogp(f'where-{l}'), typ='website', active=act, play=True, wide=' class="g wide2"',
                     scripts=data({**{k: T[k] for k in ('no', 'prac', 'left', 'cont', 'pick', 'go', 'none', 'km', 'dirs', 'l0', 'a0', 'l', 'a', 'h2', 'h4', 'near', 'win', 'lwin', 'lose', 'alose', 'map', 'copied', 'next', 'cd', 'again', 'shtx')}, 'ctry': ctry, 'places': places, 'up': up, 'lang': U['lang'], 'tab': 'as' if l != 'en' else 'eu'}) + js(up, 'confetti', 'land', 'where')))
    T, i = TR.T[l], WH.IDX[b]
    tp = {k: [col(rows[k], 2 + i * 2, l), col(rows[k], 3 + i * 2, l), (lambda v: hans(v) if l == 'zh-hans' else v)(WH.CTRY[rows[k][1][:3]][4 + i]), *SIGHTS[k]] for k in WH.order()}
    main = f'''<h1 id="h1">{esc(T['h1'])}</h1><p class="lead">{esc(T['lead'])}</p>
<div class="tr"><div class="smp" id="smp" aria-hidden="true">{'<canvas width="360" height="253"></canvas>' * 3}</div><div class="hi" id="hi" hidden role="status"><canvas width="10" height="10" aria-hidden="true"></canvas><span><b></b><small></small></span></div>
<div class="ld" id="ld"><img src="{up}img/g_trip.webp?v=2" alt="" width="{size('g_trip')[0]}" height="{size('g_trip')[1]}"></div>
<section class="mk" id="mk" hidden><h2 id="mkh">{esc(T['mk'])}</h2><p class="mt">{esc(T['mkp'])}</p><div class="bigc"><canvas id="big" width="466" height="756" role="img" aria-label="{esc(T['mk'])}"></canvas><button class="btn" id="rnd" type="button">{esc(T['rnd'])}</button></div>
<div class="tabs" id="tabs" role="tablist"></div><div class="ops" id="ops"></div><label class="nm">{esc(T['nm'])}<input type="text" id="nm" maxlength="12" autocomplete="off" enterkeyhint="done"></label><button class="btn go big" id="done" type="button">{esc(T['ok'])}</button></section>
<div id="live" hidden><section class="room" id="room"><div class="rmb"><canvas id="rm" width="1000" height="640" aria-hidden="true"></canvas><button type="button" class="meb" aria-label="{esc(T['h1'])}"><canvas id="me" width="466" height="756"></canvas></button><p class="say2" id="say2" role="status" hidden></p></div>
<div class="un"><h2 id="st"></h2><div id="gone" hidden><p class="eta" id="eta" role="timer"></p><div class="tmb"><canvas id="tm" width="900" height="470" aria-hidden="true"></canvas><canvas id="tc" width="10" height="10" aria-hidden="true"></canvas></div><p class="now" id="now" role="status"></p><p class="mt">{esc(T['wait'])}</p><p class="mw">{esc(T['meanwhile'])}<a href="{up}{PRE[l]}where/">{esc(WH.T[l]['h1'])}</a><a href="{up}{PRE[l]}choir/">{esc(CH.T[l]['h1'])}</a></p></div><div id="mail" hidden><button class="btn go big" id="open" type="button">{esc(T['open'])}</button></div></div></section>
<section class="pack" id="pack" hidden><h2>{esc(T['pk'])}</h2><h3>{esc(T['sn'])}</h3><div class="sn" id="sn"></div><p class="mt">{esc(T['snt'])}</p><h3>{esc(T['it'])}</h3><div class="it" id="it"></div><button class="btn go big" id="go" type="button"></button><p class="mt" id="fst">{esc(T['first'])}</p></section>
<section class="album"><h2>{esc(T['al'])}</h2><p class="rk" id="alp"></p><p id="emp">{esc(T['emp'])}</p><canvas id="wm" width="1440" height="640" hidden aria-hidden="true"></canvas><ul class="alb" id="alb"></ul></section>
<section class="box2"><h2>{esc(T['fr'])}</h2><ul class="pl2" id="pals2"></ul><p class="mt" id="nofr">{esc(T['nofr'])}</p><p id="frp"></p><div class="acts"><button class="btn go" id="inv" type="button"></button></div></section>
<details class="mv"><summary>{esc(T['mv'])}</summary><p>{esc(T['mvp'])}</p><div class="acts"><button class="btn" id="bkp" type="button">{esc(T['mvb'])}</button><button class="btn" id="chg" type="button">{esc(T['edit'])}</button></div><p><button class="lnk" id="wipe" type="button">{esc(T['bye2'])}</button></p></details></div>
<div class="pv" id="pv" hidden role="dialog" aria-modal="true" aria-labelledby="pat"><div class="in3"><button class="x" id="pclose" type="button" aria-label="{esc(CH.T[l]['close'])}">×</button><div class="pcd"><span class="ptag" id="ptag"></span><img id="pimg" alt="" width="1080" height="760"><div class="bk"><canvas id="pst" width="230" height="190" aria-hidden="true"></canvas><div id="ptx"></div><p class="mt" id="pat"></p></div></div><p class="psv" id="psv" hidden><img alt="" width="60" height="60"><span>{esc(T['sv'])}</span></p>
<div class="acts" id="pown"><button class="btn go" id="psend" type="button">{esc(T['send'])}</button><button class="btn" id="psave" type="button">{esc(T['pic'])}</button></div><div class="acts" id="pgst" hidden><button class="btn go big" id="pgo" type="button">{esc(T['gots'])}</button></div></div></div></div>
<section class="why">{faq([(q, a.replace('{n}', str(len(tp)))) for q, a in T['faq']])}</section>
<h2 id="more">{esc(U['more'])}</h2>{games(l, up, 'trip/')}'''
    td = {**{k: v for k, v in T.items() if k not in ('desc', 'lead', 'faq', 'card', 'mkp', 'mvp', 'mvb', 'bye2', 'pk', 'sn', 'snt', 'it', 'wait', 'emp', 'fr', 'nofr', 'al', 'meanwhile', 'sv')}, 'opt': TR.OPT[l], 'places': tp}
    made.append(page(ROOT, 'trip/', T['title'], T['desc'], main, l, every('trip/'), APP(T, l), og=ogp(f'trip-{l}'), typ='website', active=act, play=True, wide=' class="g"', scripts=data({**td, 'up': up}) + js(up, 'land', 'confetti', 'cat', 'trip')))
    page(ROOT, 'trip/card/', T['card'][0], T['card'][1], main.replace(f'src="{up}', f'src="{up}../').replace(f'href="{up}', f'href="{up}../'), l, every('trip/card/'), robots='noindex,follow', og=ogp(f'trip-card-{l}'), typ='website', active=act, play=True, wide=' class="g"',
         scripts=data({**td, 'up': up + '../', 'root': '../'}) + js(up + '../', 'land', 'confetti', 'cat', 'trip'))
    T = CH.T[l]
    ck = ''.join(f'<button type="button" data-s="{k}" aria-pressed="{"true" if k == "hbd" else "false"}">{esc(T["songs"][k])}</button>' for k in CH.order(l))
    main = f'''<h1>{esc(T['h1'])}</h1><p class="lead">{esc(T['lead'])}</p>
<div id="home"><div class="stage" id="stage"><div id="cats"></div></div></div><div class="acts" style="margin:14px 0 0"><button class="btn hot" id="rstop" hidden>■ {esc(T['stop'])}</button><button class="btn go big" id="mkgo">{esc(T['cta'])}</button></div><p class="hintk">{esc(T['hint'])}<br>{esc(T['quiet'])}</p>
<h2>{esc(T['pick'])}</h2><div class="songs" id="songs">{''.join(f'<button type="button" data-s="{k}" aria-pressed="false">{esc(T["songs"][k])}</button>' for k in CH.order(l))}</div>
{talk(up, 'l', P.T[l]['liya'], T['l']).replace('<p>', '<p id="tl">')}{talk(up, 'a', P.T[l]['alisa'], T['a']).replace('<p>', '<p id="ta">')}
<section class="box2 mail" id="make"><div><h2 id="mkh">{esc(T['ch'])}</h2><p id="mkp">{esc(T['cp'])}</p><div class="fld"><div><label>{esc(T['cs'])}</label><div class="chips" id="ck">{ck}</div></div><label>{esc(T['ct'])}<input type="text" id="cto" maxlength="20" autocomplete="off"></label><label>{esc(T['cm'])}<input type="text" id="cm" maxlength="60" autocomplete="off" placeholder="{esc(T['msg']['hbd'])}"></label><label>{esc(T['cf'])}<input type="text" id="cfr" maxlength="20" autocomplete="off"></label></div><div class="acts"><button class="btn go" id="csend">{esc(T['send'])}</button><button class="btn" id="cview">{esc(T['view'])}</button></div><p class="mt">{esc(T['privacy'])}</p></div></section>
<section class="box2" id="mybox"><h2>{esc(T['mine'])}</h2><p>{esc(T['minep'])}</p><div class="acts"><button class="btn" id="rec">{esc(T['rec'])}</button></div><p id="rn" role="status" style="text-align:center;margin-top:10px"></p><div class="acts" id="mine" hidden><button class="btn" id="hear">{esc(T['hear'])}</button><button class="btn go" id="sendt">{esc(T['sendt'])}</button></div></section>
<div class="env" id="env" hidden role="dialog" aria-modal="true" aria-labelledby="eto"><div class="in2"><h2 id="eto"></h2><p class="ef" id="efr"></p><svg class="ltr" viewBox="0 0 300 200" aria-hidden="true"><rect x="5" y="5" width="290" height="190" rx="18" fill="#fffdf6" stroke="#5a3226" stroke-width="7"/><path d="M12 18l138 100L288 18" fill="none" stroke="#5a3226" stroke-width="7" stroke-linejoin="round"/><circle cx="150" cy="118" r="34" fill="#c23f32" stroke="#5a3226" stroke-width="6"/><path d="M150 138c-14 0-18-10-10-17 6-6 14-6 20 0 8 7 4 17-10 17zM131 113a5 6 0 1 1 .1 0zM143 102a5 6 0 1 1 .1 0zM157 102a5 6 0 1 1 .1 0zM169 113a5 6 0 1 1 .1 0z" fill="#fff"/></svg><div id="estage"></div><p class="ms" id="emsg" role="status"></p><div class="acts"><button class="btn go big" id="eopen">{esc(T['open'])}</button><button class="btn" id="emk" hidden>{esc(T['mk'])}</button><button class="btn" id="ecl" hidden>{esc(T['close'])}</button></div><p class="hintk">{esc(T['quiet'])}</p></div></div>
<section class="why"><h2>{esc(T['how'])}</h2>{''.join(f'<p>{esc(x)}</p>' for x in T['hows'])}</section>
<h2>{esc(U['more'])}</h2>{games(l, up, 'choir/')}'''
    made.append(page(ROOT, 'choir/', T['title'], T['desc'], main, l, every('choir/'), APP(T, l), og=ogp(f'choir-{l}'), typ='website', active=act, play=True, wide=' class="g"',
                     scripts=data({k: T[k] for k in CHK}) + js(up, 'confetti', 'choir')))
    # 卡片連結開這一頁：內容一樣，只有預覽圖和標題不同。不給搜尋引擎收
    page(ROOT, 'choir/card/', T['card'][0], T['card'][1], main.replace(f'src="{up}', f'src="{up}../').replace(f'href="{up}', f'href="{up}../'), l, every('choir/card/'), robots='noindex,follow', og=ogp(f'choir-card-{l}'), typ='website', active=act, play=True, wide=' class="g"',
         scripts=data({**{k: T[k] for k in CHK}, 'root': '../'}) + js(up + '../', 'confetti', 'choir'))
    T, i = EA.T[l], EA.IDX[b]
    def item(r):
        n, d = col(r, 4 + i * 2, l), col(r, 5 + i * 2, l); v = int(r[3]); lab = (T['vp'] if r[2] == 'p' else T['vd'])[v]; key = ' '.join([n, r[4], r[6], r[0]])
        return f'<li id="{r[0]}" class="v{v}" data-c="{r[2]}" data-k="{esc(key)}"><details><summary><span class="em" aria-hidden="true">{r[1]}</span><h3>{re.sub("([、・，,（(])", lambda m: ("<wbr>" + m[1]) if m[1] in "（(" else m[1] + "<wbr>", esc(n))}</h3><span class="vd">{esc(lab)}</span></summary><div class="bd"><p>{esc(d)}</p></div></details></li>'
    main = f'''<h1>{esc(T['h1'])}</h1><p class="lead">{esc(T['lead'])}</p>
<div class="eatq"><input type="search" id="q" placeholder="{esc(T['ph'])}" aria-label="{esc(T['h1'])}" autocomplete="off" enterkeyhint="search"><div class="ec" id="ec">{''.join(f'<button type="button" data-c="{k}" aria-pressed="{"true" if not k else "false"}">{esc(v)}</button>' for k, v in T['cats'].items())}</div></div>
<div class="top6"><b>{esc(T['top'])}</b>{''.join(f'<a href="#{r[0]}">{r[1]} {esc(re.split("[、・,（(]", col(r, 4 + i * 2, l))[0].strip())}</a>' for r in EA.ROWS if r[0] in ('lily', 'onion', 'painkiller', 'chocolate', 'string', 'fleadog'))}</div><ul class="eat">{''.join(item(r) for r in EA.ROWS)}</ul><p class="noi" id="no" hidden role="status">{esc(T['none'])}</p>
<section class="sos"><h2>{esc(T['sos'])}</h2><ol>{''.join(f'<li>{esc(x)}</li>' for x in T['sost'])}</ol></section>
{two(up, l, T['l'], T['a'])}<div class="acts"><button class="btn go" id="sh">{esc(T['send'])}</button></div>
<section class="why"><h2>{esc(T['how'])}</h2>{''.join(f'<p>{esc(x)}</p>' for x in T['hows'])}<p class="mt">{esc(T['src'])}: {', '.join(f'<a target="_blank" rel="noopener" href="{h}">{esc(n)}</a>' for n, h in EA.SRC)}. {esc(T['chk'])}</p></section>
{app(l, up)}<h2>{esc(U['more'])}</h2>{games(l, up, 'can-cats-eat/')}'''
    made.append(page(ROOT, 'can-cats-eat/', T['title'], T['desc'], main, l, every('can-cats-eat/'), APP(T, l, 'WebApplication', 'UtilitiesApplication'), og=ogp(f'can-cats-eat-{l}'), typ='website', active=act, play=True, wide=' class="g"', scripts=data({'h1': T['h1'], 'copied': P.T[l]['copied']}) + js(up, 'eat')))
    T = NM.T[l]; sep = '、' if b in ('zh', 'ja') else ', '
    main = f'''<h1 id="h1">{esc(T['h1'])}</h1><p class="lead">{esc(T['lead'])}</p><p class="friend" id="vt" hidden>{esc(T['vote'])}</p>
<div class="nmc"><div class="tagn" id="tg" role="status"></div><p class="why2" id="wy" role="status"></p><div class="cats2" id="ct2"><img src="{up}games/liya.webp" alt="{esc(P.T[l]['liya'])}" width="556" height="662"><img src="{up}games/alisa.webp" alt="{esc(P.T[l]['alisa'])}" width="426" height="662"></div></div>
<div class="acts tri"><button class="btn go" id="dr">{esc(T['go'])}</button><button class="btn" id="cl">{esc(T['call'])}</button><button class="btn" id="kp">{esc(T['keep'])}</button></div>
<div class="chips" id="gp"><button type="button" data-g="all" aria-pressed="true">{esc(T['alln'])}</button>{''.join(f'<button type="button" data-g="{g[0]}" aria-pressed="false">{esc(g[1])}</button>' for g in T['L'])}</div>
<section class="box2" id="fb" hidden><h2>{esc(T['kept'])}</h2><p>{esc(T['keptp'])}</p><ul class="fav" id="fv"></ul><div class="acts"><button class="btn go" id="sd">{esc(T['send'])}</button></div></section>
{two(up, l, T['l'], T['a'])}
<section class="why"><h2>{esc(T['alln'])}</h2><p>{esc(T['allp'])}</p>{''.join(f'<h3 id="{g[0]}">{esc(g[1])}</h3><p>{esc(g[2])}</p><div class="nl">{"".join(f"<button type=button>{esc(n)}</button>" for n in dict.fromkeys(g[3]))}</div>' for g in T['L'])}</section>
<article><h2>{esc(T['tipsh'])}</h2>{faq(T['tips'])}<p>{esc(T['jp'])}</p><p class="mt">{esc(T['src'])}: <a target="_blank" rel="noopener" href="{NM.SRC[1]}">{NM.SRC[0]}</a></p></article>
<h2>{esc(U['more'])}</h2>{games(l, up, 'cat-names/')}'''
    made.append(page(ROOT, 'cat-names/', T['title'], T['desc'], main, l, every('cat-names/'), APP(T, l, 'WebApplication', 'LifestyleApplication'), og=ogp(f'cat-names-{l}'), typ='website', active=act, play=True, wide=' class="g"', scripts=data({'L': [[g[0], g[3], g[2]] for g in T['L']], 'react': T['react'], 'sendt': T['sendt'], 'copied': T['copied'], 'sep': sep}) + js(up, 'names')))

# 各語言文章：第一行註解「標題|說明|插圖」
def world(l):
    d = f'{WORLD}/{l}'; return sorted(f[:-5] for f in os.listdir(d) if f.endswith('.html')) if os.path.isdir(d) else []
ORDER = ['houtong-cat-village', 'tashirojima-cat-island', 'cat-days-around-the-world', 'maneki-neko-legend']
def arts(l): return [s for s in ORDER if s in world(l)]
def langs_of(s): return {'zh': s + '/', **({'zh-hans': s + '/'} if s in OPEN else {}), **{x: s + '/' for x in ('en', 'ja', 'ko') if have(x, s)}}
def head(l, s): t = open(f'{WORLD}/{l}/{s}.html', encoding='utf-8').read(); m = re.match(r'<!--\s*(.*?)\|(.*?)\|(.*?)\s*-->\n', t); return m.group(1), m.group(2), m.group(3), t[m.end():]
def acard(l, x, up): h = head(l, x); return f'<li><a href="{up}{PRE[l]}{x}/"><span class="im">{pic(up, scn(h[2]), " loading=lazy")}</span><b>{esc(h[0])}</b></a></li>'
def talks(s, up, l): return re.sub(r'^([LA])> (.*)$', lambda m: talk(up, m.group(1).lower(), P.T[l]['liya' if m.group(1) == 'L' else 'alisa'], m.group(2)), s, flags=re.M)
for l in ('en', 'ja', 'ko'):
    for s in arts(l):
        t, d, im, b = head(l, s); im = scn(im); up = '../../'; W, H = size(im); a, _, c = t.replace(': ', '：', 1).partition('：')
        ld = [{'@context': 'https://schema.org', '@type': 'Article', 'headline': t, 'description': d, 'inLanguage': UI[l]['lang'], 'datePublished': '2026-12-30', 'dateModified': TODAY, 'image': f'{URL}og/{s}.jpg', 'mainEntityOfPage': f'{URL}{PRE[l]}{s}/', 'author': {'@type': 'Organization', 'name': 'Pocket Joy Studio', 'url': 'https://pocketjoystudio.com/'}, 'publisher': {'@type': 'Organization', 'name': 'Pocket Joy Studio', 'url': 'https://pocketjoystudio.com/'}}]
        main = f'''<h1>{esc(a)}{f'<span class="vh">: </span><small>{esc(c)}</small>' if c else ''}</h1><p class="lead">{esc(d)}</p>
<div class="hero{' full' if im.startswith('s_') else ''}"><img src="{up}img/{im}.webp?v=2" alt="" width="{W}" height="{H}" fetchpriority="high"><a class="btn go" href="{up}{'#@' + s if s in [v[4] for v in P.CATS.values()] else ''}" data-e="to_map">{esc(P.T[l]['onmap'] if s in [v[4] for v in P.CATS.values()] else UI[l]['map'])}</a></div>
<article>
{talks(b, up, l)}
</article>
<h2>{esc(UI[l]['more'])}</h2>{games(l, up)}
<h2>{esc(UI[l]['read'])}</h2><ul class="list">{''.join(acard(l, x, up) for x in arts(l) if x != s)}</ul>'''
        ks = re.findall(r'data-w="(\w+)"', b); sc = data({'up': up, 'alisa': P.T[l]['alisa'], 'w': {k: WG.W[l][k] for k in ks}}) + js(up, 'w') if ks else ''
        made.append(page(ROOT, s + '/', t, d, main, l, langs_of(s), ld, og=ogp(f'{s}-{l}'), active='read', play=True, scripts=sc))
    U = UI[l]; up = '../'
    main = f'''<h1>{esc(U['h1'])}</h1><p class="lead">{esc(U['lead'])}</p>{nyb(l, up)}{games(l, up)}
<a class="sheetmap" href="../"><img src="../../assets/img/catmap-s.webp?v=2" alt="{esc(U['map'])}" width="720" height="393" loading="lazy"><span class="btn go">{esc(U['map'])}</span></a><p class="mt">{esc(U['mapnote'])}</p>
<h2 id="read">{esc(U['read'])}</h2><ul class="list">{''.join(acard(l, x, up) for x in arts(l))}</ul>
<h2>{esc(P.T[l]['all'])}</h2><p>{esc(P.T[l]['allp'])}</p><ul class="who">{''.join(f'<li><a href="{up}{PRE[l]}passport/{k}/"><span class="im">{pic(up, P.CATS[k][0], " loading=lazy")}</span><small>{esc(P.T[l]["r"][k][0])}</small><b>{esc(P.T[l]["r"][k][1])}</b></a></li>' for k in P.CATS)}</ul>'''
    made.append(page(ROOT, '', U['title'], U['lead'], main, l, {x: '' for x in ('zh', 'en', 'ja', 'ko')}, og=ogp(f'passport-{l}'), typ='website', active='home', play=True))
def zcard(l, k, up):
    h = open(f'{HERE}/../content/zh/{k}.html', encoding='utf-8').readline(); t = re.match(r'<!--\s*(.*?)\|', h).group(1); im = re.search(r'<div class="hero[^"]*"><img src="\.\./img/([\w-]+)\.webp', open(f'{C}/{k}/index.html', encoding='utf-8').read()).group(1)
    return f'<li><a href="{up}{PRE[l]}{k}/"><span class="im">{pic(up, im, " loading=lazy")}</span><b>{esc(hans(t) if l == "zh-hans" else t)}</b></a></li>'
for l in ('zh', 'zh-hans'):
    U, up = UI[l], '../' * (1 + PRE[l].count('/'))
    made.append(page(ROOT, 'play/', U['title'] + '｜' + U['site'], U['lead'] + P.T[l]['desc'], f'<h1>{esc(U["h1"])}</h1><p class="lead">{esc(U["lead"])}</p>{nyb(l, up)}{games(l, up)}<h2 id="read">{esc(hans('文章裡也可以玩')) if l == 'zh-hans' else '文章裡也可以玩'}</h2><ul class="list">{''.join(zcard(l, k, up) for k in ['houtong-cat-village', 'night-shift-feeder', 'maneki-neko-legend', 'cat-days-around-the-world'] + ([k for k in OPEN if k not in ('houtong-cat-village', 'night-shift-feeder', 'maneki-neko-legend', 'cat-days-around-the-world')] if l == 'zh-hans' else []))}</ul>', l, {x: 'play/' for x in ('zh', 'zh-hans')}, og=ogp(f'passport-{l}'), typ='website', active='play', play=True))
for l in LANGS:   # 加到手機主畫面：打開就是當天的題目
    json.dump({'name': WH.T[l]['h1'], 'short_name': {'zh': '貓在哪裡', 'zh-hans': '猫在哪里', 'en': 'Where Cats', 'ja': 'どこ猫', 'ko': '어디냥'}[l], 'lang': UI[l]['lang'], 'start_url': f'../{PRE[l]}where/?from=home', 'scope': '../', 'display': 'standalone', 'background_color': '#fff3dc', 'theme_color': '#fff3dc', 'icons': [{'src': f'icon-{z}.png', 'sizes': f'{z}x{z}', 'type': 'image/png', 'purpose': 'any maskable'} for z in (192, 512)]}, open(f'{C}/games/app-{l}.webmanifest', 'w', encoding='utf-8'), ensure_ascii=False)
sm = open(ROOT + '/sitemap.xml', encoding='utf-8').read(); sm = re.sub(r'  <url><loc>https://pocketjoystudio\.com/catmap/(?:(?:en|ja|ko|zh-hans)/|passport/|work-cat/|pet/|cat-age/|play/|where/|trip/|choir/|can-cats-eat/|cat-names/).*?</url>\n', '', sm)
made += [f'{URL}zh-hans/{k}/' for k in OPEN if os.path.exists(f'{C}/zh-hans/{k}/index.html')]
open(ROOT + '/sitemap.xml', 'w', encoding='utf-8').write(sm.replace('</urlset>', ''.join(f'  <url><loc>{u}</loc><lastmod>{TODAY}</lastmod></url>\n' for u in dict.fromkeys(made)) + '</urlset>')); print(len(set(made)), 'pages')
