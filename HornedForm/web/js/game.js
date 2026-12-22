// Moves, timing, camera work and controls.
const G = { t: 0, slow: 1, stop: 0, busy: null, cine: true, evs: [], hits: 0, hitT: 0, started: false };
const at = (t, f) => G.evs.push({ t: G.t + t, f }); // run f after t seconds of game time
const during = (t0, t1, f) => at(t0, () => FX.add({ life: t1 - t0, tick: (t, dt) => f(t, dt, cl(t / (t1 - t0))) }));
const every = (t0, t1, dt, f) => { for (let t = t0, i = 0; t < t1; t += dt, i++) { const j = i; at(t, () => f(j)); } };

class Actor {
  constructor(o) { this.rig = new Rig(o); this.play('stand', 0); }
  play(n, fade = .08, sp = 1) { this.from = fade ? this.rig.pose : null; this.ft = 0; this.fade = fade; this.name = n; this.clip = CLIPS[n]; this.t = 0; this.sp = sp; }
  shift(z) { this.rig.pos.addScaledVector(this.rig.fwd, z); const p = this.rig.pose; p.r = [p.r[0], p.r[1], p.r[2] + z, 0]; } // move the root under a pose without a jump
  step(dt) { this.t += dt * this.sp; let q = this.clip.at(this.t); if (this.from) { this.ft += dt; const u = this.ft / this.fade; if (u < 1) q = blend(this.from, q, E.out2(u)); else this.from = null; } this.rig.pose = q; this.rig.apply(); }
}
const me = new Actor({ horns: true, blade: true }), foe = new Actor({ body: '#6a6872', limb: '#5d5b65', head: '#7d7b85', eye: [.02, .02, .025] }), HOME = V3(0, 0, -9);
me.play('idle', 0); me.rig.pos.set(0, 0, 0); foe.rig.pos.copy(HOME); foe.rig.yaw = Math.PI;
const aura = new Aura(me.rig), tipTrail = new Trail(.16, 22);

// ---------- camera
const C = { yaw: .5, pitch: .20, dist: 11.5, kick: V3(), tr: 0, fov: 52, shot: null, pos: V3(4, 5, 11), look: V3(0, 3, 0), back: 1 };
const shake = (k, dir) => { if (REDUCED) k *= .15; C.tr = Math.min(1.25, Math.max(C.tr, k)); if (dir) C.kick.addScaledVector(dir, k * .9); };
const punch = (rb, ca = 0, lines = 0) => { if (REDUCED) return; F.rb = Math.max(F.rb, rb); F.ca = Math.max(F.ca, ca); F.lines = Math.max(F.lines, lines); };
const hitstop = s => { G.stop = Math.max(G.stop, s); };
let inkQ = []; const inkFrames = a => { if (!REDUCED) inkQ = a.map(x => [...x]); }; // [[mode, seconds], ...] in real time
const centre = p => { const q = p.clone().project(cam); if (q.z < 1) FIN.uniforms.ctr.value.set(cl(q.x * .5 + .5, .1, .9), cl(q.y * .5 + .5, .1, .9)); };
// shots: [time, camera, look, fov, cut?] in the frame of an anchor
function shots(list, len, anchor, yaw) { const o = V3().copy(anchor), y = yaw; C.shot = { t: 0, len, k: list.map(([t, p, l, f, cut]) => ({ t, p: V3(...p).applyAxisAngle(UP, y).add(o), l: V3(...l).applyAxisAngle(UP, y).add(o), f, cut })) }; }
function camStep(dt, rdt) {
  const r = me.rig, s = C.shot; let P, L, f; const tall = cam.aspect < 1 ? 1 + (1 / cam.aspect - 1) * .52 : 1;
  { const mid = foe.rig.g.visible && !G.moving ? r.pos.clone().lerp(foe.rig.pos, .32) : r.pos.clone(); mid.y = 2.9; C.mid = C.mid ? C.mid.lerp(mid, 1 - Math.exp(-rdt * 7)) : mid; const d = C.dist * (cam.aspect < 1 ? 1.28 : 1); C.gp = V3(Math.sin(C.yaw) * Math.cos(C.pitch) * d, Math.sin(C.pitch) * d, Math.cos(C.yaw) * Math.cos(C.pitch) * d).add(C.mid); C.gp.y = Math.max(.5, C.gp.y); }
  if (s && G.cine) { s.t += dt; let i = 0; while (i < s.k.length - 1 && s.t >= s.k[i + 1].t) i++; const a = s.k[i], b = s.k[i + 1]; if (!b || b.cut) { P = a.p; L = a.l; f = a.f; } else { const u = E.io((s.t - a.t) / (b.t - a.t)); P = a.p.clone().lerp(b.p, u); L = a.l.clone().lerp(b.l, u); f = mix(a.f, b.f, u); } P = L.clone().add(P.clone().sub(L).multiplyScalar(tall)); P.y = Math.max(.35, P.y); if (s.t >= s.len) { C.shot = null; C.back = 0; } C.pos.copy(P); C.look.copy(L); C.fov = f; }
  else { if (s) { s.t += dt; if (s.t >= s.len) C.shot = null; } C.back = Math.min(1, C.back + rdt * 1.7); const k = C.back < 1 ? E.io(C.back) * .35 : 1; C.pos.lerp(C.gp, C.back < 1 ? k : 1 - Math.exp(-rdt * 14)); C.look.lerp(C.mid, C.back < 1 ? k : 1 - Math.exp(-rdt * 14)); C.fov += ((52 + 9 * (C.fk || 0)) - C.fov) * (1 - Math.exp(-rdt * 9)); }
  C.fk = (C.fk || 0) * Math.exp(-rdt * 7); C.tr *= Math.exp(-rdt * 4.6); C.kick.multiplyScalar(Math.exp(-rdt * 12)); const T = performance_(), n = (a, b) => Math.sin(T * a + b) * .6 + Math.sin(T * a * 1.73 + b * 2.1) * .4, q = C.tr * C.tr; cam.position.copy(C.pos).add(C.kick); cam.up.set(0, 1, 0); cam.lookAt(C.look); cam.translateX(n(61, 1) * q * .42); cam.translateY(n(53, 4) * q * .42); cam.rotateZ(n(47, 2) * q * .030); cam.rotateX(n(71, 3) * q * .012); cam.fov = C.fov; cam.updateProjectionMatrix(); cam.updateMatrixWorld();
}
let _rt = 0; const performance_ = () => _rt;

// ---------- HUD tags
const $ = id => document.getElementById(id), tag = $('tag'), ttl = $('title');
function hit(n = 1, big = 0) { G.hits += n; G.hitT = 1.7; tag.firstElementChild.textContent = G.hits; tag.lastElementChild.textContent = G.hits === 1 ? 'HIT' : 'HITS'; tag.className = 'hud on' + (big ? ' big' : ''); if (tag.animate) tag.animate([{ transform: `rotate(-6deg) scale(${big ? 1.9 : 1.45})` }, { transform: 'rotate(-6deg) scale(.94)', offset: .55 }, { transform: 'rotate(-6deg) scale(1)' }], { duration: big ? 340 : 200, easing: 'cubic-bezier(.2,.9,.3,1)' }); }
function title(s) { ttl.textContent = s; ttl.className = ''; void ttl.offsetWidth; ttl.className = 'on'; }

// ---------- shared beats
const face = () => { const d = foe.rig.pos.clone().sub(me.rig.pos); me.rig.yaw = Math.atan2(-d.x, -d.z); foe.rig.yaw = me.rig.yaw + Math.PI; };
const chest = r => r.at('torso', V3(0, .1, 0));
function hop(to, cb) { // quick step to a spot, leaving burned after-images
  const r = me.rig, a = r.pos.clone(), L = a.distanceTo(to); if (L < .6) return cb(); const T = L > 9 ? .2 : .15; me.play('dash', .04, .26 / (T + .06)); Snd.play('dash', .7); dust(r.pos, 6, 7, 1.2, { dir: to.clone().sub(a).normalize().negate(), k: 1.2 }); const back = to.clone().sub(a).dot(r.fwd) < 0; FX.add({ life: T, tick: t => { r.pos.copy(a).lerp(to, E.io(cl(t / T))); }, end: () => { r.pos.copy(to); cb(); } }); every(.02, T, .05, () => ghost(r, .17)); aura.boost = Math.max(aura.boost, .5);
}
function spot(dist) { const f = foe.rig.pos, d = me.rig.pos.clone().sub(f).setY(0); if (d.length() < .1) d.set(0, 0, 1); return f.clone().addScaledVector(d.normalize(), dist); }
function respawn(wait) { at(wait, () => { const r = foe.rig; FX.add({ life: .5, tick: t => { r.u.uDis.value = cl(t / .45) * 1.05; }, end: () => { r.show(false); r.pos.copy(HOME); r.yaw = Math.atan2(me.rig.pos.x - HOME.x, me.rig.pos.z - HOME.z) + Math.PI; if (r.pos.distanceTo(me.rig.pos) < 5) r.pos.addScaledVector(me.rig.fwd, 9); foe.play('stand', 0); at(.25, () => { r.show(true); r.yaw = Math.atan2(r.pos.x - me.rig.pos.x, r.pos.z - me.rig.pos.z); FX.add({ life: .5, tick: t => { r.u.uDis.value = 1.05 * (1 - cl(t / .5)); }, end: () => { r.u.uDis.value = 0; } }); }); } }); }); }
const white = (r, k = 1) => FX.add({ life: .1, tick: t => { r.u.uHit.value = k * (1 - cl(t / .1)); }, end: () => { r.u.uHit.value = 0; } });
const begin = (n, ab) => { G.busy = n; G.queue = 0; if (ab) document.body.classList.add('ab'); }, done = () => { G.busy = null; document.body.classList.remove('ab'); me.play('idle', .22); };
const reset = () => { U.uDark.value = 0; F.sat = 1; };
const darken = (a, b, t0, t1) => during(t0, t1, (t, dt, u) => { U.uDark.value = mix(a, b, u); });

// ================= combo
const STEP = [{ n: 'm1', next: .30, end: .46, sh: .5, s: 'swing1', w: 2.5 }, { n: 'm2', next: .30, end: .44, sh: .9, s: 'swing2', w: 2.7 }, { n: 'm3', next: .40, end: .54, sh: 1.2, s: 'swing3', w: 3.0 }, { n: 'm4', next: 9, end: 1.12, sh: 1.4, s: 'swing4', w: 3.6 }];
function combo() { if (G.busy === 'combo') { G.queue = 1; return; } if (G.busy) return; begin('combo'); face(); hop(spot(5.1), () => { face(); swing(0); }); }
function swing(i) {
  const S = STEP[i], c = CLIPS[S.n], r = me.rig, last = i === 3; G.queue = 0; me.play(S.n, i ? 0 : .05); aura.boost = Math.max(aura.boost, last ? .9 : .45); const id = G.sw = (G.sw || 0) + 1;
  at(c.from - .035, () => { Snd.play(S.s); const a = bladeArc(r, c), tilt = { R: a.R + .75, W: S.w, a0: a.a0, sw: a.sw, c: a.c, X: a.X, Y: a.Y }; slash({ ...tilt, sweep: c.to - c.from + .02, hold: .05, out: .26, cone: .10, fat: 1 }); slash({ ...tilt, R: a.R + 1.25, W: S.w * .42, a0: a.a0 - .10, sweep: c.to - c.from + .05, hold: .02, out: .20, heat: .9, cone: -.12, fat: .8 }); slash({ ...tilt, R: a.R - .55, W: S.w * .75, a0: a.a0 - .22, sweep: c.to - c.from + .06, hold: .07, out: .34, ink: 1, cone: .2, fat: .9 }); if (i === 2) slash({ ...tilt, R: a.R + .2, a0: a.a0 + Math.PI * .85, sweep: .14, hold: .04, out: .24, cone: .15 }); punch(.10, .25); });
  const ht = last ? .435 : mix(c.from, c.to, .55); at(ht, () => {
    const f = foe.rig, p = chest(f), v = r.dir([.9, -.9, .9, 0][i], [.35, .1, .15, -1][i], -.5); const reach = r.pos.distanceTo(f.pos) < 8.5; if (reach) { white(f); hit(1, last); Snd.play(last ? 'hit4' : 'hit' + (1 + i % 2), 1, rnd(.94, 1.06)); }
    if (!last) { if (reach) { foe.play(i === 1 ? 'hurtR' : 'hurtL', .02); f.pos.addScaledVector(r.fwd, .55); hitstop(.055 + .012 * i); flashAt(p, 3.1, .13); const side = r.dir([1, -1, 1][i], [.9, .18, .3][i], 0).multiplyScalar(8.5); Spr.emit({ k: 'cut', p, s: [.24, .10], axis: side, life: .2, hold: .25, bias: 1 }); slivers(p, 13, 26, { dir: v, k: 1.4 }); blast(p.clone().addScaledVector(v, .5), 1.7, .34, { f0: 5 }); shake(.42, v.clone().multiplyScalar(.35)); lightAt(1, p, 7); } punch(.16, .5); }
    else { const g = r.rel(0, 0, -5.4); if (reach) foe.play('launch', .02); if (reach) FX.add({ life: .62, tick: (t, dt) => { f.pos.addScaledVector(r.fwd, dt * 9 * (1 - t / .7)); } }); inkFrames([[1, .045], [2, .045]]); centre(g); hitstop(.11); shake(.95, V3(0, -.7, 0)); punch(.34, 1, .5); C.fk = 1;
      crack(g, 5.6, 5, { g: 1.25, cool: 2.4 }); groundRing(g, 9.5, .5, { w: .36 }); groundRing(g, 7, .6, { w: .3, ink: 1 }); shock(g.clone().setY(1.2), 5.4, .3, { w: .5 }); dust(g, 14, 15, 2.5, { life: 1.1, a: .7 }); Rocks.blast(g, 26, 14, .42, { R: 2 }); slivers(g.clone().setY(.6), 26, 32, { up: .8 }); flashAt(g.clone().setY(1), 6.2, .16); lightAt(0, g.clone().setY(2), 14); Snd.play('slam');
      for (let k = 0; k < 7; k++) { const z = 5.6 + k * 1.9; at(.03 + k * .022, () => { const q = r.rel(rnd(-.4, .4), 0, -z); blast(q.clone().setY(1.5 + .25 * k), 3.2 + .28 * k, .62, { f0: 4 }); if (k % 2) Rocks.blast(q, 4, 11, .32, { R: .6 }); lightAt(1, q.clone().setY(2), 9); }); } // the split runs on through the ground
      const nrm = r.dir(1, 0, 0); slash({ c: r.rel(0, .3, -6), X: r.dir(0, 1, 0), Y: r.fwd, R: 6.2, a0: -.15, sw: 1.7, W: 3.4, sweep: .06, hold: .06, out: .34, fly: r.fwd.multiplyScalar(17), cone: .05 }); if (reach) respawn(1.7); }
  });
  at(S.next, () => { if (G.sw === id && G.queue && !last) { face(); swing(i + 1); } }); at(S.end, () => { if (G.sw === id && G.busy === 'combo') { if (!last && G.queue) { face(); return swing(i + 1); } me.shift(S.sh); done(); } });
}

// ================= horn cannon
const HC = { orb: null, r: 0 };
function cannon() {
  if (G.busy) return; begin('beam', 1); face(); hop(spot(25), () => {
    face(); const r = me.rig, f = foe.rig; me.play('beam', .08); title('Horn Cannon'); aura.hold = 0; const fo = () => r.focus(), FW = r.fwd; let R0 = 0, on = 1;
    const tall = cam.aspect < 1, side = tall ? [[3.18, [9.5, 3.4, 6.5], [-2.2, 4.4, -16], 56, 1], [4.40, [8.2, 2.6, 5.0], [-2.0, 4.8, -16], 60]] : [[3.18, [24, 4.2, -26], [0, 4.4, -11], 50, 1], [4.40, [21, 3.0, -29], [0, 4.6, -12], 53]];
    shots([[0, [3.6, 1.1, -6.8], [0, 3.1, -.4], 46], [.5, [2.9, 1.5, -6.0], [0, 2.6, -.8], 44], [.56, [-6.6, 1.0, -8.6], [0, 3.2, -.6], 50, 1], [2.08, [-3.6, 1.5, -9.4], [0, 3.3, -.9], 38], [2.12, [9.6, 2.4, -3.4], [0, 2.9, -1.3], 38, 1], [2.40, [9.0, 2.4, -3.2], [0, 2.9, -1.4], 33], [2.43, [7.2, 5.6, 7.0], [-1.6, 3.2, -14], 54, 1], [2.62, [8.2, 6.2, 8.6], [-1.6, 3.2, -14], 68], [3.14, [8.6, 6.4, 9.2], [-1.6, 3.2, -14], 64], ...side, [4.46, [7.5, 3.4, 7.5], [0, 7.5, -25], 56, 1], [5.35, [7.0, 3.0, 6.8], [0, 6.0, -23], 50]], 5.55, r.pos, r.yaw);
    darken(0, .62, .1, .55); darken(.62, .86, 1.2, 2.1); during(0, 2.4, (t, dt, u) => { aura.hold = .15 + .75 * u; });
    // stance
    at(.47, () => { Snd.play('stomp'); shake(.5, V3(0, -.4, 0)); crack(r.pos, 4.6, 6.5, { g: 1.2, cool: 6 }); groundRing(r.pos, 6, .45); dust(r.pos, 11, 9, 1.7); Rocks.blast(r.pos, 12, 8, .26, { R: 1.4 }); Snd.play('charge'); });
    // gather: a black sun winds up between the horn tips
    at(.55, () => { const m = pSun.get(), sd = rnd(); FX.add({ life: 1.9, tick: t => { const p = fo(), T = t + .55, beat = Math.max(...[.98, 1.42, 1.80].map(b => T > b ? Math.exp(-(T - b) * 9) : 0)); R0 = T < 2.12 ? mix(.10, 1.62, E.io(cl((T - .55) / 1.5)) ** 1.15) * (1 + .20 * beat) : 1.95 * (1 - E.in3(cl((T - 2.12) / .22))) + .001; if (T > 2.12 && T < 2.17) R0 = mix(1.65, 2.1, (T - 2.12) / .05); place(m, p, R0, R0, 'cam'); setU(m, { sp: 1.6 + 2.2 * cl((T - .5) / 1.6), dir: 1, core: .40, o: 1, k: 1, sd }); lightAt(0, p, 3 + 7 * R0 / 2.4 + 6 * beat); }, end: () => { m.visible = false; } }); });
    every(.55, 2.0, .11, i => Strands.pull(fo, 5 + i / 3 | 0, 7.5, mix(.62, .40, i / 13), { spin: 1.9, y0: -.5, y1: .9, stag: .1, w: 1 + i * .05 }));
    every(.62, 2.05, .13, i => { const h = r.horn[i % 2]; Bolt.add(() => r.at('head', h), fo, { amp: .22 + .02 * i, w: .06 + .004 * i, life: .16, hot: i % 3 === 0 ? 1 : 0 }); });
    every(1.0, 2.1, .17, () => { const a = rnd(TAU), d = rnd(1.2, 2.6); Bolt.add(fo, () => fo().add(V3(Math.cos(a) * d, rnd(-1.5, 1.8), Math.sin(a) * d)), { amp: .4, w: .07, life: .14, hot: rnd() < .5 ? 1 : 0 }); });
    every(.7, 2.0, .07, () => { const a = rnd(TAU), d = rnd(1.8, 6); Rocks.emit({ p: V3(r.pos.x + Math.cos(a) * d, .05, r.pos.z + Math.sin(a) * d), v: V3(0, 2, 0), s: rnd(.10, .34), life: 2.2, lift: { until: rnd(.9, 1.5), v: rnd(1.8, 4), to: fo } }); });
    [.98, 1.42, 1.80].forEach((b, i) => at(b, () => { shock(fo(), 3.4 + i, .24, { w: .11 }); groundRing(r.pos, 6 + 2 * i, .4, { w: .25 }); shake(.28 + .12 * i); punch(.12 + .05 * i, .3, .10 * i); centre(fo()); dust(r.pos, 6, 7 + 2 * i, 1.4, { R: 1.5 }); }));
    // everything collapses into a point, one held breath
    at(2.12, () => { bend(fo(), 6, .3, -.8); Snd.play('hush'); }); during(2.12, 2.42, (t, dt, u) => { F.sat = mix(1, .35, u); U.uDark.value = mix(.86, 1, u); aura.hold = .9 * (1 - u); }); at(2.33, () => { const p = fo(); Spr.emit({ k: 'cut', p, s: [.05, .09], axis: V3(0, 0, 1).applyQuaternion(cam.quaternion).cross(UP).normalize().multiplyScalar(7), life: .10, hold: .8 }); flashAt(p, 1.3, .1); });
    // fire
    at(2.43, () => {
      F.sat = 1; aura.hold = 1; const o = fo(), tg = f.pos.clone().setY(2.7), D = tg.clone().sub(o).normalize(); D.y *= .55; D.normalize(); const B_ = Beam.u; Beam.on(true); Snd.play('fire'); inkFrames([[2, .05], [1, .055], [2, .035]]); centre(o); hitstop(.05); shake(1.15, FW.clone().multiplyScalar(-1.2)); punch(.6, 1.4, .8);
      crack(r.pos, 7.5, 6, { g: 1.25, cool: 3 }); groundRing(r.pos, 15, .55, { w: .3 }); groundRing(r.pos, 11, .7, { w: .4, ink: 1 }); dust(r.pos, 16, 20, 2.6, { dir: FW.clone().negate(), k: .7, life: 1.2, a: .6 }); Rocks.blast(r.pos, 24, 15, .36, { R: 2 }); shock(o.clone().addScaledVector(D, .6), 6.5, .32, { dir: D, w: .4 }); shock(o.clone().addScaledVector(D, 1.6), 4.4, .4, { dir: D, w: .5, ink: 1, move: 14 }); flashAt(o, 9, .14); darken(1, .78, 0, .3);
      const L = 150, T2 = .73, T3 = 1.98, tr = pTrench.get(); B_.L.value = L; const yaw = Math.atan2(-D.x, -D.z); let dead = 0, hitF = 0; const fl = f.pos.clone();
      own(0, tr, t => { const w = t < T2 ? 2.3 : mix(2.3, 6.2, E.out3(cl((t - T2) / .25))); const s = 3; tr.position.set(o.x + D.x * (s + L / 2), .05, o.z + D.z * (s + L / 2)); tr.rotation.set(0, yaw, 0); tr.scale.set(w, 1, L / 2); setU(tr, { hd: Math.min(t * 260, L), L, g: 1.25 * ss(5.6, 2.1, t), o: ss(7.2, 6, t) }); }, 7.2);
      FX.add({ life: T3 + .34, tick: (t, dt) => {
        const p = fo(); Beam.aim(p, D); const a = E.out3(cl(t / .10)), g = E.back(cl((t - T2) / .16)), cz = E.in3(cl((t - T3) / .20)); const rad = (mix(.2, 1.9, a) + 1.2 * Math.exp(-t * 16) + (t > T2 ? 2.2 * g : 0) + .10 * Math.sin(t * 41)) * (1 - .97 * cz); B_.rad.value = Math.max(rad, .03); B_.hd.value = 260 * t; B_.ph.value = ss(T2 - .01, T2 + .14, t) * 1.02; B_.fl.value = 1 + .8 * Math.exp(-Math.abs(t - T2) * 6); B_.er.value = E.in2(cl((t - T3 - .10) / .24)); lightAt(0, p.clone().addScaledVector(D, 3), 16 + 8 * g); lightAt(1, f.pos.clone().setY(3), t > .1 ? 13 : 0); U.uHeat.value = Math.max(U.uHeat.value, .08 + .14 * g); C.tr = Math.max(C.tr, REDUCED ? .1 : .34 + .20 * g * (1 - cz)); F.rb = Math.max(F.rb, REDUCED ? 0 : .06 + .05 * g);
        const sun = HC.sun || (HC.sun = pSun.get()); sun.visible = true; const sr = rad * 1.25 + 1.2; sun.renderOrder = 12; place(sun, p.clone().addScaledVector(D, .5), sr, sr, D); setU(sun, { sp: 5, dir: -1, core: .30, o: 1 - cz, k: 1, sd: .3 });
        if (!hitF && B_.hd.value > p.distanceTo(f.pos)) { hitF = 1; foe.play('brace', .03); white(f, 1); hit(1); blast(chest(f), 6, .6); Snd.play('hit4', .7); }
        if (hitF && !dead) { f.pos.copy(fl).addScaledVector(D.clone().setY(0), 2.6 * E.out2(cl((t - .1) / T2))); f.u.uHit.value = .25 + .25 * Math.sin(t * 60); if (rnd() < dt * 26) { const q = chest(f).add(V3(rnd(-1, 1), rnd(-1.6, 1.6), rnd(-1, 1))); blast(q, rnd(2, 3.6), .36, { f0: 6 }); slivers(q, 4, 30, { dir: D, k: -.3 }); } }
      }, end: () => { Beam.on(false); HC.sun.renderOrder = 20; HC.sun.visible = false; HC.sun = null; } });
      every(.12, T2, .11, () => shock(fo().addScaledVector(D, rnd(3, 8)), 4.2, .30, { dir: D, w: .25, move: 46 })); every(.16, T3, .12, () => { hit(1); });
      every(.05, T3, .045, i => { const z = 5 + (i * 7.3) % 46, s = i % 2 ? 1 : -1, w = i * .045 > T2 ? 5.6 : 2.4, q = r.rel(s * rnd(w * .8, w * 1.2), .1, -z); Rocks.emit({ p: q, v: r.dir(s * rnd(5, 12), rnd(8, 17), rnd(-10, 0)), s: rnd(.15, .5) }); if (i % 2) Spr.emit({ k: 'dust', p: q.clone().setY(1), v: r.dir(s * rnd(6, 11), rnd(1, 4), -6), d: 2.6, s: [1.5, rnd(3, 4.6)], r: rnd(6), w: rnd(-.4, .4), f: [6, 40], life: rnd(.8, 1.2), hold: .25, soft: 1, c: DUSTC, a: .5 }); else blast(q.clone().setY(.8), rnd(1.6, 2.6), .42, { f0: 6 }); });
      every(.1, T3, .09, i => { const z = rnd(2, 34), a = rnd(TAU), w = i * .09 > T2 ? 3.6 : 1.9, c = r.rel(0, 0, -z).setY(o.y), q = c.clone().add(r.dir(Math.cos(a) * w, Math.sin(a) * w, 0)), e = c.clone().add(r.dir(Math.cos(a + .8) * w * 2.2, Math.max(.1 - o.y, Math.sin(a + .8) * w * 2.2), -rnd(3, 8))); Bolt.add(q, e, { amp: .7, w: .12, life: .13, hot: i % 3 === 0 ? 1 : 0 }); });
      // second gear: the core turns black and the beam doubles
      at(T2, () => { Snd.play('invert'); inkFrames([[1, .05], [2, .05]]); centre(chest(f)); hitstop(.06); shake(1.2, FW.clone().multiplyScalar(-.6)); punch(.5, 1.6, .7); shock(fo().addScaledVector(D, 1), 11, .42, { dir: D, w: .42 }); shock(fo().addScaledVector(D, 2), 8, .55, { dir: D, w: .5, ink: 1, move: 30 }); groundRing(r.pos, 18, .6, { w: .26 }); dust(r.pos, 14, 24, 3, { dir: FW.clone().negate(), k: .5, a: .55 }); Rocks.blast(r.pos, 20, 18, .5, { R: 3 }); dead = 1; f.u.uHit.value = 0; ghost(f, .5, 1); f.show(false); blast(chest(f), 8, .6); });
      every(T2 + .08, T3, .10, () => shock(fo().addScaledVector(D, rnd(4, 12)), 7.4, .32, { dir: D, w: .2, move: 60 }));
      // it thins to a thread, then the far end goes up
      at(T3, () => { aura.hold = .3; Snd.play('cutoff'); }); darken(.78, .8, T3 - .1, T3 + .1);
      at(T3 + .16, () => { const e = fl.clone().addScaledVector(D.clone().setY(0).normalize(), 4); inkFrames([[2, .05], [1, .05]]); centre(e.clone().setY(3)); boom(e, 1); hit(8, 1); Snd.play('boom'); darken(.8, 0, .1, 1.3); });
    });
    // spent: smoke pours off the horns
    every(4.75, 5.7, .07, i => { const p = r.at('head', r.horn[i % 2]); Spr.emit({ k: 'dust', p, v: V3(rnd(-.4, .4), rnd(1.6, 3), rnd(-.4, .4)), d: .6, s: [.16, rnd(.7, 1.2)], r: rnd(6), w: rnd(-1, 1), f: [8, 44], life: rnd(.7, 1.1), hold: .2, c: [.34, .31, .33], a: .5 }); }); at(4.75, () => Snd.play('steam', .5));
    during(4.45, 5.4, (t, dt, u) => { aura.hold = .3 * (1 - u); }); at(6.25, () => { aura.hold = 0; reset(); done(); }); respawn(5.2);
  });
}
function boom(p, k = 1) { // the big one
  const h = p.clone().setY(1.5 * k); shake(1.25); hitstop(.09); punch(.55, 1.6, .5); bend(h.clone().setY(4), 22 * k, .7, .9); const d = dome.get(); own(0, d, t => { const u = cl(t / .8), s = 11.5 * k * E.out4(cl(t / .42)); d.position.copy(p).setY(-.2); d.scale.set(s, s * .92, s); setU(d, { k: E.in2(cl((t - .12) / .68)), sd: .3 }); }, .82); const c = pillar.get(); own(0, c, t => { const u = E.out3(cl(t / .28)); c.position.copy(p); c.scale.set(7.4 * k * (1 - .35 * cl(t / 1.0)), 34 * k * u, 7.4 * k * (1 - .35 * cl(t / 1.0))); setU(c, { k: E.in2(cl((t - .34) / .75)), sd: .7 }); }, 1.1);
  groundRing(p, 26 * k, .75, { w: .24 }); groundRing(p, 19 * k, .9, { w: .34, ink: 1 }); shock(h.clone().setY(4 * k), 17 * k, .42, { w: .26 }); flashAt(h, 15 * k, .18); scorch(p, 10 * k, 6.5, { cool: 3.2 }); crack(p, 13 * k, 7, { g: 1.2, cool: 3.6, open: .2 });
  for (let i = 0; i < 9; i++) { const a = i / 9 * TAU + rnd(.4), r = rnd(3, 7) * k; blast(V3(p.x + Math.cos(a) * r, rnd(1.6, 5) * k, p.z + Math.sin(a) * r), rnd(4.4, 7) * k, rnd(.7, 1.05), { wait: .03 + i * .022, v: V3(Math.cos(a) * 5, 4, Math.sin(a) * 5), hold: .45 }); } blast(h.clone().setY(5 * k), 10 * k, .95, { hold: .4 });
  dust(p, 18, 30 * k, 4.4 * k, { life: 1.7, a: .6, R: 4 }); Rocks.blast(p, 46, 25, .75 * k, { R: 4 }); slivers(h, 34, 52, { up: .5, s: 1.9, l: 1.4 }); lightAt(1, h.clone().setY(6), 30); U.uHeat.value = Math.max(U.uHeat.value, .45);
  every(.15, 1.0, .06, () => { const a = rnd(TAU), r = rnd(2, 9) * k; Spr.emit({ k: 'wisp', p: V3(p.x + Math.cos(a) * r, rnd(1, 3), p.z + Math.sin(a) * r), v: V3(0, rnd(4, 8), 0), d: .5, s: [2, rnd(4, 6) * k], h: 1.4, life: rnd(.8, 1.3), hold: .25, a: .85, soft: 1 }); for (let j = 0; j < 3; j++) Spr.emit({ k: 'ember', p: V3(p.x + rnd(-9, 9) * k, rnd(.5, 5), p.z + rnd(-9, 9) * k), v: V3(rnd(-2, 2), rnd(4, 11), rnd(-2, 2)), d: .6, s: [rnd(.08, .2), 0], h: 1.6, r: rnd(6), w: 3, life: rnd(.8, 1.6) }); });
}

// ================= rift reaper
const CUTS = [[.62, 'cutA', [1, .45, .2]], [.80, 'cutB', [-1, .30, .5]], [.95, 'cutC', [.25, 1, -.3]], [1.08, 'cutA', [-1, -.5, -.4]], [1.19, 'cutB', [1, .05, -.8]], [1.29, 'cutC', [-.6, 1, .5]], [1.37, 'cutA', [1, -.75, .3]], [1.44, 'cutB', [-.9, .8, -.2]]];
function reaper() {
  if (G.busy) return; begin('rift', 1); face(); hop(spot(12), () => {
    face(); const r = me.rig, f = foe.rig, yaw = r.yaw, FW = r.fwd, o0 = r.pos.clone(), fp = f.pos.clone(), mid = fp.clone().setY(3); me.play('coil', .06); title('Rift Reaper'); Snd.play('coil');
    const zf = fp.distanceTo(o0), end = fp.clone().addScaledVector(FW, 8.2);
    shots([[0, [-2.5, 1.0, -5.6], [.3, 2.2, 0], 48], [.50, [-2.0, .8, -4.7], [.3, 2.0, 0], 42], [.53, [9, 3.6, -zf + 7], [0, 3.0, -zf], 50, 1], [1.02, [12.5, 4.4, -zf - 1], [0, 3.0, -zf], 47], [1.05, [-7, 1.1, -zf + 8], [0, 3.2, -zf], 52, 1], [1.50, [-9, 1.4, -zf + 3], [0, 3.4, -zf], 56], [1.54, [6.6, 1.3, -zf - 17.6], [1.7, 3.2, -zf - 8.2], 40, 1], [2.52, [5.9, 1.4, -zf - 16.4], [1.5, 3.3, -zf - 8.2], 36], [2.56, [6.9, 1.4, -zf - 18.2], [1.7, 4.0, -zf - 8.2], 46], [3.55, [7.6, 1.5, -zf - 19.6], [1.8, 4.6, -zf - 8.2], 50]], 3.75, o0, yaw);
    darken(0, .72, .05, .5); during(0, .5, (t, dt, u) => { aura.hold = .8 * u; }); every(.1, .5, .07, () => Strands.pull(() => r.tip(.5), 4, 4, .3, { spin: 1.2, y0: -.1, y1: .7, stag: .05, w: .8 }));
    // gone
    at(.5, () => { ghost(r, .42, 1); Snd.play('vanish'); const p = chest(r); for (let i = 0; i < 6; i++) Spr.emit({ k: 'wisp', p: p.clone().add(V3(rnd(-1, 1), rnd(-1.6, 1.6), rnd(-1, 1))), v: FW.clone().multiplyScalar(rnd(2, 9)).add(V3(0, rnd(0, 2), 0)), d: 3, s: [1, 2.2], h: 1.1, r: rnd(-1, 1), life: rnd(.3, .5), hold: .15, a: .8 }); slivers(p, 14, 34, { dir: FW, k: 2.5 }); dust(o0, 9, 13, 1.7, { dir: FW.clone().negate(), k: .8 }); crack(o0, 3, 4, { g: 1.1, cool: 1.5 }); r.show(false); punch(.4, 1, .5); shake(.5); groundRing(o0, 6, .35); });
    at(.60, () => { foe.play('hang', .03); });
    // eight cuts, each faster than the last; every line stays hanging in the air
    const lines = []; CUTS.forEach(([t, pose, d], i) => at(t, () => {
      const v = V3(...d).normalize().applyAxisAngle(UP, yaw), L = 13 + i * .9, p = mid.clone().add(V3(rnd(-.35, .35), rnd(-.5, .5), rnd(-.35, .35))), e = p.clone().addScaledVector(v, 4.6); const n = Spr.emit({ k: 'cut', p, s: [.34, .10], es: E.expo, axis: v.clone().multiplyScalar(L), life: 5, hold: .999, sd: i * .13 }); lines.push([n, v, p]);
      r.show(true); r.pos.set(e.x, Math.max(0, e.y - 2.6), e.z); r.yaw = Math.atan2(-(fp.x - e.x), -(fp.z - e.z)) + Math.PI; me.play(pose, 0); me.step(0); ghost(r, .26, 1); at(.045, () => r.show(false));
      const X = v.clone(), Z = FW.clone().negate(), Y = Z.clone().cross(X).normalize(); slash({ c: p.clone().addScaledVector(Y, -2.6), X: X.clone().negate(), Y, R: 5.2, a0: .1, sw: 2.9, W: 2.3, sweep: .05, hold: .03, out: .20, ex: 1.25, ink: i % 3 === 2 ? 1 : 0 }); if (i % 3 !== 2) slash({ c: p.clone().addScaledVector(Y, -2.6), X: X.clone().negate(), Y, R: 4.5, a0: -.05, sw: 2.9, W: 1.9, sweep: .06, hold: .05, out: .26, ex: 1.25, ink: 1 }); flashAt(p, 3 + .25 * i, .1); slivers(p, 10, 34, { dir: v, k: 1.8 }); white(f, .30); hit(1); Snd.play('cut', .8, .9 + i * .055); shake(.34 + .05 * i, v.clone().multiplyScalar(.25)); punch(.12, .5); if (i % 2) hitstop(.022); f.pose.r[0] += v.x * .1; lightAt(1, p, 8); blast(p.clone().addScaledVector(v, 2.4), 1.7, .28, { f0: 6 });
    }));
    // stillness, blade turned home behind the target
    at(1.53, () => { r.pos.copy(end); r.yaw = yaw; r.show(true); me.play('sheath', 0); me.step(0); ghost(r, .3); dust(end, 10, 10, 1.6, { dir: FW, k: .9 }); Snd.play('slide', .8); shake(.3); }); during(1.53, 1.95, (t, dt, u) => { F.sat = mix(1, .30, u); U.uDark.value = mix(.72, .97, u); aura.hold = .8 * (1 - u); aura.want = mix(1, .25, u); });
    every(1.7, 2.5, .10, i => { const [n, v] = lines[i % lines.length]; Spr.emit({ k: 'ember', p: n.p.clone().addScaledVector(v, rnd(-5, 5)), v: V3(0, -rnd(.5, 1.5), 0), s: [.09, 0], life: .5 }); }); at(1.75, () => Snd.play('tension'));
    // click
    at(2.555, () => { Snd.play('snick'); flashAt(r.tip(.15), 1.5, .16); });
    at(2.60, () => {
      F.sat = 1; aura.want = 1; aura.hold = .9; Snd.play('rift'); inkFrames([[2, .06], [1, .06], [2, .04]]); centre(mid); hitstop(.07); shake(1.1); punch(.5, 1.6, .7); darken(.97, .55, 0, .25);
      lines.forEach(([n, v, p], i) => { n.t = 0; n.life = .34; n.hold = .15; n.s = [.55, .8]; for (let k = -2; k <= 2; k++) at(.01 * Math.abs(k) + i * .008, () => { const q = p.clone().addScaledVector(v, k * 2.3); slivers(q, 3, 26, { s: 1.2 }); if (k % 2 === 0) blast(q, rnd(2, 3.2), .4, { f0: 5 }); }); });
      const nr = FW.clone(), wd = r.dir(1, 0, 0); [[.62, .2, 0], [-.72, .6, .03]].forEach(([a, sd, w], i) => at(w, () => { const m = pTear.get(); own(0, m, t => { const op = t < .42 ? E.back(cl(t / .13)) * (1 + .06 * Math.sin(t * 50)) : 1 - E.in3(cl((t - .42) / .11)); m.position.copy(mid).setY(3.6).addScaledVector(nr, i * .05); m.quaternion.setFromUnitVectors(ZA, nr); m.quaternion.multiply(new THREE.Quaternion().setFromAxisAngle(ZA, a)); m.scale.set(10.5 * mix(.7, 1, E.out3(cl(t / .1))), 4.6, 1); m.updateMatrixWorld(); setU(m, { op, sd, er: E.in2(cl((t - .46) / .16)), k: 1 }); lightAt(0, mid, 15 * op + 3); }, .64); }));
      f.u.uHit.value = 0; FX.add({ life: .5, tick: t => { f.u.uDis.value = cl(t / .42) * 1.05; f.pos.y = .25 * t; }, end: () => { f.show(false); } }); const sk = () => mid.clone().setY(3.6); every(.04, .40, .05, () => Strands.pull(sk, 6, 9, .26, { spin: 1.4, y0: -.35, y1: .8, stag: .04, w: 1.5 })); for (let i = 0; i < 18; i++) { const a = rnd(TAU); Rocks.emit({ p: V3(fp.x + Math.cos(a) * rnd(2, 7), .1, fp.z + Math.sin(a) * rnd(2, 7)), v: V3(-Math.cos(a) * 7, rnd(4, 9), -Math.sin(a) * 7), s: rnd(.2, .5), life: 1.4, lift: { until: .45, v: 6, to: sk } }); } bend(sk(), 12, .5, -.6); hit(4, 1);
    });
    at(3.12, () => { boom(fp, .78); inkFrames([[1, .05]]); centre(mid); hit(8, 1); Snd.play('boom', .9, 1.12); darken(.55, 0, .1, .9); during(.2, 1, (t, dt, u) => { aura.hold = .9 * (1 - u); }); f.pos.y = 0; }); respawn(3.7); at(4.02, () => { aura.hold = 0; reset(); done(); });
  });
}

// ================= awakening
function awaken() {
  if (G.busy) return; if (aura.want) { aura.want = 0; Snd.play('down', .6); Snd.aura(0); return; } begin('awaken', 1); const r = me.rig, FW = r.fwd, c = () => r.at('torso', V3(0, .2, 0)); me.play('awaken', .12); title('Awakening'); if (G.cine) { foe.rig.g.visible = false; at(3.05, () => { foe.rig.g.visible = true; }); }
  shots([[0, [2.6, 1.3, -8.4], [0, 2.4, 0], 48], [1.3, [.8, 1.0, -6.8], [0, 2.1, 0], 40], [1.36, [0, 1.15, -10.5], [0, 3.7, 0], 50, 1], [2.6, [-1.0, 1.3, -11.6], [0, 3.7, 0], 52]], 2.95, r.pos, r.yaw); darken(0, .85, .1, 1.2); Snd.play('gather');
  every(.15, 1.15, .09, i => Strands.pull(c, 5 + i / 2 | 0, 8, .5, { spin: 2.2, stag: .08, y0: -.2, y1: 1, w: 1.2 })); every(.3, 1.2, .12, () => { const a = rnd(TAU), d = rnd(2.4, 5); Bolt.add(V3(r.pos.x + Math.cos(a) * d, .05, r.pos.z + Math.sin(a) * d), c, { amp: .5, w: .07, life: .15 }); }); every(.3, 1.2, .06, () => { const a = rnd(TAU), d = rnd(1.8, 6); Rocks.emit({ p: V3(r.pos.x + Math.cos(a) * d, .05, r.pos.z + Math.sin(a) * d), v: V3(0, 2, 0), s: rnd(.1, .3), life: 1.9, lift: { until: 1.1, v: rnd(1.5, 3.4), to: c } }); });
  at(1.05, () => crack(r.pos, 3.6, 6, { g: 1.2, cool: 5, open: .3 })); at(1.36, () => { aura.want = 1; aura.k = 1; aura.boost = 1.6; Snd.play('awaken'); Snd.aura(1); inkFrames([[1, .055], [2, .055]]); centre(c()); hitstop(.07); shake(1.1); punch(.55, 1.5, .7); const m = pSun.get(), p0 = r.pos.clone().addScaledVector(FW, -3.2).setY(4.3); own(0, m, t => { const s = 8.2 * (E.back(cl(t / .32)) * (1 - E.in3(cl((t - 1.5) / .32)))); place(m, p0, s, s, FW); setU(m, { sp: 1.5, dir: -1, core: .46, o: 1, k: 1, sd: .11 }); lightAt(0, p0, 9 * s / 8.2 + 4); }, 1.84);
    crack(r.pos, 7, 7, { g: 1.25, cool: 4 }); groundRing(r.pos, 17, .6, { w: .28 }); groundRing(r.pos, 12, .75, { w: .4, ink: 1 }); shock(c(), 9, .4, { w: .34 }); dust(r.pos, 16, 22, 2.4, { a: .42, R: 3.4 }); Rocks.blast(r.pos, 28, 16, .4, { R: 2 }); slivers(c(), 28, 40, { up: .4, s: 1.4 }); bend(c(), 12, .5, .8); darken(.85, .35, 0, .5); U.uHeat.value = .5; });
  every(1.45, 2.4, .10, i => { shake(.36); const a = rnd(TAU), d = rnd(1, 2.4); Spr.emit({ k: 'lick', p: V3(r.pos.x + Math.cos(a) * d, 1.2, r.pos.z + Math.sin(a) * d).addScaledVector(r.pos.clone().sub(cam.position).setY(0).normalize(), 1.6), v: V3(0, rnd(5, 9), 0), s: [1.1, 2.2], h: 1.7, life: .5, hold: .3, soft: .6 }); }); during(1.4, 2.6, (t, dt, u) => { aura.hold = 1 - u; }); darken(.35, 0, 2.3, 3.0); at(3.1, () => { aura.hold = 0; reset(); done(); });
}

// ---------- controls
const keys = {}, joy = { x: 0, y: 0 }; const act = { combo, beam: cannon, rift: reaper, aura: awaken };
const press = n => { if (!G.started) return start(); act[n](); };
addEventListener('keydown', e => { if (e.repeat || e.ctrlKey || e.metaKey) return; const k = e.key.toLowerCase(); keys[k] = 1; if (k === 'j' || k === ' ') { e.preventDefault(); if (document.activeElement && document.activeElement !== document.body) document.activeElement.blur(); press('combo'); } if (k === '1') press('beam'); if (k === '2') press('rift'); if (k === 'r') press('aura'); }); addEventListener('keyup', e => { keys[e.key.toLowerCase()] = 0; }); addEventListener('blur', () => { for (const k in keys) keys[k] = 0; });
document.querySelectorAll('[data-a]').forEach(b => { b.addEventListener('pointerdown', e => { e.preventDefault(); b.classList.add('dn'); press(b.dataset.a); }); for (const n of ['pointerup', 'pointerleave', 'pointercancel']) b.addEventListener(n, () => b.classList.remove('dn')); b.addEventListener('click', e => { if (e.detail === 0) press(b.dataset.a); }); });
{ let id = null, x0, y0; canvas.addEventListener('pointerdown', e => { if (!G.started) return start(); if (id !== null) return; id = e.pointerId; x0 = e.clientX; y0 = e.clientY; canvas.setPointerCapture(id); }); canvas.addEventListener('pointermove', e => { if (e.pointerId !== id) return; C.yaw -= (e.clientX - x0) * .0062; C.pitch = cl(C.pitch + (e.clientY - y0) * .0045, -.12, 1.2); x0 = e.clientX; y0 = e.clientY; }); const up = e => { if (e.pointerId === id) id = null; }; canvas.addEventListener('pointerup', up); canvas.addEventListener('pointercancel', up); canvas.addEventListener('wheel', e => { e.preventDefault(); C.dist = cl(C.dist * (1 + e.deltaY * .001), 5, 34); }, { passive: false }); }
{ const j = $('joy'), k = j.firstElementChild; let id = null; const mv = e => { const b = j.getBoundingClientRect(), x = (e.clientX - b.left) / b.width * 2 - 1, y = (e.clientY - b.top) / b.height * 2 - 1, l = Math.max(1, Math.hypot(x, y)); joy.x = x / l; joy.y = y / l; k.style.transform = `translate(${joy.x * 34}px,${joy.y * 34}px)`; }; j.addEventListener('pointerdown', e => { if (!G.started) return start(); id = e.pointerId; j.setPointerCapture(id); mv(e); }); j.addEventListener('pointermove', e => { if (e.pointerId === id) mv(e); }); const up = e => { if (e.pointerId === id) { id = null; joy.x = joy.y = 0; k.style.transform = ''; } }; j.addEventListener('pointerup', up); j.addEventListener('pointercancel', up); }
const tog = (id, f) => { const b = $(id); b.addEventListener('click', () => { const v = b.getAttribute('aria-pressed') !== 'true'; b.setAttribute('aria-pressed', v); f(v); }); };
tog('day', v => { G.day = v ? 1 : 0; }); tog('slow', v => { G.slow = v ? .25 : 1; Snd.rate(v ? .5 : 1); }); tog('cine', v => { G.cine = v; }); tog('snd', v => Snd.mute(!v));
function start() { if (G.started) return; G.started = true; document.body.classList.add('go'); Snd.init(); setTimeout(() => awaken(), 250); } $('start').addEventListener('click', start);

function moveStep(dt) { let x = joy.x + (keys.d || keys.arrowright ? 1 : 0) - (keys.a || keys.arrowleft ? 1 : 0), y = joy.y + (keys.s || keys.arrowdown ? 1 : 0) - (keys.w || keys.arrowup ? 1 : 0); const l = Math.hypot(x, y), r = me.rig; G.moving = l > .15 && !G.busy; if (G.busy) return; if (l > .15) { const run_ = l > .62 && !keys.shift, a = Math.atan2(x, y) + C.yaw, sp = run_ ? 20 : 7.5, want = a + Math.PI; let d = ((want - r.yaw + Math.PI) % TAU + TAU) % TAU - Math.PI; r.yaw += d * (1 - Math.exp(-dt * 12)); r.pos.addScaledVector(r.fwd, sp * dt); const L = r.pos.length(); if (L > 46) r.pos.multiplyScalar(46 / L); const n = run_ ? 'run' : 'walk'; if (me.name !== n) me.play(n, .12); if (run_ && aura.want) { aura.boost = Math.max(aura.boost, .22); G.st = (G.st || 0) - dt; if (G.st < 0) { G.st = .14; dust(r.pos, 2, 4, .8, { life: .5, a: .4 }); Spr.emit({ k: 'lick', p: r.rel(rnd(-.5, .5), .7, .6), s: [.7, 1.2], h: 1.2, life: .4, hold: .2, a: .86, soft: .3 }); } } } else if (me.name !== 'idle') me.play('idle', .16); }

// ---------- one tick of everything
function tick(rdt) {
  rdt = Math.min(rdt, .05); _rt += rdt; let dt = rdt * G.slow; if (G.stop > 0) { G.stop -= rdt * G.slow; dt *= .04; } if (inkQ.length) { F.ink = inkQ[0][0]; if ((inkQ[0][1] -= rdt * G.slow) <= 0) { inkQ.shift(); F.seed = rnd(); } } else F.ink = 0; U.uInk.value = F.ink; if (F.ink) F.lines = Math.max(F.lines, .9);
  G.t += dt; U.uT.value += dt; let due = G.evs.filter(e => e.t <= G.t).sort((a, b) => a.t - b.t); if (due.length) { G.evs = G.evs.filter(e => e.t > G.t); due.forEach(e => e.f()); }
  moveStep(dt); me.step(dt); foe.step(dt); FX.step(dt); camStep(dt, rdt); aura.step(dt); Spr.step(dt); Rocks.step(dt); Strands.step(dt); Bolt.step(dt); { const p = me.rig.tip(.94), v = G.lt ? p.distanceTo(G.lt) / Math.max(dt, 1e-3) : 0; G.lt = p; tipTrail.step(p, me.rig.g.visible && aura.k > .3 && v > 5 && v < 160 && dt > 0, .12); } Spr.flush(); stageStep(dt, me.rig.pos.clone().lerp(foe.rig.pos, .4));
  const k = Math.exp(-rdt * 7 * Math.max(G.slow, .4)); F.rb = F.rb < .012 ? 0 : F.rb * k; F.ca = F.ca < .02 ? 0 : F.ca * k; F.lines = F.lines < .03 ? 0 : F.lines * k; U.uHeat.value *= Math.exp(-dt * 2.2); U.uDay.value += ((G.day || 0) - U.uDay.value) * (1 - Math.exp(-rdt * 5)); if (F.lines && Math.floor(_rt * 14) !== G.ls) { G.ls = Math.floor(_rt * 14); F.seed = Math.random(); }
  if (G.hitT > 0 && (G.hitT -= dt) <= 0) { G.hits = 0; tag.className = 'hud'; }
}
addEventListener('resize', resize); resize(); face();
let last = 0, slowN = 0, fastN = 0, acc = []; const DBG = /[?#&]dbg/.test(location.href);
function loop(t) { requestAnimationFrame(loop); if (document.hidden) { last = t; return; } const d = (t - last) / 1000; last = t; if (d <= 0 || d > 1) return; tick(d); draw(); acc.push(d); if (acc.length >= 40) { const m = acc.sort((a, b) => a - b)[20]; acc = []; if (m > .0245 && quality > .6) { quality = Math.max(.6, quality * .84); resize(); } } }
if (!DBG) requestAnimationFrame(t => { last = t; loop(t); }); else window.D = { G, C, me, foe, aura, act, tick, draw, step(n, dt = 1 / 60) { for (let i = 0; i < n; i++) tick(dt); }, F, U, Spr, start };
