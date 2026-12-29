# 用同畫風的貓拼新場景；道具也用同一種棕色毛筆線加顆粒感
from cats import *
def obj(size,items,seed=1):
    """items: (種類, 點, 顏色, 線寬)。poly=直線多邊形 curve=平滑封閉 line=毛筆線 fill=沒有外框的色塊"""
    w,h=size; o=np.zeros((h,w,4))
    for n,(kind,pts,col,wd) in enumerate(items):
        im=Image.new('L',(w*2,h*2),0); d=ImageDraw.Draw(im)
        if kind=='line':
            m=brush(size,[(pts,wd)],seed+n); c=np.array(col,float)
        else:
            if kind in('curve','fillc'): pts=[tuple(p) for p in cat_curve(list(pts)+[pts[0],pts[1]])]
            elif kind=='ell': x0,y0,x1,y1=pts; pts=[((x0+x1)/2+(x1-x0)/2*np.cos(t),(y0+y1)/2+(y1-y0)/2*np.sin(t)) for t in np.linspace(0,2*np.pi,90)]
            elif kind=='fille': x0,y0,x1,y1=pts; pts=[((x0+x1)/2+(x1-x0)/2*np.cos(t),(y0+y1)/2+(y1-y0)/2*np.sin(t)) for t in np.linspace(0,2*np.pi,90)]
            q=[(x*2,y*2) for x,y in pts]; d.polygon(q,fill=255); m=np.array(im.resize((w,h),Image.LANCZOS))/255.; m=blur(warp(m,1.6,23,seed),.5)
            if wd:
                im=Image.new('L',(w*2,h*2),0); d=ImageDraw.Draw(im); q=q+[q[0],q[1]]; d.line(q,fill=255,width=int(wd*2),joint='curve'); [d.ellipse((x-wd,y-wd,x+wd,y+wd),fill=255) for x,y in q]
                e=blur(warp(np.array(im.resize((w,h),Image.LANCZOS))/255.,1.6,23,seed),.4); e=np.clip(e*(1+.05*grain((h,w),seed)),0,1)
            c=np.array(col,float)
        g=1+.022*grain((h,w),seed+n)[...,None]; al=o[...,3:]/255; M=m[...,None]; A_=M+al*(1-M); o[...,:3]=np.where(A_>0,(np.clip(c*g,0,255)*M+o[...,:3]*al*(1-M))/np.maximum(A_,1e-6),0); o[...,3:]=A_*255
        if kind not in('line','fillc','fille','fill') and wd: E=e[...,None]; al=o[...,3:]/255; A_=E+al*(1-E); o[...,:3]=np.where(A_>0,(INK*E+o[...,:3]*al*(1-E))/np.maximum(A_,1e-6),0); o[...,3:]=A_*255
    return Image.fromarray(np.clip(o,0,255).astype('uint8'))
def spr(k,j,h,crop=None,flip=False):
    f=frame(cat(k,j),k); f=f.crop((0,0,FW,crop)) if crop else f; s=h/662; f=f.resize((round(f.width*s),round(f.height*s)),Image.LANCZOS); return f.transpose(Image.FLIP_LEFT_RIGHT) if flip else f
def bow(k): return {0:(206,66,54),6:(140,200,210)}.get(k,(250,206,92))
def withbow(k,j):
    f=frame(cat(k,j),k); y=306 if k in(0,1,2,3,5) else 366; x=233 if k in(0,1,2,3,5) else 315; c=bow(k)
    f.alpha_composite(obj((FW,FH),[('curve',[(x-2,y),(x-26,y-19),(x-47,y-17),(x-49,y),(x-47,y+18),(x-26,y+19)],c,8),('curve',[(x+2,y),(x+26,y-19),(x+47,y-17),(x+49,y),(x+47,y+18),(x+26,y+19)],c,8),('ell',(x-12,y-13,x+12,y+13),c,8)],k+3)); return f
def stage(size,shadow=None):
    im=Image.new('RGBA',size,(0,0,0,0))
    if shadow: im.alpha_composite(obj(size,[('fille',s,(226,232,240),0) for s in shadow]))
    return im
def out(im,name,w=480):
    b=im.getchannel('A').point(lambda v:255 if v>8 else 0).getbbox(); im=im.crop(b); im=im.resize((w,round(im.height*w/im.width)),Image.LANCZOS) if im.width>w else im; im.save(f'out/{name}.webp',quality=88,method=6); im.save(f'out/{name}.png'); return im
if __name__=='__main__':
    import os,sys; os.makedirs('out',exist_ok=True)
    # 合唱團：八隻、兩個表情，一張圖
    sh=Image.new('RGBA',(8*260,2*344),(0,0,0,0)); B={}
    for k in range(8):
        for j in (0,1): B[k,j]=withbow(k,j); sh.alpha_composite(B[k,j].resize((260,344),Image.LANCZOS),(k*260,j*344))
    sh.save('out/choir-sheet.webp',quality=86,method=6)
    P=lambda im,f,x,y,h: im.alpha_composite(f.resize((round(f.width*h/f.height),h),Image.LANCZOS),(x,y))
    im=stage((1300,1010),[(60,900,1240,1000)]); 
    for k,x in((5,120),(3,440),(7,750)): P(im,B[k,1],x,20,640)
    for k,x in((1,-10),(4,265),(0,590),(2,880)): P(im,B[k,1],x,430,540)
    out(im,'choir')
    # 米克斯：橘、三花、黑
    im=stage((1100,720),[(30,610,1080,712)])
    for k,x in((1,-20),(2,620),(4,270)): im.alpha_composite(spr(k,0,650),(x,20))
    out(im,'street')
    # 英短
    im=stage((640,760),[(60,640,590,752)]); im.alpha_composite(spr(0,0,690),(60,15)); out(im,'british',400)
    # 紙箱裡的莉亞
    im=stage((760,800),[(30,700,740,796)]); im.alpha_composite(spr(6,0,640),(150,10))
    TAN,TD,TL=(214,166,112),(188,138,88),(230,190,140)
    im.alpha_composite(obj((760,800),[('poly',[(110,430),(40,370),(196,352),(250,410)],TL,10),('poly',[(650,430),(724,372),(570,352),(520,410)],TL,10),('poly',[(100,430),(660,430),(640,750),(122,750)],TAN,11),('fill',[(118,640),(646,640),(638,742),(128,742)],TD,0),('fill',[(345,436),(415,436),(412,560),(348,560)],TL,0),('line',[(345,436),(348,500),(346,560)],(160,112,70),5),('line',[(415,436),(412,500),(414,560)],(160,112,70),5),('ell',(222,398,304,470),(255,254,247),9),('ell',(456,398,538,470),(255,254,247),9),('line',[(250,440),(250,452),(250,464)],INK,6),('line',[(276,440),(276,452),(276,464)],INK,6),('line',[(484,440),(484,452),(484,464)],INK,6),('line',[(510,440),(510,452),(510,464)],INK,6),('fillc',[(500,620),(520,606),(540,620),(536,640),(504,640)],(150,104,66),0),('fille',(486,590,502,610),(150,104,66),0),('fille',(506,578,522,598),(150,104,66),0),('fille',(526,578,542,598),(150,104,66),0),('fille',(544,592,558,612),(150,104,66),0)],4)); out(im,'box')
    # 貓砂：阿麗莎坐在砂盆裡，莉亞在旁邊
    im=stage((1000,800),[(20,700,985,796)]); im.alpha_composite(spr(6,0,590),(0,170)); im.alpha_composite(spr(0,0,600),(430,40))
    BL,BD=(142,204,212),(110,176,188)
    im.alpha_composite(obj((1000,800),[('fillc',[(440,560),(520,520),(620,540),(690,524),(800,530),(890,560),(890,600),(440,600)],(238,222,190),0),('poly',[(400,570),(925,570),(938,612),(388,612)],(176,224,228),11),('poly',[(408,614),(918,614),(890,752),(438,752)],BL,11),('fill',[(424,690),(904,690),(888,744),(446,744)],BD,0)]+[('fille',(x,y,x+9,y+7),(198,176,140),0) for x,y in((470,548),(520,540),(500,556),(860,552),(820,545),(840,560),(880,562))],6)); out(im,'litter')
    # 出門：行李箱
    im=stage((1160,800),[(30,700,1140,796)]); im.alpha_composite(spr(6,0,620),(20,140)); im.alpha_composite(spr(0,0,650),(640,110))
    R,RD=(222,104,84),(190,78,64)
    im.alpha_composite(obj((1160,800),[('line',[(520,470),(520,340),(535,322),(650,322),(664,340),(664,470)],INK,30),('line',[(520,470),(520,342),(537,324),(648,324),(664,342),(664,470)],(190,180,176),13),('ell',(462,730,502,770),(90,80,84),9),('ell',(682,730,722,770),(90,80,84),9),('curve',[(450,480),(470,452),(590,446),(712,452),(734,480),(736,600),(732,724),(712,746),(590,750),(470,746),(450,724),(446,600)],R,11),('line',[(500,466),(497,600),(500,734)],RD,12),('line',[(684,466),(687,600),(684,734)],RD,12),('ell',(556,560,632,636),(255,240,205),8),('fillc',[(580,612),(594,600),(608,612),(604,624),(584,624)],INK,0),('fille',(572,586,584,600),INK,0),('fille',(588,576,600,592),INK,0),('fille',(604,586,616,600),INK,0)],8)); out(im,'trip')
    # 貓抓板
    im=stage((900,820),[(30,716,880,812)]); im.alpha_composite(spr(5,0,650),(330,130)); SA,SB=(226,196,148),(196,160,108)
    it=[('curve',[(60,730),(90,700),(210,692),(330,700),(362,730),(330,768),(210,778),(90,768)],(140,196,140),11),('poly',[(140,180),(280,180),(280,716),(140,716)],SA,11)]+[('line',[(146,y+10),(210,y-3),(274,y-16)],SB,9) for y in range(214,716,34)]+[('curve',[(92,150),(120,116),(210,106),(300,116),(328,150),(300,190),(210,200),(120,190)],(250,206,92),11),('line',[(228,360),(238,400),(230,440)],(160,120,76),7),('line',[(250,350),(260,396),(252,446)],(160,120,76),7)]
    im.alpha_composite(obj((900,820),it,9)); out(im,'scratch')
    # 貓齡四個階段
    for n,(k,h) in enumerate(((7,430),(1,640),(3,650))): im=stage((560,740),[(60 if n else 110,650,510 if n else 450,730)]); f=spr(k,0,h); im.alpha_composite(f,((560-f.width)//2,695-f.height)); out(im,f'age{n}',360)
    s=Image.open(G+'../img/nikko.webp').convert('RGBA'); print(s.size)
    import glob; K=['choir','street','british','box','litter','trip','scratch','age0','age1','age2']; w=Image.new('RGB',(5*400,2*400),(170,219,223))
    for i,k in enumerate(K): a=Image.open(f'out/{k}.png'); a.thumbnail((390,390)); w.paste(a,(i%5*400,i//5*400),a)
    w.save('/tmp/s.png')
