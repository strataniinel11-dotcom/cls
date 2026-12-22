"""Shattered-ground sheet: R = distance to the nearest crack, G = random shade per slab, B = how far out the slab is broken loose."""
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as nd
rng = np.random.default_rng(11); N = 1024; S = 2
im = Image.new('L', (N*S, N*S), 0); d = ImageDraw.Draw(im); c = N*S/2
def pol(a, r): return (c+np.cos(a)*r*c, c+np.sin(a)*r*c)
def line(p, w0, w1):
    n = len(p)-1
    for i in range(n):
        w = (w0+(w1-w0)*i/n)*S; d.line([p[i], p[i+1]], fill=255, width=max(1, int(w))); q = p[i+1]; d.ellipse([q[0]-w/2, q[1]-w/2, q[0]+w/2, q[1]+w/2], fill=255)
K = 13; A = np.sort((np.arange(K)+rng.uniform(-.3, .3, K))/K*2*np.pi); rays = []
for k, a in enumerate(A):
    R = rng.uniform(.62, .97) if k % 2 else rng.uniform(.45, .75); n = 26; r = np.linspace(0, R, n); j = np.cumsum(rng.normal(0, .035, n)); j -= j[0]; ang = a+j*np.minimum(1, r*4); rays.append((r, ang, R)); line([pol(x, y) for x, y in zip(ang, r)], 11, 1.5)
    for _ in range(rng.integers(1, 4)):                     # forks
        i = rng.integers(9, n-4); L = rng.uniform(.10, .26); s = rng.choice([-1, 1]); m = 9; x, y = pol(ang[i], r[i]); th = ang[i]+s*rng.uniform(.5, .95); P = [(x, y)]
        for q in range(m): th += rng.normal(0, .18); x += np.cos(th)*L*c/m; y += np.sin(th)*L*c/m; P.append((x, y))
        line(P, 5, 1)
for ring in (.13, .27, .43, .60):                            # broken rings joining the rays
    for k in range(K):
        r1, a1, R1 = rays[k]; r2, a2, R2 = rays[(k+1) % K]; q = ring*rng.uniform(.82, 1.18)
        if q > min(R1, R2)*.93 or (ring > .5 and rng.random() < .35): continue
        s = np.interp(q, r1, a1); q2 = min(ring*rng.uniform(.82, 1.18), R2*.95); e = np.interp(q2, r2, a2); e += 2*np.pi if e < s else 0; n = 9; t = np.linspace(0, 1, n); w = rng.normal(0, .012, n)*np.sin(t*np.pi); line([pol(s+(e-s)*u, (q+(q2-q)*u)*(1-.05*np.sin(u*np.pi))+v) for u, v in zip(t, w)], 7*(1-ring), 6*(1-ring))
m = np.array(im) > 127; dist = nd.distance_transform_edt(~m)/S; ins = nd.distance_transform_edt(m)/S
sd = np.clip(128+(-ins*6+dist*3.2), 0, 255)                 # 128 is the lip, below is inside the crack
lab, n = nd.label(~m); sh = rng.uniform(.15, 1, n+1); big = np.argmax(np.bincount(lab.ravel())[1:])+1; sh[0] = .5; g = sh[lab]
yy, xx = np.mgrid[0:N*S, 0:N*S]; r = np.hypot(xx-c, yy-c)/c; loose = np.where(lab == big, 0, 1)*np.clip(1.15-r*1.1, 0, 1)
out = np.stack([sd, g*255, loose*255], -1); out = np.stack([np.array(Image.fromarray(out[..., k].astype('uint8')).resize((N, N), Image.LANCZOS)) for k in range(3)], -1)
Image.fromarray(out).save('../web/tex/crack.webp', lossless=True); print(n)
