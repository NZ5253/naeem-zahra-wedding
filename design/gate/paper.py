"""The cotton paper behind the card: long soft fibres and fine tooth, a seamless 480 px tile. usage: paper.py <out.webp>"""
import sys,numpy as np,cv2
rng=np.random.default_rng(3); n=480
def blur(a,s):
    F=np.fft.fft2(a); u=np.fft.fftfreq(n)[:,None]; v=np.fft.fftfreq(n)[None]; return np.real(np.fft.ifft2(F*np.exp(-2*(np.pi*s)**2*(u*u+v*v)))).astype(np.float32)
norm=lambda a:(a-a.mean())/a.std()
a=norm(blur(rng.normal(size=(n,n)),.8))*.55+norm(blur(rng.normal(size=(n,n)),2.4))*.6+norm(blur(rng.normal(size=(n,n)),9))*.45
fib=np.zeros((n*3,n*3),np.float32)
for _ in range(420):
    x,y,t=rng.uniform(0,n),rng.uniform(0,n),rng.uniform(0,6.28); L=rng.uniform(18,70); c=rng.uniform(-.05,.05); p=[(x,y)]
    for k in range(14): t+=c; p.append((p[-1][0]+np.cos(t)*L/14,p[-1][1]+np.sin(t)*L/14))
    p=np.array(p)
    for ox in(0,n,2*n):
        for oy in(0,n,2*n): cv2.polylines(fib,[np.round((p+[ox,oy])*16).astype(np.int32).reshape(-1,1,2)],False,float(rng.choice([1,-1])),1,cv2.LINE_AA,4)
fib=blur(fib[n:2*n,n:2*n],.7); a+=fib*1.5
gx=np.roll(a,1,1)-np.roll(a,-1,1); gy=np.roll(a,1,0)-np.roll(a,-1,0); lit=norm(-gx-gy)
v=np.clip(246+lit*2.6+norm(blur(a,12))*1.1,0,255); cv2.imwrite(sys.argv[1],np.repeat(v[...,None],3,2).astype(np.uint8),[cv2.IMWRITE_WEBP_QUALITY,62])
