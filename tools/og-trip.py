# 「我家的貓去旅行」的分享圖（1200x630，五種語言）和來玩頁的小圖 img/g_trip.webp
from oglib import *
import sys, base64, io; sys.path[:0]=['/home/claude/cats-site/tools','/home/claude/cats-site/content/play']
sys.argv=['x',ROOT]
from shell import *; import trip as TR; from PIL import Image
TR.T['zh-hans']=hans(TR.T['zh']); C=ROOT+'/catmap'; O=C+'/og/play'; u=serve(8132)
FF={'ko':'Jua','zh-hans':"'ZCOOL KuaiLe',Huninn"}
SUB={'zh':'捏一隻你家的貓，等牠寄明信片回來','en':'Make your cat. Get postcards back.','ja':'猫をつくって、絵はがきを待とう','ko':'고양이를 만들고 엽서를 기다려요'}; SUB['zh-hans']=hans({'a':SUB['zh']})['a']
A=[('neuschwanstein',5,3,0,'05500110'),('santorini',31,0,0,'02110111'),('moai',21,4,0,'08120115')]
def html(l,im,big,sub,card):
    ps=[(im[1],168,-6,-3,860)] if card else [(im[0],-40,262,-9,460),(im[2],780,262,9,460),(im[1],350,232,0,500)]
    f=''.join(f'<img src="{s}" style="position:absolute;left:{x}px;top:{y}px;width:{w}px;transform:rotate({r}deg);border:12px solid #fffdf6;border-radius:8px;box-shadow:0 8px 26px #3c140e55">' for s,x,y,r,w in ps)
    z=lambda t,a,m:min(a,int(m/sum(1 if ord(c)>0x2e80 and l!='ko' else .56 if ord(c)<0x2e80 else .9 for c in t)))
    t=f'<div style="position:absolute;inset:auto 0 0;background:#3c140e;padding:16px 30px 22px"><b style="font-size:{z(big,72,1080)}px;color:#ffe9b8">{esc(big)}</b></div>' if card else f'<div style="position:absolute;inset:24px 20px auto"><b style="font-size:{z(big,96,1080)}px">{esc(big)}</b><p style="font-size:{z(sub,42,1000)}px">{esc(sub)}</p></div>'
    return f'''<link href="https://fonts.googleapis.com/css2?family=Huninn&display=swap" rel="stylesheet"><style>*{{box-sizing:border-box}}body{{margin:0;width:1200px;height:630px;overflow:hidden;background:#aadbdf;font-family:{FF.get(l,"Huninn")};color:#3c140e;text-align:center}}b{{display:block;font-weight:400;line-height:1.2}}p{{margin:4px 0 0;color:#5a3226}}</style>{f}{t}'''
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox']); c=b.new_context(viewport={'width':1200,'height':630}); fonts(c); g=c.new_page()
    c.route('**/functions/**',lambda r:r.abort())
    for l in LANGS:
        g.goto(f'{u}/catmap/{PRE[l]}trip/'); g.evaluate('document.fonts.ready'); g.wait_for_timeout(1200)
        im=g.evaluate('''async A=>{const o=[];for(const a of A){const c=await tripTest.front({k:a[0],r:a[1],i:a[2],s:0,f:a[3]},'',a[4],1080);o.push(c.toDataURL('image/png'))}if(A[1][1]===31){const c=await tripTest.front({k:'santorini',r:31,i:0,s:0,f:0,q:1},'','02110111',1080);o.push(c.toDataURL('image/png'))}return o}''',A)
        if l=='zh': Image.open(io.BytesIO(base64.b64decode(im[3].split(',')[1]))).convert('RGB').crop((17,17,1063,743)).resize((900,625),Image.LANCZOS).save(C+'/img/g_trip.webp',quality=84,method=6)
        T=TR.T[l]
        for k,a,d,cd in ((f'trip-{l}',T['h1'],SUB[l],0),(f'trip-card-{l}',T['card'][0],T['card'][1],1)):
            g.set_content(html(l,im,a,d,cd)); g.evaluate('document.fonts.ready'); g.wait_for_timeout(500); g.screenshot(path=f'{O}/{k}.jpg',type='jpeg',quality=84)
    b.close()
