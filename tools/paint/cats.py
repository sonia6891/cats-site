# 用莉亞、阿麗莎的原畫做同畫風的其他貓：線條、筆觸、毛邊都是原畫的，只換毛色、花紋、眼睛和嘴巴
from PIL import Image, ImageDraw, ImageFilter
import numpy as np
from scipy import ndimage as nd
from liya import cat_curve
G='/home/claude/pocketjoystudio-site/catmap/games/'; INK=np.array([61,21,9.]); S=4
A=np.array(Image.open(G+'alisa.webp').convert('RGBA')).astype(float); L=np.array(Image.open('liya1.png')).astype(float)
def lum(a): return a[...,0]*.299+a[...,1]*.587+a[...,2]*.114
def sat(a): return a[...,:3].max(2)-a[...,:3].min(2)
def blur(m,r): return nd.gaussian_filter(m,r)
z=L[245:292,486:522]; z[(lum(z)>228)&(z[...,3]>250)]=[255,254,247,255]
def warp(m,amp,cell,seed):
    h,w=m.shape; r=np.random.default_rng(seed); n=[np.array(Image.fromarray(r.random((h//cell+2,w//cell+2)).astype('f4')).resize((w,h),Image.BICUBIC))-.5 for _ in (0,1)]; yy,xx=np.mgrid[0:h,0:w]
    return nd.map_coordinates(m,[yy+n[0]*amp*2,xx+n[1]*amp*2],order=1)
def grain(shape,seed=5): r=np.random.default_rng(seed); g=blur(r.random(shape),1.1); return (g-g.mean())/g.std()
def patch(sz,fn,amp=5,cell=11,seed=1,soft=.9,gr=.045):
    w,h=sz; im=Image.new('L',sz,0); fn(ImageDraw.Draw(im)); return np.clip(blur(warp(np.array(im)/255.,amp,cell,seed),soft)*(1+gr*grain((h,w),seed)),0,1)
def brush(sz,strokes,seed=1):
    """兩頭細、中間粗的毛筆線"""
    w,h=sz; im=Image.new('L',(w*S,h*S),0); d=ImageDraw.Draw(im); r=np.random.default_rng(seed)
    for pts,wd in strokes:
        c=cat_curve(pts)
        for i,(x,y) in enumerate(c): t=i/len(c); k=wd/2*(.5+.5*np.sin(np.pi*min(1,max(.12,t*.9+.05)))**.6)*(.95+.1*r.random())*S; d.ellipse((x*S-k,y*S-k,x*S+k,y*S+k),fill=255)
    return np.array(im.resize((w,h),Image.LANCZOS))/255.
def lay(a,col,m,shade=True):
    o=a.copy(); m=np.clip(m,0,1)[...,None]; c=np.array(col,float)[None,None,:]
    if shade: v=(a[...,3]>200)&(lum(a)>60); k=np.clip(blur(lum(a),.6)/np.median(lum(a)[v]),.82,1.1)[...,None]; c=c*k
    o[...,:3]=a[...,:3]*(1-m)+c*m; return o
sA=(A.shape[1],A.shape[0]); sL=(L.shape[1],L.shape[0])
# --- 阿麗莎：毛的範圍、眼睛、嘴 ---
lA=lum(A); furA=blur(np.clip((lA-62)/26,0,1)*np.clip((36-sat(A))/14,0,1),.6)*(A[...,3]>0)
base=np.median(lA[furA>.9]); furfill=np.array([np.median(A[...,k][furA>.9]) for k in range(3)])
EA=[(119,196),(273,204)]; MA=(196,240)
def bare(a,marks):
    """把阿麗莎的眼睛、嘴蓋成毛色，留給新的五官"""
    o=a.copy(); tex=a[96:150,110:290,:3].mean((0,1)); m=patch(sA,lambda d:[d.ellipse(b,fill=255) for b in marks],1.5,9,3,1.6,0); g=grain(m.shape,9)[...,None]*2.2
    o[...,:3]=a[...,:3]*(1-m[...,None])+(furfill+g)*m[...,None]; return o
eyes0=[(60,142,174,250),(218,146,332,258)]; mouth0=[(160,194,234,276)]
A0=bare(A,eyes0+mouth0); furA0=np.clip(furA+patch(sA,lambda d:[d.ellipse(b,fill=255) for b in eyes0+mouth0],1.5,9,3,1.6,0),0,1)
# --- 莉亞的眼睛（亮點和睫毛） ---
def cut(cx,cy):
    y0,x0=int(cy-46),int(cx-52); r=L[y0:y0+84,x0:x0+104].copy(); dk=lum(r)<120; lab,n=nd.label(nd.binary_closing(dk,iterations=2)); yy,xx=np.mgrid[0:84,0:104]; dk&=np.hypot(yy-46,xx-52)<47.5; keep=nd.binary_fill_holes(dk); al=blur(keep.astype(float),.7); r[...,3]=al*255; return r
EL=[cut(277,212),cut(412,200)]
def eye(a,cx,cy,src,ring=None,s=1.0):
    im=Image.fromarray(np.clip(src,0,255).astype('uint8')); r=np.array(im).astype(float)
    navy=(r[...,2]>r[...,0]+18)&(r[...,3]>120)&(lum(r)<130); ys,xs=np.nonzero(navy); ey,ex=ys.mean(),xs.mean()
    k=blur(navy.astype(float),.6)[...,None]
    if ring is not None:
        yy,xx=np.mgrid[0:r.shape[0],0:r.shape[1]]; d=np.hypot(yy-ey,xx-ex); inner=np.clip((20.5-d)/1.6,0,1)[...,None]; edge=np.clip((d-26.2)/1.5,0,1)[...,None]
        c=np.array(ring,float)*(1-.12*((yy-ey)/28)[...,None]); c=c*(1-inner)+np.array([38,18,14.])*inner; c=c*(1-edge)+INK*edge; r[...,:3]=r[...,:3]*(1-k)+c*k
    else: r[...,:3]=r[...,:3]*(1-k)+np.array([44,22,18.])*k
    im=Image.fromarray(np.clip(r,0,255).astype('uint8')); im=im.resize((int(im.width*s),int(im.height*s)),Image.LANCZOS); base_=Image.fromarray(np.clip(a,0,255).astype('uint8')); base_.alpha_composite(im,(int(cx-ex*s),int(cy-ey*s))); return np.array(base_).astype(float)
def draw(a,strokes,col=INK,seed=1): return lay(a,col,brush((a.shape[1],a.shape[0]),strokes,seed),False)
def dot(a,pts,col,amp=1): return lay(a,col,patch((a.shape[1],a.shape[0]),lambda d:d.polygon(pts,fill=255),amp,9,2,1.2),False)
def blush(a,cs,al=.55):
    m=patch((a.shape[1],a.shape[0]),lambda d:[d.ellipse((x-27,y-17,x+27,y+17),fill=255) for x,y in cs],2,9,4,5)*al; return lay(a,(246,150,134),m,False)
def face(a,E,M,ring,nose,sing,ink=INK,s=1.0,src=EL):
    (x1,y1),(x2,y2)=E; mx,my=M; o=blush(a,[(x1-34,y1+44),(x2+34,y2+44)])
    if sing:   # 瞇眼唱歌
        o=draw(o,[([(x1-30,y1+8),(x1-14,y1-10),(x1+8,y1-12),(x1+27,y1+5)],10),([(x2-27,y2+4),(x2-8,y2-12),(x2+14,y2-10),(x2+30,y2+7)],10)],ink,3)
    else:
        o=eye(o,x1,y1,src[0],ring,s); o=eye(o,x2,y2,src[1],ring,s)
    o=dot(o,[(mx-13,my-14),(mx+13,my-14),(mx+5,my-3),(mx,my),(mx-5,my-3)],nose)
    if sing: o=openmouth(o,mx,my+30)
    else: o=draw(o,[([(mx-26,my+10),(mx-17,my+17),(mx-6,my+14),(mx,my+3)],8),([(mx,my+3),(mx+6,my+14),(mx+17,my+17),(mx+26,my+10)],8)],ink,4)
    return o
def openmouth(o,x,y,rx=25,ry=29):
    sz=(o.shape[1],o.shape[0]); o=lay(o,INK,patch(sz,lambda d:d.ellipse((x-rx,y-ry,x+rx,y+ry),fill=255),2,13,2,.8),False)
    o=lay(o,(122,38,32),patch(sz,lambda d:d.ellipse((x-rx+8,y-ry+8,x+rx-8,y+ry-8),fill=255),1.6,13,3,.8),False); t=patch(sz,lambda d:d.ellipse((x-rx+10,y+2,x+rx-10,y+ry+10),fill=255),1.4,11,5,.8)*patch(sz,lambda d:d.ellipse((x-rx+8,y-ry+8,x+rx-8,y+ry-8),fill=255),1.6,13,3,.8); return lay(o,(250,136,122),t,False)
def paintA(col,marks=()):
    k=(lum(A0)/base)[...,None]; o=A0.copy(); f=furA0[...,None]; o[...,:3]=A0[...,:3]*(1-f)+np.clip(np.array(col)[None,None,:]*(1+(k-1)*1.2),0,255)*f
    for m,c in marks: o=lay(o,c,m*furA0)
    return o
lL=lum(L); furL=blur(np.clip((lL-150)/40,0,1),.6)*(L[...,3]>0)
EL_=[(277,212),(412,200)]; ML=(350,222)
def bareL(a,col): # 蓋掉莉亞的眼睛和嘴，唱歌的時候用
    m=patch(sL,lambda d:(d.ellipse((226,164,330,254),fill=255),d.ellipse((362,152,466,242),fill=255),d.rounded_rectangle((303,233,401,299),14,fill=255)),1,9,3,1.2,0); return lay(a,col,m,False)
def paintL(marks=(),tint=None):
    o=L.copy(); f=furL[...,None]
    if tint is not None: o[...,:3]=o[...,:3]*(1-f)+o[...,:3]*np.array(tint)/255*f
    for m,c in marks: o=lay(o,c,m*furL)
    return o
tab=[([(170,44),(172,72),(178,98)],17),([(197,36),(198,72),(199,108)],18),([(226,44),(223,72),(218,98)],17),([(30,262),(52,264),(76,258)],13),([(36,288),(56,288),(74,282)],12),([(392,268),(370,270),(346,264)],13),([(388,294),(368,294),(350,288)],12),([(44,392),(74,402),(104,396)],17),([(34,430),(66,442),(98,438)],17),([(384,398),(354,408),(324,402)],17),([(392,436),(360,448),(330,444)],17)]
muzzle=lambda d:(d.ellipse((122,206,270,312),fill=255),d.ellipse((132,356,262,600),fill=255))
paws=lambda d:(d.ellipse((84,592,200,680),fill=255),d.ellipse((204,592,322,680),fill=255))
def cat(k,sing):
    if k==0:
        if not sing: return A.copy()
        o=bare(A,mouth0); o=dot(o,[(183,212),(209,214),(201,225),(196,228),(190,225)],INK); return openmouth(o,196,254)
    if k==1: return face(paintA((243,163,78),[(patch(sA,muzzle,7,13,4,2),(255,236,206)),(brush(sA,tab,3),(212,116,40)),(patch(sA,paws,5,11,6,2),(255,240,214))]),EA,MA,None,(232,120,110),sing)
    if k==2: return face(paintA((82,74,80),[(patch(sA,lambda d:d.ellipse((150,330,246,410),fill=255),7,11,4,2),(236,228,220))]),EA,MA,(255,206,84),(240,150,140),sing,np.array([26,10,8.]) if not sing else np.array([255,222,150.]))
    if k==3: return face(paintA((246,232,208),[(patch(sA,lambda d:d.ellipse((92,170,304,322),fill=215),9,14,4,14),(140,104,88)),(patch(sA,lambda d:(d.polygon([(28,140),(34,0),(150,40),(120,96)],fill=235),d.polygon([(280,40),(372,0),(398,140),(320,100)],fill=235)),7,12,5,9),(140,104,88)),(patch(sA,paws,6,11,6,6),(140,104,88))]),EA,MA,(124,196,238),INK,sing,INK)
    if k==5: return face(paintA((186,150,116),[(patch(sA,muzzle,7,13,8,2),(244,226,200)),(brush(sA,tab,5),(116,82,58))]),EA,MA,(150,200,104),(214,110,100),sing)
    # 長毛的三隻
    if k==4: o=paintL([(patch(sL,lambda d:d.polygon([(160,190),(166,20),(270,52),(326,70),(318,128),(280,160),(222,176),(196,214)],fill=255),8,15,6,1),(243,166,86)),(patch(sL,lambda d:d.polygon([(384,64),(470,0),(520,60),(530,200),(480,182),(440,158),(398,128)],fill=255),8,15,7,1),(112,100,104)),(patch(sL,lambda d:d.ellipse((92,420,250,600),fill=255),9,15,8,1),(112,100,104)),(patch(sL,lambda d:d.ellipse((410,330,556,470),fill=255),9,15,9,1),(243,166,86))]); col=(255,254,247)
    if k==6: o=L.copy(); col=(255,254,247)
    if k==7: tint=(255,226,186); o=paintL([],tint); col=(255,225,182)
    if not sing:
        if k!=6: o=bareL(o,col); o=blush(o,[]); o=eye(o,277,212,EL[0],{4:(136,196,120),7:(236,160,80)}[k]); o=eye(o,412,200,EL[1],{4:(136,196,120),7:(236,160,80)}[k]); o=draw(o,[([(320,240),(331,248),(344,244),(350,233)],8),([(350,233),(358,243),(371,245),(381,236)],8)],INK,4)
        return o
    o=bareL(o,col); o=draw(o,[([(246,222),(262,204),(286,202),(306,216)],10),([(384,210),(402,192),(426,192),(444,208)],10)],INK,3); return openmouth(o,351,266,27,30)
FW,FH=500,662
def frame(a,k):
    im=Image.fromarray(np.clip(a,0,255).astype('uint8')); f=Image.new('RGBA',(FW,FH),(0,0,0,0)); s=.9 if a.shape[1]>500 else 1; im=im.resize((round(im.width*s),round(im.height*s)),Image.LANCZOS) if s!=1 else im; f.alpha_composite(im,((FW-im.width)//2,FH-im.height)); return f
if __name__=='__main__':
    w=Image.new('RGB',(8*230,2*310),(168,60,50))
    for k in range(8):
        for j in (0,1):
            f=frame(cat(k,j),k); f.save(f'c{k}{j}.png'); t=f.resize((228,302),Image.LANCZOS); w.paste(t,(k*230,j*310+4),t)
    w.save('/tmp/cats.png')
