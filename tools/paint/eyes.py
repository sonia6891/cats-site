# 找每張圖的眼睛：成對的圓形深色塊
from PIL import Image, ImageDraw
import numpy as np, glob, os, json
from scipy import ndimage as nd
I='/home/claude/pocketjoystudio-site/catmap/img/'
def find(a):
    h,w=a.shape[:2]; l=a[...,:3]@[.299,.587,.114]; op=a[...,3]>200; best=None
    s=a[...,:3].max(2)-a[...,:3].min(2)
    for th in (70,95,50,120):
        m=(l<th)&op; lab,n=nd.label(m); 
        if n==0: continue
        ob=nd.find_objects(lab); C=[]
        for i,o in enumerate(ob):
            H=o[0].stop-o[0].start; W=o[1].stop-o[1].start
            if not(w*.018<W<w*.16 and w*.018<H<w*.16 and .55<W/H<1.8): continue
            ar=(lab[o]==i+1).sum(); f=ar/(W*H)
            if f<.52: continue
            cy,cx=(o[0].start+o[0].stop)/2,(o[1].start+o[1].stop)/2
            if cy>h*.62: continue
            C.append((cx,cy,W,H,f))
        for i in range(len(C)):
            for j in range(len(C)):
                A,B=C[i],C[j]; dx=B[0]-A[0]
                if dx<w*.07 or dx>w*.42: continue
                if abs(A[1]-B[1])>dx*.35: continue
                rs=(A[2]*A[3])/(B[2]*B[3])
                if not .4<rs<2.5: continue
                sz=np.sqrt(A[2]*A[3]); sc=abs(A[1]-B[1])/dx+abs(np.log(rs))*.5+abs(sz/dx-.24)*1.2-(A[4]+B[4])*.4
                if best is None or sc<best[0]: best=(sc,A,B)
        if best: break
    return best
if __name__=='__main__':
    R={}; K=sorted(glob.glob(I+'tl_*.webp')+glob.glob(I+'br_*.webp'))
    for f in K:
        a=np.array(Image.open(f).convert('RGBA')).astype(float); b=find(a); k=os.path.basename(f)[:-5]; R[k]=[[round(x,1) for x in e[:4]] for e in b[1:]] if b else None
    json.dump(R,open('eyes.json','w'))
    n=0; P=[k for k in R]; print(len(P),[k for k in P if not R[k]])
    for pg in range(0,len(P),35):
        w=Image.new('RGB',(7*285,5*305),(170,219,223)); d=ImageDraw.Draw(w)
        for i,k in enumerate(P[pg:pg+35]):
            im=Image.open(I+k+'.webp').convert('RGBA'); s=280/max(im.size); im=im.resize((int(im.width*s),int(im.height*s)),Image.LANCZOS); x,y=i%7*285,i//7*305; w.paste(im,(x,y+14),im); d.text((x+2,y),k,fill='black')
            if R[k]:
                for cx,cy,W,H in R[k]: d.ellipse((x+(cx-W*.9)*s,y+14+(cy-H*.9)*s,x+(cx+W*.9)*s,y+14+(cy+H*.9)*s),outline=(255,0,160),width=2)
        w.save(f'/tmp/e{pg//35}.png')
