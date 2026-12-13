/* The opening scene: a carved marble shell (pictures wall-*.webp) with a ruby in it.
   The ruby is calculated live: light is followed through the cut stone, so it answers to the tilt of the phone.
   Without WebGL the still picture gate-*.webp is shown instead. Nothing here needs changing to edit the invitation. */
(function (root) {
"use strict";

/* ---------- shaders. Wall coordinates: 1 = width of the carved front, y up, ruby at 0,0 ---------- */
const VS = `attribute vec2 a;varying vec2 v;void main(){v=a;gl_Position=vec4(a,0.,1.);}`;
const WALL = `precision highp float;varying vec2 v;uniform vec2 uHalf,uOff;uniform vec4 uBox;uniform sampler2D uDay,uGlow;uniform float uPulse,uZoom,uDim;
void main(){vec2 p=(v*uHalf+uOff)/uZoom;vec2 t=vec2((p.x-uBox.x)/(uBox.y-uBox.x),(uBox.w-p.y)/(uBox.w-uBox.z));t.x=abs(mod(t.x+1.,2.)-1.); // wider than the picture: mirror it
 vec3 d=texture2D(uDay,t).rgb;d*=d;float g=texture2D(uGlow,t).r;g*=g;float r=length(p);
 float au=smoothstep(.62,.36,d.b/max(d.r,.004));
 float near=exp(-max(0.,r-.225)*9.5);float e=g*uPulse*(.045+1.25*near);float k=1.-exp(-e*4.6);k*=1.-.72*au;
 float night=mix(1.,.86,smoothstep(.66,.26,r)*smoothstep(-.40,-.30,p.y));
 vec3 c=d*uDim*night*(1.-vec3(.34,.87,.81)*k)+d*vec3(.62,.008,.022)*(e*.52+e*e*.55)*(1.-.5*au);
 gl_FragColor=vec4(sqrt(c),1.);}`;
const PVS = `attribute vec4 a;attribute vec4 b;varying vec2 q;varying vec4 k;varying vec2 w;uniform vec2 uHalf,uOff;uniform float uZoom;
void main(){q=a.zw;k=b;w=a.xy;gl_Position=vec4((a.xy*uZoom-uOff)/uHalf,0.,1.);}`;
const PFS = `precision highp float;varying vec2 q;varying vec4 k;varying vec2 w;uniform vec4 uBox;uniform sampler2D uDay,uGlow;uniform float uStar;
void main(){vec2 s=abs(q);
 if(uStar>.5){float l=exp(-s.y*26.)*pow(max(0.,1.-s.x),3.)+exp(-s.x*26.)*pow(max(0.,1.-s.y),3.);float h=exp(-dot(q,q)*26.);gl_FragColor=vec4(k.rgb*(l*.9+h)*k.a,0.);return;}
 vec2 t=vec2((w.x-uBox.x)/(uBox.y-uBox.x),(uBox.w-w.y)/(uBox.w-uBox.z));float g=texture2D(uGlow,t).r;g=clamp(g*2.2,0.,1.25);vec3 d=texture2D(uDay,t).rgb;
 float e=1.-smoothstep(.30,1.,s.x*.70+s.y*.70+.2*s.x*s.x);float gate=smoothstep(.215,.27,length(w));vec3 fr=vec3(1.+q.x*.30,1.,1.-q.x*.42);
 gl_FragColor=vec4(k.rgb*fr*d*(e*e*.5+e*.5)*g*k.a*gate,0.);}`;
const OPTICS = n => `precision highp float;varying vec2 v;uniform vec2 uHalf,uOff;uniform float uZoom,uR,uGain,uPx,uFov,uDeep,uAA,uBounce;uniform mat3 uM;uniform vec4 uPl[${n}];uniform vec3 uLamp[7];uniform vec2 uTilt;
const float N=1.77;
float bx(float x,float a,float b,float s){return smoothstep(a-s,a+s,x)*(1.-smoothstep(b-s,b+s,x));}
vec3 env(vec3 d){d.xy+=uTilt*.35;float z=d.z;vec3 c=mix(vec3(.020,.012,.012),vec3(.21,.195,.185),smoothstep(-.5,.95,d.y));
 if(z<0.)c=mix(c,vec3(.10,.035,.012),smoothstep(0.,-.35,z))*.8;vec2 u=d.xy/(abs(z)+.30);
 float w=bx(u.x,-1.55,-.35,.05)*bx(u.y,.12,1.5,.05);w*=1.-.8*bx(abs(u.x+.95),-.1,.035,.015);w*=1.-.8*bx(abs(u.y-.8),-.1,.035,.015);
 c+=vec3(4.2,3.95,3.6)*w+vec3(1.9,1.8,1.75)*bx(u.x,.85,1.25,.08)*bx(u.y,-.9,1.1,.15)+vec3(1.5,1.,.6)*bx(u.x,-1.1,.7,.2)*bx(u.y,-1.5,-1.05,.1);
 vec3 e=normalize(d);for(int i=0;i<7;i++){float a=max(0.,dot(e,uLamp[i]));c+=vec3(1.,.93,.82)*(pow(a,900.)*110.+pow(a,70.)*3.2);}return c;}
void hit(vec3 o,vec3 d,out float t,out float t2,out vec3 n){t=1e5;t2=1e5;n=vec3(0.,0.,1.);for(int i=0;i<${n};i++){vec4 P=uPl[i];float k=dot(P.xyz,d);if(k>1e-5){float s=(P.w-dot(P.xyz,o))/k;if(s<t){t2=t;t=s;n=P.xyz;}else if(s<t2)t2=s;}}}
vec3 inner(vec3 o,vec3 d){vec3 T=vec3(1.),L=vec3(0.);float t,t2;vec3 n;
 for(int b=0;b<7;b++){if(float(b)>uBounce)break;hit(o,d,t,t2,n);if(t>9e4)break;T*=exp(-vec3(.13,2.60,1.75)*t);L+=T*vec3(.050,.0004,.0035)*t;o+=d*t;vec3 r=refract(d,-n,N);float c1=dot(d,n);
  if(dot(r,r)>0.){float c2=dot(r,n);float rs=(N*c1-c2)/(N*c1+c2),rp=(c1-N*c2)/(c1+N*c2);float F=.5*(rs*rs+rp*rp);L+=T*(1.-F)*env(uM*r);T*=F;}
  d=reflect(d,-n);if(T.r<.012)break;o+=d*1e-4;}return L;}
float edge(vec3 h,vec3 n){float m=9.;for(int i=0;i<${n};i++){vec4 P=uPl[i];float k=dot(P.xyz,n);if(k<.9999)m=min(m,(P.w-dot(P.xyz,h))/sqrt(1.-k*k));}return m;} // distance to the nearest edge of this facet
vec3 stars(vec3 o,vec3 d){ // inside the stone: dark red rooms, every edge a line of gold
 vec3 T=vec3(1.),L=vec3(0.);float t,t2,D=0.;vec3 n;
 for(int b=0;b<4;b++){hit(o,d,t,t2,n);if(t>9e4)break;D+=t;o+=d*t;float c1=dot(d,n),q=edge(o,n)*(.35+.65*c1),w=.0042*D;
  float l=1.-smoothstep(w*.5,w,q);
  L+=T*(vec3(.050,.0004,.0036)*(.10+1.6*c1*c1*c1)+vec3(1.25,.80,.31)*l+vec3(.11,.022,.008)*exp(-q*26./(.3+D)));
  vec3 r=refract(d,-n,N);if(dot(r,r)>0.)L+=T*min(env(uM*r),vec3(4.))*vec3(.050,.003,.006);
  T*=mix(vec3(.70,.50,.48),vec3(0.),l);d=reflect(d,-n);o+=d*1e-4;}return L;}
mat3 I;
vec4 stone(vec2 p){const float E=3.1;vec3 o=I*vec3(0.,0.,E),d=I*normalize(vec3(p,-E));float tn=-1e5,tf=1e5;vec3 nn=vec3(0.,0.,1.);
 for(int i=0;i<${n};i++){vec4 P=uPl[i];float k=dot(P.xyz,d),s=P.w-dot(P.xyz,o);if(k<-1e-5){float t=s/k;if(t>tn){tn=t;nn=P.xyz;}}else if(k>1e-5)tf=min(tf,s/k);}
 if(tn>tf)return vec4(0.);vec3 h=o+d*tn;float c1=-dot(d,nn);vec3 r=refract(d,nn,1./N);float c2=-dot(r,nn);float rs=(c1-N*c2)/(c1+N*c2),rp=(N*c1-c2)/(N*c1+c2);float F=.5*(rs*rs+rp*rp);
 return vec4(inner(h+r*1e-4,r)*(1.-F)+env(uM*reflect(d,nn))*F,1.);}
vec3 film(vec3 c){c*=uGain;c=c*(1.+c*.16)/(1.+c*.62);return pow(c,vec3(1./2.05));}
const float WY=.4143;
`;
const TURN = "I=mat3(uM[0].x,uM[1].x,uM[2].x,uM[0].y,uM[1].y,uM[2].y,uM[0].z,uM[1].z,uM[2].z);";
const STONE = n => OPTICS(n) + `void main(){${TURN}vec2 p=(v*uHalf+uOff)/uZoom/uR;if(dot(p,p)>1.05)discard;vec4 c=stone(p);if(uAA>.5){c+=stone(p+vec2(.46,.22)*uPx)+stone(p+vec2(-.22,.46)*uPx);c/=3.;}
 if(c.a<=0.)discard;float al=c.a*(1.-smoothstep(1.-uPx*1.6,1.,length(p)));gl_FragColor=vec4(film(c.rgb/c.a)*al,al);}`;
const WEDGE = n => OPTICS(n) + `void main(){${TURN}vec2 s=(v*.5+.5)*vec2(1.,WY);if(s.y>s.x*WY+uPx*3.)discard;gl_FragColor=vec4(film(stars(vec3(0.,0.,uDeep),normalize(I*vec3(s*uFov,-1.)))+vec3(.012,0.,.002)),1.);}`;
const MIRROR = `precision highp float;varying vec2 v;uniform vec2 uHalf;uniform float uPx,uSpin,uHole;uniform sampler2D uWedge;
void main(){vec2 q=v*uHalf/max(uHalf.x,uHalf.y);float m=1e3;if(uHole>0.){vec2 a=abs(q),b=abs(vec2(q.x+q.y,q.x-q.y))*.7071068;m=min(max(a.x,a.y),max(b.x,b.y))-uHole;}
 if(m<-uPx)discard;const float g=.3926991;float l=length(q)/length(uHalf)*max(uHalf.x,uHalf.y),a=abs(mod(atan(q.y,q.x)+uSpin,2.*g)-g);vec2 s=l*vec2(cos(a),sin(a));
 vec3 c=texture2D(uWedge,vec2(s.x,s.y/.4143)).rgb;float rim=.010+uHole*.016;c=mix(c,vec3(.90,.72,.38),1.-smoothstep(rim*.6,rim,m));c+=vec3(1.,.78,.46)*.42*exp(-max(m,0.)*12.)*step(.0001,uHole);
 float al=smoothstep(-uPx,uPx,m);gl_FragColor=vec4(c*al,al);}`;

/* ---------- the cut: from above, its facets draw an eight-pointed star ---------- */
function planes() {
  const P = [], D = Math.PI / 180, g = .018, rt = .56, ca = 34.6, zt = g + (1 - rt) * Math.tan(ca * D);
  const up = (tilt, phi, r, z) => { const s = Math.sin(tilt * D), c = Math.cos(tilt * D); P.push([s * Math.cos(phi * D), s * Math.sin(phi * D), c, s * r + c * z]); };
  const dn = (tilt, phi, r, z) => { const s = Math.sin(tilt * D), c = Math.cos(tilt * D); P.push([s * Math.cos(phi * D), s * Math.sin(phi * D), -c, s * r + c * z]); };
  P.push([0, 0, 1, zt]);
  for (let i = 0; i < 8; i++) up(ca, i * 45, 1, g);
  for (let i = 0; i < 8; i++) up(21.5, i * 45 + 22.5, rt * Math.cos(22.5 * D), zt);
  for (let i = 0; i < 16; i++) up(41.6, i * 22.5 + 11.25, 1, g);
  for (let i = 0; i < 8; i++) dn(41.2, i * 45, 1, g);
  for (let i = 0; i < 16; i++) dn(43, i * 22.5 + 11.25, 1, g);
  for (let i = 0; i < 16; i++) P.push([Math.cos(i * 22.5 * D), Math.sin(i * 22.5 * D), 0, .992]);
  return P;
}
/* ---------- how the wall sits on a screen of a given shape (the same sums are in the style sheet, .gate) ---------- */
const KINDS = {
  tall: { box: [-.5, .5, -1.25, .86], fit: a => { const hx = Math.min(.5, 1.055 * a), hy = hx / a, top = Math.min(.86, Math.max(.745, 2 * hy - 1.02)); return [hx, hy, 0, top - hy]; } },
  wide: { box: [-1.28, 1.28, -.86, .74], fit: a => { const hy = Math.min(.80, Math.max(.70, 1.28 / a)), hx = hy * a, top = .38 + .45 * hy; return [hx, hy, 0, top - hy]; } },
};
const kindFor = a => a > .64 ? "wide" : "tall";
const R = .1985, clamp = (v, a, b) => v < a ? a : v > b ? b : v, ease = t => t < .5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2, smooth = (a, b, x) => { const t = clamp((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t); };

function scene(canvas, pics, box, keep) {
  const gl = canvas.getContext("webgl", { alpha: true, premultipliedAlpha: true, antialias: false, depth: false, powerPreference: "high-performance", preserveDrawingBuffer: !!keep });
  if (!gl) return null; const hp = gl.getShaderPrecisionFormat(gl.FRAGMENT_SHADER, gl.HIGH_FLOAT); if (!hp || hp.precision < 20) return null;
  const PL = planes(), NP = PL.length, flat = new Float32Array(PL.flat()); if (gl.getParameter(gl.MAX_FRAGMENT_UNIFORM_VECTORS) < NP + 24) return null;
  const sh = (t, s) => { const o = gl.createShader(t); gl.shaderSource(o, s); gl.compileShader(o); return o; };
  const prog = (a, b) => { const p = gl.createProgram(), x = sh(gl.VERTEX_SHADER, a), y = sh(gl.FRAGMENT_SHADER, b); gl.attachShader(p, x); gl.attachShader(p, y); gl.bindAttribLocation(p, 0, "a"); gl.linkProgram(p);
    if (!gl.getProgramParameter(p, gl.LINK_STATUS)) throw new Error("shader: " + (gl.getShaderInfoLog(x) || "") + (gl.getShaderInfoLog(y) || "") + gl.getProgramInfoLog(p));
    const u = {}, n = gl.getProgramParameter(p, gl.ACTIVE_UNIFORMS); for (let i = 0; i < n; i++) { const q = gl.getActiveUniform(p, i).name.replace(/\[0\]$/, ""); u[q] = gl.getUniformLocation(p, q); } return { p, u, b: gl.getAttribLocation(p, "b") }; };
  const W = prog(VS, WALL), G = prog(VS, STONE(NP)), K = prog(VS, WEDGE(NP)), X = prog(VS, MIRROR), Q = prog(PVS, PFS);
  const quad = gl.createBuffer(); gl.bindBuffer(gl.ARRAY_BUFFER, quad); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 1, -1, -1, 1, 1, 1]), gl.STATIC_DRAW);
  const pb = gl.createBuffer(), NQ = 64, pv = new Float32Array(NQ * 48);
  const tex = (img, unit) => { const t = gl.createTexture(); gl.activeTexture(gl.TEXTURE0 + unit); gl.bindTexture(gl.TEXTURE_2D, t); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGB, gl.RGB, gl.UNSIGNED_BYTE, img); [[gl.TEXTURE_MIN_FILTER, gl.LINEAR], [gl.TEXTURE_MAG_FILTER, gl.LINEAR], [gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE], [gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE]].forEach(q => gl.texParameteri(gl.TEXTURE_2D, q[0], q[1])); };
  tex(pics.day, 0); tex(pics.glow, 1);
  const wedge = gl.createTexture(), fbo = gl.createFramebuffer(); let ww = 0, wh = 0;
  function room(w) { // the texture that holds the wedge
    w = Math.max(64, Math.min(1400, Math.round(w))); if (w === ww) return; ww = w; wh = Math.round(w * .4143);
    gl.activeTexture(gl.TEXTURE2); gl.bindTexture(gl.TEXTURE_2D, wedge); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, ww, wh, 0, gl.RGBA, gl.UNSIGNED_BYTE, null);
    [[gl.TEXTURE_MIN_FILTER, gl.LINEAR], [gl.TEXTURE_MAG_FILTER, gl.LINEAR], [gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE], [gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE]].forEach(q => gl.texParameteri(gl.TEXTURE_2D, q[0], q[1]));
    gl.bindFramebuffer(gl.FRAMEBUFFER, fbo); gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.TEXTURE_2D, wedge, 0); gl.bindFramebuffer(gl.FRAMEBUFFER, null);
  }
  const st = { tx: 0, ty: 0, spin: 0, pulse: 1, dim: 1, zoom: 1, inside: 0, gain: 1.12, fov: 1.5, deep: .1, kspin: 0, hole: 0, t: 0, aa: 1, bounce: 6, fine: 1, view: [.5, 1, 0, 0] };
  const rot = (x, y, z) => { const a = Math.cos(x), b = Math.cos(y), c = Math.cos(z), d = Math.sin(x), e = Math.sin(y), f = Math.sin(z); return [b * c, d * e * c + a * f, -a * e * c + d * f, -b * f, -d * e * f + a * c, a * e * f + d * c, e, -d * b, a * b]; };
  let n = 0;
  const quadAt = (cx, cy, ux, uy, len, wid, c) => { if (n >= NQ) return; [[-1, -1], [1, -1], [-1, 1], [-1, 1], [1, -1], [1, 1]].forEach((s, j) => { const o = (n * 6 + j) * 8; pv[o] = cx + ux * len * s[0] - uy * wid * s[1]; pv[o + 1] = cy + uy * len * s[0] + ux * wid * s[1]; pv[o + 2] = s[0]; pv[o + 3] = s[1]; pv[o + 4] = c[0]; pv[o + 5] = c[1]; pv[o + 6] = c[2]; pv[o + 7] = c[3]; }); n++; };
  const turn = (M, P) => [M[0] * P[0] + M[3] * P[1] + M[6] * P[2], M[1] * P[0] + M[4] * P[1] + M[7] * P[2], M[2] * P[0] + M[5] * P[1] + M[8] * P[2]];
  const L = [-.564, .658, .499];                                     // daylight from the upper left
  function thrown(M) { // every facet is a small mirror or lens that throws a patch of light on the marble
    for (let i = 1; i < NP - 16; i++) { const P = PL[i], up = P[2] > 0, v = turn(M, P), z = Math.abs(v[2]), d = L[0] * v[0] + L[1] * v[1] + L[2] * z; if (d <= 0) continue;
      let X = 2 * d * v[0] - L[0], Y = 2 * d * v[1] - L[1], Z = 2 * d * z - L[2]; if (!up) { X = -X * 1.1 + v[0] * .5; Y = -Y * 1.1 + v[1] * .5; Z = Math.abs(Z) * .5; }
      const q = Math.hypot(X, Y); if (q < .12) continue; const el = Z / q, r = .27 + .20 * Math.max(0, el + .55) * (up ? 1 : 1.25); if (r > .72 || el < -.9) continue;
      const ux = X / q, uy = Y / q, k = Math.min(1, d * 1.5) * (1 - clamp((r - .40) / .32, 0, 1)); if (k < .03 || uy * r < -.36) continue;
      quadAt(ux * r, uy * r, ux, uy, (up ? .042 : .060) * (.8 + r), (up ? .016 : .024) * (.7 + r * 1.4), up ? [1.2, .96, .84, k * .20 * st.pulse] : [1.45, .07, .11, k * .42 * st.pulse]); } }
  function glints(M, lamps) { // stars on the facets that happen to mirror a lamp at you
    const out = []; for (let i = 0; i < 33; i++) { const v = turn(M, PL[i]); let s = 0; for (let j = 0; j < 7; j++) { const h = [lamps[j * 3], lamps[j * 3 + 1], lamps[j * 3 + 2] + 1], l = Math.hypot(h[0], h[1], h[2]); s = Math.max(s, (v[0] * h[0] + v[1] * h[1] + v[2] * h[2]) / l); }
      const a = Math.pow(Math.max(0, s), 420); if (a > .08) { const rr = i === 0 ? 0 : i < 9 ? .78 : i < 17 ? .60 : .90, f = Math.atan2(v[1], v[0]); out.push([a, i ? Math.cos(f) * rr * R : -.05, i ? Math.sin(f) * rr * R : .06]); } }
    out.sort((a, b) => b[0] - a[0]); out.slice(0, 3).forEach(o => { const z = .05 + .07 * o[0]; quadAt(o[1], o[2], 1, 0, z, z, [1, .93, .84, Math.min(1, o[0] * 1.2) * .85 * Math.min(1, st.pulse)]); }); }
  function blit() { gl.bindBuffer(gl.ARRAY_BUFFER, pb); gl.bufferData(gl.ARRAY_BUFFER, pv.subarray(0, n * 48), gl.DYNAMIC_DRAW); gl.enableVertexAttribArray(Q.b); gl.vertexAttribPointer(0, 4, gl.FLOAT, false, 32, 0); gl.vertexAttribPointer(Q.b, 4, gl.FLOAT, false, 32, 16); gl.drawArrays(gl.TRIANGLES, 0, n * 6); gl.disableVertexAttribArray(Q.b); }
  function full() { gl.bindBuffer(gl.ARRAY_BUFFER, quad); gl.vertexAttribPointer(0, 2, gl.FLOAT, false, 0, 0); gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4); }
  function use(P) { gl.useProgram(P.p); const u = P.u, V = st.view; u.uHalf && gl.uniform2f(u.uHalf, V[0], V[1]); u.uOff && gl.uniform2f(u.uOff, V[2], V[3]); u.uZoom && gl.uniform1f(u.uZoom, st.zoom); u.uBox && gl.uniform4fv(u.uBox, box); u.uDay && gl.uniform1i(u.uDay, 0); u.uGlow && gl.uniform1i(u.uGlow, 1); return u; }
  gl.enableVertexAttribArray(0);
  function draw() {
    gl.viewport(0, 0, canvas.width, canvas.height); gl.clearColor(0, 0, 0, 0); gl.clear(gl.COLOR_BUFFER_BIT);
    const M = rot(st.ty, st.tx, st.spin), la = new Float32Array(21); for (let i = 0; i < 7; i++) { const a = st.t * .11 * (i % 2 ? 1 : -1) + i * 2.4, e = (.35 + .5 * ((i * .37) % 1)) * 1.3; la[i * 3] = Math.cos(a) * Math.sin(e); la[i * 3 + 1] = Math.sin(a) * Math.sin(e); la[i * 3 + 2] = Math.cos(e); }
    if (!st.inside) { const u = use(W); gl.disable(gl.BLEND); gl.uniform1f(u.uPulse, st.pulse); gl.uniform1f(u.uDim, st.dim); full(); gl.enable(gl.BLEND); n = 0; thrown(M); if (n) { const q = use(Q); gl.uniform1f(q.uStar, 0); gl.blendFunc(gl.ONE, gl.ONE); blit(); } }
    if (st.inside) room(Math.hypot(canvas.width, canvas.height) / 2 * st.fine);
    const u = use(st.inside ? K : G), far = Math.hypot(st.view[0], st.view[1]) / Math.max(st.view[0], st.view[1]);
    gl.uniform1f(u.uGain, st.gain * (.35 + .65 * Math.min(1.4, st.pulse))); gl.uniformMatrix3fv(u.uM, false, M); gl.uniform4fv(u.uPl, flat); gl.uniform2f(u.uTilt, st.tx, -st.ty); gl.uniform3fv(u.uLamp, la);
    if (st.inside) {
      gl.disable(gl.BLEND); gl.bindFramebuffer(gl.FRAMEBUFFER, fbo); gl.viewport(0, 0, ww, wh); gl.clear(gl.COLOR_BUFFER_BIT); gl.uniform1f(u.uPx, 1 / ww); gl.uniform1f(u.uFov, st.fov * far); gl.uniform1f(u.uDeep, st.deep); full();
      gl.bindFramebuffer(gl.FRAMEBUFFER, null); gl.viewport(0, 0, canvas.width, canvas.height); const m = use(X); gl.activeTexture(gl.TEXTURE2); gl.bindTexture(gl.TEXTURE_2D, wedge); gl.uniform1i(m.uWedge, 2); gl.uniform1f(m.uPx, 2 / Math.max(canvas.width, canvas.height)); gl.uniform1f(m.uSpin, st.kspin); gl.uniform1f(m.uHole, st.hole); full();
    } else { gl.enable(gl.BLEND); gl.blendFunc(gl.ONE, gl.ONE_MINUS_SRC_ALPHA); gl.uniform1f(u.uR, R); gl.uniform1f(u.uAA, st.aa); gl.uniform1f(u.uBounce, st.bounce); gl.uniform1f(u.uPx, 2 * st.view[0] / canvas.width / R / st.zoom); full(); }
    if (!st.inside) { n = 0; glints(M, la); if (n) { const q = use(Q); gl.uniform1f(q.uStar, 1); gl.blendFunc(gl.ONE, gl.ONE); blit(); } }
  }
  st.inside = 1; st.fine = .1; draw(); st.inside = 0; st.fine = 1;
  return { gl, st, draw, pics(p, b) { box = b; tex(p.day, 0); tex(p.glow, 1); } };
}

/* ---------- running it on the page ---------- */
const load = src => new Promise((ok, no) => { const i = new Image(); i.onload = () => ok(i); i.onerror = no; i.src = src; });
function start(o) { // { gate, canvas, path, still, onOpen, onDone }
  let S = null, kind = "", raf = 0, t0 = 0, opening = 0, dead = false, scale = 1, part = 1, slow = 0, frames = 0, prev = 0, told = false, ready = null, late = 0;
  const aim = { x: 0, y: 0 }, now = { x: 0, y: 0, s: 0 }, drag = { on: false, x: 0, y: 0, vx: 0 };
  const size = () => [o.gate.clientWidth || innerWidth, o.gate.clientHeight || innerHeight];
  function place() { // keep the still picture, the plate and the touch area lined up with the wall
    const [w, h] = size(), a = w / h, k = kindFor(a), V = KINDS[k].fit(a), B = KINDS[k].box, u = w / (2 * V[0]), top = V[3] + V[1];
    if (!CSS.supports("width", "1cqh")) Object.entries({ u, cy: top * u, slab: (top + .545) * u, slabh: Math.min((k === "tall" ? .66 : .27) * u, h - (top + .545) * u - 14), top: (top - B[3]) * u, wide: (B[1] - B[0]) * u, tall: (B[3] - B[2]) * u }).forEach(([n, v]) => o.gate.style.setProperty("--" + n, v + "px"));
    o.gate.dataset.kind = k;
    if (k !== kind) { kind = k; if (S) Promise.all([load(o.path + "wall-" + k + ".webp"), load(o.path + "glow-" + k + ".webp")]).then(p => S && S.pics({ day: p[0], glow: p[1] }, KINDS[k].box), () => {}); }
    if (S) { S.st.view = V; res(); }
  }
  function res() { const [w, h] = size(), D = Math.min(root.devicePixelRatio || 1, 2) * scale * part, W = Math.round(w * D), H = Math.round(h * D); if (o.canvas.width !== W || o.canvas.height !== H) { o.canvas.width = W; o.canvas.height = H; } }
  function frame(t) {
    raf = 0; if (dead || !S) return; if (prev && t - prev < 10.5) { raf = requestAnimationFrame(frame); return; } // fast screens (120 Hz and more): every second frame is enough
    const st = S.st, dt = Math.min(50, t - (prev || t)); prev = t; if (!t0) t0 = t; const s = (t - t0) / 1000;
    if (!opening && ++frames > 12) { slow = slow * .92 + dt * .08; if (slow > 25 && scale > .45 && frames > 34) { if (st.aa) st.aa = 0; else scale *= .78; frames = 13; slow = 16; res(); } }
    const k = 1 - Math.pow(.0025, dt / 1000); now.x += (aim.x - now.x) * k; now.y += (aim.y - now.y) * k; drag.vx *= Math.pow(.10, dt / 1000); now.s += (.055 + drag.vx) * dt / 1000;
    const fire = smooth(.25, 1.9, s), flick = fire < 1 ? .5 + .5 * Math.sin(s * 23) * Math.sin(s * 9.7) : 0;
    st.t = s; st.tx = now.x + .075 * Math.sin(s * .53); st.ty = now.y + .06 * Math.cos(s * .41); st.spin = now.s; st.dim = .62 + .38 * smooth(0, 1.6, s); st.pulse = fire * (1 - .35 * flick * (1 - fire)) * (1 + .07 * Math.sin(s * 1.7));
    if (opening) { const e = (t - opening) / 1000; // light up, fall into the stone, turn among the stars, open
      if (e > .24 && e <= 1.04 && part === 1) { part = .5; st.aa = 0; st.bounce = 4; res(); } // the stone fills the screen now: draw it coarser while it rushes past
      st.pulse += 1.5 * smooth(0, .75, e); st.spin += 1.5 * e * e; st.zoom = 1 + 7.5 * Math.pow(smooth(.22, 1.12, e), 2.1); st.gain = 1.12 + .5 * smooth(.5, 1.05, e);
      if (e > 1.04) { const q = e - 1.04; if (part !== 1) { part = 1; st.fine = Math.min(scale < 1 ? .6 : .85, 760 / (Math.hypot(...size()) / 2 * Math.min(root.devicePixelRatio || 1, 2) * scale)); res(); } else if (dt > 24 && ++late > 1 && st.fine > .3) { st.fine *= .76; late = 0; } st.inside = 1; st.pulse = 1.4; st.gain = 1.05 + 3.2 * Math.pow(1 - smooth(0, .42, q), 2); st.fov = 2.0 - 1.05 * smooth(0, 1.7, q); st.deep = .24 - .34 * smooth(0, 1.8, q); st.kspin = q * .34; st.tx = .10 * Math.sin(q * 1.4); st.ty = .10 * Math.cos(q * 1.1); st.hole = Math.pow(smooth(.95, 2.15, q), 1.8) * 1.46; }
      if (e > 1.9 && !told) { told = true; o.onOpen(); }
      if (e > 3.22) { finish(); return; } }
    S.draw(); if (s > .02) { o.gate.classList.add("live"); settle(); } raf = requestAnimationFrame(frame);
  }
  function finish() { dead = true; cancelAnimationFrame(raf); if (S) { const x = S.gl.getExtension("WEBGL_lose_context"); x && x.loseContext(); } if (!told) { told = true; o.onOpen(); } o.onDone(); }
  function open() { if (opening || dead) return; o.gate.classList.add("opening"); opening = performance.now();
    if (!S || o.still) { setTimeout(() => { if (!told) { told = true; o.onOpen(); } }, 350); setTimeout(finish, 1100); } }
  function settle() { const f = ready; ready = null; if (f) f(); }
  function whenReady(f) { if (o.still || o.gate.classList.contains("live")) f(); else { ready = f; setTimeout(settle, 2500); } } // not longer than 2.5 s
  place(); let rz = 0; root.addEventListener("resize", () => { if (dead) return; clearTimeout(rz); rz = setTimeout(place, 60); });
  o.gate.addEventListener("pointermove", e => { if (drag.on) { drag.vx += (e.clientX - drag.x) * .012; aim.x = clamp(aim.x + (e.clientX - drag.x) * .0022, -.26, .26); aim.y = clamp(aim.y + (e.clientY - drag.y) * .0022, -.22, .22); drag.x = e.clientX; drag.y = e.clientY; } else if (e.pointerType === "mouse") { const [w, h] = size(); aim.x = (e.clientX / w - .5) * .40; aim.y = (e.clientY / h - .45) * .34; } });
  o.gate.addEventListener("pointerdown", e => { drag.on = true; drag.x = e.clientX; drag.y = e.clientY; }); ["pointerup", "pointercancel", "pointerleave"].forEach(n => o.gate.addEventListener(n, () => { drag.on = false; }));
  if (root.DeviceOrientationEvent && typeof DeviceOrientationEvent.requestPermission !== "function") root.addEventListener("deviceorientation", e => { if (dead || e.gamma == null || drag.on) return; aim.x = clamp(e.gamma / 90, -.26, .26); aim.y = clamp((e.beta - 45) / 110, -.22, .22); });
  document.addEventListener("visibilitychange", () => { prev = 0; if (!document.hidden && S && !dead && !raf) raf = requestAnimationFrame(frame); });
  if (!o.still) Promise.all([load(o.path + "wall-" + kind + ".webp"), load(o.path + "glow-" + kind + ".webp")]).then(p => { if (dead) return; S = scene(o.canvas, { day: p[0], glow: p[1] }, KINDS[kind].box, o.keep); if (!S) return; place(); raf = requestAnimationFrame(frame); }).catch(e => { S = null; console.warn("ruby: showing the still picture", e && e.message); });
  return { open, get scene() { return S; }, finish, size: place, whenReady };
}
root.Ruby = { start, scene, planes, KINDS, kindFor };
})(window);
