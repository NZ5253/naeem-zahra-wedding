"""The two names, drawn for this card in the floriated Kufic of Fatimid Cairo."""
import sys; sys.path.insert(0,__file__.rsplit("/",1)[0])
from vec import *
S=100
def _leafhead(a,h,y1,one=False):
    """split leaf that ends an upright (points run left -> right)"""
    L=[(-a-.06*h,y1+.34*h),(-a-.64*h,y1+.82*h,1),(-a-.12*h,y1+.93*h),(-.10*h,y1+.78*h,1)] if not one else [(-a,y1+.1*h),(-a+.10*h,y1+.62*h)]
    return L+[(.12*h,y1+1.24*h),(.64*h,y1+1.66*h),(a+1.22*h,y1+1.80*h,1),(a+.66*h,y1+1.30*h),(a+.22*h,y1+.80*h),(a+.02*h,y1+.32*h)]
def _mirror(L): return [(-p[0],*p[1:]) for p in L[::-1]]
def stem(x,y1,w0=90,w1=114,head="R",k=1.0,y0=0,spur=14,one=False):
    h=w1*k; a=w1/2; leaf=_leafhead(a,h,y1,one)
    if head=="L": leaf=_mirror(leaf)
    L=[(x-w0/2,y0,1),(x-w0/2+1,y0+(y1-y0)*.34),(x-a,y1)]+[(x+p[0],*p[1:]) for p in leaf]+[(x+a,y1),(x+w0/2-1,y0+(y1-y0)*.34),(x+w0/2+spur,y0,1)]
    return solid(spline(L))
def bar(x0,x1,y0=0,y1=S): return solid(spline([(x0,y0,1),(x0,y1,1),(x1,y1,1),(x1,y0,1)]))
def gem(x,y,r=58):
    k=.40; return solid(spline([(x,y+r,1),(x+r*k,y+r*k),(x+r,y,1),(x+r*k,y-r*k),(x,y-r,1),(x-r*k,y-r*k),(x-r,y,1),(x-r*k,y+r*k)],tension=.8))
def ayn(cx):
    o=spline([(cx-86,50,1),(cx-96,160),(cx-156,286),(cx-262,420,1),(cx-140,388),(cx,378),(cx+140,388),(cx+262,420,1),(cx+156,286),(cx+96,160),(cx+86,50,1)])
    h=spline([(cx,152,1),(cx+46,210),(cx+104,298,1),(cx,291),(cx-104,298,1),(cx-46,210)])
    return solid(o)+hole(h)
def _blade(x,a,depth,reach):
    """the sweep under the line shared by reh, zay and meem (right edge down, tip, back up)"""
    return [(x+a-4,40),(x+a-26,-84),(x+a-96,-190),(x-112,-depth+6),(x-reach+30,-depth-6),(x-reach-72,-depth+92,1),(x-reach+30,-depth+96),(x-126,-depth+142),(x-a-30,-70),(x-a-2,60)]
def tail(x,top,depth=252,reach=250,k=.64,w=104,head="R"):
    a=w/2; leaf=_leafhead(a,w*k,top)
    if head=="L": leaf=_mirror(leaf)
    return solid(spline([(x-a,top)]+[(x+p[0],*p[1:]) for p in leaf]+[(x+a,top)]+_blade(x,a,depth,reach)))
def meem(cx):
    ring=solid(circle(cx,132,182))+hole(circle(cx+6,140,62)); x=cx-128
    return ring+solid(spline([(x+10,262),(x+70,200)]+_blade(x,52,252,238)+[(x-50,170)]))
def heh(cx):
    outer=spline([(cx+250,0,1),(cx+256,130),(cx+218,288),(cx+100,402),(cx-60,446),(cx-164,486),(cx-236,574,1),(cx-254,474),(cx-228,380),(cx-150,340),(cx-26,328),(cx+78,288),(cx+136,206),(cx+150,100),(cx+150,0,1)])
    return solid(outer)+solid(circle(cx-60,146,156))+hole(circle(cx-54,156,50))
def hamza(x):
    return solid(spline([(x+96,268,1),(x+32,300),(x-48,276),(x-94,200),(x-74,124),(x-44,100),(x-96,64),(x-172,-14,1),(x-30,18),(x+118,26,1),(x+122,114,1),(x+56,104),(x+10,124),(x+2,160),(x+24,188),(x+82,186,1)]))
def naeem():
    P=[bar(-960,-58),stem(-58,400,k=.78,spur=20),ayn(-424),stem(-764,272,k=.66,head="L",spur=0),meem(-1046)]
    D=[gem(-44,676,62),gem(-700,-118,50),gem(-826,-118,50)]
    return P,D,(-1460,130)
def zahra():
    P=[tail(-60,250),heh(-590),bar(-900,-345),tail(-902,250,k=.6),stem(-1330,650,w0=94,w1=126,k=1.02,spur=0),hamza(-1580)]
    D=[gem(-44,566,62)]
    return P,D,(-1790,130)
NAMES={"naeem":naeem,"zahra":zahra}
def joined(P):
    q=Path()
    for p in P: q=q+p
    return q
if __name__=="__main__":
    out=[]
    for f in (naeem,zahra):
        P,D,(x0,x1)=f()
        out.append(f'<svg viewBox="{x0} -930 {x1-x0} 1260" style="height:430px;display:block;margin:10px auto"><g fill="#7c0a22">'+"".join(f'<path d="{p.d()}"/>' for p in P+D)+"</g></svg>")
    open(sys.argv[1],"w").write('<!doctype html><meta charset=utf-8><body style="margin:0;background:#f6f0e2">'+"".join(out))
