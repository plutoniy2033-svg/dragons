// Гранёный «бумажный» дракон: треугольники + трассировка лучей. node paper.js <ракурс> <out.png>
const fs = require('fs'), zlib = require('zlib'), WT = require('worker_threads');
const [view, out] = process.argv.slice(2), W = view==='wing'?1200:1400, H = view==='wing'?1000:800, AA = +process.env.AA || 2, TH = +process.env.TH || 2;
const D = Math.PI / 180, { sin, cos, abs, max, min, floor, hypot, PI } = Math;
const add = (a, b, k = 1) => [a[0] + b[0] * k, a[1] + b[1] * k, a[2] + b[2] * k], sub = (a, b) => add(a, b, -1), dot = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2];
const cross = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]], nrm = v => { const l = hypot(...v) || 1; return [v[0] / l, v[1] / l, v[2] / l]; }, mix = (a, b, k) => [0, 1, 2].map(i => a[i] + (b[i] - a[i]) * k);
const RX = a => p => [p[0], p[1] * cos(a * D) - p[2] * sin(a * D), p[1] * sin(a * D) + p[2] * cos(a * D)], RY = a => p => [p[0] * cos(a * D) + p[2] * sin(a * D), p[1], -p[0] * sin(a * D) + p[2] * cos(a * D)], RZ = a => p => [p[0] * cos(a * D) - p[1] * sin(a * D), p[0] * sin(a * D) + p[1] * cos(a * D), p[2]];
const hex = h => [1, 3, 5].map(i => parseInt(h.slice(i, i + 2), 16) / 255);
const hash = (a, b) => { let h = Math.imul(a, 374761393) ^ Math.imul(b, 668265263); h = Math.imul(h ^ (h >>> 13), 1274126177); return ((h ^ (h >>> 16)) >>> 0) / 4294967296; };
const soft = (x, y) => { const a = floor(x), b = floor(y), f = x - a, g = y - b, u = f * f * (3 - 2 * f), v = g * g * (3 - 2 * g); return (hash(a, b) * (1 - u) + hash(a + 1, b) * u) * (1 - v) + (hash(a, b + 1) * (1 - u) + hash(a + 1, b + 1) * u) * v; };
const ramp = (pal, t) => { t = max(0, min(.9999, t)) * (pal.length - 1); const i = floor(t); return mix(pal[i], pal[i + 1], t - i); };
// --- ракурсы
const V = { scale:{yaw:47,cam:[0,59,335],look:[-10,23,0],fov:.275,w1:12,ws:5,w2:-8}, amber:{yaw:15,cam:[0,86,158],look:[7,34.8,26],fov:.181}, nose:{yaw:-21,cam:[0,33,158],look:[-11,34.4,26],fov:.154}, ref:{yaw:15,cam:[0,86,158],look:[7,34.8,26],fov:.181}, wing:{yaw:-90,cam:[0,59,400],look:[32,56,0],fov:.186}, tail:{yaw:7,cam:[-58,159,-127],look:[-27,24,-103],fov:.39,w1:75,ws:5,w2:0}, stand: { yaw: 53, cam: [0, 58, 350], look: [-31, 24, 0], fov: .23, w1: -10, ws: 26, w2: -4, lean: 0 },
  tilt:{yaw:10,cam:[0,38,190],look:[5,35,20],fov:.162,w1:64,ws:8,w2:4},profile:{yaw:-36,cam:[0,49,190],look:[-15,35,20],fov:.155,w1:68,ws:8,w2:4},face: { yaw: 12, cam: [0, 46, 190], look: [6, 35.6, 20], fov: .15, w1: 74, ws: 8, w2: 4, lean: 32 },
  side: { yaw: -90, cam: [0, 53, 400], look: [36, 57, 0], fov: .269, w1: 80, ws: 6, w2: 3, lean: 10, wsz: .89, sun: [-.35, .6, .75] },
  back: { yaw: 138, cam: [0, 78, 270], look: [-12, 30, 0], fov: .31, w1: 62, ws: 20, w2: 0, lean: 25, sun: [-.3, .8, .7] },
  fly: { yaw: 42, y: 90, roll: 26, cam: [0, 120, 290], look: [-21, 112, 0], fov: .395, w1: 24, ws: 2, w2: -27, fly: 1, wsz: .9 } }[view];
// --- сетка
let part="body"; const T = [], root = p => { let [x,y,z]=p;if(part==="tail"){let k=max(0,min(1,(-z-18)/55));p=[x*(1-.42*k),y*(1-.14*k),z-14*k]} if(part==="body")p=[x,21+(y-21)*.89,z]; const a = RX(V.roll || 0)(RY(V.yaw)(p)); return [a[0], a[1] + (V.y || 0), a[2]]; };
const tri = (a, b, c, col, glow = 0, ra = a, rb = b, rc = c) => T.push({ p: [root(a), root(b), root(c)], r: [ra, rb, rc], col, glow });
const quad = (a, b, c, d, col, g) => { tri(a, b, c, col, g); tri(a, c, d, col, g); };
const PAL = ['#f6f3ff', '#e3e1f3', '#c7cee6', '#a9c3ea'].map(hex), WING = ['#f5effa', '#d3cde9', '#c9c2e6', '#b9bfe8', '#9cc2ee', '#a3c7e3', '#b5def9'].map(hex);
const fur = t => p => ramp(PAL, t + (soft(p[0] / 5 + p[2] / 7 + 40, p[1] / 5 + p[2] / 9 + 40) - .5) * .45);
const flat = c => () => c;
// оболочка вдоль ломаной: st = [центр, полуширина, полувысота, оттенок]
const SP = [[0, 1], [.58, .74], [1, .1], [.78, -.62], [.34, -1], [-.34, -1], [-.78, -.62], [-1, .1], [-.58, .74]], LG = [[0, 1], [.85, .5], [.9, -.45], [0, -1], [-.9, -.45], [-.85, .5]], SQ = [[.7, .7], [.7, -.7], [-.7, -.7], [-.7, .7]];
const frames = st => st.map((s, i) => { const a = st[max(0, i - 1)][0], b = st[min(st.length - 1, i + 1)][0], t = nrm(sub(b, a)), u = nrm(sub([1, 0, 0], [t[0] * t[0], t[0] * t[1], t[0] * t[2]])); return { t, u, v: cross(t, u) }; });
function loft(st, prof, map = p => p, colf) { const fr = frames(st), R = st.map(([c, w, h], i) => prof.map(([x, y]) => add(add(c, fr[i].u, x * w), fr[i].v, y * h))), n = prof.length;
  for (let i = 0; i + 1 < st.length; i++) for (let k = 0; k < n; k++) { const l = (k + 1) % n, a = R[i][k], b = R[i][l], c = R[i + 1][l], d = R[i + 1][k], f = colf || fur((st[i][3] + st[i + 1][3]) / 2), m = [map(a), map(b), map(c), map(d)];
    if ((i + k) % 2) { tri(m[0], m[1], m[2], f, 0, a, b, c); tri(m[0], m[2], m[3], f, 0, a, c, d); } else { tri(m[0], m[1], m[3], f, 0, a, b, d); tri(m[1], m[2], m[3], f, 0, b, c, d); } }
  for (const [i, c] of [[0, st[0][0]], [st.length - 1, st[st.length - 1][0]]]) for (let k = 0; k < n; k++) tri(map(c), map(R[i][k]), map(R[i][(k + 1) % n]), colf || fur(st[i][3]), 0, c, R[i][k], R[i][(k + 1) % n]); return fr; }
// ===== приземистый угловатый дракон =====
const F = V.fly, CH = [[.8, 1], [1, .72], [1, -.72], [.8, -1], [-.8, -1], [-1, -.72], [-1, .72], [-.8, 1]], id = p => p;
const px = (p, s = 1.5) => hash(floor(p[0] / s + .37) * 57 + floor(p[2] / s + .41) * 131, floor(p[1] / s + .33) * 17) - .5;
const skin = t => p => ramp(PAL, t + (soft(p[0] / 6 + p[2] / 8 + 40, p[1] / 6 + p[2] / 9 + 40) - .5) * .4 + px(p,1.15) * .33);
const dark = flat(hex('#34324a')), bar = (a, b, w0, h0, w1, h1, t = .15, m = id, c) => loft([[a, w0, h0, t], [b, w1, h1, t]], CH, m, c || skin(t));
// плоская толстая треугольная пластина: A, B основание, X вершина, d половина толщины
const plate = (A, B, X, d, c, m = id) => { const a = [A, B, X].map(p => add(p, d)), b = [A, B, X].map(p => sub(p, d)); tri(m(a[0]), m(a[1]), m(a[2]), c, 0, ...a); tri(m(b[0]), m(b[1]), m(b[2]), c, 0, ...b); for (let i = 0; i < 3; i++) { const j = (i + 1) % 3; quad(m(a[i]), m(a[j]), m(b[j]), m(b[i]), flat(hex('#c3c3e0'))); } };
const fin = (c, t, up, L, H) => { const u = nrm(cross(up, t)); plate(add(c, t, L * .5), add(c, t, -L * .5), add(add(c, up, H), t, -L * .42), u.map(x => x * .75), skin(.5)); };
// туловище
bar([0, 20.5, -21], [0, 21, -6], 7.4, 7.4, 8.3, 8.2); bar([0, 20.6, -7.5], [0, 21, 6], 7.6, 7.5, 7.8, 7.8, .2); bar([0, 21, 4.5], [0, 21.5, 17], 8.8, 8.8, 8.2, 8.4, .1);
// грудная пластина
{ const a = [[-6.6, 27, 17], [6.6, 27, 17], [7, 20, 17], [4.4, 11.8, 15.5], [-4.4, 11.8, 15.5], [-7, 20, 17]], b = [[-5, 26, 20], [5, 26, 20], [5.2, 20.2, 22.4], [3, 13.4, 18.6], [-3, 13.4, 18.6], [-5.2, 20.2, 22.4]]; for (let i = 0; i < 6; i++) { const j = (i + 1) % 6; quad(a[i], a[j], b[j], b[i], skin(.5)); } quad(b[0], b[1], b[2], b[5], skin(.28)); quad(b[5], b[2], b[3], b[4], skin(.38)); }
// шея короткая и толстая
const hc = F ? [0, 30.5, 29] : (view==='side'||view==='wing')?[0,24,32]:[0,33,27]; bar([0, 24, 11], add(hc, [0, -1.5, -5]), 7.2, 6.8, 6.4, 6, .12);
// хвост
part="tail";const TP = F ? [[0, 20.5, -18, 7, 6.8], [0, 20, -30, 6.3, 6], [-.6, 19.5, -42, 5.7, 5.4], [-1.8, 19.5, -54, 5.1, 4.8], [-3.6, 20.5, -65, 4.4, 4.2], [-6, 22.5, -75, 3.7, 3.5], [-8.4, 25.5, -84, 3, 2.8]] : [[0, 20, -18, 7, 6.8], [0, 16.5, -29, 6.3, 6], [-1.5, 12.5, -40, 5.7, 5.4], [-5, 9.6, -51, 5.1, 4.8], [-10.5, 9.8, -61.5, 4.4, 4.2], [-17, 13.5, -71, 3.7, 3.5], [-23.5, 20, -78.5, 3, 2.8]];
let tt, tu; for (let i = 0; i + 1 < TP.length; i++) { const a = TP[i], b = TP[i + 1], A = a.slice(0, 3), B = b.slice(0, 3), t = nrm(sub(B, A)); let up = nrm(sub([0, 1, 0], t.map(x => x * t[1]))); bar(add(A, t, -1.6), add(B, t, .4), a[3]*(.94-i*.074),a[4]*(.94-i*.074),b[3]*(.99-i*.078),b[4]*(.99-i*.078), .1 + .07 * i); fin(add(mix(A, B, .5), up, (a[4] + b[4]) / 2 - .4), t.map(x => -x), up, 7.4 - .6 * i, 1.9 - .18*i); tt = t; tu = up; }
// крупный гребень на спине и шее
for (const [y, z, L, H] of [[28.1, -15.5, 8, 7], [28.3, -6.5, 8.4, 7.6], [28.6, 2.5, 8.4, 7.8], [29.6, 11, 7.6, 7]]) fin([0, y, z], [0, 0, 1], [0, 1, 0], L, H*.23);
// веер хвоста: лопасть-«крылышко» с лучами и ступенчатым краем

part="fluke";
{
 const o=F?[-4.87,21.93,-98]:[-13.63,17.2,-92.5];
 const f=nrm(F?[-.16,.19,-1]:[-.43,.48,-1]),u=nrm(cross(f,[0,1,0])),v=cross(u,f);
 for(const q of [-1,1]){
 const P=(x,y,z)=>add(add(add(o,u,q*x),v,y+x*(F?.1:.34)+q*x*(F?.03:-.32)),f,z);
 const a=P(0,0,-1), b=P(0,0,9);
 let edge=[[0,0,9],[5,1,18],[9,1,29],[14,2,34],[18,3,31],[21,4,24],[22,4,17],[18,3,12],[11,1,7],[4,0,1]];
 for(let i=0;i<edge.length-1;i++){
 let A=edge[i],B=edge[i+1];
 for(let j=0;j<4;j++){
 const point=(k,r)=>{let [x,y,z]=mix(A,B,k/4);return P(x*r,(y+sin(k*PI/4))*r,(z-(k%2)*1.25)*r)};
 for(let h=0;h<5;h++)quad(point(j,h/5),point(j+1,h/5),point(j+1,(h+1)/5),point(j,(h+1)/5),p=>ramp(WING,.08+.18*h+px(p)*.18))
 }
 if(i%2===1)bar(a,P(...A),.75,.65,.29,.26,.65)
 }
 bar(a,b,1.65,1.55,.65,.65,.4);
 }}
part="tail";
for(let q of [-1,1]){
 const o=[q*5,22,-16], end=[[18,20,-28],[17,18,-33],[14,16,-38],[9,14,-41],[3,12,-43]].map(([x,y,z])=>[x*q,y,z]);
 for(let j=0;j<4;j++){tri(o,end[j],end[j+1],skin(.45+j*.09));bar(o,end[j],.56,.54,.25,.25,.72)}
}
part="head";{
const turn=view==='stand'?-50:view==='face'?-12:view==='tilt'?17:0;
const m=p=>add(RY(turn)(RZ(view==='tilt'?18:0)(RX(F?0:view==='tilt'?-4:(view==='face'||view==='stand'?13:7))(p))),hc);
const outline=[[-2.65,10],[0,10.22],[2.65,10],[9,5.3],[9,-4.8],[7,-7],[-7,-7],[-9,-4.8],[-9,5.3]];
function layer(y,t,Y,T,c){
 const at=(i,h,k)=>m([outline[i][0]*k,h,outline[i][1]*k]);
 for(let i=0;i<9;i++){let j=(i+1)%9;
 if(!(y===-3.78&&(i<=2||i===8)))quad(at(i,y,t),at(j,y,t),at(j,Y,T),at(i,Y,T),c);
 for(let [b,k] of [[y,t],[Y,T]])tri(at(i,b,k),at(j,b,k),m([0,b,0]),c)
 }}
layer(-5.8,.78,-3.78,1,skin(.22));
layer(-3.78,1,4.35,1,skin(.14));
layer(4.35,1,4.95,.96,skin(.06));
// Наклонная переносица
{
 const rows=[[4.35,10,2.65],[-1.35,12.25,1.94],[-3.78,11.93,1.8]];
 const p=(i,q)=>{let [y,z,w]=rows[i];return m([q*w,y,z])};
 const peak=m([0,4.35,10.22]), chin=m([0,-3.78,10.22]);
 const ridge=m([0,-1.35,12.58]);
 for(const q of [-1,1]){

 const near=m([q*2.88,-2.0577,10-.23*4.7/6.35]),far=m([q*8.66,-1.1907,10-6.01*4.7/6.35]),side=m([q*9,-3.78,5.3]);
 const upper=m([q*2.88,1.0545,10-.23*4.7/6.35]);
 const join=m([q*2.88,-1.43,11.31]),edge=m([q*2.88,-3.78,10.96]);
 quad(p(0,q),p(1,q),join,upper,skin(.29));
 tri(upper,join,near,skin(.31));
 tri(near,join,far,skin(.08));
 quad(p(1,q),p(2,q),edge,join,skin(.18));
 quad(join,edge,side,far,skin(.18));
 const jaw=m([q*2.65,-3.78,10]);
 tri(jaw,edge,side,skin(.32));
 quad(chin,p(2,q),edge,jaw,skin(.31));
 quad(peak,p(0,q),p(1,q),ridge,skin(.19));
 quad(ridge,p(1,q),p(2,q),m([0,-3.78,12.26]),skin(.33));
 tri(chin,p(2,q),m([0,-3.78,12.26]),skin(.48));
 }
}
for(let q of [-1,1]){

 const P=(x,y,d)=>m([q*x,y,10-(x-2.65)*4.7/6.35+d]);
 const lidPoint=(x,y,z)=>P(x,.78*y+.15*(x-5.77)-.15,z); const rect=(a,b,c,d,z)=>[lidPoint(a,b,z),lidPoint(c,b,z),lidPoint(c,d,z),lidPoint(a,d,z)];
 const bridge=(a,b,colors)=>{for(let k=0;k<4;k++){let l=(k+1)%4;quad(a[k],a[l],b[l],b[k],colors[k])}};
 let outer=[P(2.65,-3.78,0),P(9,-3.78,0),P(9,4.35,0),P(2.65,4.35,0)],rim=rect(2.88,-1.89,8.66,2.1,0),inner=rect(3.04,-1.64,8.41,1.98,-1.12);
 for(let k of [1,2])quad(outer[k],outer[k+1],rim[k+1],rim[k],skin(k===1?.18:.08));
 bridge(rim,inner,[skin(.03),skin(.52),skin(.78),skin(.3)]);
 quad(...inner,flat(hex('#a3a2b9')));
 const eye=(l,b,r,t,d,c)=>quad(...rect(l+(d>.03?.18:0),b,r+(d>.03?.18:0),t,-1.12+d),flat(hex(view==='amber'?({'#265581':'#853e24','#418cb2':'#aa5126','#72cce1':'#ce7941','#293051':'#572d28','#101427':'#290f10'}[c]||c):c)),1);
 eye(3.06,-1.62,8.4,1.96,.01,'#bfc1d1');
 eye(3.06,.88,8.4,1.96,.02,'#64617b');
 eye(3.35,-1.61,6.32,1.74,.04,'#265581');
 eye(3.35,-1.61,6.32,-.35,.055,'#418cb2');
 eye(3.35,-1.61,6.32,-1.19,.065,'#72cce1');
 eye(4.12,-1.61,5.06,1.74,.08,'#101427');
 eye(4.64,.12,5.25,1.19,.10,'#efffff');
 eye(3.35,1.13,6.32,1.91,.115,'#293051');

 const top=(x,z,h)=>m([q*x,4.96+h,z]);
 const lid=h=>[top(2.1,2.1,h),top(8.7,5.04,h),top(8.51,-4.43,h*.05),top(2.1,-4.9,h*.05)];
 quad(...lid(.38),skin(.08));
 bridge(lid(.38),lid(-.18),[skin(.65),skin(.28),skin(.22),skin(.25)]);
 const n=(x,y)=>m([q*x,y,12.61+(y+1.35)*.32/2.43-.173*x]);
 quad(n(.82,-2.36),n(1.69,-2.36),n(1.69,-1.86),n(.82,-1.86),flat(hex('#272339')));
 bar([q*5.25,3.35,-3],[q*6.7,9.85,-12],3.05,1.53,2.83,1.27,.17,m);

 // Each curved cheek fin starts beneath the cheek surface.
 const cheekFin = (sections, tint) => {
   const rings = sections.map(([x,y,z,width,height]) => [[q*x,y,z],width,height,tint]);

   const square = [[1,1],[1,-1],[-1,-1],[-1,1]];
   loft(rings, square, m, skin(tint));
 };
 cheekFin([
   [7.6, .83, 1.8, 1.28, 1.19],
   [8.52, .98, -.6, 1.19, 1.12],
   [9.44, 1.18, -2.95, 1.13, 1.08],
   [10.47, 1.47, -5.08, 1.08, 1.04],
   [11.58, 1.85, -7, 1.05, 1.03]
 ], .19);
 cheekFin([
   [7.65, -1.42, 1.6, 1.04, .94],
   [8.62, -1.52, -.35, .97, .9],
   [9.57, -1.52, -2.13, .92, .87],
   [10.56, -1.35, -3.82, .88, .85]
 ], .24);
}}
part="legs";
for (const q of [-1, 1]) { const m = p => [p[0] * q, p[1], p[2]], g = F ? 0 : q * 1.8, foot = (c, L, ty) => { const d = ty ? -1 : 1, a = add(c, [0, 0, -3.6 * d]), b = add(c, [0, ty ? -1.5 : -.3, L * d]); bar(a, b, 4, 2.1, 4.45, 1.75, .6, m); for (const x of [-3, 0, 3]) { const o = add(b, [x, 0, -.3 * d]), r = [[-1.3, -1.5, 0], [1.3, -1.5, 0], [1.1, 1, 0], [-1.1, 1, 0]].map(v => add(o, v)), e = [[-.6, -1.5, 3.1 * d], [.6, -1.5, 3.1 * d], [.5, -.6, 2.9 * d], [-.5, -.6, 2.9 * d]].map(v => add(o, v)); for (let i = 0; i < 4; i++) { const j = (i + 1) % 4; quad(m(r[i]), m(r[j]), m(e[j]), m(e[i]), dark); } quad(...e.map(m), dark); } };
  if (F) { bar([8, 21, 12], [10, 13, 6], 4.6, 5.8, 4.4, 4.9, .15, m); bar([10, 13.5, 8], [10, 10.5, -2], 4, 4, 3.9, 3.6, .3, m); foot([10, 9.4, -4], 5, 1); bar([7.6, 20, -12], [10, 13.5, -17], 5, 7.4, 4.8, 6, .15, m); bar([10, 13.5, -15], [10, 11.5, -27], 4.2, 4.2, 4, 3.8, .3, m); foot([10, 10.4, -29], 5, 1); }

  else {
    const limb=(a,b,w,h,u,v,c)=>{let t=nrm(sub(b,a));bar(add(a,t,-.85),add(b,t,.75),w,h,u,v,c,m)};
    let elbow=[9.4,11.8,6+g],wrist=[9.6,3,11+g];
    limb([7,22,12],elbow,4.2,5.1,3.55,3.7,.15);
    limb(elbow,wrist,3.65,3.8,3.9,3.6,.27);
    foot([9.6,2.1,12+g],5);
    let knee=[9,13,-9-g],heel=[9.7,8,-16-g],ankle=[9.7,3,-14-g];
    limb([6.7,22,-16],knee,5.1,6.6,4.3,4.7,.12);
    limb(knee,heel,4.1,4.2,3.3,3.3,.28);
    limb(heel,ankle,3.35,3.5,3.65,3.2,.25);
    foot([9.7,2.1,-13-g],5);
  }}

part="wing";
for(const q of [-1,1]){
 const folded=["face","tilt","profile","ref","nose","amber"].includes(view)||view==='stand'||(view==='side'||view==='wing')&&q===1;
 const P=([x,y,z])=>{
  if(folded)return [q*(6+.115*x+.19*z+y),27+3.4*sin(x*.062)-.116*x-.128*z+y,12-.73*x-.2*z];
  if((view==='side'||view==='wing'))return [q*(6+.14*x+y),26+x,12-z];
  const a=RZ(V.w1)([min(x,32),0,0]),b=RZ(V.w1+V.w2)([max(0,x-32),y,0]);
  return [q*(6+a[0]+b[0]),26+a[1]+b[1],12-z];
 };
 const shoulder=[0,0,0],el=[11,0,12],hub=[30,0,10],tip=[86,0,32];
 const edge=[tip,[71,0,41],[55,0,47],[41,0,48],[27,0,46],[13,0,40],[0,0,31]];
 const tint=([x,y,z])=>{
 let n=px([x,0,z],.83)*.063+.073*(soft(x/4,z/4)-.5);
 let t=min(1,max(0,(x-43)/22+n*2));
 let c=mix([.71,.69,.76],[.60,.74,.84],t);
 return c.map(v=>v+n+.105*(z/48)-.095*max(0,1-hypot(x-30,z-10)/26)+.08*max(0,(x-68)/18)+y*.024-(folded?.17:0))
 };
 function cloth(a,b,c){tri(P(a),P(b),P(c),tint,1,a,b,c)}
 function fan(o,a,b,sag){
  let last=a;
  for(let i=1;i<=16;i++){
   let t=i/16,e=mix(a,b,t);e[2]-=sag*sin(PI*t);
   if(i<16){e[2]=Math.round(e[2]*1.4)/1.4;e[0]=Math.round(e[0]*1.4)/1.4}
   cloth(o,last,e);last=e
  }
 }
 for(let i=0;i<6;i++)fan(hub,edge[i],edge[i+1],[2.65,.72,.55,.55,.7,1.8][i]);
 cloth(hub,el,edge[6]);cloth(el,shoulder,edge[6]);
 const joint=[72,0,23];cloth(hub,joint,tip);
 const rod=(a,b,h,k,c)=>{let A=P(a),B=P(b);bar(A,B,h,h,k,k,.12,id,c)};
 rod(shoulder,el,2.4,1.75,skin(.35));rod(el,hub,1.73,1.36,skin(.18));
 rod(hub,joint,1.3,.77,skin(.24));rod(joint,tip,.8,.14,skin(.26));
 for(let i=1;i<=5;i++)rod(hub,edge[i],.29,.17,flat(hex('#a2abc5')));
}

if(view==='scale'){
 part='figure';
 // 24 model units = one standing player, 1.8 blocks.
 const box=(x,y,z,w,h,d,color)=>{
 const corners=[];
 for(const a of [-1,1])for(const b of [0,1])for(const c of [-1,1])
 corners.push([43+x+a*w/2,y+b*h,34+z+c*d/2]);
 for(const face of [[0,1,3,2],[4,6,7,5],[0,4,5,1],[2,3,7,6],[1,5,7,3],[0,2,6,4]])
 quad(...face.map(i=>corners[i]),flat(hex(color)));
 };
 for(const side of [-1,1]){
 box(side*1.5,0,0,3,9,3,'#334968');
 box(side*4.5,9,0,3,9,3,'#c79c83');
 box(side*4.5,15,0,3.04,3,3.04,'#578f94');
 }
 box(0,9,0,6,9,3,'#578f94');
 box(0,18,0,6,6,6,'#d7ad91');
 box(0,22,0,6.04,2,6.04,'#684d41');
}
// --- ускоритель
const N = T.length, A = new Float64Array(N * 9), NN = new Float64Array(N * 3); T.forEach((t, i) => { const [a, b, c] = t.p, e = sub(b, a), f = sub(c, a); A.set([...a, ...e, ...f], i * 9); NN.set(nrm(cross(e, f)), i * 3); });
const nodes = [], cen = T.map(t => [0, 1, 2].map(k => (t.p[0][k] + t.p[1][k] + t.p[2][k]) / 3)), ord = [];
(function build(ids) { const lo = [1e9, 1e9, 1e9], hi = [-1e9, -1e9, -1e9]; for (const i of ids) for (const p of T[i].p) for (let k = 0; k < 3; k++) { lo[k] = min(lo[k], p[k] - 1e-4); hi[k] = max(hi[k], p[k] + 1e-4); } const me = nodes.length, n = { lo, hi, s: 0, n: 0, r: 0 }; nodes.push(n); if (ids.length <= 3) { n.s = ord.length; n.n = ids.length; ord.push(...ids); return me; } const ax = [0, 1, 2].sort((a, b) => hi[b] - lo[b] - hi[a] + lo[a])[0]; ids.sort((a, b) => cen[a][ax] - cen[b][ax]); const h = ids.length >> 1; build(ids.slice(0, h)); n.r = build(ids.slice(h)); return me; })(T.map((_, i) => i));
const BB = new Float64Array(nodes.length * 6), ND = new Int32Array(nodes.length * 3); nodes.forEach((n, i) => { BB.set([...n.lo, ...n.hi], i * 6); ND.set([n.s, n.n, n.r], i * 3); }); const stk = new Int32Array(64), res = { t: 0, i: 0, u: 0, v: 0 };
function hit(ox, oy, oz, dx, dy, dz, any) { const ix = 1 / (dx || 1e-12), iy = 1 / (dy || 1e-12), iz = 1 / (dz || 1e-12); let best = 1e9, bi = -1, sp = 0; stk[sp++] = 0;
  while (sp) { const n = stk[--sp], b = n * 6; let a = (BB[b] - ox) * ix, c = (BB[b + 3] - ox) * ix, t0 = a < c ? a : c, t1 = a < c ? c : a; a = (BB[b + 1] - oy) * iy; c = (BB[b + 4] - oy) * iy; if (a > c) { const s = a; a = c; c = s; } if (a > t0) t0 = a; if (c < t1) t1 = c; a = (BB[b + 2] - oz) * iz; c = (BB[b + 5] - oz) * iz; if (a > c) { const s = a; a = c; c = s; } if (a > t0) t0 = a; if (c < t1) t1 = c; if (t0 > t1 || t1 < 0 || t0 > best) continue;
    const k = ND[n * 3 + 1]; if (!k) { stk[sp++] = ND[n * 3 + 2]; stk[sp++] = n + 1; continue; }
    for (let j = 0; j < k; j++) { const i = ord[ND[n * 3] + j], o = i * 9, e1 = A[o + 3], e2 = A[o + 4], e3 = A[o + 5], f1 = A[o + 6], f2 = A[o + 7], f3 = A[o + 8], p1 = dy * f3 - dz * f2, p2 = dz * f1 - dx * f3, p3 = dx * f2 - dy * f1, de = e1 * p1 + e2 * p2 + e3 * p3; if (de > -1e-10 && de < 1e-10) continue; const s = 1 / de, x = ox - A[o], y = oy - A[o + 1], z = oz - A[o + 2], u = (x * p1 + y * p2 + z * p3) * s; if (u < 0 || u > 1) continue; const q1 = y * e3 - z * e2, q2 = z * e1 - x * e3, q3 = x * e2 - y * e1, v = (dx * q1 + dy * q2 + dz * q3) * s; if (v < 0 || u + v > 1) continue; const t = (f1 * q1 + f2 * q2 + f3 * q3) * s; if (t < 1e-3 || t >= best) continue; if (any) return true; best = t; bi = i; res.u = u; res.v = v; } }
  res.t = best; res.i = bi; return bi >= 0; }
// --- картинка: нейтральная студия вместо травы
const cam = V.cam, fw = nrm(sub(V.look, cam)), rt = nrm(cross(fw, [0, 1, 0])), up = cross(rt, fw), sun = nrm(V.sun || [-.5, .85, .6]);
function shade(d) { const h = hit(...cam, ...d, false), tg = d[1] < 0 ? -cam[1] / d[1] : 1e9; if (h && res.t < tg) { const { t, i, u, v } = res, T1 = T[i], r = [0, 1, 2].map(k => T1.r[0][k] * (1 - u - v) + T1.r[1][k] * u + T1.r[2][k] * v), c = T1.col(r); if (T1.glow) return c; let n = [NN[i * 3], NN[i * 3 + 1], NN[i * 3 + 2]]; if (dot(n, d) > 0) n = n.map(x => -x); const p = [0, 1, 2].map(k => cam[k] + d[k] * t + n[k] * .03); let l = max(0, dot(n, sun)); if (l && hit(...p, ...sun, true)) l = 0; const a = .54 + .1 * n[1] + .07 * n[2] + .36 * l; return [c[0] * a, c[1] * a * 1.0, c[2] * (a + .035)]; }
  if(view==="stand"||(view==="side"||view==="wing"))return [.018,.022,.042]; const far = [.30, .335, .45], k = d[1] < 0 ? min(1, tg / 900) : 1; if (d[1] >= 0) return mix(far, [.14, .16, .25], min(1, d[1] * 1.8)); let g = mix([.40, .435, .55], far, k); if (tg < 900 && hit(cam[0] + d[0] * tg, .01, cam[2] + d[2] * tg, ...sun, true)) g = mix(g.map(x => x * .62), g, k); return g; }
const raw = Buffer.alloc((W * 3 + 1) * H), R = W * 3 + 1;
if (!WT.isMainThread) { for (let y = WT.workerData; y < H; y += TH) for (let x = 0; x < W; x++) { let a = 0, b = 0, c = 0; for (let j = 0; j < AA * AA; j++) { const u = ((x + (j % AA + .5) / AA) / W * 2 - 1) * V.fov, v = (1 - (y + (floor(j / AA) + .5) / AA) / H * 2) * V.fov * H / W, s = shade(nrm([0, 1, 2].map(i => fw[i] + rt[i] * u + up[i] * v))); a += min(1, s[0]); b += min(1, s[1]); c += min(1, s[2]); } const o = y * R + 1 + x * 3, k = 255 / (AA * AA); raw[o] = a * k; raw[o + 1] = b * k; raw[o + 2] = c * k; } WT.parentPort.postMessage(raw); }
else { let left = TH; for (let i = 0; i < TH; i++) new WT.Worker(__filename, { workerData: i, argv: process.argv.slice(2) }).on('message', b => { b = Buffer.from(b); for (let y = i; y < H; y += TH) b.copy(raw, y * R, y * R, y * R + R); if (--left) return;
  const tb = [...Array(256)].map((_, n) => { for (let k = 0; k < 8; k++) n = n & 1 ? 0xedb88320 ^ (n >>> 1) : n >>> 1; return n >>> 0; }), crc = b => { let c = ~0; for (const v of b) c = tb[(c ^ v) & 255] ^ (c >>> 8); return ~c >>> 0; }, ch = (t, d) => { const b = Buffer.concat([Buffer.from(t), d]), l = Buffer.alloc(4), e = Buffer.alloc(4); l.writeUInt32BE(d.length); e.writeUInt32BE(crc(b)); return Buffer.concat([l, b, e]); }, ih = Buffer.alloc(13); ih.writeUInt32BE(W); ih.writeUInt32BE(H, 4); ih[8] = 8; ih[9] = 2;
  fs.writeFileSync(out, Buffer.concat([Buffer.from([137, 80, 78, 71, 13, 10, 26, 10]), ch('IHDR', ih), ch('IDAT', zlib.deflateSync(raw)), ch('IEND', Buffer.alloc(0))])); console.log(out, 'граней:', N); }); }










