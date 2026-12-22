// Shared helpers, renderer, two-step drawing (solid world, then effects over it) and the finishing pass.
'use strict';
const V3 = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z), D2R = Math.PI / 180, TAU = Math.PI * 2;
const cl = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), mix = (a, b, t) => a + (b - a) * t, ss = (a, b, x) => { const t = cl((x - a) / (b - a)); return t * t * (3 - 2 * t); };
let _s = 1; const rnd = (a = 1, b) => { _s = (_s * 16807) % 2147483647; const r = _s / 2147483647; return b === undefined ? r * a : a + r * (b - a); };
const pick = a => a[Math.floor(rnd(a.length))];
const E = {
  lin: t => t, in2: t => t * t, in3: t => t ** 3, in4: t => t ** 4, out2: t => 1 - (1 - t) ** 2, out3: t => 1 - (1 - t) ** 3, out4: t => 1 - (1 - t) ** 4, expo: t => t >= 1 ? 1 : 1 - 2 ** (-10 * t),
  io: t => t * t * (3 - 2 * t), io4: t => t < .5 ? 8 * t ** 4 : 1 - (-2 * t + 2) ** 4 / 2, back: t => 1 + 2.2 * (t - 1) ** 3 + 1.2 * (t - 1) ** 2, snap: t => 1 - (1 - t) ** 6
};
const REDUCED = matchMedia('(prefers-reduced-motion: reduce)').matches;
const lin = h => new THREE.Color(h).convertSRGBToLinear();

const canvas = document.getElementById('c');
const R = new THREE.WebGLRenderer({ canvas, antialias: false, powerPreference: 'high-performance' });
R.autoClear = false; R.shadowMap.enabled = true; R.shadowMap.type = THREE.PCFSoftShadowMap; R.outputEncoding = THREE.LinearEncoding;
const world = new THREE.Scene(), fx = new THREE.Scene(), warp = new THREE.Scene();
const cam = new THREE.PerspectiveCamera(52, 1, .15, 900);

const TX = {}; { const L = new THREE.TextureLoader(); for (const [k, f, rep] of [['noise', 'noise.png', 1], ['strokes', 'strokes.png', 1], ['lick', 'lick.webp'], ['heat', 'burst_heat.webp'], ['smoke', 'burst_smoke.webp'], ['crack', 'crack.webp']]) { const t = TX[k] = L.load('tex/' + f, () => { TX.n = (TX.n || 0) + 1; }); if (rep) t.wrapS = t.wrapT = THREE.RepeatWrapping; t.anisotropy = 8; if (!rep) { if (k !== 'crack') { t.generateMipmaps = false; t.minFilter = THREE.LinearFilter; } } } }

// one set of uniforms shared by every effect
const U = { uT: { value: 0 }, uRes: { value: new THREE.Vector2(1, 1) }, uNF: { value: new THREE.Vector2(cam.near, cam.far) }, uDepth: { value: null }, uN: { value: TX.noise }, uS: { value: TX.strokes }, uInk: { value: 0 }, uDark: { value: 0 }, uDay: { value: 0 }, uHeat: { value: 0 } };
const GL = `
uniform sampler2D uDepth,uN,uS;uniform vec2 uRes,uNF;uniform float uT,uInk;
float lz(float d){float z=d*2.-1.;return 2.*uNF.x*uNF.y/(uNF.y+uNF.x-z*(uNF.y-uNF.x));}
float gap(){return lz(texture2D(uDepth,gl_FragCoord.xy/uRes).r)-lz(gl_FragCoord.z);}
float st(float e,float x){float w=fwidth(x)*.75+1e-4;return smoothstep(e-w,e+w,x);}
float sat(float x){return clamp(x,0.,1.);}
const vec3 INK=vec3(.012,.004,.008),WINE=vec3(.20,.004,.012),CRIM=vec3(.62,.008,.016),RED=vec3(1.85,.045,.030),ORA=vec3(3.3,.50,.055),HOT=vec3(5.2,3.0,1.15);uniform float uDay;
// flat painted fire: ink, wine, crimson, red, orange, white-hot. colour comes premultiplied
vec4 fire(float h){vec3 c=INK;c=mix(c,WINE,st(.16,h));c=mix(c,CRIM,st(.32,h));c=mix(c,RED,st(.52,h));c=mix(c,ORA,st(.76,h));c=mix(c,HOT,st(.915,h));float a=st(.045,h);return vec4(c*a,a);}
void put(vec4 c){if(c.a<.004&&dot(c.rgb,vec3(1.))<.004)discard;gl_FragColor=c;}
`;
const PM = { transparent: true, depthTest: false, depthWrite: false, blending: THREE.CustomBlending, blendEquation: THREE.AddEquation, blendSrc: THREE.OneFactor, blendDst: THREE.OneMinusSrcAlphaFactor, side: THREE.DoubleSide, extensions: { derivatives: true } };
const fxMat = (vs, fs, u = {}, o = {}) => new THREE.ShaderMaterial({ vertexShader: 'uniform float uT;uniform sampler2D uN;\n' + vs, fragmentShader: GL + fs, uniforms: { ...U, ...Object.fromEntries(Object.entries(u).map(([k, v]) => [k, { value: v }])) }, ...PM, ...o });
const fxMesh = (g, m, order = 0, scene = fx) => { const x = new THREE.Mesh(g, m); x.frustumCulled = false; x.renderOrder = order; x.visible = false; scene.add(x); return x; };

// ---------- targets
const half = R.capabilities.isWebGL2 && R.extensions.get('EXT_color_buffer_float') ? THREE.HalfFloatType : THREE.UnsignedByteType;
const rt = (o = {}) => new THREE.WebGLRenderTarget(4, 4, { type: half, minFilter: THREE.LinearFilter, magFilter: THREE.LinearFilter, stencilBuffer: false, depthBuffer: false, ...o });
const A = rt({ depthBuffer: true }), B = rt(), W = rt(), BL = [rt(), rt(), rt(), rt(), rt()], BU = [rt(), rt(), rt(), rt()];
A.depthTexture = new THREE.DepthTexture(4, 4, THREE.UnsignedIntType); U.uDepth.value = A.depthTexture;
const tri = new THREE.BufferGeometry(); tri.setAttribute('position', new THREE.BufferAttribute(new Float32Array([-1, -1, 0, 3, -1, 0, -1, 3, 0]), 3));
const qs = new THREE.Scene(), qm = new THREE.Mesh(tri); qm.frustumCulled = false; qs.add(qm); const qc = new THREE.Camera();
const pass = (fs, u) => new THREE.ShaderMaterial({ vertexShader: 'varying vec2 q;void main(){q=position.xy*.5+.5;gl_Position=vec4(position.xy,0.,1.);}', fragmentShader: 'varying vec2 q;\n' + fs, uniforms: Object.fromEntries(Object.entries(u).map(([k, v]) => [k, { value: v }])), depthTest: false, depthWrite: false });
const run = (m, to) => { qm.material = m; R.setRenderTarget(to); R.render(qs, qc); };
const mCopy = pass('uniform sampler2D t;void main(){gl_FragColor=vec4(texture2D(t,q).rgb,1.);}', { t: null });
const mDown = pass(`uniform sampler2D t;uniform vec2 px;uniform float th;void main(){vec3 c=vec3(0.);float w=0.;for(int i=0;i<4;i++){vec2 o=vec2(i==0||i==2?-1.:1.,i<2?-1.:1.);vec3 s=min(texture2D(t,q+o*px).rgb,vec3(9.));if(th>0.){float l=max(s.r,max(s.g,s.b));s*=smoothstep(th,th+1.6,l);float k=1./(1.+l*.35);s*=k;w+=k;}else w+=1.;c+=s;}gl_FragColor=vec4(c/w,1.);}`, { t: null, px: new THREE.Vector2(), th: 0 });
const mUp = pass(`uniform sampler2D t,b;uniform vec2 px;uniform float k;void main(){vec3 c=texture2D(t,q).rgb*4.;for(int i=0;i<4;i++){float s=i<2?1.:-1.;vec2 o=(i==0||i==2)?vec2(s,0.):vec2(0.,s);c+=texture2D(t,q+o*px).rgb*2.;vec2 d=vec2(i==0||i==3?1.:-1.,s);c+=texture2D(t,q+d*px).rgb;}gl_FragColor=vec4(c/16.*k+texture2D(b,q).rgb,1.);}`, { t: null, b: null, px: new THREE.Vector2(), k: 1 });
const FIN = pass(`uniform sampler2D t,bl,w,uS,uN;uniform vec2 px,ctr;uniform float rb,ca,ink,lines,flash,sat,vig,asp,T,bk,day,seed;uniform vec3 tint;
vec3 tap(vec2 u){return texture2D(t,clamp(u,.001,.999)).rgb;}
vec3 tone(vec3 c){c*=1.02;return c*(2.51*c+.03)/(c*(2.43*c+.59)+.14);}
float lum(vec3 c){return dot(c,vec3(.3,.56,.14));}
void main(){vec2 u=q;vec2 o=texture2D(w,u).xy;u+=o*.10;vec2 d=u-ctr;vec3 c;
 if(rb>.001){c=vec3(0.);float j=fract(sin(dot(gl_FragCoord.xy,vec2(12.98,78.2)))*43758.5);for(int i=0;i<10;i++){float k=1.-rb*(float(i)+j)/10.*.34*smoothstep(.02,.5,length(d));c+=tap(ctr+d*k);}c/=10.;}
 else{c=tap(u);vec3 a=tap(u+px*vec2(1.,0.)),b=tap(u-px*vec2(1.,0.)),e=tap(u+px*vec2(0.,1.)),f=tap(u-px*vec2(0.,1.));vec4 l=vec4(lum(a),lum(b),lum(e),lum(f));l=l/(1.+l);float m=lum(c);m/=1.+m;float hi=max(max(l.x,l.y),max(l.z,l.w)),lo=min(min(l.x,l.y),min(l.z,l.w));if(max(hi,m)-min(lo,m)>.05){vec2 g=vec2(l.z-l.w,-(l.x-l.y));g=normalize(g+1e-5)*px;c=(tap(u+g*.7)+tap(u-g*.7)+c+tap(u+g*.3)+tap(u-g*.3))/5.;}}
 vec3 bb=texture2D(bl,u).rgb;c+=bb*bk;
 float L=lum(c);c=mix(vec3(L),c,sat);
 vec2 e=(q-ctr)*vec2(asp,1.);float r=length(e),an=atan(e.y,e.x)/6.2832;
 float sp=texture2D(uS,vec2(r*.22+seed*.37,an*1.+seed*.61)).r;float ln=smoothstep(.70,.80,sp)*smoothstep(.34,.95,r+.12*sp);
 if(lines>.001)c=mix(c,ink>1.5?vec3(1.):INKC(c),ln*lines);
 c=tone(max(c*tint,0.));
 if(ink>.5){float redness=c.r-max(c.g,c.b);float l=lum(c);float g=(texture2D(uN,q*vec2(asp,1.)*2.2+seed).g-.5)*.12;float k=smoothstep(.40,.43,l+g+(ink>1.5?-.05:.0));vec3 dk=vec3(.03,.01,.015),lt=vec3(.97,.95,.92);vec3 z=mix(dk,lt,k);z=mix(z,vec3(.80,.02,.03),smoothstep(.30,.36,redness)*(1.-smoothstep(.80,.88,l)));c=mix(z,ink>1.5?vec3(.97,.95,.92):dk,ln);}
 else{float v=smoothstep(1.05,.25,length(q-.5)*vig);c*=mix(.55,1.,v);}
 c=mix(c,vec3(1.,.97,.93),flash);gl_FragColor=vec4(pow(max(c,0.),vec3(1./2.2)),1.);}`.replace('INKC(c)', 'c*.12'),
  { t: null, bl: null, w: null, uS: TX.strokes, uN: TX.noise, px: new THREE.Vector2(), ctr: new THREE.Vector2(.5, .5), rb: 0, ca: 0, ink: 0, lines: 0, flash: 0, sat: 1, vig: 1, asp: 1, T: 0, bk: .32, day: 0, seed: 0, tint: V3(1, 1, 1) });
const F = {}; for (const k in FIN.uniforms) Object.defineProperty(F, k, { get: () => FIN.uniforms[k].value, set: v => { FIN.uniforms[k].value = v; } });

let quality = Math.min(devicePixelRatio || 1, matchMedia('(pointer: coarse)').matches ? 1.3 : 1.6), vw = 2, vh = 2;
function resize() {
  vw = canvas.clientWidth || innerWidth; vh = canvas.clientHeight || innerHeight; R.setPixelRatio(quality); R.setSize(vw, vh, false);
  const w = Math.max(2, Math.floor(vw * quality)), h = Math.max(2, Math.floor(vh * quality)); A.setSize(w, h); B.setSize(w, h); W.setSize(w >> 1, h >> 1);
  let a = w, b = h; BL.forEach((t, i) => { a = Math.max(2, a >> 1); b = Math.max(2, b >> 1); t.setSize(a, b); if (BU[i]) BU[i].setSize(a, b); });
  U.uRes.value.set(w, h); FIN.uniforms.px.value.set(1 / w, 1 / h); F.asp = w / h; cam.aspect = w / h; cam.updateProjectionMatrix();
}
function draw() {
  R.setClearColor(0, 1); R.setRenderTarget(A); R.clear(); R.render(world, cam);
  mCopy.uniforms.t.value = A.texture; run(mCopy, B); R.shadowMap.autoUpdate = false; R.setRenderTarget(B); R.render(fx, cam);
  R.setClearColor(0, 0); R.setRenderTarget(W); R.clear(); if (warp.children.some(c => c.visible)) R.render(warp, cam); R.shadowMap.autoUpdate = true;
  let src = B; BL.forEach((t, i) => { const u = mDown.uniforms; u.t.value = src.texture; u.px.value.set(.5 / src.width, .5 / src.height).multiplyScalar(i ? 2 : 1.5); u.th.value = i ? 0 : 1.25; run(mDown, t); src = t; });
  let up = BL[4]; for (let i = 3; i >= 0; i--) { const u = mUp.uniforms; u.t.value = up.texture; u.b.value = BL[i].texture; u.px.value.set(1 / up.width, 1 / up.height); u.k.value = .8; run(mUp, BU[i]); up = BU[i]; }
  F.t = B.texture; F.bl = up.texture; F.w = W.texture; run(FIN, null);
}
