"""Small vector-drawing kit: smooth closed shapes from a few points, pen strokes with a width profile, spirals, leaves."""
import numpy as np, math
def A(p): return np.asarray(p,float)
def rot(p,a,o=(0,0)):
    p=A(p)-A(o); c,s=math.cos(a),math.sin(a); return p@np.array([[c,s],[-s,c]])+A(o)
class Path:
    """list of subpaths; each subpath = list of cubic segments (p0,c1,c2,p3), y up"""
    def __init__(s,subs=None): s.subs=subs or []
    def __add__(s,o): return Path(s.subs+o.subs)
    def map(s,f): return Path([[tuple(f(q) for q in seg) for seg in sub] for sub in s.subs])
    def place(s,x=0,y=0,a=0,k=1,flip=False):
        c,si=math.cos(a),math.sin(a)
        def f(q):
            u,v=q[0]*k*(-1 if flip else 1),q[1]*k
            return (x+u*c-v*si, y+u*si+v*c)
        return s.map(f)
    def d(s,prec=0):
        out=[]
        F=lambda q: f"{q[0]:.{prec}f} {-q[1]:.{prec}f}"
        for sub in s.subs:
            out.append("M"+F(sub[0][0]))
            for a,b,c,e in sub: out.append("C"+F(b)+" "+F(c)+" "+F(e))
            out.append("Z")
        return "".join(out)
    def poly(s,n=10):
        t=np.linspace(0,1,n,endpoint=False)[:,None]; res=[]
        for sub in s.subs:
            res.append(np.concatenate([(1-t)**3*A(a)+3*(1-t)**2*t*A(b)+3*(1-t)*t*t*A(c)+t**3*A(e) for a,b,c,e in sub]))
        return res
def spline(pts,closed=True,tension=1.0):
    """pts: (x,y) smooth points or (x,y,1) corners. Returns Path through them."""
    P=[A(p[:2]) for p in pts]; C=[len(p)>2 and bool(p[2]) for p in pts]; n=len(P); segs=[]
    rng=range(n if closed else n-1)
    for i in rng:
        p0,p1,p2,p3=P[(i-1)%n],P[i],P[(i+1)%n],P[(i+2)%n]
        if not closed and i==0: p0=p1
        if not closed and i==n-2: p3=p2
        d=np.linalg.norm(p2-p1)
        def tan(a,b,c):     # tangent at b, scaled for uneven spacing
            l1,l2=np.linalg.norm(b-a),np.linalg.norm(c-b)
            if l1<1e-9 or l2<1e-9: return (c-a)*0
            return ((b-a)/l1*l2+(c-b)/l2*l1)/(l1+l2)
        t1=tan(p0,p1,p2) if not C[i] else None; t2=tan(p1,p2,p3) if not C[(i+1)%n] else None
        c1=p1+(t1*d/3*tension if t1 is not None and np.any(t1) else (p2-p1)/3)
        c2=p2-(t2*d/3*tension if t2 is not None and np.any(t2) else (p2-p1)/3)
        if t1 is None and t2 is not None: c1=p1+((c2-p1)*0.5)
        if t2 is None and t1 is not None: c2=p2+((c1-p2)*0.5)
        segs.append((tuple(p1),tuple(c1),tuple(c2),tuple(p2)))
    return Path([segs])
def resample(P,n):
    P=A(P); s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]
    t=np.linspace(0,s[-1],n); return np.c_[np.interp(t,s,P[:,0]),np.interp(t,s,P[:,1])]
def smooth(pts,n=80):
    """dense polyline through control points"""
    q=spline(pts,closed=False); 
    return resample(np.vstack([q.poly(14)[0],A(pts[-1][:2])[None]]),n)
def brush(line,w,n=26):
    """variable-width pen stroke as a closed smooth shape; w = function of t in 0..1 or (start,mid,end)"""
    L=resample(line,n); T=np.gradient(L,axis=0); T/=np.linalg.norm(T,axis=1)[:,None]+1e-9; N=np.c_[-T[:,1],T[:,0]]
    t=np.linspace(0,1,n)
    if not callable(w): ws=np.interp(t,np.linspace(0,1,len(w)),w)
    else: ws=np.array([w(u) for u in t])
    a=L+N*ws[:,None]/2; b=(L-N*ws[:,None]/2)[::-1]
    pts=[(*p,1 if i in(0,n-1) else 0) for i,p in enumerate(a)]+[(*p,1 if i in(0,n-1) else 0) for i,p in enumerate(b)]
    pts=[(p[0],p[1],p[2]) if p[2] else (p[0],p[1]) for p in pts]
    return spline(pts)
def arc_spiral(c,r0,r1,a0,turn,n=90,ease=1.0):
    """spiral about c from radius r0 (angle a0, degrees) winding by `turn` degrees to radius r1"""
    t=np.linspace(0,1,n); a=np.radians(a0+turn*t); r=r0*(r1/r0)**(t**ease)
    return np.c_[c[0]+r*np.cos(a),c[1]+r*np.sin(a)]
def circle(x,y,r,cw=False):
    k=.5523*r; s=[((x+r,y),(x+r,y+k),(x+k,y+r),(x,y+r)),((x,y+r),(x-k,y+r),(x-r,y+k),(x-r,y)),((x-r,y),(x-r,y-k),(x-k,y-r),(x,y-r)),((x,y-r),(x+k,y-r),(x+r,y-k),(x+r,y))]
    if cw: s=[(d,c,b,a) for a,b,c,d in s[::-1]]
    return Path([s])

def _area(sub):
    q=Path([sub]).poly(8)[0]; return .5*np.sum(q[:,0]*np.roll(q[:,1],-1)-np.roll(q[:,0],-1)*q[:,1])
def _rev(sub): return [(d,c,b,a) for a,b,c,d in sub[::-1]]
def solid(p): return Path([s if _area(s)>0 else _rev(s) for s in p.subs])
def hole(p): return Path([s if _area(s)<0 else _rev(s) for s in p.subs])
