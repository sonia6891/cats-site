import sys; sys.argv=['x','/home/claude/pocketjoystudio-site']+sys.argv[1:]   # 例：python3 tools/og-play.py work
from oglib import *
sys.path[:0]=['/home/claude/cats-site/tools','/home/claude/cats-site/content/play']
from shell import *; import passport as P, games as GM, work as WK, re
for D in (P.T,GM.PET,GM.AGE,WK.T): D['zh-hans']=hans(D['zh'])
C='/home/claude/pocketjoystudio-site/catmap'; O=C+'/og/play'; os.makedirs(O,exist_ok=True); u=serve(8126)
FF={'ko':'Jua','zh-hans':"'ZCOOL KuaiLe',Huninn"}
def html(l,tag,big,sub,img,bg='#aadbdf',st='',sq=0):
    n=len(big)*(1 if l in('zh','zh-hans','ja') else .56 if l=='en' else .8); fs=78 if n<9 else 66 if n<13 else 56 if n<19 else 47
    return f'''<link href="https://fonts.googleapis.com/css2?family=Huninn&display=swap" rel="stylesheet"><style>*{{box-sizing:border-box}}body{{margin:0;width:1200px;height:630px;background:{bg};font-family:{FF.get(l,'Huninn')};color:#5a3226;display:flex;align-items:center;padding:40px;gap:26px;word-break:{'keep-all' if l in('ko','en') else 'normal'}}}.c{{position:relative;flex:1;background:#fffdf6 repeating-radial-gradient(circle at 88% 112%,#f3e2c4 0 2px,#0000 2px 20px);border:7px solid #5a3226;border-radius:44px;height:550px;padding:40px 48px;display:flex;flex-direction:column;justify-content:center;overflow:hidden}}b{{font-weight:400;font-size:{fs}px;line-height:1.25;text-wrap:balance}}p{{margin:20px 0 0;font-size:34px;line-height:1.5;color:#82604f;text-wrap:balance}}i{{font-style:normal;font-size:29px;color:#c23f32;margin-bottom:14px}}img{{width:440px;max-height:540px;object-fit:contain}}.s{{position:absolute;right:34px;bottom:26px;border:6px solid #c23f32;color:#c23f32;border-radius:16px;padding:6px 20px;font-size:30px;transform:rotate(-9deg);background:#fffdf6cc}}</style><div class=c><i>{esc(tag)}</i><b>{esc(big)}</b><p>{esc(sub)}</p>{f'<div class=s>{esc(st)}</div>' if st else ''}</div><img src="{u}/catmap/{img}"{' style="width:500px;height:550px;max-height:none;object-fit:cover;border:7px solid #5a3226;border-radius:44px"' if sq else ''}>'''
jobs=[]
for l in LANGS:
    T=P.T[l]; jobs.append((f'passport-{l}',html(l,T['pass_'],T['h1'],{'zh':'八個問題，阿麗莎幫你蓋章','zh-hans':'八个问题，阿丽莎帮你盖章','en':'Eight questions. One stamp.','ja':'8つの質問で、スタンプひとつ','ko':'질문 여덟 개, 도장 하나'}[l],'img/sukjong.webp','#ffd45e',T['granted'])))
    for k,v in P.CATS.items(): r=T['r'][k]; jobs.append((f'{k}-{l}',html(l,T['pass_']+'・'+r[0],r[1],r[2],f'img/{v[0]}.webp',st=T['granted'])))
    W=WK.T[l]; jobs.append((f'work-{l}',html(l,W['pass_'],W['h1'],{'zh':'八個問題，領一張員工證','zh-hans':'八个问题，领一张员工证','en':'Eight questions. One badge.','ja':'8つの質問で社員証を発行','ko':'질문 여덟 개, 사원증 하나'}[l],'img/w_fish.webp','#ffd45e',W['granted'],1)))
    for k,v in WK.CATS.items(): r=W['r'][k]; jobs.append((f'work-{k}-{l}',html(l,W['pass_']+'・'+r[0],r[1],r[2],f'img/{v[0]}.webp',st=W['granted'],sq=1)))
    a=GM.PET[l]; jobs.append((f'pet-{l}',html(l,P.T[l]['alisa'],a['h1'],a['rank'][3][1]+'？' if l[:2]=='zh' else a['try_'],'games/alisa.webp','#f7c9b8')))
    a=GM.AGE[l]; jobs.append((f'cat-age-{l}',html(l,re.split('[:：]',a['title'])[0],a['h1'],a['lead'],'img/la_age0.webp','#8cc5cb')))
for l in('en','ja','ko'):
    d=f'/home/claude/cats-site/content/world/{l}'
    for f in os.listdir(d):
        m=re.match(r'<!--\s*(.*?)\|(.*?)\|(.*?)\s*-->',open(f'{d}/{f}',encoding='utf-8').read()); a,_,b=re.sub(': ','：',m.group(1),count=1).partition('：'); jobs.append((f'{f[:-5]}-{l}',html(l,UI[l]['site'],a,b,f'img/{m.group(3)}.webp')))
if len(sys.argv)>2: jobs=[j for j in jobs if j[0].startswith(sys.argv[2])]   # 只重做一部分
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox']); c=b.new_context(viewport={'width':1200,'height':630}); fonts(c); g=c.new_page(); g.goto(u+'/catmap/p.css')
    for n,h in jobs: g.set_content(h); g.evaluate('document.fonts.ready'); g.wait_for_timeout(260); g.screenshot(path=f'{O}/{n}.jpg',type='jpeg',quality=80)
    b.close()
print(len(jobs))
