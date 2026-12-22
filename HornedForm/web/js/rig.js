// Plain grey R6 placeholder with standard proportions and joints. Legs are planted: each key says where the foot is, not how the hip turns.
// Facing is -Z and right is +X, the same as in Roblox, so poses carry over joint for joint.
const softBox = (w, h, d, r = .07) => { const g = new THREE.BoxGeometry(w, h, d, 4, 4, 4), p = g.attributes.position, n = g.attributes.normal, H = [w / 2, h / 2, d / 2], v = [0, 0, 0], c = [0, 0, 0]; for (let i = 0; i < p.count; i++) { for (let k = 0; k < 3; k++) { const q = p.array[i * 3 + k] / H[k]; v[k] = Math.abs(q) > .9 ? Math.sign(q) * H[k] : Math.abs(q) > .3 ? Math.sign(q) * (H[k] - r * .55) : 0; c[k] = cl(v[k], -(H[k] - r), H[k] - r); } const e = V3(v[0] - c[0], v[1] - c[1], v[2] - c[2]).normalize(); p.setXYZ(i, c[0] + e.x * r, c[1] + e.y * r, c[2] + e.z * r); n.setXYZ(i, e.x, e.y, e.z); } return g; };
const headGeo = () => { const pts = [], R0 = .62, H = .6, r = .26; pts.push(new THREE.Vector2(.0001, -H)); for (let i = 0; i <= 6; i++) { const a = -Math.PI / 2 + i / 6 * Math.PI / 2; pts.push(new THREE.Vector2(R0 - r + Math.cos(a) * r, -H + r + Math.sin(a) * r)); } for (let i = 0; i <= 6; i++) { const a = i / 6 * Math.PI / 2; pts.push(new THREE.Vector2(R0 - r + Math.cos(a) * r, H - r + Math.sin(a) * r)); } pts.push(new THREE.Vector2(.0001, H)); return new THREE.LatheGeometry(pts, 36); };
const CU = { uRim: { value: new THREE.Color(0, 0, 0) }, uRimDir: { value: V3(0, 1, 0) } };
function plastic(col, mine) { // Roblox-like smooth plastic with a rim light, an ink mode for impact frames, and a dissolve
  const m = new THREE.MeshStandardMaterial({ color: lin(col), roughness: .62, metalness: 0 });
  m.onBeforeCompile = s => { Object.assign(s.uniforms, { uInk: U.uInk, uDark: U.uDark, uT: U.uT, uN: U.uN, ...CU }, mine); s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vLoc;').replace('#include <begin_vertex>', '#include <begin_vertex>\nvLoc=position;');
    s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nuniform float uInk,uDark,uDis,uHit,uT;uniform vec3 uRim;uniform sampler2D uN;varying vec3 vLoc;').replace('#include <dithering_fragment>', `
      float n_=texture2D(uN,vLoc.xy*.42+vLoc.zx*.31).r;if(uDis>0.&&n_<uDis)discard;vec3 nn=normalize(normal),ve=normalize(vViewPosition);float f=1.-abs(dot(nn,ve));
      vec3 o=gl_FragColor.rgb*mix(1.,.50,uDark)*.72;o+=uRim*(smoothstep(.55,.98,f)*(.55+.45*nn.y)*1.1+.02);if(uDis>0.)o=mix(o,vec3(4.,.5,.08),smoothstep(uDis+.09,uDis+.02,n_));o=mix(o,vec3(3.2,2.6,2.),uHit);
      if(uInk>1.5)o=vec3(2.5)*step(.25,f);else if(uInk>.5)o=vec3(0.);gl_FragColor=vec4(o,1.);`); };
  return m;
}
const GRIP = V3(0, -.78, 0), BLEN = 4.6;
class Rig {
  constructor(o = {}) {
    this.u = { uDis: { value: 0 }, uHit: { value: 0 } }; if (!o.horns) this.u.uRim = { value: new THREE.Color(0, 0, 0) }; const g = this.g = new THREE.Group(), mk = c => plastic(c, this.u), P = this.P = {}; world.add(g);
    const body = mk(o.body || '#8f8e93'), limb = mk(o.limb || '#8f8e93'), headM = mk(o.head || '#8f8e93'); this.mats = [body, limb, headM];
    const part = (n, geo, m, to = g) => { const x = new THREE.Mesh(geo, m); x.castShadow = x.receiveShadow = true; to.add(x); return P[n] = x; };
    part('torso', softBox(2, 2, 1), body); part('head', headGeo(), headM);
    for (const s of ['ra', 'la', 'rl', 'll']) part(s, softBox(.98, 2, .98), limb);
    const eye = new THREE.Shape(); eye.moveTo(-.17, .055); eye.lineTo(.17, -.045); eye.quadraticCurveTo(.06, -.115, -.08, -.075); eye.quadraticCurveTo(-.17, -.03, -.17, .055);
    this.eyeM = new THREE.MeshBasicMaterial({ color: new THREE.Color(...(o.eye || [5, .7, .12])), side: THREE.DoubleSide }); const eg = new THREE.ShapeGeometry(eye, 8);
    for (const s of [1, -1]) { const e = new THREE.Mesh(eg, this.eyeM); e.position.set(.24 * s, .1, -.60); e.scale.set(-s, 1, 1); e.rotation.y = -.35 * s; P.head.add(e); }
    this.horn = []; if (o.horns) { const hm = mk('#8d8c90'); for (const s of [1, -1]) { const c = new THREE.CatmullRomCurve3([V3(.42, .28, -.12), V3(.86, .42, -.22), V3(1.12, .82, -.42), V3(1.06, 1.38, -.72)].map(v => (v.x *= s, v))), T = 18, N = 10, pos = [], ix = []; for (let i = 0; i <= T; i++) { const t = i / T, p = c.getPoint(t), tg = c.getTangent(t), a = V3(0, 0, 1).cross(tg).normalize(), b = tg.clone().cross(a), r = .20 * (1 - t ** 1.6) + .004; for (let j = 0; j <= N; j++) { const w = j / N * TAU, q = p.clone().addScaledVector(a, Math.cos(w) * r).addScaledVector(b, Math.sin(w) * r); pos.push(q.x, q.y, q.z); if (i < T && j < N) { const k = i * (N + 1) + j; ix.push(k, k + 1, k + N + 1, k + 1, k + N + 2, k + N + 1); } } } const hg = new THREE.BufferGeometry(); hg.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); hg.setIndex(ix); hg.computeVertexNormals(); hm.side = THREE.DoubleSide; const h = new THREE.Mesh(hg, hm); h.castShadow = true; P.head.add(h); this.horn.push(V3(1.06 * s, 1.38, -.72)); } }
    if (o.blade) { // simple single-edged placeholder: blade runs along -Y of its own group
      const b = P.blade = new THREE.Group(); g.add(b); const sh = new THREE.Shape(); sh.moveTo(-.17, 0); sh.lineTo(-.17, -BLEN * .86); sh.quadraticCurveTo(-.12, -BLEN * .97, .17, -BLEN); sh.quadraticCurveTo(.20, -BLEN * .5, .16, 0); const eg2 = new THREE.ExtrudeGeometry(sh, { depth: .05, bevelEnabled: true, bevelThickness: .035, bevelSize: .035, bevelSegments: 1, curveSegments: 8 }); eg2.translate(0, 0, -.025); eg2.rotateY(Math.PI / 2);
      const bm = mk('#2b2a30'); bm.roughness = .35; bm.metalness = .5; const m = new THREE.Mesh(eg2, bm); m.position.y = -.42; m.castShadow = true; b.add(m); const gr = new THREE.Mesh(new THREE.CylinderGeometry(.085, .085, 1.15, 10), mk('#55535a')); gr.position.y = .1; b.add(gr); const gd = new THREE.Mesh(softBox(.16, .1, .62, .04), mk('#55535a')); gd.position.y = -.4; b.add(gd);
    }
    this.pos = V3(); this.yaw = 0; this.pose = norm({}); this.apply();
  }
  apply() { const q = this.pose, P = this.P, T = solve(q); this.g.position.copy(this.pos); this.g.rotation.y = this.yaw; for (const k in T) if (P[k]) { P[k].position.copy(T[k].p); P[k].quaternion.copy(T[k].q); } this.g.updateMatrixWorld(true); }
  at(part, v) { return this.P[part].localToWorld(v.clone()); }
  rel(x, y, z) { return V3(x, y, z).applyAxisAngle(UP, this.yaw).add(this.pos); }
  dir(x, y, z) { return V3(x, y, z).applyAxisAngle(UP, this.yaw); }
  get fwd() { return this.dir(0, 0, -1); }
  tip(k = 1) { return this.P.blade.localToWorld(V3(0, -.42 - BLEN * k, 0)); }
  focus() { return this.at('head', V3(0, .95, -1.75)); }
  show(v) { this.g.visible = v; }
}
const UP = V3(0, 1, 0), XA = V3(1, 0, 0), ZA = V3(0, 0, 1);
const q3 = a => new THREE.Quaternion().setFromEuler(new THREE.Euler(-a[0] * D2R, a[1] * D2R, a[2] * D2R, 'YXZ')); // [lean forward, turn left, roll]
const qa = (a, s) => new THREE.Quaternion().setFromAxisAngle(UP, -s * (a[2] || 0) * D2R).multiply(new THREE.Quaternion().setFromAxisAngle(XA, a[0] * D2R)).multiply(new THREE.Quaternion().setFromAxisAngle(ZA, s * (a[1] || 0) * D2R)).multiply(new THREE.Quaternion().setFromAxisAngle(UP, s * (a[3] || 0) * D2R)); // [raise, out, open, twist]
const BASE = { p: [0, 2, 0], t: [0, 0, 0], h: [0, 0, 0], ra: [0, 0, 0, 0], la: [0, 0, 0, 0], rf: [.5, 0, 0, 0], lf: [-.5, 0, 0, 0], b: 90, r: [0, 0, 0, 0], as: 0 };
const norm = (k, prev = BASE) => { const o = {}; for (const n in BASE) o[n] = k[n] ?? prev[n]; o.Q = { t: q3(o.t), h: q3(o.h), ra: qa(o.ra, 1), la: qa(o.la, -1) }; return o; };
const l3 = (a, b, t) => typeof a === 'number' ? mix(a, b, t) : a.map((x, i) => mix(x || 0, b[i] || 0, t));
const blend = (a, b, t) => { const o = { Q: {} }; for (const n of ['p', 'rf', 'lf', 'b', 'r', 'as']) o[n] = l3(a[n], b[n], t); for (const n in a.Q) o.Q[n] = a.Q[n].clone().slerp(b.Q[n], t); return o; };
function solve(q) { // pose -> part transforms in root space
  const r = V3(q.r[0], q.r[1], q.r[2]), O = {}, hip = V3(...q.p), T = q.Q.t, tc = hip.clone().add(V3(0, 1, 0).applyQuaternion(T)); O.torso = { p: tc.clone().add(r), q: T.clone() };
  O.head = { q: T.clone().multiply(q.Q.h) }; O.head.p = tc.clone().add(V3(0, 1, 0).applyQuaternion(T)).add(V3(0, .6, 0).applyQuaternion(O.head.q)).add(r);
  for (const [k, s] of [['ra', 1], ['la', -1]]) { const w = T.clone().multiply(q.Q[k]), pv = tc.clone().add(V3(s, .5, 0).applyQuaternion(T)); O[k] = { q: w, p: pv.add(V3(s * .5, -.5, 0).applyQuaternion(w)).add(r) }; }
  { const w = O.ra.q.clone().multiply(new THREE.Quaternion().setFromAxisAngle(XA, q.b * D2R)); O.blade = { q: w, p: O.ra.p.clone().add(GRIP.clone().applyQuaternion(O.ra.q)) }; }
  for (const [k, f, s] of [['rl', q.rf, 1], ['ll', q.lf, -1]]) { const top = hip.clone().add(V3(s * .5, 0, 0).applyQuaternion(T)), ft = V3(f[0], f[1], f[2]), d = top.clone().sub(ft), L = d.length(); if (L > 2.25) { ft.addScaledVector(d, (L - 2.25) / L); } d.normalize(); const w = new THREE.Quaternion().setFromUnitVectors(UP, d).multiply(new THREE.Quaternion().setFromAxisAngle(UP, (f[3] || 0) * D2R)); O[k] = { q: w, p: ft.clone().addScaledVector(d, 1).add(r) }; }
  return O;
}
class Clip { // keys: [time, pose, ease into this key]
  constructor(keys, o = {}) { let prev; this.k = keys.map(([t, p, e]) => ({ t, e: E[e || 'io'], p: prev = norm(p, prev) })); this.len = keys[keys.length - 1][0]; this.loop = !!o.loop; Object.assign(this, o); }
  at(t) { const k = this.k; if (this.loop) t = ((t % this.len) + this.len) % this.len; let i = 1; while (i < k.length - 1 && t > k[i].t) i++; const a = k[i - 1], b = k[i]; return blend(a.p, b.p, b.e(cl((t - a.t) / Math.max(b.t - a.t, 1e-6)))); }
}
