// Path tracer for a carved wall given as a height map. Orthographic view from the front.
// bake in.bin out.bin nx ny spp mode gx gy gz gr   (mode 0: daylight, 1: light coming from the stone in the middle)
#include <stdio.h>
#include <stdlib.h>
#include <math.h>
#include <string.h>
#include <omp.h>
typedef struct{float x,y,z;} v3;
static int NX,NY; static float *H,*ALB; static unsigned char *M; static float ZMAX=-1e9f;
static inline v3 V(float x,float y,float z){v3 r={x,y,z};return r;}
static inline v3 add(v3 a,v3 b){return V(a.x+b.x,a.y+b.y,a.z+b.z);} static inline v3 mul(v3 a,float k){return V(a.x*k,a.y*k,a.z*k);}
static inline v3 had(v3 a,v3 b){return V(a.x*b.x,a.y*b.y,a.z*b.z);} static inline float dot(v3 a,v3 b){return a.x*b.x+a.y*b.y+a.z*b.z;}
static inline v3 norm(v3 a){return mul(a,1.f/sqrtf(dot(a,a)+1e-20f));} static inline v3 cross(v3 a,v3 b){return V(a.y*b.z-a.z*b.y,a.z*b.x-a.x*b.z,a.x*b.y-a.y*b.x);}
typedef struct{unsigned long long s;} rng; static inline float rnd(rng*r){r->s^=r->s<<13;r->s^=r->s>>7;r->s^=r->s<<17;return (float)((r->s>>40)&0xFFFFFF)/16777216.f;}
static inline float ht(float x,float y){ if(x<0)x=0;if(y<0)y=0;if(x>NX-1.001f)x=NX-1.001f;if(y>NY-1.001f)y=NY-1.001f; int i=(int)x,j=(int)y;float f=x-i,g=y-j;const float*p=H+(size_t)j*NX+i; return (p[0]*(1-f)+p[1]*f)*(1-g)+(p[NX]*(1-f)+p[NX+1]*f)*g;}
static inline v3 nrm(float x,float y){ float e=.7f; return norm(V(ht(x-e,y)-ht(x+e,y),ht(x,y-e)-ht(x,y+e),2*e)); }
static int march(v3 o,v3 d,v3*hit){ // grid units, +z to the viewer
  float t=.6f; float px=0;
  for(int i=0;i<900;i++){ v3 p=add(o,mul(d,t)); if(p.z>ZMAX||p.x<-60||p.y<-60||p.x>NX+60||p.y>NY+60) return 0;
    float g=p.z-ht(p.x,p.y); if(g<0){ float a=px,b=t; for(int k=0;k<6;k++){float m=(a+b)*.5f; v3 q=add(o,mul(d,m)); if(q.z-ht(q.x,q.y)<0)b=m; else a=m;} *hit=add(o,mul(d,a)); return 1; }
    px=t; float s=g*.55f; if(s<.7f)s=.7f; if(s>14)s=14; t+=s; }
  return 0; }
static void basis(v3 n,v3*t,v3*b){ v3 a=fabsf(n.z)<.9f?V(0,0,1):V(1,0,0); *t=norm(cross(a,n)); *b=cross(n,*t);}
static v3 SUN; static const v3 SUNC={6.3f,5.55f,4.45f};
static inline float box(float u,float v,float u0,float u1,float v0,float v1,float s){ // soft rectangle
  float a=fminf(u-u0,u1-u)/s,b=fminf(v-v0,v1-v)/s; a=a<0?0:a>1?1:a; b=b<0?0:b>1?1:b; return a*b; }
static v3 env(v3 d,int spec){ // image y is down: "up" in the room is -y
  float up=-d.y, right=d.x, z=d.z; float k=.5f+.5f*up; v3 c=V(.22f+.25f*k,.215f+.25f*k,.215f+.26f*k);
  if(z<0) c=mul(c,.4f);
  float u=right/(z+.35f),v=up/(z+.35f);
  if(spec){ c=mul(c,.52f); float w=box(u,v,-1.5f,-.5f,.15f,1.5f,.1f)*(box(fabsf(u+1.f),0,.035f,9,-9,9,.02f))*(box(fabsf(v-.82f),0,.035f,9,-9,9,.02f)); c=add(c,mul(V(6.2f,5.7f,4.9f),w)); // a paned window, upper left
            c=add(c,mul(V(1.7f,1.6f,1.5f),box(u,v,.75f,1.15f,-.5f,1.3f,.12f))); c=add(c,mul(V(.9f,.6f,.35f),box(u,v,-1.6f,1.6f,-1.9f,-.9f,.5f))); }
  else c=add(c,mul(V(.34f,.30f,.24f),box(u,v,-2.2f,.2f,-.1f,2.2f,.8f)));
  return c; }
int main(int c,char**a){ NX=atoi(a[3]);NY=atoi(a[4]);int spp=atoi(a[5]),mode=atoi(a[6]); float gx=atof(a[7]),gy=atof(a[8]),gz=atof(a[9]),gr=atof(a[10]); size_t n=(size_t)NX*NY;
  H=malloc(n*4);ALB=malloc(n*12);M=malloc(n); FILE*f=fopen(a[1],"rb"); if(fread(H,4,n,f)!=n||fread(ALB,4,n*3,f)!=n*3||fread(M,1,n,f)!=n){puts("short read");return 1;} fclose(f);
  for(size_t i=0;i<n;i++) if(H[i]>ZMAX)ZMAX=H[i]; ZMAX+=.5f; float*O=calloc(n*3,4); SUN=norm(V(-.62f,-.70f,.66f));
  #pragma omp parallel for schedule(dynamic,4)
  for(int j=0;j<NY;j++){ rng r={0x9E3779B97F4A7C15ULL*(j*7919ULL+13+mode*101)}; for(int k=0;k<8;k++)rnd(&r);
    for(int i=0;i<NX;i++){ v3 S=V(0,0,0);
      for(int s=0;s<spp;s++){ float x=i+rnd(&r)-.5f,y=j+rnd(&r)-.5f; if(x<0)x=0;if(y<0)y=0; v3 p=V(x,y,ht(x,y)),wo=V(0,0,1),T=V(1,1,1),L=V(0,0,0);
        for(int b=0;b<5;b++){ v3 N=nrm(p.x,p.y); int ix=(int)(p.x+.5f),iy=(int)(p.y+.5f); ix=ix<0?0:ix>=NX?NX-1:ix;iy=iy<0?0:iy>=NY?NY-1:iy; size_t id=(size_t)iy*NX+ix; v3 A=V(ALB[id*3],ALB[id*3+1],ALB[id*3+2]); int mat=M[id];
          v3 q=add(p,mul(N,.35f)),h,t1,b1; basis(N,&t1,&b1); float co=fmaxf(.02f,dot(N,wo)); float F=mat==1?1.f:.035f+.5f*powf(1-co,5); int sp=mat==1||rnd(&r)<F;
          if(sp){ float al=mat==1?.085f:.10f,u=rnd(&r),v=6.2831853f*rnd(&r),ct=sqrtf((1-u)/(1+(al*al*4-1)*u+1e-9f)); if(ct>1)ct=1; float st=sqrtf(fmaxf(0,1-ct*ct)); v3 m=norm(add(add(mul(t1,st*cosf(v)),mul(b1,st*sinf(v))),mul(N,ct)));
            v3 wi=add(mul(m,2*dot(wo,m)),mul(wo,-1)); if(dot(wi,N)<=.001f){ wi=add(wi,mul(N,-2*dot(wi,N)+.01f)); wi=norm(wi);} if(mat==1) T=had(T,A);
            if(march(q,wi,&h)){ p=h; wo=mul(wi,-1); continue; }
            if(mode==0) L=add(L,had(T,env(wi,1))); break; }
          T=had(T,A);
          if(mode==0){ float sr=.105f; float u=sqrtf(rnd(&r))*sr,v=6.2831853f*rnd(&r); v3 st,sb; basis(SUN,&st,&sb); v3 wi=norm(add(SUN,add(mul(st,u*cosf(v)),mul(sb,u*sinf(v))))); float nl=dot(N,wi); if(nl>0&&!march(q,wi,&h)) L=add(L,mul(had(T,SUNC),nl*.3183f)); }
          else { float u=sqrtf(rnd(&r))*gr,v=6.2831853f*rnd(&r); v3 lp=V(gx+u*cosf(v),gy+u*sinf(v),gz); v3 d=add(lp,mul(q,-1)); float dist=sqrtf(dot(d,d)); v3 wi=mul(d,1/dist); float nl=dot(N,wi); if(nl>0){ int bl=march(q,wi,&h); if(bl){ v3 e=add(h,mul(q,-1)); if(sqrtf(dot(e,e))>dist*.97f) bl=0; } if(!bl) L=add(L,mul(T,nl*gr*gr/(dist*dist+gr*gr*.12f))); } }
          float u=rnd(&r),v=6.2831853f*rnd(&r),rr=sqrtf(u); v3 wi=norm(add(add(mul(t1,rr*cosf(v)),mul(b1,rr*sinf(v))),mul(N,sqrtf(1-u))));
          if(march(q,wi,&h)){ p=h; wo=mul(wi,-1); if(b>1){float k=fmaxf(T.x,T.y); if(rnd(&r)>k)break; T=mul(T,1/k);} continue; }
          if(mode==0) L=add(L,had(T,env(wi,0))); break; }
        if(L.x>14)L.x=14; if(L.y>14)L.y=14; if(L.z>14)L.z=14; S=add(S,L); }
      size_t id=(size_t)j*NX+i; O[id*3]=S.x/spp;O[id*3+1]=S.y/spp;O[id*3+2]=S.z/spp; } }
  f=fopen(a[2],"wb"); fwrite(O,4,n*3,f); fclose(f); return 0; }
