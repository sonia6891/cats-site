from oglib import *; import re,sys
sys.argv=['x','/home/claude/pocketjoystudio-site']; src=open('/home/claude/cats-site/tools/build-catmap.py',encoding='utf-8').read().split('def h1(')[0]; exec(compile(src,'x','exec'),{**globals(),'__file__':'/home/claude/cats-site/tools/build-catmap.py'} if False else globals().update(__file__='/home/claude/cats-site/tools/build-catmap.py') or globals())
DESC=lambda k:re.match('.+?[。？]',open(f'/home/claude/cats-site/content/zh/{k}.html',encoding='utf-8').readline().split('|')[1])[0]
os.makedirs(C+'/og',exist_ok=True); u=serve(8125)
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox']); c=b.new_context(viewport={'width':1200,'height':630}); fonts(c); pg=c.new_page()
    for k in OPEN:
        m=re.match(r'(.+?)(：|？)(.*)',META[k][0]); a,d=(m[1]+('？' if m[2]=='？' else ''),m[3]) if m else (META[k][0],''); d=d or DESC(k); d=d if len(d)<30 else d[:d.rfind('、',0,30)] if '、' in d[:30] else d[:28]
        h=f'''<link href="https://fonts.googleapis.com/css2?family=Huninn&display=swap" rel="stylesheet"><style>*{{box-sizing:border-box}}body{{margin:0;width:1200px;height:630px;background:#aadbdf;font-family:Huninn;color:#5a3226;display:flex;align-items:center;padding:44px;gap:30px}}.c{{flex:1;background:#fffdf6;border:7px solid #5a3226;border-radius:44px;height:542px;padding:46px 48px;display:flex;flex-direction:column;justify-content:center}}b{{font-weight:400;font-size:{74 if len(a)<9 else 62 if len(a)<12 else 54}px;line-height:1.25;text-wrap:balance}}p{{margin:20px 0 0;font-size:35px;line-height:1.5;color:#82604f;text-wrap:balance}}i{{font-style:normal;font-size:27px;color:#c23f32;margin-bottom:16px}}img{{width:430px;max-height:480px;object-fit:contain}}</style><div class=c><i>{CAT[META[k][1]]}</i><b>{a}</b><p>{d}</p></div><img src="{u}/catmap/img/{art(k)}.webp">'''
        pg.goto(u+'/catmap/p.css'); pg.set_content(h); pg.wait_for_timeout(500); pg.evaluate('document.fonts.ready'); pg.wait_for_timeout(200); pg.screenshot(path=f'{C}/og/{k}.jpg',type='jpeg',quality=84)
    b.close()
