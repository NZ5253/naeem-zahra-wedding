import sys,time,json; sys.path.insert(0,__file__.rsplit("/",1)[0])
from botany import *
def canopy(seed=6,w=2.1):
    """top of the card: a bough leaning in from the left corner, with a burst fruit hanging over the sheet"""
    rng=np.random.default_rng(seed); S=Scene(1000,1120); F=[]
    M=curve([(-50,36,0),(90,104,8),(250,128,16),(420,96,14),(590,84,8),(740,118,4),(850,196,0)],n=400); tube(S,M,8.6,2.4,0,.55,w=w,rng=rng)
    leaves(S,M,[.345,.50,.62,.73,.84,.93],122,rng,0,.55,w=w,tip=False,grow=lambda u:1.1-.34*u)
    flower(S,(857,206,4),V(.50,.78,.40),96,rng,.55,w=w)
    A_,_=at(M,.315); H=curve([tuple(A_),(286,196,14),(262,262,20),(268,318,24)],n=80); tube(S,H,4.6,3.6,.18,.36,w=w,rng=rng); leaves(S,H,[.40,.74],104,rng,.18,.36,w=w,tip=False,spread=(52,84))
    F.append(split_fruit(S,(280,432,44),V(.16,.94,.28),116,rng,.36,w=w,cut_c=(-.06,-.02),cut=(.76,.54),nseeds=44))
    B_,_=at(M,.60); N=curve([tuple(B_),(570,150,10),(586,214,14)],n=60); tube(S,N,3.2,2.6,.32,.44,w=w,rng=rng,hatch=False); leaves(S,N,[.55],84,rng,.32,.44,w=w,tip=False,both=True); fruit(S,(598,274,18),V(.16,.93,.33),60,rng,.44,w=w)
    C_,_=at(M,.10); L=curve([tuple(C_),(64,232,-8),(40,370,-12),(58,520,-10),(44,680,-6),(60,820,0)],n=300); tube(S,L,5.6,2.0,.08,.60,w=w,rng=rng)
    leaves(S,L,[.20,.36,.50,.64,.78,.90],106,rng,.08,.60,w=w,tip=False,grow=lambda u:1.08-.32*u); bud(S,(61,828,0),V(.18,.96,.2),62,rng,.60,w=w)
    D_,_=at(L,.60); K=curve([tuple(D_),(92,640,6),(104,716,8)],n=50); tube(S,K,2.8,2,.36,.50,w=w,rng=rng,hatch=False); flower(S,(106,724,8),V(.20,.92,.40),76,rng,.50,w=w)
    E_,_=at(M,.835); Q=curve([tuple(E_),(800,96,8),(884,74,10)],n=50); tube(S,Q,2.6,1.9,.46,.56,w=w,rng=rng,hatch=False); bud(S,(890,72,10),V(.88,-.36,.2),52,rng,.56,w=w)
    return S,F
def foot(seed=9,w=2.1):
    """bottom of a sheet: a bough rising from the right corner"""
    rng=np.random.default_rng(seed); S=Scene(1000,1000); F=[]
    M=curve([(1050,960,0),(900,900,8),(740,880,14),(560,916,12),(400,906,8),(250,850,0)],n=400); tube(S,M,8.4,2.2,0,.5,w=w,rng=rng); leaves(S,M,[.30,.44,.57,.70,.82,.93],118,rng,0,.5,w=w,tip=False,grow=lambda u:1.1-.34*u); flower(S,(242,846,4),V(-.78,-.48,.40),94,rng,.5,w=w)
    A_,_=at(M,.12); L=curve([tuple(A_),(944,770,-6),(962,630,-10),(936,470,-8),(956,320,-4),(934,190,0)],n=300); tube(S,L,5.8,2.0,.08,.6,w=w,rng=rng); leaves(S,L,[.18,.32,.46,.60,.74,.88],108,rng,.08,.6,w=w,tip=False,grow=lambda u:1.08-.32*u); flower(S,(932,182,0),V(-.25,-.90,.36),84,rng,.6,w=w)
    B_,_=at(M,.40); H=curve([tuple(B_),(690,800,16),(706,742,20)],n=60); tube(S,H,4.2,3.4,.2,.34,w=w,rng=rng); leaves(S,H,[.6],92,rng,.2,.34,w=w,tip=False,spread=(60,85)); F.append(split_fruit(S,(716,640,40),V(.12,-.93,.34),98,rng,.34,w=w,cut_c=(-.05,.03),cut=(.76,.54),nseeds=40))
    C_,_=at(M,.66); N=curve([tuple(C_),(468,850,8),(452,800,10)],n=40); tube(S,N,2.8,2,.34,.42,w=w,rng=rng,hatch=False); bud(S,(450,794,10),V(-.18,-.95,.2),58,rng,.42,w=w)
    return S,F
def izan(k,w=2.3):
    """one ripe fruit for each gathering; its seeds are the seats"""
    rng=np.random.default_rng([41,52,67][k]); S=Scene(420,420); F=[]; a=[V(.10,.95,.28),V(-.22,.92,.30),V(.26,.90,.32)][k]; c=(210,238)
    top=(c[0]-a[0]*108,c[1]-a[1]*108); sx=[-1,1,-1][k]; H=curve([(top[0]+sx*74,-14,4),(top[0]+sx*30,44,8),(*top,12)],n=60); tube(S,H,4.6,3.6,0,.3,w=w,rng=rng); leaves(S,H,[.50],104,rng,0,.3,w=w,tip=False,spread=(50,80))
    F.append(split_fruit(S,(*c,30),a,112,rng,.3,w=w,cut_c=(-.05,[-.02,.03,-.03][k]),cut=(.80,.60),nseeds=[38,40,36][k],membranes=[(-.30,.36),(-.02,),(-.38,.22)][k])); return S,F
def sprig(w=2.0):
    """small divider"""
    rng=np.random.default_rng(12); S=Scene(520,120); F=[]
    for s_ in (1,-1):
        C=curve([(260+s_*30,62,0),(260+s_*110,50,4),(260+s_*200,66,2),(260+s_*244,58,0)],n=90); tube(S,C,2.6,1.5,0,.7,w=w,rng=rng,hatch=False); leaves(S,C,[.22,.48,.74],46,rng,0,.7,w=w,tip=True,spread=(34,50))
    F.append(split_fruit(S,(260,56,20),V(0,-.95,.3),30,rng,0,w=w*.8,cut=(.74,.58),nseeds=14,membranes=(),hatch=.4)); return S,F
if __name__=="__main__":
    import cv2; items=[("canopy",canopy(),1000,1120),("foot",foot(),1000,1000)]+[(f"izan{k}",izan(k),420,420) for k in range(3)]+[("sprig",sprig(),520,120)]
    for n,(S,F),W,H in items:
        st=S.solve(minlen=4,halo=2.6); print(n,len(st),[len(f["gems"]) for f in F],len(json.dumps(to_json(st),separators=(",",":")))//1024,"kB"); preview(st,W,H,f"shots/sp_{n}.png",scale=.62 if W>=1000 else .9,fruits=F,bg=(246,240,228))
    a,b=cv2.imread("shots/sp_canopy.png"),cv2.imread("shots/sp_foot.png"); H=max(a.shape[0],b.shape[0]); top=np.full((H,a.shape[1]+b.shape[1]+10,3),255,np.uint8); top[:a.shape[0],:a.shape[1]]=a; top[:b.shape[0],a.shape[1]+10:]=b
    r=[cv2.imread(f"shots/sp_{n}.png") for n in("izan0","izan1","izan2")]+[cv2.imread("shots/sp_sprig.png")]; row=np.full((380,top.shape[1],3),255,np.uint8); x=0
    for q in r: 
        q=q[:, :max(0,row.shape[1]-x)]; row[:q.shape[0],x:x+q.shape[1]]=q; x+=q.shape[1]+6
    cv2.imwrite("shots/sprays.png",np.vstack([top,row]))
