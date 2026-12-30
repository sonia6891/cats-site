# 上班貓：白底換成淡色、時鐘改成五點五十九分，存成 catmap/img/w_*.webp
from PIL import Image,ImageDraw,ImageFilter,ImageChops
import numpy as np, math
from scipy import ndimage as nd
C='/home/claude/pocketjoystudio-site/catmap/img/'
P={'ontime':(1,None),'fish':(1,'#fbdcb4'),'fire':(1,'#ffe3a1'),'read':(2,'#cfe8de'),'night':(1,'#c9d2ea'),'old':(1,'#f3e4c8'),'space':(1,'#d3daf6'),'party':(1,'#ffd5cc')}
for k,(s,c) in P.items():
    im=Image.open(f'klein/w_{k}_{s}_00001_.png').convert('RGB'); W,H=im.size; a=np.asarray(im).astype(float)
    if c:
        lum=a.min(2); L,n=nd.label(lum>205); ed=np.unique(np.concatenate([L[0],L[-1],L[:,0],L[:,-1]])); ed=ed[ed>0]
        big=[e for e in ed if (L==e).sum()>900]; m=np.isin(L,big); m=nd.binary_dilation(m,iterations=2)&(lum>120)|m
        m=nd.gaussian_filter(m.astype(float),.7)[...,None]; t=np.array([int(c[i:i+2],16) for i in (1,3,5)])/255.
        a=a*(1-m)+a*t*m; im=Image.fromarray(a.clip(0,255).astype('uint8'))
    if k=='ontime':
        z=4; b=im.resize((W*z,H*z),Image.LANCZOS); d=ImageDraw.Draw(b); cx,cy,r=645.5*z,146.5*z,60*z; d.ellipse([cx-r,cy-r,cx+r,cy+r],fill=(253,252,249))
        for i in range(12): 
            q=math.radians(i*30); R=52*z; rr=(3.2 if i%3==0 else 2)*z; d.ellipse([cx+R*math.sin(q)-rr,cy-R*math.cos(q)-rr,cx+R*math.sin(q)+rr,cy-R*math.cos(q)+rr],fill=(90,45,25))
        for ang,ln,w in ((179.5,31,8),(354,44,6)):
            q=math.radians(ang); d.line([cx,cy,cx+ln*z*math.sin(q),cy-ln*z*math.cos(q)],fill=(62,26,14),width=w*z); e=w*z/2; x,y=cx+ln*z*math.sin(q),cy-ln*z*math.cos(q); d.ellipse([x-e,y-e,x+e,y+e],fill=(62,26,14))
        d.ellipse([cx-6*z,cy-6*z,cx+6*z,cy+6*z],fill=(62,26,14)); im=b.resize((W,H),Image.LANCZOS)
    im.resize((640,640),Image.LANCZOS).save(C+f'w_{k}.webp',quality=84,method=6)
# 遊戲入口的圖：三隻並排
t=Image.new('RGB',(900,619),'#aadbdf')
g=Image.new('RGB',(900,619),'#5a3226')
for i,k in enumerate(('ontime','fish','fire')): q=Image.open(C+f'w_{k}.webp').convert('RGB').resize((619,619)); w=296; g.paste(q.crop(({'ontime':170,'fish':190,'fire':150}[k],0,{'ontime':170,'fish':190,'fire':150}[k]+w,619)),(i*302,0))
g.save(C+'g_work.webp',quality=82,method=6)
r=Image.new('RGB',(480*4,480*2+400))
for i,k in enumerate(P): r.paste(Image.open(C+f'w_{k}.webp').convert('RGB').resize((480,480)),(i%4*480,i//4*480))
r.paste(g.resize((582,400)),(0,960)); r.save('/tmp/w3.png')
