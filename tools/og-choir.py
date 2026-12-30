# 合唱團和卡片連結的分享圖（1200x630，五種語言），背景是 games/sky.webp 的煙火
import sys; sys.argv=['x','/home/claude/pocketjoystudio-site']
from oglib import *
sys.path[:0]=['/home/claude/cats-site/tools','/home/claude/cats-site/content/play']
from shell import *; import choir as CH, base64
CH.T['zh-hans']=hans(CH.T['zh']); C='/home/claude/pocketjoystudio-site/catmap'; O=C+'/og/play'; u=serve(8131)
FF={'ko':'Jua','zh-hans':"'ZCOOL KuaiLe',Huninn"}
SUB={'zh':'填朋友的名字，八隻貓喵給他聽','en':'Type a friend’s name. Eight cats meow it out.','ja':'友だちの名前を書くと、8匹が歌ってくれる','ko':'친구 이름을 쓰면 여덟 마리가 노래해요'}; SUB['zh-hans']=hans({'a':SUB['zh']})['a']
def n(t,l): return len(t)*(1 if l[:2] in('zh','ja') else .56 if l=='en' else .8)
def html(l,st,big,sub):
    z=84 if n(big,l)<9 else 72 if n(big,l)<14 else 58
    return f'''<link href="https://fonts.googleapis.com/css2?family=Huninn&display=swap" rel="stylesheet"><style>*{{box-sizing:border-box}}body{{margin:0;width:1200px;height:630px;overflow:hidden;background:url({u}/catmap/games/sky.webp) 50% 8%/1200px auto;font-family:{FF.get(l,"Huninn")};word-break:{"keep-all" if l in("ko","en") else "normal"}}}b,p{{paint-order:stroke;-webkit-text-stroke:16px #1b2450;text-align:center;margin:0}}b{{display:block;font-weight:400;font-size:{z}px;line-height:1.25;color:#fff3dc}}p{{font-size:35px;color:#ffd98a;-webkit-text-stroke-width:12px;margin-top:2px;text-wrap:balance}}</style>
<div style="position:absolute;inset:auto 0 0;height:34px;background:#c98f5a;border-top:4px solid #5a3226"></div><img src="{st}" style="position:absolute;left:50%;bottom:-10px;width:760px;transform:translateX(-50%)"><div style="position:absolute;inset:20px 20px auto;z-index:2"><b>{esc(big)}</b><p>{esc(sub)}</p></div>'''
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox']); c=b.new_context(viewport={'width':1200,'height':630}); fonts(c); g=c.new_page()
    s=b.new_page(viewport={'width':800,'height':900},device_scale_factor=1.6); s.route('**/*',lambda r:r.continue_() if '127.0.0.1' in r.request.url or 'localhost' in r.request.url else r.abort()); s.goto(u+'/catmap/choir/?season=none'); s.evaluate("[1,2,4,6,7].forEach(i=>document.querySelector('.c'+i).classList.add('sing'));document.querySelector('#stage').style.cssText='border:0;border-radius:0;background:none;overflow:visible;padding:60px 60px 0';document.head.insertAdjacentHTML('beforeend','<style>.stage::before,.stage::after{display:none}html,body,main{background:none!important}</style>')"); s.wait_for_timeout(400); st='data:image/png;base64,'+base64.b64encode(s.locator('#stage').screenshot(omit_background=True)).decode()
    g.goto(u+'/catmap/p.css')
    for l in LANGS:
        T=CH.T[l]
        for k,a,d in ((f'choir-{l}',T['h1'],SUB[l]),(f'choir-card-{l}',T['card'][0],T['card'][1])):
            g.set_content(html(l,st,a,d)); g.evaluate('document.fonts.ready'); g.wait_for_timeout(400); g.screenshot(path=f'{O}/{k}.jpg',type='jpeg',quality=84)
    b.close()
