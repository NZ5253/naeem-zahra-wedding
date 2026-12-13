"""3-D modelled pomegranate branches -> pen strokes with hidden lines removed (an engraver's drawing, computed)."""
import numpy as np, math, warnings; warnings.filterwarnings("ignore")
from numba import njit
from matplotlib import _contour
def zero_lines(z):
    ny,nx=z.shape; x,y=np.meshgrid(np.arange(nx,dtype=float),np.arange(ny,dtype=float))
    r=_contour.QuadContourGenerator(x,y,np.asarray(z,float),None,False,0).create_contour(0.0)
    return r[0] if isinstance(r,tuple) else r
V=lambda *a: np.array(a,float)
def unit(v): return v/(np.linalg.norm(v)+1e-12)
def axis_rot(v,k,a):
    k=unit(k); return v*math.cos(a)+np.cross(k,v)*math.sin(a)+k*np.dot(k,v)*(1-math.cos(a))
@njit(cache=True)
def raster(T,I,Z,D):
    H,W=Z.shape
    for n in range(T.shape[0]):
        ax,ay,az,bx,by,bz,cx,cy,cz=T[n,0,0],T[n,0,1],T[n,0,2],T[n,1,0],T[n,1,1],T[n,1,2],T[n,2,0],T[n,2,1],T[n,2,2]
        x0=max(0,int(min(ax,bx,cx)));x1=min(W-1,int(max(ax,bx,cx))+1);y0=max(0,int(min(ay,by,cy)));y1=min(H-1,int(max(ay,by,cy))+1)
        d=(by-cy)*(ax-cx)+(cx-bx)*(ay-cy)
        if abs(d)<1e-9: continue
        for y in range(y0,y1+1):
            for x in range(x0,x1+1):
                l=((by-cy)*(x-cx)+(cx-bx)*(y-cy))/d; m=((cy-ay)*(x-cx)+(ax-cx)*(y-cy))/d; k=1-l-m
                if l>=-1e-4 and m>=-1e-4 and k>=-1e-4:
                    z=l*az+m*bz+k*cz
                    if z>Z[y,x]: Z[y,x]=z; D[y,x]=I[n]
@njit(cache=True)
def visible(P,own,Z,D,eself,eother,halo):
    H,W=Z.shape; out=np.ones(P.shape[0],np.uint8); r=int(halo)
    for i in range(P.shape[0]):
        x=int(round(P[i,0]));y=int(round(P[i,1]));z=P[i,2]
        if x<0 or y<0 or x>=W or y>=H: continue
        if D[y,x]==own:
            if Z[y,x]>z+eself: out[i]=0; continue
        elif Z[y,x]>z+eother: out[i]=0; continue
        if r>0:
            hit=False
            for dy in range(-r,r+1):
                for dx in range(-r,r+1):
                    if dx*dx+dy*dy>r*r: continue
                    X=x+dx;Y=y+dy
                    if X<0 or Y<0 or X>=W or Y>=H: continue
                    if D[Y,X]!=own and D[Y,X]>=0 and Z[Y,X]>z+eother+r*2.2: hit=True; break
                if hit: break
            if hit: out[i]=0
    return out
class Scene:
    SS=2.0                                   # depth-buffer pixels per unit
    def __init__(s,W,H): s.W,s.H=W,H; s.T=[];s.I=[];s.C=[];s.n=0;s.fills=[]
    def new(s): s.n+=1; return s.n
    def flat(s,polys,z=0.):
        """flat shapes (letters) that hide what is behind them; holes by even-odd per shape list"""
        oid=s.new(); s.fl=getattr(s,'fl',[]); s.fl.append((polys,z,oid)); return oid
    def grid(s,P,oid):
        a,b,c,d=P[:-1,:-1],P[1:,:-1],P[1:,1:],P[:-1,1:]
        t=np.concatenate([np.stack([a,b,c],-2).reshape(-1,3,3),np.stack([a,c,d],-2).reshape(-1,3,3)])
        s.T.append(t); s.I.append(np.full(len(t),oid,np.int32))
    def line(s,P,oid,w=1.0,t0=0.0,t1=None,taper=(.35,.35),lift=0.0,tone=0,halo=None,clip=True,eself=None):
        P=np.asarray(P,float)
        if len(P)>1: s.C.append(dict(P=P,oid=oid,w=w,t0=t0,t1=t0+.2 if t1 is None else t1,taper=taper,lift=lift,tone=tone,halo=halo,clip=clip,eself=eself))
    def silhouettes(s,P,oid,**k):
        Pu=np.gradient(P,axis=0);Pv=np.gradient(P,axis=1); nz=np.cross(Pu,Pv)[...,2]
        for c in zero_lines(nz):
            if len(c)<4: continue
            i=np.clip(c[:,1],0,P.shape[0]-1.001);j=np.clip(c[:,0],0,P.shape[1]-1.001);i0=i.astype(int);j0=j.astype(int);f=(i-i0)[:,None];g=(j-j0)[:,None]
            Q=P[i0,j0]*(1-f)*(1-g)+P[i0+1,j0]*f*(1-g)+P[i0,j0+1]*(1-f)*g+P[i0+1,j0+1]*f*g
            s.line(Q,oid,**k)
    def solve(s,halo=2.2,eself=5.0,eother=.8,minlen=5.0):
        SS=s.SS; Z=np.full((int(s.H*SS),int(s.W*SS)),-1e9); D=np.full(Z.shape,-1,np.int32)
        if s.T: raster(np.concatenate(s.T)*SS,np.concatenate(s.I),Z,D)
        import cv2
        for polys,z,oid in getattr(s,'fl',[]):
            m=np.zeros(Z.shape,np.uint8); cv2.fillPoly(m,[np.round(p*SS*16).astype(np.int32) for p in polys],1,cv2.LINE_8,4); k=(m>0)&(z*SS>Z); Z[k]=z*SS; D[k]=oid
        s.Z,s.D=Z,D; out=[]
        for c in s.C:
            P=c["P"]; L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P[:,:2],axis=0),axis=1))]
            if L[-1]<minlen*.5: continue
            n=max(6,int(L[-1]*1.2)); t=np.linspace(0,L[-1],n); Q=np.stack([np.interp(t,L,P[:,k]) for k in range(3)],1)
            if c["clip"]:
                q=Q*SS; q[:,2]+=c["lift"]*SS
                vis=visible(q,c["oid"],Z,D,(eself if c["eself"] is None else c["eself"])*SS,eother*SS,(halo if c["halo"] is None else c["halo"])*SS)
            else: vis=np.ones(n,np.uint8)
            i=0
            while i<n:
                if not vis[i]: i+=1; continue
                j=i
                while j+1<n and vis[j+1]: j+=1
                if t[j]-t[i]>=minlen:
                    out.append(dict(p=Q[i:j+1,:2],a=t[i]/L[-1],b=t[j]/L[-1],w=c["w"],t0=c["t0"]+(c["t1"]-c["t0"])*t[i]/L[-1],t1=c["t0"]+(c["t1"]-c["t0"])*t[j]/L[-1],taper=c["taper"],tone=c["tone"]))
                i=j+1
        return out
# ---------------------------------------------------------------- plants
def frame(d,up=V(0,0,1)):
    T=unit(d); B=unit(np.cross(up,T)); N=np.cross(T,B); return T,N,B
def leaf(S,p,d,L,W,rng,t0,bend=.5,roll=0.,twist=0.,cup=.35,wave=.05,veins=6,w=1.0,up=None,side=None):
    """lanceolate leaf; d = growth direction, up = direction its face looks at"""
    oid=S.new(); nu,nv=41,13
    T,N,B=frame(d,V(0,0,1) if up is None else up); N,B=[axis_rot(x,T,roll) for x in (N,B)]
    u=np.linspace(0,1,nu); v=np.linspace(-1,1,nv); mid=[V(*p)]; fr=[(T,N,B)]
    du=1/(nu-1); k1,ph=rng.uniform(.6,1.4),rng.uniform(0,6.28)
    for i in range(1,nu):
        a=bend*du*(0.4+1.5*u[i])*k1
        T,N=axis_rot(T,B,a),axis_rot(N,B,a); tw=twist*du
        N,B=axis_rot(N,T,tw),axis_rot(B,T,tw)
        mid.append(mid[-1]+T*L*du); fr.append((T,N,B))
    mid=np.array(mid); prof=(np.sin(np.pi*np.clip(u,0,1)**.82))**.86*(1-.12*u); prof[0]=.05; prof[-1]=.0
    P=np.zeros((nu,nv,3))
    for i in range(nu):
        T,N,B=fr[i]
        for j,vv in enumerate(v):
            lift=cup*abs(vv)**1.25 + wave*math.sin(u[i]*9+ph+(1.7 if vv>0 else 0))*abs(vv)**2
            P[i,j]=mid[i]+W*prof[i]*(B*vv*math.cos(cup*.8)+N*lift)
    S.grid(P,oid); dt=.16
    k=dict(t0=t0,t1=t0+dt)
    S.line(P[:,0],oid,w=w*1.08,taper=(.5,.18),**k); S.line(P[:,-1],oid,w=w*.92,taper=(.5,.18),**k)
    S.line(P[:int(nu*.95),nv//2],oid,w=w*.82,taper=(.9,.12),lift=.5,**k)
    S.silhouettes(P,oid,w=w,taper=(.3,.3),**k)
    side=rng.choice([0,1]) if side is None else side
    for sd in (0,1):
        n=veins if sd==side else max(0,veins-3)
        for q in range(n):
            a=.14+.66*(q+.5)/max(n,1)+rng.uniform(-.015,.015); reach=rng.uniform(.62,.9) if sd==side else rng.uniform(.3,.5)
            vs=np.linspace(0.02,reach,12); us=np.clip(a+.17*vs**1.25,0,.995); sg=1 if sd else -1
            fi=us*(nu-1); fj=(1+sg*vs)/2*(nv-1); i0=np.minimum(fi.astype(int),nu-2);j0=np.minimum(fj.astype(int),nv-2);f=(fi-i0)[:,None];g=(fj-j0)[:,None]
            Q=P[i0,j0]*(1-f)*(1-g)+P[i0+1,j0]*f*(1-g)+P[i0,j0+1]*(1-f)*g+P[i0+1,j0+1]*f*g
            S.line(Q,oid,w=w*.5,t0=t0+dt*.6,t1=t0+dt*1.3,taper=(.9,.05),lift=.6,tone=1)
    return P
def tube(S,C,r0,r1,t0,t1,w=1.0,rng=None,hatch=True,oid=None):
    """twig: two contour lines and a little bark hatching on the shaded side"""
    oid=oid or S.new(); C=np.asarray(C,float); n=len(C); T=np.gradient(C,axis=0); T/=np.linalg.norm(T,axis=1)[:,None]
    r=np.linspace(r0,r1,n); side=np.stack([-T[:,1],T[:,0],np.zeros(n)],1); side/=np.linalg.norm(side,axis=1)[:,None]+1e-9
    th=np.linspace(0,2*np.pi,11); up=np.cross(T,side)
    P=C[:,None]+r[:,None,None]*(np.cos(th)[None,:,None]*side[:,None]+np.sin(th)[None,:,None]*up[:,None])
    S.grid(P,oid); k=dict(t0=t0,t1=t1,taper=(.8,.5))
    S.line(C+side*r[:,None],oid,w=w*.9,lift=r0,**k); S.line(C-side*r[:,None],oid,w=w*1.25,lift=r0,**k)
    if hatch and rng is not None and r0>2.2:
        L=np.linalg.norm(np.diff(C,axis=0),axis=1).sum(); m=int(L/13)
        for q in range(m):
            a=rng.uniform(.02,.95); ln=rng.uniform(.02,.06); i0=int(a*(n-1)); i1=min(n-1,i0+max(2,int(ln*n))); o=rng.uniform(-.75,.1)
            Q=C[i0:i1+1]+side[i0:i1+1]*(r[i0:i1+1,None]*o); S.line(Q,oid,w=w*.5,t0=t0+(t1-t0)*a,t1=t0+(t1-t0)*a+.03,lift=r0*1.2,tone=1)
    return oid
def revolve(profile,c,a,nth=73,lob=0.,k=5,ph=0.,ref=None):
    """surface of revolution about axis a through c; profile = [(h,r)]"""
    a=unit(a); e1=unit(np.cross(a,V(.31,.92,.17) if ref is None else ref)); e2=np.cross(a,e1)
    h=np.array([p[0] for p in profile]);r=np.array([p[1] for p in profile]); th=np.linspace(0,2*np.pi,nth)
    m=1+lob*np.cos(k*th+ph)[None,:]*np.sin(np.pi*np.linspace(0,1,len(h)))[:,None]
    P=c+h[:,None,None]*a+(r[:,None]*m)[...,None]*(np.cos(th)[None,:,None]*e1+np.sin(th)[None,:,None]*e2)
    return P,th,(a,e1,e2)
def crown(S,c,a,r0,r1,H,rng,t0,n=6,w=1.0,curl=.25,oid=None,depth=.5,inner=True):
    """the little crown of a pomegranate (or the calyx of its flower): n pointed sepals"""
    oid=oid or S.new(); a=unit(a); e1=unit(np.cross(a,V(.31,.92,.17))); e2=np.cross(a,e1); ph=rng.uniform(0,6.28)
    nth=n*16+1; nt=15; th=np.linspace(0,2*np.pi,nth); t=np.linspace(0,1,nt); jit=rng.uniform(.82,1.14,n)
    fr=((th+0)*n/(2*np.pi))%1; idx=np.minimum(((th)*n/(2*np.pi)).astype(int),n-1); tri=(1-np.abs(2*fr-1))**.85*jit[idx]
    top=H*(1-depth+depth*tri); rr=r0+(r1-r0)*(t[:,None]**1.35)*(1+.0*tri[None])+curl*r1*(t[:,None]**3)*(tri[None]-.2)
    hh=t[:,None]*top[None]-curl*.35*H*(t[:,None]**4)*tri[None]
    P=c+hh[...,None]*a+rr[...,None]*(np.cos(th+ph)[None,:,None]*e1+np.sin(th+ph)[None,:,None]*e2)
    S.grid(P,oid); k=dict(t0=t0,t1=t0+.12)
    S.line(P[-1],oid,w=w*1.05,taper=(.8,.8),**k); S.silhouettes(P,oid,w=w,taper=(.5,.5),**k)
    for q in range(n):
        j=int((q+.5)*16); S.line(P[2:-1,j],oid,w=w*.5,taper=(.8,.1),lift=.6,t0=t0+.06,t1=t0+.14,tone=1)
        j=int(q*16); S.line(P[:int(nt*.96),j],oid,w=w*.62,taper=(.9,.4),lift=.5,**k)
    return P
def fruit(S,c,a,R,rng,t0,w=1.0,hatch=1.0,crown_len=.5):
    """whole pomegranate; a = where its crown points"""
    oid=S.new(); a=unit(a); c=V(*c)
    ph=np.linspace(0.02,np.pi*.93,44); prof=[(-R*math.cos(q)*.93+(.035*R if q>2.6 else 0),R*(math.sin(q)**.9)*(1+.05*math.sin(q)**4)) for q in ph]
    P,th,(a,e1,e2)=revolve(prof,c,a,lob=.022,k=6,ph=rng.uniform(0,6)); S.grid(P,oid)
    S.silhouettes(P,oid,w=w*1.2,taper=(.55,.55),t0=t0,t1=t0+.22,eself=R)
    neck=c+a*(prof[-1][0]-.01*R); crown(S,neck,a,prof[-1][1]*.98,R*.36,R*crown_len,rng,t0+.2,n=6,w=w,oid=None,curl=.28,depth=.62)
    # engraving lines: meridians that fade out where the light falls (upper left)
    light=unit(V(-.55,-.62,.62)); Pu=np.gradient(P,axis=0);Pv=np.gradient(P,axis=1); N=np.cross(Pv,Pu); N/=np.linalg.norm(N,axis=2)[...,None]+1e-9
    sh=(N@light)
    m=int(34*hatch); lo,hi=4,P.shape[0]-3
    for q in range(m):
        j=int((q+rng.uniform(-.2,.2))/m*(len(th)-1))%(len(th)-1); dark=sh[:,j]; vis=N[:,j,2]>.06
        thr=rng.uniform(-.06,.34); on=(dark<thr)&vis; on[:lo]=False; on[hi:]=False
        i=0
        while i<len(on):
            if not on[i]: i+=1; continue
            e=i
            while e+1<len(on) and on[e+1]: e+=1
            if e-i>3: S.line(P[i:e+1,j],oid,w=w*.5,taper=(.1,.1),lift=.8,t0=t0+.2,t1=t0+.34,tone=1)
            i=e+1
    for q in range(int(26*hatch)):                           # stipple
        i=rng.integers(6,P.shape[0]-8); j=rng.integers(0,len(th)-1)
        if N[i,j,2]>.25 and .05<sh[i,j]<.75:
            b=P[i,j]; S.line(np.array([b,b+V(1.4,.5,0)]),oid,w=w*.8,taper=(1,1),lift=1,t0=t0+.3,t1=t0+.31,tone=2)
    return c+a*(prof[0][0])
def _voronoi_cells(pts,poly):
    from scipy.spatial import Voronoi
    c=poly.mean(0); far=np.abs(poly-c).max()*6; ext=np.vstack([pts,c+far*np.array([[1,0],[-1,0],[0,1],[0,-1]])]); v=Voronoi(ext); out=[]
    for i in range(len(pts)):
        r=v.regions[v.point_region[i]]
        out.append(v.vertices[r] if r and -1 not in r else None)
    return out
def _clip(poly,h):
    """convex polygon clipped by half-planes (n,d): keep n.x<=d"""
    for n,d in h:
        if len(poly)<3: return poly
        s_=poly@n-d; out=[]
        for i in range(len(poly)):
            a,b=poly[i],poly[(i+1)%len(poly)]; sa,sb=s_[i],s_[(i+1)%len(poly)]
            if sa<=0: out.append(a)
            if (sa<0)!=(sb<0): out.append(a+(b-a)*sa/(sa-sb))
        poly=np.array(out)
    return poly
def inside(p,poly):
    import cv2
    return cv2.pointPolygonTest(poly.astype(np.float32).reshape(-1,1,2),(float(p[0]),float(p[1])),True)
def split_fruit(S,c,a,R,rng,t0,w=1.0,cut_c=(-.10,.10),cut_ax=None,cut=(.74,.50),nseeds=34,hatch=1.0,crown_len=.5,membranes=(-.34,.30)):
    """a ripe pomegranate that has burst open: rind, membranes, and seeds cut like small rubies"""
    c=V(*c); a=unit(a); fruit(S,c,a,R,rng,t0,w=w,hatch=hatch,crown_len=crown_len)
    ax=unit(V(a[0],a[1],0)) if cut_ax is None else unit(V(*cut_ax,0)); ax=ax[:2]; ay=np.array([-ax[1],ax[0]]); cc=c[:2]+R*(cut_c[0]*ax+cut_c[1]*ay)
    n=220; th=np.linspace(0,2*np.pi,n,endpoint=False); lx,ly=cut[0]*R,cut[1]*R
    e=2/1.55; X=np.sign(np.cos(th))*np.abs(np.cos(th))**e*lx; Y=np.sign(np.sin(th))*np.abs(np.sin(th))**(e*.92)*ly
    nz=np.zeros(n); 
    for k,amp in ((5,.030),(9,.034),(16,.022),(27,.012)): nz+=amp*np.sin(k*th+rng.uniform(0,6.28))
    tri=np.abs(((th*11/(2*np.pi)+rng.uniform(0,1))%1)-.5)*2; nz+=.05*(tri-.5)
    O=cc+np.outer(X*(1+nz),ax)+np.outer(Y*(1+nz),ay)
    zf=lambda p: c[2]+np.sqrt(np.maximum(0,(R*1.02)**2-((p-c[:2])**2).sum(-1)))
    oid=S.new(); Pz=np.c_[O,zf(O)+2.0]; m=np.r_[cc,zf(cc)+4.0]
    ring=np.linspace(0,1,9)[:,None,None]; G=m+(np.vstack([Pz,Pz[:1]])[None]-m)*ring; G[...,2]=zf(G[...,:2])+2.5; S.grid(G,oid)
    kk=dict(t0=t0+.34,t1=t0+.52); S.line(np.vstack([Pz,Pz[:1]]),oid,w=w*1.25,taper=(1,1),lift=3,eself=R,**kk)
    # inner lip of the rind, seen on the side that faces us
    inw=cc+(O-cc)*(1-(.085+.05*np.sin(th-.7)+.018*np.sin(7*th))[:,None]); Iz=np.c_[inw,zf(inw)+2.5]
    S.line(np.vstack([Iz,Iz[:1]]),oid,w=w*.72,taper=(1,1),lift=3,t0=t0+.42,t1=t0+.58,eself=R)
    for q in range(26):
        i=int((q+rng.uniform(.1,.9))/26*n)%n; f=np.linspace(.12,rng.uniform(.5,.95),5)[:,None]; S.line(np.c_[O[i]+(inw[i]-O[i])*f,np.full(5,zf(O[i])+4)],oid,w=w*.45,taper=(1,.2),lift=3,t0=t0+.5,t1=t0+.6,tone=1)
    for s_ in (1,-1):                                            # little cracks running on from the two ends
        p=cc+ax*lx*s_*1.0; L=[p]; d=ax*s_
        for q in range(5): d=unit(np.r_[d+ay*rng.uniform(-.5,.5),0])[:2]; L.append(L[-1]+d*R*.05)
        L=np.array(L); r_=np.linalg.norm(L-c[:2],axis=1)<R*.97; L=L[r_]
        if len(L)>2: S.line(np.c_[L,zf(L)+3],oid,w=w*.8,taper=(1,.1),lift=4,t0=t0+.3,t1=t0+.36)
    # seeds: relaxed points -> cells -> gems
    import cv2
    hull=cv2.convexHull(inw.astype(np.float32)).reshape(-1,2).astype(float); hm=hull.mean(0); walls=[]
    for q in range(len(hull)):
        A_,B_=hull[q],hull[(q+1)%len(hull)]; nn=np.array([(B_-A_)[1],-(B_-A_)[0]]); l=np.linalg.norm(nn)
        if l<1e-6: continue
        nn/=l; nn=nn if nn@(hm-A_)<0 else -nn; walls.append((nn,nn@A_))
    mem=[]                                                       # membranes (lines the seeds keep clear of)
    for q in membranes:
        b0=cc+ax*lx*(q+rng.uniform(-.04,.04)); mem.append((b0,unit(np.r_[ay+ax*rng.uniform(-.4,.4),0])[:2]))
    pts=[]
    while len(pts)<nseeds:
        p=cc+(rng.uniform(-1,1)*lx)*ax+(rng.uniform(-1,1)*ly)*ay
        if inside(p,inw)>R*.03: pts.append(p)
    pts=np.array(pts); box=hm+R*2*np.array([[-1,-1],[1,-1],[1,1],[-1,1]])
    def cell_of(i,gap=0.):
        p=pts[i]; h=[]
        for j,q in enumerate(pts):
            d=q-p; l=np.linalg.norm(d)
            if j!=i and 1e-6<l<R*.8: nn=d/l; h.append((nn,nn@p+l/2-gap))
        for b0,d in mem:
            nn=np.array([-d[1],d[0]]); s_=(p-b0)@nn; nn=-nn*np.sign(s_+1e-9); h.append((nn,nn@b0-R*.024))
        return _clip(box.copy(),walls+h)
    for it in range(26):
        for i in range(len(pts)):
            cell=cell_of(i)
            if len(cell)<3: pts[i]=cc+(pts[i]-cc)*.6; continue
            x,y=cell[:,0],cell[:,1]; cr=x*np.roll(y,-1)-np.roll(x,-1)*y; ar=cr.sum()/2
            if abs(ar)<1e-6: continue
            cm=np.array([((x+np.roll(x,-1))*cr).sum(),((y+np.roll(y,-1))*cr).sum()])/(6*ar); pts[i]=pts[i]*.35+cm*.65
    gems=[]; light=unit(V(-.55,-.62,.62))
    for i,p in enumerate(pts):
        r=R*.17; cell=cell_of(i,R*.0125); circ=[(np.array([math.cos(q),math.sin(q)]),math.cos(q)*p[0]+math.sin(q)*p[1]+r) for q in np.linspace(0,6.283,13)[:-1]]; cell=_clip(cell,circ)
        hull=inw; ins=np.array([inside(v,hull) for v in cell]) if len(cell)>2 else np.array([-1])
        if len(cell)<4: continue
        for it in range(14):                                       # pull corners inside the rind
            bad=np.array([inside(v,hull) for v in cell])<R*.012
            if not bad.any(): break
            cell[bad]+= (p-cell[bad])*.14
        area=.5*abs(np.sum(cell[:,0]*np.roll(cell[:,1],-1)-np.roll(cell[:,0],-1)*cell[:,1]))
        if area<(R*.052)**2*3.1 or inside(p,hull)<R*.03: continue
        # merge tiny edges, then bevel the corners a little
        k=[cell[0]]; 
        for v in cell[1:]:
            if np.linalg.norm(v-k[-1])>R*.028: k.append(v)
        if np.linalg.norm(k[0]-k[-1])<R*.028: k=k[:-1]
        k=np.array(k); 
        if len(k)<4: continue
        bev=[]
        for q in range(len(k)):
            A_,B_,C_=k[q-1],k[q],k[(q+1)%len(k)]; bev+= [B_+(A_-B_)*min(.3,R*.03/np.linalg.norm(A_-B_)),B_+(C_-B_)*min(.3,R*.03/np.linalg.norm(C_-B_))]
        g=np.array(bev); cen=g.mean(0); table=cen+(g-cen)*.54+np.array([-.010,-.013])*R; fac=[]
        for q in range(len(g)):
            A_,B_=g[q],g[(q+1)%len(g)]; mid=(A_+B_)/2-cen; nrm=unit(np.r_[unit(np.r_[mid,0])[:2]*.8,.62]); fac.append((np.array([A_,B_,table[(q+1)%len(g)],table[q]]),float(nrm@light)))
        gems.append(dict(c=cen,poly=g,table=table,fac=fac,area=area,z=float(zf(cen))))
    gems.sort(key=lambda g:-(g["area"]/(R*R)*9-np.linalg.norm(g["c"]-cc)/R*.55))
    for b0,d in mem:
        tt=np.linspace(-1.2,1.2,60)[:,None]*R; L=b0+d*tt; k=np.array([inside(v,inw)>-R*.005 for v in L]); L=L[k]
        if len(L)>5:
            wob=np.sin(np.linspace(0,5,len(L)))[:,None]*R*.008
            for o in(-.011,.011): nn=np.array([-d[1],d[0]]); S.line(np.c_[L+nn*(R*o)+nn*wob,zf(L)+4],oid,w=w*.5,taper=(.8,.8),lift=4,t0=t0+.5,t1=t0+.6,tone=1)
    return dict(gems=gems,open=O,inner=inw,c=c,R=R,t0=t0+.55)
def flower(S,c,a,R,rng,t0,w=1.0,petals=6,open_=.75):
    """gulnar: thick pointed calyx, crumpled petals, a brush of stamens"""
    c=V(*c); a=unit(a); oid=S.new()
    prof=[(0,.03*R),(.06*R,.15*R),(.2*R,.235*R),(.38*R,.25*R),(.55*R,.22*R),(.66*R,.225*R)]
    hh=np.linspace(0,.66*R,16); rr=np.interp(hh,[p[0] for p in prof],[p[1] for p in prof]); 
    P,th,(a,e1,e2)=revolve(list(zip(hh,rr)),c,a); S.grid(P,oid); S.silhouettes(P,oid,w=w*1.15,t0=t0,t1=t0+.1,eself=R*.3)
    for j in range(0,72,9):
        S.line(P[3:12+rng.integers(0,4),j],oid,w=w*.5,taper=(.1,.5),lift=.7,t0=t0+.06,t1=t0+.12,tone=1)
    top=c+a*.64*R; crown(S,top,a,.225*R,.47*R,.5*R,rng,t0+.1,n=6,w=w,curl=.34,depth=.72)
    ph0=rng.uniform(0,6.28)
    for q in range(petals):
        po=S.new(); ang=ph0+q*2*np.pi/petals+rng.uniform(-.14,.14); rad=math.cos(ang)*e1+math.sin(ang)*e2; tan=np.cross(a,rad)
        sp=open_*rng.uniform(.8,1.15); Lp=R*rng.uniform(.82,1.04); na,nr=33,15; aa=np.linspace(-1,1,na); r=np.linspace(0,1,nr)
        k1,k2,p1,p2=rng.uniform(2.2,3.2),rng.uniform(5,7),rng.uniform(0,6),rng.uniform(0,6); G=np.zeros((na,nr,3))
        for j,rj in enumerate(r):
            wid=R*.60*rj**.62*(1-.12*rj); dirv=unit(a*math.cos(sp*(.25+.95*rj))+rad*math.sin(sp*(.25+.95*rj)))
            base=top+a*.06*R+rad*.16*R+dirv*Lp*rj; nn=unit(np.cross(tan,dirv))
            cr=(np.sin(k1*aa*np.pi*.5+p1)*.075+np.sin(k2*aa*np.pi*.5+p2)*.05)*R*rj**1.4
            edge=(np.sin(k2*aa*2.1+p1)*.045+np.sin(k1*aa*3.7+p2)*.035-.14*np.abs(aa)**2.4)*R*rj**2
            G[:,j]=base+tan*(aa*wid)[:,None]+nn*cr[:,None]+dirv*edge[:,None]
        S.grid(G,po); kk=dict(t0=t0+.2+.02*q,t1=t0+.36+.02*q)
        S.line(G[:,-1],po,w=w*1.02,taper=(.55,.55),**kk); S.line(G[0],po,w=w*.85,taper=(.5,.7),**kk); S.line(G[-1],po,w=w*.85,taper=(.5,.7),**kk)
        S.silhouettes(G,po,w=w*.8,taper=(.2,.2),**kk)
        for z in range(5):
            i=int((.14+.72*(z+rng.uniform(.2,.8))/5)*(na-1)); e=rng.integers(nr-6,nr-1); S.line(G[i,2:e],po,w=w*.5,taper=(.7,.05),lift=.7,t0=t0+.32,t1=t0+.42,tone=1)
    for q in range(15):
        so=S.new(); ang=rng.uniform(0,6.28); rad=math.cos(ang)*e1+math.sin(ang)*e2; k=rng.uniform(.1,.46); tt=np.linspace(0,1,12)[:,None]
        Q=top+a*R*.1+(a*R*rng.uniform(.5,.72))*tt+rad*R*k*tt**1.7; S.line(Q,so,w=w*.5,taper=(.6,.8),lift=2,t0=t0+.36,t1=t0+.44,halo=0)
        e=Q[-1]; th=np.linspace(0,6.28,9); rr=R*.022; S.line(np.c_[e[0]+rr*np.cos(th),e[1]+rr*np.sin(th),np.full(9,e[2])],so,w=w*1.2,taper=(1,1),lift=2,t0=t0+.43,t1=t0+.45,halo=0,tone=2)
def bud(S,c,a,R,rng,t0,w=1.0):
    c=V(*c);a=unit(a);oid=S.new(); hh=np.linspace(0,.8*R,16); rr=np.interp(hh/R,[0,.1,.35,.6,.8],[.04,.2,.31,.26,.2])*R
    P,th,_=revolve(list(zip(hh,rr)),c,a); S.grid(P,oid); S.silhouettes(P,oid,w=w*1.1,t0=t0,t1=t0+.1,eself=R*.3); crown(S,c+a*.78*R,a,.2*R,.13*R,.42*R,rng,t0+.1,n=5,w=w,curl=-.1,depth=.8)
    for j in range(0,72,10): S.line(P[3:11,j],oid,w=w*.5,taper=(.1,.5),lift=.7,t0=t0+.06,t1=t0+.12,tone=1)
# ---------------------------------------------------------------- strokes -> outline polygons / preview
def outline(st,scale=1.0,wk=1.0):
    p=st["p"]*scale; n=len(p); 
    if n<3: p=np.linspace(p[0],p[-1],3); n=3
    L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))]; m=max(4,min(64,int(L[-1]/(3.2*scale))+3)); t=np.linspace(0,L[-1],m)
    q=np.stack([np.interp(t,L,p[:,0]),np.interp(t,L,p[:,1])],1)
    if m>6: q[1:-1]=(q[:-2]+2*q[1:-1]+q[2:])/4
    T=np.gradient(q,axis=0); T/=np.linalg.norm(T,axis=1)[:,None]+1e-9; N=np.c_[-T[:,1],T[:,0]]
    u=st["a"]+(st["b"]-st["a"])*t/L[-1]; ta,tb=st["taper"]; e=.16
    w=np.minimum(1,ta+(1-ta)*np.clip(u/e,0,1)**.7)*np.minimum(1,tb+(1-tb)*np.clip((1-u)/(e*1.6),0,1)**.8)*(.86+.14*np.sin(np.pi*u))
    w=w*st["w"]*scale*wk
    return q,w,N
def preview(strokes,W,H,file,scale=2.0,col=(176,132,58),bg=(250,246,238),wk=1.0,panel=None,fruits=None,letters=None):
    import cv2
    ss=3; im=np.full((int(H*scale*ss),int(W*scale*ss),3),bg[::-1],np.uint8)
    if panel: cv2.rectangle(im,tuple(int(v*scale*ss) for v in panel[:2]),tuple(int(v*scale*ss) for v in panel[2:4]),panel[4][::-1],-1)
    for polys,c_ in letters or []: cv2.fillPoly(im,[np.round(p*scale*ss*16).astype(np.int32) for p in polys],c_[::-1],cv2.LINE_AA,4)
    for st in strokes:
        q,w,N=outline(st,scale*ss,wk); a=q+N*w[:,None]/2; b=(q-N*w[:,None]/2)[::-1]
        c=tuple(int(v) for v in col[::-1]) if st["tone"]!=1 else tuple(int(v*.72+g*.28) for v,g in zip(col[::-1],bg[::-1]))
        cv2.fillPoly(im,[np.round(np.vstack([a,b])*16).astype(np.int32)],c,cv2.LINE_AA,4)
    for F in fruits or []:
        for g in F["gems"]:
            P_=lambda p:[np.round(p*scale*ss*16).astype(np.int32)]
            cv2.fillPoly(im,P_(g["poly"]),(38,8,120),cv2.LINE_AA,4)
            for f,l in g["fac"]:
                k=np.clip(.5+.62*l,0,1); c0,c1=np.array((30,4,84)),np.array((120,86,236)); cv2.fillPoly(im,P_(f),tuple(int(v) for v in c0+(c1-c0)*k**1.5),cv2.LINE_AA,4)
            cv2.fillPoly(im,P_(g["table"]),(48,16,176),cv2.LINE_AA,4)
            h=g["table"].mean(0)+(g["table"]-g["table"].mean(0))*.5+np.array([-.02,-.03])*F["R"]; cv2.fillPoly(im,P_(h[:max(3,len(h)//2)]),(150,130,246),cv2.LINE_AA,4)
    cv2.imwrite(file,cv2.resize(im,None,fx=1/ss,fy=1/ss,interpolation=cv2.INTER_AREA))

# ---------------------------------------------------------------- whole sprays
def curve(pts,n=120,z=None):
    """smooth 3-D centre line through 2-D points (third value = height towards the viewer)"""
    from scipy.interpolate import CubicSpline
    P=np.array([(*p,0)[:3] for p in pts],float); d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1)**.5)]
    return CubicSpline(d,P,bc_type="natural")(np.linspace(0,d[-1],n))
def at(C,u):
    i=min(len(C)-2,max(1,int(u*(len(C)-1)))); return C[i],unit(C[i+1]-C[i-1])
def leaves(S,C,us,L,rng,t0,t1,w=1.,spread=(38,62),both=True,ratio=.155,tip=True,grow=lambda u:1.):
    sgn=1
    for u in us:
        p,d=at(C,u); tt=t0+(t1-t0)*u
        for s_ in ((1,-1) if both else (sgn,)):
            an=math.radians(rng.uniform(*spread))*s_; dd=axis_rot(V(d[0],d[1],0),V(0,0,1),an); dd=unit(dd+V(0,0,rng.uniform(-.25,.45)))
            l=L*rng.uniform(.78,1.14)*grow(u); up=unit(V(rng.uniform(-.55,.55),rng.uniform(-.55,.35),1))
            leaf(S,p+V(0,0,rng.uniform(-3,5)),dd,l,l*ratio*rng.uniform(.88,1.14),rng,tt,bend=rng.uniform(-.55,.75)*(1 if rng.random()<.7 else 1.6),roll=rng.uniform(-.5,.5),twist=rng.uniform(-.9,.9),cup=rng.uniform(.15,.5),wave=rng.uniform(.02,.12),veins=rng.integers(4,7),w=w,up=up)
        sgn=-sgn
    if tip:
        p,d=at(C,1.); leaf(S,C[-1],unit(d+V(0,0,.2)),L*.95*grow(1),L*.145*grow(1),rng,t1,bend=rng.uniform(-.4,.4),w=w,veins=5)
def to_json(strokes,prec=1,wk=1.0):
    """compact strokes: [t0,t1,tone,[x,y,w,...]] with few points"""
    out=[]
    for st in strokes:
        q,w,N=outline(st,1.0,wk); keep=[0]
        for i in range(1,len(q)-1):                              # drop points that lie on the line between neighbours
            a,b=q[keep[-1]],q[i+1]; ab=b-a; l=np.linalg.norm(ab)+1e-9; dev=abs(ab[0]*(q[i]-a)[1]-ab[1]*(q[i]-a)[0])/l
            if dev>.16 or l>26 or abs(w[i]-w[keep[-1]])>.28: keep.append(i)
        keep.append(len(q)-1); arr=[]
        for i in keep: arr+= [round(float(q[i][0]),prec),round(float(q[i][1]),prec),round(float(max(.12,w[i])),2)]
        out.append([round(float(st["t0"]),3),round(float(st["t1"]),3),int(st["tone"]),arr])
    return out
