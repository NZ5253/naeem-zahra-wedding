"""writes art.js: every drawing as compact pen strokes + ruby seeds + the letters"""
import sys,json; sys.path.insert(0,__file__.rsplit("/",1)[0])
from botany import *
import names,sprays,kufic
def pack(S,F,W,H,wk=1.0,halo=2.6,extra=None):
    st=S.solve(minlen=4,halo=halo); out=[]
    for t0,t1,tone,a in sorted(to_json(st,2,wk),key=lambda q:q[0]):
        pts=[(round(a[i]*4),round(a[i+1]*4),round(a[i+2]*20)) for i in range(0,len(a),3)]; f=[round(t0*1000),max(1,round((t1-t0)*1000)),tone]; px=py=pw=0
        for x,y,w in pts: f+=[x-px,y-py,w-pw]; px,py,pw=x,y,w
        out.append(f)
    def dl(p):
        o=[];px=py=0
        for x,y in np.round(np.asarray(p)*4).astype(int): o+=[int(x-px),int(y-py)]; px,py=x,y
        return o
    d=dict(w=W,h=H,s=out,f=[dict(t=round(f["t0"]*1000),r=round(float(f["R"])),c=[round(float(v),1) for v in f["c"][:2]],o=dl(f["inner"][::3]),g=[[dl(g["poly"]),dl(g["table"])] for g in f["gems"]]) for f in F])
    if extra: d.update(extra)
    return d
def letters(name,o,K):
    P,D,_=kufic.NAMES[name](); return [p.map(lambda q:(o[0]+q[0]*K,-(o[1]-q[1]*K))).d(1) for p in P+D]
if __name__=="__main__":
    A={}; S,F,_=names.build(); A["names"]=pack(S,F,names.W,names.H,halo=2.8,extra=dict(a=letters("naeem",names.A0,names.K),b=letters("zahra",names.B0,names.K)))
    S,F=sprays.canopy(); A["canopy"]=pack(S,F,1000,1120); S,F=sprays.foot(); A["foot"]=pack(S,F,1000,1000)
    for k in range(3): S,F=sprays.izan(k); A[f"izan{k}"]=pack(S,F,420,420)
    S,F=sprays.sprig(); A["sprig"]=pack(S,F,520,120)
    js="/* Drawings for the invitation: pen strokes [start, length, tone, x,y,width deltas...] and ruby seeds. Made for this card. */\nwindow.ART="+json.dumps(A,separators=(",",":"))+";\n"; open(sys.argv[1],"w").write(js)
    import gzip; print({k:(len(v["s"]),len(json.dumps(v,separators=(",",":")))//1024) for k,v in A.items()},"total kB",len(js)//1024,"gzip kB",len(gzip.compress(js.encode()))//1024)
