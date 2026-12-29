# 故事貓、品種貓換成莉亞和阿麗莎的畫風：眼睛（睫毛、亮點）、腮紅、紙的顆粒、棕色線條；品種的毛色和體型不動
from cats import *
import json,os,cv2,glob,sys
POS=json.load(open('pos.json'))
G_,B_,Y_,C_,A_=(136,190,112),(112,180,232),(250,200,84),(226,140,66),(112,200,190)
RING={**{k:G_ for k in 'abyssinian americanshorthair brazilian burmilla dragonli egyptianmau havana korat nebelung russianblue russianwhite samsawet singapura somali thaililac norwegian europea'.split()},**{k:B_ for k in 'balinese birman colorpoint himalayan javanese mekong neva ojos siamese snowshoe thai toybob ragamuffin'.split()},**{k:Y_ for k in 'bombay burmese karelian konja lykoi sphynx suphalak tiffanie yorkchocolate asian germanrex donskoy levkoy chausie'.split()},'chartreux':C_,'chantilly':Y_,'tonkinese':A_,'yule':Y_,'round':Y_,'ship':Y_,'vote':Y_,'orientalbicolor':Y_,'storyteller':None,'glow':None,'matagot':Y_,'witch':Y_,'persian':C_,'exotic':C_,'scottishfold':Y_,'mainecoon':G_}
ODD={'angora':(B_,C_),'khaomanee':(B_,Y_)}
BLACK=set('bombay konja germanrex karelian orientalbicolor lykoi captain yule vote round ship witch matagot king yorkchocolate'.split())
NOEYE=set()
BIG={'bombay':.40,'yule':.40,'egyptianmau':.38,'dragonli':.36,'lykoi':.36,'samsawet':.34,'siamese':.34,'sphynx':.36,'balinese':.33,'angora':.34,'burmilla':.34,'burmese':.33}
def peel(a):
    """線條有缺口的貼紙：只剝掉最外圈那一層白邊"""
    op=a[...,3]>30; D=nd.distance_transform_edt(np.pad(op,1))[1:-1,1:-1]; dk=op&(lum(a)<175); T=np.percentile(D[dk],12); T=min(T,.05*max(op.shape)); m=op&(D<=T+1)&(a[...,:3].min(2)>205); m|=op&(D<=T*.55); b=a.copy(); al=np.where(m,0,a[...,3]); l2,n2=nd.label(al>30); sz=nd.sum(al>30,l2,range(1,n2+1)); b[...,3]=np.where(np.isin(l2,[i+1 for i,q in enumerate(sz) if q>.004*op.sum()]),al,0); return b
def unhalo(a):
    h,w=a.shape[:2]; op=a[...,3]>30; wh=op&(a[...,:3].min(2)>232); lab,n=nd.label(wh|~op); edge=set(np.unique(np.r_[lab[0],lab[-1],lab[:,0],lab[:,-1]]))-{0}; m=np.isin(lab,list(edge))&wh
    if m.sum()<.02*op.sum(): return a
    m=nd.binary_dilation(m); b=a.copy(); al=np.where(m,0,a[...,3]); l2,n2=nd.label(al>30); sz=nd.sum(al>30,l2,range(1,n2+1)); keep=np.isin(l2,[i+1 for i,s in enumerate(sz) if s>.004*op.sum()]); b[...,3]=np.where(keep,al,0); return b
def restyle(k):
    a=np.array(Image.open(f'orig/{k}.webp').convert('RGBA')).astype(float); n=k[3:]; h,w=a.shape[:2]; s280=max(h,w)/280
    if n in('khaomanee','levkoy','lykoi','tonkinese','toybob','toyger','yorkchocolate'): a=unhalo(a)
    if n in('turkishvan','angora'): a=peel(a)
    if n=='turkishvan': l2,n2=nd.label(a[...,3]>30); sz=nd.sum(a[...,3]>30,l2,range(1,n2+1)); a[...,3]=np.where(l2==1+int(np.argmax(sz)),a[...,3],0)
    if n=='lykoi':
        m=(a[...,3]>30)&(a[...,:3].min(2)>190); D=nd.distance_transform_edt(np.pad(a[...,3]>30,1))[1:-1,1:-1]; a[...,3]=np.where(m&(D<9),0,a[...,3]); l2,n2=nd.label(a[...,3]>30); sz=nd.sum(a[...,3]>30,l2,range(1,n2+1)); a[...,3]=np.where(l2==1+int(np.argmax(sz)),a[...,3],0)
    if n=='kurilian':
        m=np.zeros((h,w),'uint8'); cv2.circle(m,(int(88*s280),int(109*s280)),int(9*s280),255,-1); a[...,:3]=cv2.inpaint(np.clip(a[...,:3],0,255).astype('uint8'),m,4,cv2.INPAINT_TELEA)
    if n=='ojos':
        op=a[...,3]>100; big=nd.binary_fill_holes(nd.binary_closing(np.pad(op,40),iterations=22))[40:-40,40:-40]; big=nd.binary_erosion(big,iterations=2); m=(big&~op).astype(float); m[:int(h*.33)]=0; m=blur(m,.6)[...,None]; al=a[...,3:]/255; a[...,:3]=a[...,:3]*al+np.array([255,254,247.])*(1-al); a[...,3:]=np.maximum(a[...,3:],m*255)
    if n in('americanbobtail','koreanbobtail','kurilian','mekong'):
        y={'americanbobtail':130,'koreanbobtail':136,'kurilian':136,'mekong':131}[n]*s280; x0,x1=(242*s280,277*s280); st=[([(x0-2*s280,y-7*s280),(x0+8*s280,y+2*s280),((x0+x1)/2,y+1*s280),(x1-9*s280,y+3*s280),(x1-1*s280,y-6*s280)],8*s280)]; m=brush((w,h),st,3); a[...,:3]=a[...,:3]*(1-m[...,None])+INK*m[...,None]; a[...,3]=np.maximum(a[...,3],m*255)
    op=a[...,3]>120; l=lum(a)
    if n not in BLACK:   # 黑線改成同樣的深棕色
        t=np.clip((52-l)/26,0,1)*(sat(a)<48)*op; a[...,:3]=a[...,:3]*(1-.85*t[...,None])+INK*.85*t[...,None]
    pairs=POS.get(k,[]) if n not in NOEYE else []
    for (x1,y1),(x2,y2) in pairs:
        d=float(np.hypot(x2-x1,y2-y1)); rgb=np.clip(a[...,:3],0,255).astype('uint8')[...,::-1].copy(); m=np.zeros((h,w),'uint8'); wide=n in RING and RING[n] is not None or n in ODD
        for x,y in((x1,y1),(x2,y2)): cv2.circle(m,(int(round(x)),int(round(y))),int(round(d*BIG.get(n,.30 if wide else .225)+1.5)),255,-1)
        m[~op]=0; f=cv2.inpaint(rgb,m,4,cv2.INPAINT_TELEA)[...,::-1].astype(float) if n not in('yule','bombay') else np.zeros((h,w,3))+({'yule':(3,3,4),'bombay':(27,26,30)}[n]); mm=blur(m/255.,.8)[...,None]; a[...,:3]=a[...,:3]*(1-mm)+f*mm
        sc=d/135*(1.06 if d/s280>40 else 1.0); r1,r2=ODD.get(n,(RING.get(n),RING.get(n)))
        dark=np.median(lum(a)[int(max(0,y1+d*.3)):int(y1+d*.45)+1,int(max(0,x1-d*.2)):int(x1+d*.1)+1])<95
        if dark and r1 is None and n not in RING: r1=r2=Y_
        bl=np.zeros((h,w)); yy,xx=np.mgrid[0:h,0:w]
        for x,y,sg in((x1,y1,-1),(x2,y2,1)): bl=np.maximum(bl,np.clip(1.25-np.hypot((xx-(x+sg*d*.24))/(d*.2),(yy-(y+d*.36))/(d*.125)),0,1))
        a=lay(a,(246,150,134),blur(bl,1.2)*op*(.42 if not dark else .3),False)
        a=eye(a,x1,y1,EL[0],r1,sc); a=eye(a,x2,y2,EL[1],r2,sc)
    # 紙的顆粒和小白點
    al=a[...,3].copy(); g=grain((h,w),len(n)*7+3); mid=np.clip((lum(a)-55)/40,0,1); r=np.random.default_rng(len(n)); sp=blur((r.random((h,w))>.9985).astype(float),.7)*2.2*np.clip((225-lum(a))/60,0,1); a[...,:3]=np.clip(a[...,:3]*(1+.017*(g*mid)[...,None])+(sp*mid*34)[...,None],0,255)
    a=np.dstack([warp(a[...,c],.45,5,11) for c in range(4)]); a[...,3]=np.where(al==0,np.minimum(a[...,3],60),a[...,3])
    return Image.fromarray(np.clip(a,0,255).astype('uint8'))
if __name__=='__main__':
    K=sys.argv[1:] or [os.path.basename(f)[:-5] for f in sorted(glob.glob('orig/*.webp'))]
    for k in K: restyle(k).save(f'new/{k}.png')
    K=[k for k in K if k!='br_street']
    for pg in range(0,len(K),35):
        w=Image.new('RGB',(7*285,5*305),(170,219,223)); d=ImageDraw.Draw(w)
        for i,k in enumerate(K[pg:pg+35]): im=Image.open(f'new/{k}.png'); s=280/max(im.size); im=im.resize((int(im.width*s),int(im.height*s)),Image.LANCZOS); w.paste(im,(i%7*285,i//7*305+14),im); d.text((i%7*285+2,i//7*305),k,fill='black')
        w.save(f'/tmp/n{pg//35}.png')
