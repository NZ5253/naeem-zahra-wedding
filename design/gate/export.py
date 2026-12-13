"""The rendered marble as web pictures. usage: export.py <tall|wide> <folder> <quality> <exposure>"""
import numpy as np,cv2,sys; G=__file__.rsplit("/",1)[0]+"/"; kind,out,q,ex=sys.argv[1],sys.argv[2],int(sys.argv[3]),float(sys.argv[4])
def tone(L,ex): x=L*ex; return np.clip(x*(2.51*x+.03)/(x*(2.43*x+.59)+.14),0,1)
D=np.load(G+kind+"_day.npy").astype(np.float32); g=np.load(G+kind+"_glow.npy").astype(np.float32).mean(2)
I=np.sqrt(tone(D,ex)); cv2.imwrite(f"{out}/wall-{kind}.webp",(I*255+.5).astype(np.uint8)[...,::-1],[cv2.IMWRITE_WEBP_QUALITY,q])
g=np.clip(g/np.percentile(g,99.5),0,1); g=cv2.resize(g,None,fx=.5,fy=.5,interpolation=cv2.INTER_AREA); cv2.imwrite(f"{out}/glow-{kind}.webp",(np.sqrt(g)*255+.5).astype(np.uint8),[cv2.IMWRITE_WEBP_QUALITY,84])
