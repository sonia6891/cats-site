# 補好莉亞右邊被切掉的臉頰和毛（照左臉的線條畫法），畫布加寬到 556
from PIL import Image, ImageDraw, ImageFilter
import numpy as np
S=4; W,H=556,662; INK=(61,21,9); FUR=(255,254,247)
src=Image.open('/home/claude/pocketjoystudio-site/catmap/games/liya.webp').convert('RGBA') if not __import__('os').path.exists('liya0.png') else Image.open('liya0.png'); src.save('liya0.png')
im=Image.new('RGBA',(W,H),(0,0,0,0)); im.paste(src,(0,0)); a=np.array(im)
# 右邊緣舊的半截線條先清掉（只清臉頰那一段和身體側邊的切口）
def cat_curve(p,n=24):
    p=[p[0]]+list(p)+[p[-1]]; out=[]
    for i in range(1,len(p)-2):
        for t in np.linspace(0,1,n,endpoint=False):
            q=[.5*((2*p[i][k])+(-p[i-1][k]+p[i+1][k])*t+(2*p[i-1][k]-5*p[i][k]+4*p[i+1][k]-p[i+2][k])*t*t+(-p[i-1][k]+3*p[i][k]-3*p[i+1][k]+p[i+2][k])*t**3) for k in (0,1)]; out.append(q)
    return out+[p[-2]]
def stroke(d,pts,w=9.4,seed=0,col=255):
    r=np.random.default_rng(seed); c=cat_curve(pts)
    for i,(x,y) in enumerate(c):
        t=i/len(c); k=w/2*(.93+.09*np.sin(t*9+seed)+.05*r.random())*S; d.ellipse((x*S-k,y*S-k,x*S+k,y*S+k),fill=col)
fur=Image.new('L',(W*S,H*S),0); f=ImageDraw.Draw(fur)
cheek=cat_curve([(498,150),(515,162),(531,184),(542,211),(544,232),(538,250)])+[(531,240),(526,250),(525,262),(531,276),(533,284),(526,292),(519,302),(514,320),(480,320),(480,170)]
f.polygon([(x*S,y*S) for x,y in cheek],fill=255)
side=[(514,325),(520,334),(529,350),(534,366),(531,380),(524,384),(518,388),(514,400),(500,400),(500,325)]
f.polygon([(x*S,y*S) for x,y in side],fill=255)
ink=Image.new('L',(W*S,H*S),0); d=ImageDraw.Draw(ink)
stroke(d,[(515,162),(531,184),(542,211),(544,232),(537,250),(529,239)],9.4,1)
stroke(d,[(525,263),(530,273),(536,284)],9.2,2)
stroke(d,[(519,333),(528,348),(533,364),(531,378)],9.4,3)
fur=np.array(fur.resize((W,H),Image.LANCZOS)).astype(float)/255; ink=np.array(ink.resize((W,H),Image.LANCZOS)).astype(float)/255
out=a.astype(float)
# 切口附近（x>=520）原來的殘線先蓋成毛色，再上新線
yy,xx=np.mgrid[0:H,0:W]
zone=((xx>=510)&(yy>150)&(yy<300))|((xx>=522)&(yy>=325)&(yy<392))
al=out[...,3]/255
dark=((a[...,0]<150)&(a[...,3]>0)&(xx>=524)&(yy>170)&(yy<292)).astype('uint8')*255
dark=np.array(Image.fromarray(dark).filter(ImageFilter.MaxFilter(7)))>0
keep=np.array(Image.fromarray(((a[...,3]>200)&(xx<530)).astype('uint8')*255).filter(ImageFilter.MinFilter(5)))>0
wipe=(zone&(fur>0)&(dark|~keep))|((xx>=522)&(yy>=325)&(yy<392)&(fur>0))
for k in range(3): out[...,k]=np.where(wipe,FUR[k],out[...,k])
newA=np.where(zone,np.maximum(np.where(xx<526,al,0),fur),al)
for k in range(3): out[...,k]=np.where((al==0)&(fur>0),FUR[k],out[...,k]); out[...,k]=out[...,k]*(1-ink)+INK[k]*ink
out[...,3]=np.maximum(newA,ink)*255
res=Image.fromarray(np.clip(out,0,255).astype('uint8')); res.save('liya1.png')
w=Image.new('RGB',(1500,900),(168,60,50)); b=res.resize((int(556*1.3),int(662*1.3)),Image.LANCZOS); w.paste(b,(0,10),b); c=res.crop((420,100,556,440)).resize((360,900),Image.LANCZOS); w.paste(c,(800,0),c); w.save('/tmp/l.png')
