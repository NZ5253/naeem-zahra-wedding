"""A seamless piece of kasab-topi ribbon (gold thread with a white pattern), path traced like the wall."""
import sys,numpy as np,cv2; sys.path.insert(0,__file__.rsplit("/",1)[0]); import wall as W
PX,SPP,out=int(sys.argv[1]),int(sys.argv[2]),sys.argv[3]          # pixels per stitch across, samples, output
C,R=18,12; cw,ch=PX,int(round(PX*.80)); per=C*cw; edge=int(ch*1.5); H=R*ch+2*edge; Wd=per*3
xs=np.arange(Wd)+.5; ys=np.arange(H)+.5; X,Y=np.meshgrid(xs.astype(np.float32),ys.astype(np.float32))
row=np.floor((Y-edge)/ch); fy=((Y-edge)/ch-row-.5)*2; sh=np.where(row%2==0,.0,.0); col=np.floor(X/cw+sh); fx=(X/cw+sh-col-.5)*2; inb=(row>=0)&(row<R)
c=col%C; cx=np.abs(c-(C-1)/2); cy=np.abs(row-(R-1)/2)
m=cx*.62+cy
pat=((m>3.9)&(m<5.05))|(m<1.35)|((m>6.6)&(cy<2.2)&(cx>7.6))       # the same diamonds as the band on the wall
sk=fx-.30*fy*np.where(row%2==0,1,-1); bump=np.sqrt(np.clip(1-np.abs(sk)**2.4*.96-np.abs(fy)**2.4*.96,0,1))
twist=.5+.5*np.sin((fx*1.0+fy*1.6*np.where(row%2==0,1,-1))*5.2)
h=np.where(inb,.30*ch+ch*.62*bump+ch*.05*twist*bump,0.)
for e in(edge*.5,H-edge*.5):                                       # corded edges
    d=(Y-e)/(edge*.46); tw=.5+.5*np.sin((X/cw*2*np.pi)*1.0+d*1.7); z=np.abs(d)<1; h=np.where(z,np.maximum(h,.18*ch+edge*.50*np.sqrt(np.clip(1-d**2,0,1))*(.86+.14*tw)),h)
gold=~(inb&pat); rng=np.random.default_rng(3); per_st=rng.random((R+2,C*1)).astype(np.float32); ri=np.clip(row+1,0,R+1).astype(int); ci=(col%C).astype(int); v=per_st[ri,ci][...,None]
A=np.where(gold[...,None],np.array([.96,.70,.33],np.float32)*(.90+.10*v),np.array([.93,.90,.84],np.float32)*(.94+.06*v)).astype(np.float32)
f=W.HERE+"/ribbon"; h=h.astype(np.float32)
import subprocess
with open(f+".in","wb") as o: h.tofile(o); A.tofile(o); gold.astype(np.uint8).tofile(o)
subprocess.run([W.HERE+"/bake",f+".in",f+".out",str(Wd),str(H),str(SPP),"0",str(Wd/2),str(-H*30),str(1),str(2)],check=True)
D=np.fromfile(f+".out",np.float32).reshape(H,Wd,3)[:,per:2*per]
x=D*.62; x=np.clip(x*(2.51*x+.03)/(x*(2.43*x+.59)+.14),0,1); I=(np.sqrt(x)*255+.5).astype(np.uint8)[...,::-1]
cv2.imwrite(out,cv2.resize(I,(264,176),interpolation=cv2.INTER_AREA),[cv2.IMWRITE_WEBP_QUALITY,82])
