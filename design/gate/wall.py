"""Height map, colours and materials of the carved wall (al-Aqmar shell). y up, 1 unit = width of a phone screen, ruby at the origin."""
import sys,subprocess,numpy as np,cv2,math,time; sys.path.insert(0,__file__.rsplit("/",2)[0]+"/art")
from scipy.spatial import cKDTree
import botany as B
from vec import smooth
HERE=__file__.rsplit("/",1)[0]; DEEP=.245
R_GEM,R_BEZ,R_BEAD,R_RING0,R_RING1,R_FL=.190,.207,.223,.236,.287,.300
ARCH=[(.455,-.365),(.455,.02),(.440,.19),(.375,.345),(.255,.475),(.120,.575),(0,.672)]
def sstep(a,b,x): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
def torus(d,w): return w*np.sqrt(np.clip(1-(d/w)**2,0,1))
def noise(shape,cell,rng,octs=5,gain=.5):
    H,W=shape; out=np.zeros(shape,np.float32); a=1.
    for o in range(octs):
        c=max(1.5,cell/2**o); g=rng.random((int(H/c)+4,int(W/c)+4)).astype(np.float32)*2-1
        M=np.float32([[c,0,-c*rng.random()],[0,c,-c*rng.random()]]); out+=a*cv2.warpAffine(g,M,(W,H),flags=cv2.INTER_CUBIC); a*=gain
    return out
def relief_of(S,st,groove=.5):
    """bas-relief (0..1) from the depth buffer of a plant scene"""
    Z,D=S.Z,S.D; m=D>=0; z=np.where(m,Z,0); lo,hi=np.percentile(z[m],2),np.percentile(z[m],98); n=np.where(m,np.clip((z-lo)/(hi-lo+1e-6),0,1.15),0)
    h=np.where(m,.42+.58*n,0).astype(np.float32); d=cv2.distanceTransform(m.astype(np.uint8),cv2.DIST_L2,5); h*=np.clip(d/3.2,0,1)**.5
    g=np.zeros(Z.shape,np.uint8)
    for s_ in st:
        if s_["tone"]==2: continue
        q=np.round(s_["p"]*S.SS*8).astype(np.int32); cv2.polylines(g,[q.reshape(-1,1,2)],False,255 if s_["tone"]==0 else 150,2 if s_["tone"]==0 else 1,cv2.LINE_AA,3)
    return cv2.GaussianBlur(h-groove*.10*(g/255.)*m,(0,0),.7)
def build(x0,x1,y0,y1,ppu,wide=False,seed=2):
    rng=np.random.default_rng(seed); W,Hh=int(round((x1-x0)*ppu)),int(round((y1-y0)*ppu)); xs=x0+(np.arange(W)+.5)/ppu; ys=y1-(np.arange(Hh)+.5)/ppu; X,Y=np.meshgrid(xs.astype(np.float32),ys.astype(np.float32))
    r=np.hypot(X,Y); th=np.arctan2(Y,X); g=np.zeros_like(X); h=np.zeros_like(X); gold=np.zeros(X.shape,bool)
    half=smooth(ARCH,400); poly=np.vstack([half,(half*[-1,1])[::-1][1:]]); px=lambda p: np.round(np.c_[(p[:,0]-x0)*ppu-.5,(y1-p[:,1])*ppu-.5]*16).astype(np.int32)
    ins=np.zeros(X.shape,np.uint8); cv2.fillPoly(ins,[px(poly)],1,cv2.LINE_8,4); ins=ins.astype(bool)
    L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(poly,axis=0),axis=1))]; t=np.linspace(0,L[-1],6000); dens=np.c_[np.interp(t,L,poly[:,0]),np.interp(t,L,poly[:,1])]
    tree=cKDTree(dens); near=(np.abs(X)<.60)&(Y<.80)&(Y>-.37); dist=np.full(X.shape,9.,np.float32); al=np.zeros_like(dist); dd,ii=tree.query(np.c_[X[near],Y[near]],workers=-1); dist[near]=dd; al[near]=t[ii]; s=np.where(ins,-dist,dist)
    ang=np.arctan2(poly[:,1],poly[:,0]); full=np.vstack([poly,np.c_[np.linspace(-.455,.455,200),np.full(200,-.365)]]); fa=np.arctan2(full[:,1],full[:,0]); o=np.argsort(fa); Rb=lambda a: np.interp(a,fa[o],np.hypot(*full[o].T),period=2*np.pi)
    # ---- shell
    N=44; q=(th-np.pi/2)*N/(2*np.pi)+.5; fl=np.floor(q); tt=(q-fl-.5)*2; thc=(fl)*2*np.pi/N+np.pi/2; thc=(thc+np.pi)%(2*np.pi)-np.pi; Rc=Rb(thc); rho=np.clip(r/np.maximum(Rb(th),1e-3),0,1)
    hood=-DEEP*(1-rho**2.1); wid=2*np.pi*np.maximum(r,.05)/N; ew=wid*.62; e=(Rc-.012)*np.cos(np.clip(th-thc,-.2,.2))**-1-r; v=np.clip((ew-e)/ew,0,9); d2=(tt*1.03)**2+v**2
    fld=wid*.46*np.sqrt(np.clip(1-d2,0,1))*sstep(R_FL-.004,R_FL+.020,r)
    lip=np.clip(1-np.abs(np.sqrt(d2)-1)/.16,0,1)*.0016*(v>0)
    shell=hood-fld+lip
    inner=ins&(Y>-.365); h=np.where(inner,shell,h); sc_=(np.abs(np.sqrt(d2)-1.10)*wid/2<.0019)&(v>.02)&inner&(r>R_FL+.03)&(Y>-.350); gold|=sc_; h=np.where(sc_,h+.0012,h)
    # ---- medallion
    base=-DEEP+.022; m=r<R_FL; hm=np.full_like(h,base); hm=np.where(r<R_GEM-.004,base-.05,hm)
    bez=torus(r-(R_GEM+R_BEZ)/2,(R_BEZ-R_GEM)/2+.003)*1.5; hm=np.maximum(hm,base+np.where(np.abs(r-(R_GEM+R_BEZ)/2)<(R_BEZ-R_GEM)/2+.003,bez+.010,-9)); gold|=np.abs(r-(R_GEM+R_BEZ)/2)<(R_BEZ-R_GEM)/2+.003
    nb=84; a_=((th*nb/(2*np.pi))%1-.5)*2*np.pi*R_BEAD/nb; db=np.hypot(a_,r-R_BEAD); rb=.0074; hm=np.maximum(hm,np.where(db<rb,base+.002+np.sqrt(np.clip(rb*rb-db*db,0,1)),-9)); gold|=(db<rb)&m; gold|=(np.abs(r-R_BEAD)<.0105)&m
    # carved wreath in the ring (a vine bent into a circle)
    Lr=2*np.pi*(R_RING0+R_RING1)/2; hr=(R_RING1-R_RING0); U=620; S=B.Scene(int(Lr*U)+1,int(hr*U)+8); S.SS=3.0; w_=S.W; k=13; xx=np.linspace(-20,w_+20,1600); C=np.c_[xx,(S.H)/2+5.6*np.sin(2*np.pi*k*xx/w_),2+0*xx]; B.tube(S,C,1.15,1.15,0,1,rng=None,hatch=False)
    for i in range(2*k+2):
        xc=(i+.02)*w_/(2*k); sg=1 if i%2 else -1; p=np.array([xc,S.H/2+5.6*math.sin(2*np.pi*k*xc/w_),3.]); B.leaf(S,p,B.V(.72,sg*.70,.15),23,4.2,rng,0,bend=-.2,roll=.25*sg,cup=.35,wave=.02,veins=4); B.leaf(S,p+B.V(6,-sg*1.2,0),B.V(.80,-sg*.35,.1),15,2.8,rng,0,bend=.2,roll=-.2*sg,cup=.35,wave=.02,veins=3)
    st=S.solve(minlen=1); rel=relief_of(S,st,.6); u=((th/(2*np.pi))%1)*(w_*S.SS-1); vv=(R_RING1-r)/hr*(S.H*S.SS-1); rr=cv2.remap(rel,u.astype(np.float32),vv.astype(np.float32),cv2.INTER_LINEAR,borderValue=0); ring=(r>R_RING0)&(r<R_RING1)
    hm=np.where(ring,base-.004+.0105*rr,hm); gold|=ring&(rr>.16)
    for c_,w2,k2 in((R_RING0-.0025,.0035,1.2),(R_RING1+.005,.0070,1.15)): hm=np.maximum(hm,np.where(np.abs(r-c_)<w2,base+torus(r-c_,w2)*k2,-9))
    h=np.where(m,np.maximum(hm,np.where(r>R_RING1+.010,shell,-9)),h)
    # ---- archivolt
    out=~ins&(Y>-.37); lev=.016; h=np.where(out,lev,h)
    def band(c_,w2,k2,up=0.,g_=False):
        nonlocal h,gold
        z=np.abs(s-c_)<w2; z&=Y>-.365; h=np.where(z,np.maximum(h,lev+up+torus(s-c_,w2)*k2),h); gold=np.where(z,g_,gold)
    h=np.where((np.abs(s-.004)<.009)&(Y>-.365),lev+.004+torus(s-.004,.009)*1.2,h)
    gr=(s>.014)&(s<.034)&(Y>-.365); h=np.where(gr,lev-.006,h); gold|=gr; p_=L[-1]/round(L[-1]/.0182); a_=((al/p_)%1-.5)*p_; db=np.hypot(a_,s-.024); rb=.0080; h=np.where(gr&(db<rb),lev-.004+np.sqrt(np.clip(rb*rb-db*db,0,1)),h); gold=np.where(gr&(db<rb),False,gold)
    band(.042,.0085,1.1); band(.0565,.0022,.5,0.,True); 
    # ---- cornice with the stitch pattern of a kasab topi
    yc=-Y; c0,c1=.365,.515; corn=(yc>c0)&(yc<c1); h=np.where(corn,.010,h); gold=np.where(corn,False,gold)
    for yy,w2,k2,up,gg in((.374,.0095,1.15,.012,False),(.3895,.0030,.8,.010,True),(.4905,.0030,.8,.010,True),(.506,.0095,1.15,.012,False)): z=np.abs(yc-yy)<w2; h=np.where(z,.010+up+torus(yc-yy,w2)*k2,h); gold=np.where(z,gg,gold)
    cw,ch=.0114,.0090; rows=10; y_=.395; col=np.floor(X/cw); row=np.floor((yc-y_)/ch); fx=(X/cw-col-.5)*2; fy=((yc-y_)/ch-row-.5)*2; inb=(row>=0)&(row<rows)
    cx=np.abs(((col+.0)%18)-8.5); cy=np.abs(row-4.5); mm=cx*.62+cy; pat=((mm>3.9)&(mm<5.05))|(mm<1.35)|((mm>6.6)&(cy<2.2)&(cx>7.6)); sk=fx-.30*fy*np.where(row%2==0,1,-1); bump=np.sqrt(np.clip(1-np.abs(sk)**2.4*.96-np.abs(fy)**2.4*.96,0,1)); h=np.where(inb,.008+.0062*bump,h); gold=np.where(inb,~pat,gold)
    # ---- slab under it
    slab=yc>=c1; h=np.where(slab,.0,h); hw=(.455 if not wide else .455); yb=-y0 if not wide else -y0; 
    fr=np.maximum(np.abs(X)-hw,np.maximum((c1+.030)-yc,yc-(yb-.045))); z=(np.abs(fr)<.0016)&slab; gold|=z; h=np.where(z,.0022,h)
    if not wide:
        fl_=(np.abs(X)>.4790)&~corn&(yc<c0); 
    # ---- carved boughs in the spandrels
    SC=560.; bw,bh=(.52,.64) if not wide else (.80,1.34)
    S=B.Scene(int(bw*SC),int(bh*SC)); S.SS=max(1.5,ppu/SC); ox,oy=(.030,.900) if not wide else (.545,.705); P=lambda x,y,z=0:((x-ox)*SC,(oy-y)*SC,z)
    r2=np.random.default_rng(11 if not wide else 5)
    if not wide:
        M=B.curve([P(.60,.36,0),P(.485,.43,4),P(.462,.56,8),P(.405,.655,10),P(.31,.715,10),P(.215,.745,6)]); B.tube(S,M,4.4,2.0,0,1,rng=None,hatch=False); B.leaves(S,M,[.22,.36,.50,.63,.76,.89],56,r2,0,1,both=True,ratio=.18)
        F=[]; a_,_=B.at(M,.43); T=B.curve([tuple(a_),P(.470,.700,12),P(.452,.735,14)],n=30); B.tube(S,T,2.2,2,0,1,rng=None,hatch=False); B.fruit(S,P(.436,.788,18),B.V(-.18,-.9,.3),27,r2,0,hatch=.6)
        a_,_=B.at(M,.995); B.flower(S,P(.212,.747,8),B.V(-.92,-.12,.4),37,r2,0)
    else:
        M=B.curve([P(1.34,-.50,0),P(1.06,-.34,4),P(.84,-.10,8),P(.79,.14,10),P(.88,.36,10),P(.835,.535,6)]); B.tube(S,M,7,2.2,0,1,rng=None,hatch=False); B.leaves(S,M,[.30,.40,.50,.60,.70,.80,.90],92,r2,0,1,both=True,ratio=.17)
        for u_,e_,R_ in((.36,(1.095,-.06),50),(.56,(1.055,.28),42)):
            a_,_=B.at(M,u_); T=B.curve([tuple(a_),P((e_[0]+a_[0]/SC+ox)/2,e_[1]+.10,12),P(*e_,16)],n=40); B.tube(S,T,3.2,2.4,0,1,rng=None,hatch=False); B.fruit(S,P(e_[0]+.02,e_[1]-R_/SC*.92,22),B.V(.15,.92,.3),R_,r2,0,hatch=.6)
        B.flower(S,P(.832,.545,8),B.V(-.25,-.88,.42),62,r2,0)
    st=S.solve(minlen=2); rel=relief_of(S,st,.8); kx=S.W*S.SS/bw
    mx=((np.abs(X)-ox)*SC*S.SS).astype(np.float32); my=((oy-Y)*SC*S.SS).astype(np.float32); rr=cv2.remap(rel,mx,my,cv2.INTER_LINEAR,borderValue=0)
    lim=(s>.064)&(yc<c0) if not wide else ((np.abs(X)>.575)&(yc<c0)); flat=out&lim; h=np.where(flat,h-.006*sstep(.064,.072,s if not wide else np.abs(X)-.51)+.0175*rr,h)
    # ---- marble
    sc=ppu/1080.; n1=noise(X.shape,300*sc,rng,6,.55); n2=noise(X.shape,420*sc,rng,6,.52); wx=(np.arange(W)[None]+n1*150*sc).astype(np.float32)+np.zeros((Hh,1),np.float32); wy=(np.arange(Hh)[:,None]+n2*150*sc).astype(np.float32)+np.zeros((1,W),np.float32)
    base_=noise(X.shape,520*sc,rng,4,.5); vn=cv2.remap(base_,wx,wy,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT); vein=np.exp(-np.abs(vn)/.022)*np.clip(.35+noise(X.shape,260*sc,rng,3),0,1); cloud=noise(X.shape,600*sc,rng,4,.5)
    A=np.array([.905,.875,.825],np.float32)+cloud[...,None]*np.array([.020,.022,.026],np.float32); A=A*(1-.30*vein[...,None])+np.array([.60,.49,.34],np.float32)*(.30*vein[...,None]); A=np.where(gold[...,None],np.array([.96,.70,.33],np.float32),A); A=np.where((r<R_GEM-.004)[...,None],np.array([.05,.012,.014],np.float32),A)
    return h.astype(np.float32),np.clip(A,0,.96).astype(np.float32),gold&(r>=R_GEM-.004),(W,Hh)
def bake(h,A,gold,ppu,x0,y1,spp,mode,name):
    Hh,W=h.shape; f=f"{HERE}/{name}.in"
    with open(f,"wb") as o: (h*ppu).astype(np.float32).tofile(o); A.tofile(o); gold.astype(np.uint8).tofile(o)
    subprocess.run([HERE+"/bake",f,f"{HERE}/{name}.out",str(W),str(Hh),str(spp),str(mode),str(-x0*ppu),str(y1*ppu),str(.045*ppu),str(.16*ppu)],check=True)
    return np.fromfile(f"{HERE}/{name}.out",np.float32).reshape(Hh,W,3)
def tone(L,ex=.60):
    x=L*ex; x=x*(2.51*x+.03)/(x*(2.43*x+.59)+.14); return (np.clip(x,0,1)**(1/2.2)*255).astype(np.uint8)
if __name__=="__main__":
    kind,ppu,spp,out=sys.argv[1],float(sys.argv[2]),int(sys.argv[3]),sys.argv[4]; t=time.time(); ext=(-.5,.5,-1.25,.86) if kind=="tall" else (-1.28,1.28,-.86,.74)
    h,A,g,(W,H)=build(*ext,ppu,wide=kind!="tall"); print("map",W,H,round(time.time()-t,1),"s",flush=True); t=time.time()
    D=bake(h,A,g,ppu,ext[0],ext[3],spp,0,kind+"_day"); print("day",round(time.time()-t,1),"s"); np.save(f"{HERE}/{kind}_day.npy",D.astype(np.float16)); cv2.imwrite(out+"_day.png",tone(D)[...,::-1])
    t=time.time(); G=bake(h,A,g,ppu,ext[0],ext[3],max(16,spp*2//5),1,kind+"_glow"); print("glow",round(time.time()-t,1),"s",G.max()); np.save(f"{HERE}/{kind}_glow.npy",G.astype(np.float16)); cv2.imwrite(out+"_glow.png",tone(G,1.2)[...,::-1])
