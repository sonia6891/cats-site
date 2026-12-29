# 每日謎題、合唱團、能不能吃、名字的分享圖（1200x630，五種語言），還有加到主畫面的圖示
import sys; sys.argv=['x','/home/claude/pocketjoystudio-site']
from oglib import *
sys.path[:0]=['/home/claude/cats-site/tools','/home/claude/cats-site/content/play']
from shell import *; import where as WH, choir as CH, eat as EA, names as NM, base64, io
from PIL import Image
for D in (WH.T,CH.T,EA.T,NM.T): D['zh-hans']=hans(D['zh'])
C='/home/claude/pocketjoystudio-site/catmap'; O=C+'/og/play'; u=serve(8127)
FF={'ko':'Jua','zh-hans':"'ZCOOL KuaiLe',Huninn"}
paw='<svg viewBox="0 0 24 24" width="44%" fill="#5a3226"><path d="M12 21c-4 0-6-2.200-4.500-5C9 13 15 13 16.500 16 18 18.800 16 21 12 21z"/><circle cx="6" cy="11" r="2.200"/><circle cx="10" cy="7.500" r="2.300"/><circle cx="14" cy="7.500" r="2.300"/><circle cx="18" cy="11" r="2.200"/></svg>'
def head(l,bg): return f'<link href="https://fonts.googleapis.com/css2?family=Huninn&display=swap" rel="stylesheet"><style>*{{box-sizing:border-box}}body{{margin:0;width:1200px;height:630px;overflow:hidden;background:{bg};font-family:{FF.get(l,"Huninn")};color:#5a3226;word-break:{"keep-all" if l in("ko","en") else "normal"}}}b{{font-weight:400;display:block;line-height:1.22;text-wrap:balance}}p{{margin:16px 0 0;font-size:33px;line-height:1.45;color:#82604f;text-wrap:balance}}.k{{background:#fffdf6;border:7px solid #5a3226;border-radius:40px}}</style>'
def fs(t,l,big): n=len(t)*(1 if l[:2] in('zh','ja') else .56 if l=='en' else .8); return int(big*.72) if l=='ja' and n>9 else big if n<9 else int(big*.82) if n<13 else int(big*.68)
SUB={'zh':['每天一題，六次機會','按住就會唱，還能寄喵喵生日卡','香蕉、百合、起司，打字就查得到','抽到牠肯回頭為止'],'en':['One puzzle a day. Six guesses.','Hold a cat. Send a meow birthday card.','Bananas, lilies, cheese. Just type it in.','Keep drawing until your cat looks up.'],'ja':['毎日1問、チャンスは6回','押すと歌う。にゃーカードも送れます','バナナ、ユリ、チーズ。名前を入れるだけ','ふり向くまで、何度でも'],'ko':['하루 한 문제, 기회는 여섯 번','누르면 노래해요. 야옹 생일 카드도','바나나, 백합, 치즈. 이름만 쓰면 돼요','돌아볼 때까지 뽑아 봐요']}
SUB['zh-hans']=hans(SUB['zh'])
def where(l):
    T=WH.T[l]; t=''.join(f'<div style="background:{"#f2b8a0" if i%2 else "#ffd98a"};display:grid;place-items:center">{paw}</div>' if i in(0,2,4) else f'<div style="background:url({u}/catmap/img/lm_moai.webp) {-(i%3)*190+10}px {-(i//3)*222+30}px/545px auto no-repeat,linear-gradient(#aadbdf,#d7eeea)"></div>' for i in range(6))
    return head(l,'#ffd45e')+f'<div style="position:absolute;left:44px;top:70px;width:530px"><b style="font-size:{fs(T["h1"],l,82)}px">{esc(T["h1"])}</b><p style="color:#5a3226">{esc(SUB[l][0])}</p></div><img src="{u}/catmap/img/pair.webp" style="position:absolute;left:44px;bottom:26px;width:360px"><div class="k" style="position:absolute;right:40px;top:80px;width:584px;height:460px;overflow:hidden;display:grid;grid-template-columns:repeat(3,1fr);gap:5px;background:#5a3226;transform:rotate(2deg)">{t}</div>'
def choir(l,st):
    T=CH.T[l]; return head(l,'#8b2a23')+f'<div style="position:absolute;inset:auto 0 0;height:36px;background:#c98f5a;border-top:4px solid #5a3226"></div><div style="position:absolute;inset:26px 0 auto;text-align:center;z-index:2"><b style="font-size:{fs(T["h1"],l,80)}px;color:#fff3dc">{esc(T["h1"])}</b><p style="color:#ffd98a;margin-top:6px">{esc(SUB[l][1])}</p></div><img src="{st}" style="position:absolute;left:50%;bottom:-12px;width:730px;transform:translateX(-50%)">'
def eat(l):
    T=EA.T[l]; col=['#c23f32','#f6b3a7','#ffe08a','#a9dca0']; R={r[0]:r for r in EA.ROWS}
    g=''.join(f'<div style="background:#fffdf6;border:5px solid #5a3226;border-radius:28px;text-align:center;font-size:78px;line-height:1.25;padding-top:10px">{R[k][1]}<div style="font-size:23px;line-height:44px;margin-top:6px;border-top:5px solid #5a3226;border-radius:0 0 22px 22px;background:{col[int(R[k][3])]};color:{"#fff" if R[k][3]=="0" else "#5a3226"};white-space:nowrap;overflow:hidden">{esc(T["vd"][int(R[k][3])])}</div></div>' for k in('banana','lily','cheese','onion','chicken','milk'))
    return head(l,'#aadbdf')+f'<div style="position:absolute;left:44px;top:60px;width:480px"><b style="font-size:{fs(T["h1"],l,80)}px">{esc(T["h1"])}</b><p style="color:#5a3226">{esc(SUB[l][2])}</p></div><img src="{u}/catmap/games/alisa.webp" style="position:absolute;left:120px;bottom:-236px;width:300px"><div style="position:absolute;right:40px;top:74px;width:600px;height:482px;display:grid;grid-template-columns:repeat(3,1fr);gap:18px;align-content:center">{g}</div>'
def name(l):
    T=NM.T[l]; n=T['L'][0][3]; tag=lambda t,x,y,r,s,c='#fffdf6':f'<div style="position:absolute;left:{x}px;top:{y}px;transform:rotate({r}deg);background:{c};border:6px solid #5a3226;border-radius:26px;padding:6px 30px;font-size:{s}px;white-space:nowrap">{esc(t)}</div>'
    return head(l,'#f7c9b8')+f'<div style="position:absolute;left:44px;top:56px;width:640px"><b style="font-size:{fs(T["h1"],l,80)}px">{esc(T["h1"])}</b><p style="color:#5a3226">{esc(SUB[l][3])}</p></div>'+tag(n[0],70,330,-5,58,'#ffd45e')+tag(n[1],330,400,4,48)+tag(T['L'][2][3][0],110,490,3,44)+tag(T['L'][4][3][0],430,510,-4,44,'#aadbdf')+f'<img src="{u}/catmap/games/liya.webp" style="position:absolute;right:250px;bottom:-70px;width:330px"><img src="{u}/catmap/games/alisa.webp" style="position:absolute;right:10px;bottom:-70px;width:266px">'
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox']); c=b.new_context(viewport={'width':1200,'height':630}); fonts(c); g=c.new_page()
    s=b.new_page(viewport={'width':800,'height':900},device_scale_factor=1.6); s.route('**/*',lambda r:r.continue_() if '127.0.0.1' in r.request.url or 'localhost' in r.request.url else r.abort()); s.goto(u+'/catmap/choir/'); s.evaluate("[1,2,4,6,7].forEach(i=>document.querySelector('.c'+i).classList.add('sing'));document.querySelector('#stage').style.cssText='border:0;border-radius:0;background:none;overflow:visible;padding:60px 60px 0';document.head.insertAdjacentHTML('beforeend','<style>.stage::before,.stage::after{display:none}html,body,main{background:none!important}</style>')"); s.wait_for_timeout(400); st='data:image/png;base64,'+base64.b64encode(s.locator('#stage').screenshot(omit_background=True)).decode()
    g.goto(u+'/catmap/p.css')
    for l in LANGS:
        for n,h in ((f'where-{l}',where(l)),(f'choir-{l}',choir(l,st)),(f'can-cats-eat-{l}',eat(l)),(f'cat-names-{l}',name(l))):
            g.set_content(h); g.evaluate('document.fonts.ready'); g.wait_for_timeout(350); g.screenshot(path=f'{O}/{n}.jpg',type='jpeg',quality=82)
    g.set_viewport_size({'width':512,'height':512}); g.set_content(f'<body style="margin:0;background:#ffd45e;overflow:hidden"><img src="{u}/catmap/games/alisa.webp" style="position:absolute;left:66px;top:74px;width:380px">'); g.wait_for_timeout(300); g.screenshot(path='/tmp/icon.png'); b.close()
i=Image.open('/tmp/icon.png').convert('RGB')
for z in (512,192,180): i.resize((z,z),Image.LANCZOS).save(f'{C}/games/icon-{z}.png',optimize=True)
