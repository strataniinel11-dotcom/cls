// Turns the effect list of the web preview into data for Roblox: the same frames, places, counts, speeds and sizes.   node rbx_data.mjs  ->  ../roblox/src/Timeline.luau
import { createRequire } from 'module'; import fs from 'fs'; import path from 'path'; import { pathToFileURL } from 'url'; const D = path.resolve(import.meta.dirname, '..') + '/', src = fs.readFileSync(D + 'preview/fx.js', 'utf8').split('\n');
const THREE = await import(pathToFileURL(D + '.work/web/package/build/three.module.js')), MO = JSON.parse(fs.readFileSync(D + 'preview/motion.json'));
const L = t => { const i = src.findIndex(l => l.startsWith(t)); if (i < 0) throw t; return i; }, one = t => src[L(t)];
const T0 = (c, n, f) => { const k = MO.clips[c], i = Math.max(0, Math.min(k.n - 1, f)), a = Math.floor(i), b = Math.min(k.n - 1, a + 1), u = i - a, t = k.tips[n], tr = k.trav ? k.trav[a] + (k.trav[b] - k.trav[a]) * u : 0; return new THREE.Vector3(...[0, 1, 2].map(q => t[a * 3 + q] + (t[b * 3 + q] - t[a * 3 + q]) * u)).add(new THREE.Vector3(0, 0, tr)); };
// the event calls of the preview, run with writers instead of particle systems
const from = L('  // walk and run'), to = src.findIndex((l, i) => i > from && l.startsWith('  const M4 ')), calls = src.slice(from, to).join('\n');
const E = {}, N = x => Math.round(x * 100) / 100;
const head = ['const V = ', 'const rnd', 'const DUST'].map(one).join('\n'), at = [one('  const beamAt'), one('  const jit'), one('  const step'), 'const P0=(st,t,f)=>typeof t==="string"?tips(st,t,f):typeof t==="function"?t():t.clone();'].join('\n');
const code = `${head}
const CN=new Map([[RED,'R'],[PALE,'P'],[ASH,'A'],[CORE,'C'],[BONE,'B'],[ROCK,'K']]), put=(st,f,k,o)=>{for(const q in o)if(o[q]===undefined)delete o[q];(E[st]??=[]).push({f,k,...o});}, w=v=>v?[v.x,v.y,v.z]:undefined, col=c=>!c?undefined:CN.get(c)??(c[0]<.2?'D':c[0]>c[2]*3?'R':'A');
${at}
const dust=(st,f,t,n,R,sp,s,o={})=>put(st,f,'dust',{p:w(P0(st,t,f).setY(0)),n,R,v:sp,s,l:o.life??62,a:o.a??.62,up:o.up??.1,d:w(o.dir)});
const rocks=(st,f,t,n,sp,s,o={})=>put(st,f,'rocks',{p:w(P0(st,t,f)),n,R:o.R??1,v:sp,s,l:o.life??74,up:o.up??1,air:o.air,flat:o.flat,c:col(o.c),g:o.g,d:w(o.dir)});
const sparks=(st,f,t,n,sp,o={})=>put(st,f,'sparks',{p:w(P0(st,t,f)),n,v:sp,l:o.life??22,w:o.w??.055,c:col(o.c)??'P',g:o.g??34,up:o.up??.25,d:w(o.dir)});
const flash=(st,f,t,s,c,o={})=>o.lit&&put(st,f,'light',{p:w(P0(st,t,f)),b:o.lit,l:o.life??8});
const inkb=(st,f,t,s,c,o={})=>put(st,f,'ink',{p:w(P0(st,t,f)),s,l:o.life??9,c:col(c)});
const black=(st,f,at,n,s,o={})=>{const q=[...Array(n)].map((_,i)=>at(i));for(const p of q)put(st,f,'smoke',{p:w(p),n:1,s,l:o.life??80,up:o.up??2.2,a:o.a??.85,d:w(o.dir)});};
const slabs=(st,f,x,z,R,n,h,o={})=>put(st,f,'slabs',{p:[x,0,z],n,R,h,w:o.w??1,l:o.life??86,w8:o.d});
// loose particles: their middle, spread, mean speed and spread of speed
const add=(st,f,n,life,kind,at)=>{const q=[...Array(n)].map((_,i)=>at(i));if(kind==='suck')return;if(kind==='ink')return q.forEach(o=>put(st,f,'ink',{p:w(o.p),s:o.s,l:life,c:col(o.c)}));if(kind==='mist')return;
 const m=k=>q.reduce((a,o)=>a.add(o[k]),V(0,0,0)).divideScalar(n),sd=(k,c)=>q.reduce((a,o)=>a.max(V(Math.abs(o[k].x-c.x),Math.abs(o[k].y-c.y),Math.abs(o[k].z-c.z))),V(0,0,0)),p=m('p'),v=m('v'),e=q.map(o=>o.v.length());
 if(kind==='chip')return put(st,f,'bits',{l:life,g:q[0].g,flat:q[0].flat,c:col(q[0].c),q:q.map(o=>[...o.p.toArray(),...o.v.toArray(),o.s])});
 if(kind==='puff')return put(st,f,'plume',{p:w(p),b:w(sd('p',p)),n,s:q.reduce((a,o)=>a+o.s,0)/n,l:life,a:q[0].a,v:[Math.min(...e),Math.max(...e)]});
 const dir=v.clone().normalize(),spread=Math.max(...q.map(o=>Math.acos(Math.min(1,o.v.clone().normalize().dot(dir)))))*57.3;
 put(st,f,'streaks',{p:w(p),b:w(sd('p',p)),n,l:life,w:q.reduce((a,o)=>a+o.w,0)/n,c:col(q[0].c)??'P',g:q[0].g,d:w(dir),sp:Math.min(180,spread),v:[Math.min(...e),Math.max(...e)],L:q[0].L,k0:q[0].k??0});};
${calls}
return {beamAt,orbAt};`;
const { beamAt, orbAt } = new Function('THREE', 'E', 'tips', code.replaceAll('new THREE', 'new THREE'))(THREE, E, T0);
// one curve per claw: the head runs along it, the tail follows
const sp = (c, n, f) => { const i = Math.floor(f), u = f - i, P = k => T0(c, n, i + k), a = P(-1), b = P(0), d = P(1), e = P(2), q = new THREE.Vector3(); for (const k of 'xyz') q[k] = .5 * (2 * b[k] + (d[k] - a[k]) * u + (2 * a[k] - 5 * b[k] + 4 * d[k] - e[k]) * u * u + (3 * b[k] - a[k] - 3 * d[k] + e[k]) * u ** 3); return q; };
const claw = (c, n, f) => { const s = n[0], h = sp(c, s === 'l' ? 'lh' : 'rh', f), p = sp(c, n, f), m = sp(c, s + '1', f).add(sp(c, s + '2', f)).multiplyScalar(.5); return p.clone().addScaledVector(p.clone().sub(m), 1.05).addScaledVector(m.clone().sub(h), .22); };
let worst = 0; const bz = (c, t) => [0, 1, 2].map(k => (1 - t) ** 3 * c[k] + 3 * t * (1 - t) ** 2 * c[3 + k] + 3 * t * t * (1 - t) * c[6 + k] + t ** 3 * c[9 + k]), dist = (p, q) => Math.hypot(p.x - q[0], p.y - q[1], p.z - q[2]);
const fit = P => { const M = P.length - 1, d = [0]; for (let i = 1; i <= M; i++) d.push(d[i - 1] + P[i].distanceTo(P[i - 1])); let T = d.map(x => x / d[M]), C;
  for (let n = 0; n < 60; n++) { let A = [0, 0, 0], X = [[0, 0, 0], [0, 0, 0]]; P.forEach((p, i) => { const t = T[i], b = 3 * t * (1 - t) ** 2, c = 3 * t * t * (1 - t), r = p.clone().addScaledVector(P[0], -((1 - t) ** 3)).addScaledVector(P[M], -(t ** 3)).toArray(); A[0] += b * b; A[1] += b * c; A[2] += c * c; r.forEach((x, k) => { X[0][k] += b * x; X[1][k] += c * x; }); }); const D = A[0] * A[2] - A[1] ** 2; C = [...P[0].toArray(), ...X[0].map((x, k) => (x * A[2] - X[1][k] * A[1]) / D), ...X[1].map((x, k) => (x * A[0] - X[0][k] * A[1]) / D), ...P[M].toArray()]; T = P.map((p, i) => { if (!i || i === M) return i / M; let b = T[i], e = 1e9; for (let t = Math.max(.001, T[i] - .06); t < Math.min(.999, T[i] + .06); t += .004) { const q = dist(p, bz(C, t)); if (q < e) { e = q; b = t; } } return b; }); }
  worst = Math.max(worst, ...P.map((p, i) => dist(p, bz(C, T[i])))); return { b: C.map(N), t: [0, .25, .5, .75, 1].map(u => N(T[Math.round(u * M)])) }; };
const claws = [['swipe', 'r', 24.5, 33, 12, .95, 'P'], ['swipe', 'l', 47.5, 56, 12, .95, 'P'], ['swipe', 'l', 77.5, 86, 13, 1.1, 'P'], ['swipe', 'r', 77.5, 86, 13, 1.1, 'P'], ['grab', 'r', 28.5, 34, 8, .7, 'A'], ['grab', 'r', 100, 109, 10, .8, 'A'], ['charge', 'r', 25, 35, 10, .5, 'A']];
for (const [c, h, a, b, hold, w, col] of claws) for (let i = 0; i < 4; i++) { const P = [...Array(41)].map((_, k) => claw(c, h + i, a + (b - a) * k / 40)); P.forEach(p => p.y = Math.max(p.y, .15)); (E[c] ??= []).push({ f: a, k: 'claw', to: b, hold, w: N(w * [.85, 1.1, 1, .7][i]), c: col, ...fit(P) }); }
// marks on the ground, rings, warnings
const grabList = (name) => { const l = one('  const ' + name + ' = '), s = l.indexOf('[', l.indexOf(name)), t = l.slice(s); let d = 0, i = 0; for (; i < t.length; i++) { if (t[i] === '[') d++; if (t[i] === ']' && !--d) break; } return new Function('RED', 'PALE', 'ASH', 'return ' + t.slice(0, i + 1))('R', 'P', 'A'); };
for (const c of grabList('CR')) (E[c.st] ??= []).push({ f: c.f, k: 'crack', p: [c.x, 0, c.z], R: c.R, r: N(c.r * 2.4) });
for (const [st, f, x, z, R, l, c] of grabList('SW')) E[st].push({ f, k: 'ring', p: [x, 0, z], R, l, c });
{ const l = one('  const WG'), s = l.slice(l.indexOf('WN = ') + 5, l.indexOf('].map(') + 1); for (const w of new Function('return ' + s)()) E[w.st].push({ f: w.a, k: 'warn', to: w.b, kind: ['box', 'half', 'circle'][w.k], p: [w.x, 0, w.z], s: w.s }); }
for (const [st, v] of Object.entries(MO.ev)) for (const [f, a, l] of v.shake) E[st].push({ f, k: 'shake', a, l });
for (const [c, o] of [['roar', 0], ['entrance', 146]]) for (let q = 41; q < 89; q += 12) { const f = q + o, m = T0(c, 'mouth', f), d = T0(c, 'aim', f).sub(m).normalize(); E[c].push({ f, k: 'air', p: m.toArray(), d: d.toArray(), R: 8.5, l: 24, go: 16 }); }
{ const a = orbAt(84, 1.6), d = beamAt(86).sub(a).normalize(); E.cero.push({ f: 84, k: 'air', p: a.toArray(), d: d.toArray(), R: 10.5, l: 22, go: 9, c: 'R' }); }
E.entrance.push({ f: 3, k: 'rift' }); E.cero.push({ f: 26, k: 'cero' }); E.death.push({ f: 0, k: 'death' });
// eruptions behind the beam are light and ink already; the walls of the beam box come from the build sheet
const orb = []; for (let f = 34; f <= 134; f += 2) orb.push(...orbAt(f, 0).toArray().map(N), ...T0('cero', 'aim', f).sub(T0('cero', 'mouth', f)).normalize().toArray().map(N));
const lua = v => typeof v === 'number' ? String(N(v)) : typeof v === 'string' ? `"${v}"` : typeof v === 'boolean' ? String(v) : Array.isArray(v) ? '{' + v.map(lua).join(',') + '}' : '{' + Object.entries(v).map(([k, x]) => k + '=' + lua(x)).join(',') + '}';
const NM = { entrance: 'Entrance', idle: 'Idle', walk: 'Walk', run: 'Run', swipe: 'ClawSwipes', smash: 'GroundSmash', leap: 'LeapSlam', charge: 'Charge', grab: 'Grab', cero: 'Cero', roar: 'Roar', death: 'Death' };
let out = '--!strict\n-- Every effect of every move. Made by build/rbx_data.mjs from the web preview, so the times match the animation files.\n-- f = frame (60 a second), k = kind, p = place in studs from the spot where the move starts (x to its left, y up, z ahead).\nlocal T: any = {}\nT.Length = {' + Object.entries(NM).map(([k, n]) => `${n}=${MO.clips[k].n - (MO.clips[k].loop ? 0 : 1)}`).join(', ') + '}\nT.Loop = {Idle=true, Walk=true, Run=true}\n-- how far the boss should have moved ahead, every 2 frames\nT.Travel = {' + ['leap', 'charge'].map(k => `${NM[k]}=${lua(MO.clips[k].trav.filter((_, i) => i % 2 === 0))}`).join(', ') + '}\n-- the ball in front of the mouth, every 2 frames from 34: place and direction\nT.Orb = ' + lua(orb) + '\nT.Events = {}\n';
for (const [k, n] of Object.entries(NM)) { const e = (E[k] ?? []).sort((a, b) => a.f - b.f); out += `T.Events.${n} = {\n${e.map(x => '\t' + lua(x) + ',').join('\n')}\n}\n`; }
fs.mkdirSync(D + 'roblox/src', { recursive: true }); fs.writeFileSync(D + 'roblox/src/Timeline.luau', out + 'return T\n'); const cnt = {}; for (const e of Object.values(E).flat()) cnt[e.k] = (cnt[e.k] || 0) + 1; console.log(out.length, 'bytes', cnt, 'claw curve off by at most', worst.toFixed(2), 'studs');
