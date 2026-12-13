import sys,time,json; sys.path.insert(0,__file__.rsplit("/",1)[0])
from botany import *
import kufic
K=.462; W,H=1000,1690
A0=(905,650)      # right edge / line of naeem
B0=(952,1520)     # right edge / line of zahra
def put(S,name,o,K=K):
    P,D,_=kufic.NAMES[name](); out=[]
    for p in P+D:
        polys=[np.c_[o[0]+q[:,0]*K,o[1]-q[:,1]*K] for q in p.poly(14)]; S.flat(polys,0.); out.append(polys)
    return out
def build(seed=21,w=2.15):
    rng=np.random.default_rng(seed); S=Scene(W,H); F=[]; L=put(S,"naeem",A0)+put(S,"zahra",B0)
    a=lambda u,v,z=0:(A0[0]+u*K,A0[1]-v*K,z); b=lambda u,v,z=0:(B0[0]+u*K,B0[1]-v*K,z); ax=b(-1330,0)[0]
    # ---- the one vine: rises under zahra, climbs the alef, crosses the gap, runs through the mim and over naeem
    C=[]; n=40; turns=2.35
    for i in range(n):
        t=i/(n-1); q=-.9+turns*2*math.pi*t; C.append((ax+3+math.sin(q)*(43-7*t)+5*t,b(0,10)[1]-t*(b(0,10)[1]-b(0,640)[1]),math.cos(q)*36))
    root=[b(-520,-338,10),b(-760,-346,16),b(-980,-318,22),b(-1150,-240,28),b(-1262,-110,30)]
    up=[(ax+42,b(0,800)[1],26),(ax-6,b(0,930)[1],20),(ax-92,b(0,1080)[1],14),(ax-176,b(0,1270)[1],12),(ax-196,b(0,1450)[1],12),a(-1462,-190,16),a(-1376,-60,24),a(-1362,150,26),a(-1268,330,28),a(-1118,470,-22),a(-965,570,-10),a(-800,700,16),a(-640,770,18),a(-480,800,14),a(-368,880,10)]
    V1=curve(root+C+up,n=900); tube(S,V1,5.6,2.4,0,.74,w=w,rng=rng)
    u_of=lambda p: int(np.argmin(((V1[:,:2]-np.array(p[:2]))**2).sum(1)))/(len(V1)-1)
    leaves(S,V1,[.045,.085],74,rng,0,.74,w=w,tip=False)
    for u,s_ in ((.185,1),(.268,-1),(.345,1),(.418,-1)):                       # single leaves beside the alef
        p,d=at(V1,u); dd=unit(V(s_*(1 if math.sin(u*40)>-2 else 1),-.55,.25)); dd=V((1 if p[0]>ax else -1)*.86,-.46,.2); leaf(S,p,unit(dd),72*rng.uniform(.9,1.1),12.4,rng,.74*u,bend=rng.uniform(-.3,.5),roll=rng.uniform(-.4,.4),cup=.35,w=w,veins=5)
    us=[u_of(x) for x in ((ax-50,b(0,1000)[1]),(ax-136,b(0,1170)[1]),(ax-190,b(0,1360)[1]),a(-1470,-210),a(-1366,60),a(-1310,270),a(-1040,520),a(-880,640),a(-715,742),a(-560,782))]
    leaves(S,V1,us,90,rng,0,.74,w=w,tip=False,grow=lambda u:1.12-.3*u)
    flower(S,a(-360,890,12),V(.46,-.78,.44),88,rng,.74,w=w)
    # ---- over the heh: a bough with the ripe fruit
    p,_=at(V1,u_of((ax+30,b(0,770)[1]))); V2=curve([tuple(p),b(-1130,905,16),b(-880,930,10),b(-620,850,8),b(-400,830,8),b(-250,760,10)],n=220); tube(S,V2,3.9,2.0,.40,.78,w=w,rng=rng)
    leaves(S,V2,[.15,.33,.50,.66,.82,.94],88,rng,.40,.78,w=w,tip=True,grow=lambda u:1.06-.2*u)
    q,_=at(V2,.245); H1=curve([tuple(q),b(-1012,800,14),b(-1022,735,16)],n=40); tube(S,H1,2.6,2.3,.50,.58,w=w,rng=rng,hatch=False)
    F.append(split_fruit(S,(b(-1022,735)[0]+3,b(-1022,735)[1]+60,20),V(.10,.95,.25),61,rng,.58,w=w*.95,cut_c=(-.05,-.02),cut=(.75,.55),nseeds=24,membranes=(-.06,)))
    # ---- left margin of the gap: a young fruit and a bud
    p,_=at(V1,u_of((ax-176,b(0,1262)[1]))); H2=curve([tuple(p),(p[0]-52,p[1]+14,10),(p[0]-74,p[1]+72,12)],n=40); tube(S,H2,2.8,2.4,.44,.52,w=w,rng=rng,hatch=False); fruit(S,(p[0]-78,p[1]+120,16),V(-.12,.95,.28),46,rng,.52,w=w)
    p,_=at(V1,u_of(a(-800,690))); H3=curve([tuple(p),a(-800,860,10),a(-730,960,12)],n=40); tube(S,H3,2.5,2,.56,.64,w=w,rng=rng,hatch=False); bud(S,a(-726,964,12),V(.52,-.80,.2),50,rng,.64,w=w); 
    p,d=at(H3,.5); leaf(S,p,unit(V(-.7,-.6,.2)),70,12,rng,.6,bend=.2,w=w,veins=5)
    p,_=at(V1,u_of(a(-1268,330))); H4=curve([tuple(p),a(-1330,470,10),a(-1290,610,12)],n=40); tube(S,H4,2.7,2,.50,.60,w=w,rng=rng,hatch=False); flower(S,a(-1286,618,12),V(.10,-.90,.42),72,rng,.60,w=w); p,d=at(H4,.55); leaf(S,p,unit(V(-.85,-.4,.2)),72,12,rng,.56,bend=.2,w=w,veins=5)
    return S,F,L
if __name__=="__main__":
    t=time.time(); S,F,L=build(int(sys.argv[2]) if len(sys.argv)>2 else 21); st=S.solve(minlen=4,halo=2.8); print(len(st),"strokes",round(time.time()-t,1),"s",len(json.dumps(to_json(st),separators=(",",":")))//1024,"kB")
    # preview letters one part at a time (union)
    preview(st,W,H,sys.argv[1],scale=.8,fruits=F,letters=[([p],(118,9,32)) for q in L for p in q],bg=(241,230,209))
