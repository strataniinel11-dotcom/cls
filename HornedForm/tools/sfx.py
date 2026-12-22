"""Every sound here is built from scratch: noise painted in the frequency domain, pitched drops, inharmonic metal, granular debris and a synthetic room.
python3 sfx.py  ->  ../web/sfx/*.mp3"""
import numpy as np, subprocess, sys, os
from scipy.signal import fftconvolve, butter, sosfilt
SR = 44100; R = np.random.default_rng(5); OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../web/sfx')
n_ = lambda d: int(d*SR); T = lambda d: np.arange(n_(d))/SR
def env(d, pts, p=1.0):                                   # points (time, level), bent by p
    x = T(d); a = np.array(pts, float); return np.interp(x, a[:, 0], a[:, 1])**p
def paint(d, fc, bw, amp, floor=0., seed=None, width=.25):  # stereo noise with a moving band: fc(t) Hz, bw(t) octaves, amp(t)
    N = 1024; H = 256; L = n_(d)+N*2; F = L//H; t = np.arange(F)*H/SR; f = np.fft.rfftfreq(N, 1/SR)[None]+1; C = np.interp(t, *zip(*fc))[:, None]; W = np.interp(t, *zip(*bw))[:, None]; A = np.interp(t, *zip(*amp))[:, None]
    G = A*(np.exp(-.5*(np.log2(f/C)/W)**2)+floor); w = np.hanning(N+1)[:-1]; ch = []; m = R.normal(size=L+N)
    for c in range(2):
        x = m*(1-width)+R.normal(size=L+N)*width; o = np.zeros(L+N)
        ix = np.arange(N)[None]+H*np.arange(F)[:, None]; S = np.fft.irfft(np.fft.rfft(x[ix]*w, axis=1)*G, N, axis=1)*w
        for i in range(F): o[i*H:i*H+N] += S[i]
        ch.append(o[:n_(d)])
    return np.stack(ch)*.8
def tone(d, f, a, shape='sine', pm=0, pr=0):               # gliding oscillator
    x = T(d); fr = np.exp(np.interp(x, [p[0] for p in f], np.log([p[1] for p in f]))); ph = 2*np.pi*np.cumsum(fr)/SR
    if pm: ph = ph+pm*np.sin(ph*pr)
    y = np.sin(ph) if shape == 'sine' else 2*((ph/(2*np.pi)) % 1)-1 if shape == 'saw' else np.tanh(3*np.sin(ph)); return np.stack([y, y])*np.interp(x, *zip(*a))
def metal(d, base, k=9, dec=7., bright=1., spread=.5):    # inharmonic ringing, like a blade
    x = T(d); o = np.zeros((2, len(x)))
    for i in range(k):
        r = (1+i*1.47+i*i*.21)*R.uniform(.985, 1.015); f = base*r
        if f > 16000: break
        y = np.sin(2*np.pi*f*x+R.uniform(0, 6))*np.exp(-x*dec*(1+i*.35))*(bright**i)/(1+i*.35); p = .5+R.uniform(-spread, spread); o += np.stack([y*np.sqrt(1-p), y*np.sqrt(p)])
    return o
def grains(d, rate, f0, f1, amp, g=(.004, .03)):           # debris or crackle
    o = np.zeros((2, n_(d)+SR)); t = 0; A = list(zip(*amp)); Rt = rate if callable(rate) else (lambda q: rate)
    while t < d:
        t += R.exponential(1/max(Rt(t), .5)); i = n_(t)
        if i >= n_(d): break
        L = n_(R.uniform(*g)); f = np.exp(R.uniform(np.log(f0), np.log(f1))); x = np.arange(L)/SR; y = (R.normal(size=L)*.6+np.sin(2*np.pi*f*x*(1-.2*x/x[-1])))*np.exp(-x*5/x[-1]); s = butter(2, [max(f*.6, 30), min(f*1.7, 20000)], 'band', fs=SR, output='sos'); y = sosfilt(s, y)*np.interp(t, *A)*R.uniform(.3, 1); p = R.uniform(.15, .85); o[:, i:i+L] += np.stack([y*np.sqrt(1-p), y*np.sqrt(p)])
    return o[:, :n_(d)]
def ir(d, dark=2500, pre=.01):
    x = T(d); o = R.normal(size=(2, len(x)))*np.exp(-x*6.9/d); s = butter(1, dark, 'low', fs=SR, output='sos'); o = sosfilt(s, o); o = np.concatenate([np.zeros((2, n_(pre))), o], 1); return o/np.sqrt((o**2).sum(1, keepdims=True))
ROOM, HALL = ir(.7, 4500), ir(2.6, 2600, .02)
def verb(x, k, h=None, tail=.6):
    h = ROOM if h is None else h; y = np.concatenate([x, np.zeros((2, n_(tail)))], 1); w = np.stack([fftconvolve(y[c], h[c])[:y.shape[1]] for c in range(2)]); return y+w*k
def drive(x, g): return np.tanh(x*g)/np.tanh(g)
def lp(x, f): return sosfilt(butter(2, f, 'low', fs=SR, output='sos'), x)
def hp(x, f): return sosfilt(butter(2, f, 'high', fs=SR, output='sos'), x)
def mixl(*L):                                              # (start seconds, sound, gain)
    E = max(n_(s)+x.shape[1] for s, x, g in L); o = np.zeros((2, E))
    for s, x, g in L: o[:, n_(s):n_(s)+x.shape[1]] += x*g
    return o
def save(name, x, lev=.9, fade=.05, kb='112k'):
    x = hp(x, 24); pk = np.abs(x).max(); x = np.tanh(x/pk*1.5)/np.tanh(1.5)*lev; f = min(n_(fade), x.shape[1]//2); x[:, -f:] *= np.linspace(1, 0, f)**2; x[:, :40] *= np.linspace(0, 1, 40)
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 's16le', '-ar', str(SR), '-ac', '2', '-i', '-', '-b:a', kb, f'{OUT}/{name}.mp3'], stdin=subprocess.PIPE); p.communicate((x.T*32000).astype('<i2').tobytes()); print(name, round(x.shape[1]/SR, 2))
def thump(d, f0, f1, k=1.6): return drive(tone(d, [(0, f0), (d*.22, f1), (d, f1*.8)], [(0, 1), (d*.25, .75), (d, 0)]), k)
def crack_(d=.02): return paint(d+.03, [(0, 3500), (d, 2500)], [(0, 2)], [(0, 1), (d, .3), (d+.03, 0)], .1)*2.2
def whoosh(d, pk, lo, hi, w=.55): return paint(d, [(0, lo), (d*pk, hi), (d, lo*.8)], [(0, w), (d*pk, w*1.5), (d, w)], [(0, 0), (d*pk*.6, .35), (d*pk, 1), (d*pk+d*.18, .45), (d, 0)])
def fire(d, amp, r=70): return paint(d, [(0, 220), (d, 160)], [(0, 1.1)], amp)*.9+grains(d, r, 700, 5200, amp, (.002, .012))*.8

S = {}
def swing(d, lo, hi, base, fk, pk=.32): return verb(mixl((0, whoosh(d, pk, lo, hi), 1), (0, whoosh(d*.8, pk*1.1, hi*2.2, hi*3.6, .5), .32), (d*pk*.8, metal(.34, base, 7, 13, .86), .10), (d*pk*.7, fire(d*.8, [(0, 0), (.04, 1), (d*.8, 0)]), fk), (0, tone(d, [(0, 90), (d*pk, 170), (d, 60)], [(0, 0), (d*pk, .5), (d, 0)]), .5)), .16)
S['swing1'] = lambda: swing(.36, 420, 2100, 1900, .30)
S['swing2'] = lambda: swing(.34, 520, 2600, 2300, .30, .28)
S['swing3'] = lambda: swing(.50, 340, 1900, 1650, .45, .36)
S['swing4'] = lambda: swing(.62, 260, 1700, 1400, .55, .55)
def hit(f, base): return verb(mixl((0, crack_(), 1), (0, thump(.26, 210*f, 58*f, 2.4), 1.15), (.002, drive(paint(.16, [(0, 1900), (.16, 700)], [(0, .9)], [(0, 1), (.03, .6), (.16, 0)]), 2.5), .75), (.004, metal(.30, base, 8, 15, .9), .22), (.01, fire(.3, [(0, 1), (.3, 0)]), .35), (.015, grains(.18, 90, 900, 4000, [(0, 1), (.18, 0)]), .35)), .20)
S['hit1'] = lambda: hit(1, 2100)
S['hit2'] = lambda: hit(.88, 2700)
def big(d, sub, body, deb, rm=.32): return verb(mixl((0, crack_(.03), 1.1), (0, thump(d*.8, 150, sub, 2.6), 1.3), (0, drive(paint(d, [(0, 1500), (.12, 420), (d, 110)], [(0, 1.5), (d, .9)], [(0, 1), (.10, .85), (d*.4, .30), (d, 0)], .02), 2.2), body), (.05, grains(d, lambda t: 110*np.exp(-t*2.2)+6, 180, 2600, [(0, .6), (.1, 1), (d, .15)], (.006, .05)), deb), (.02, fire(d, [(0, 1), (d*.5, .5), (d, 0)]), .5)), rm, HALL, 1.0)
S['hit4'] = lambda: mixl((0, hit(.8, 1500), .8), (0, big(.6, 42, .8, .4, .2), .8))
S['slam'] = lambda: big(1.3, 34, 1., .9)
S['boom'] = lambda: mixl((0, big(2.6, 26, 1.25, 1.0, .45), 1), (.10, big(1.7, 30, .9, .7, .3), .6), (.24, thump(1.6, 70, 24, 3), .7))
S['dash'] = lambda: verb(mixl((0, whoosh(.26, .22, 700, 3000, .6), 1), (0, tone(.14, [(0, 900), (.14, 140)], [(0, .5), (.14, 0)]), .3), (.02, fire(.28, [(0, 1), (.28, 0)]), .4)), .12)
S['stomp'] = lambda: big(.7, 44, .7, .9, .25)
def charge():
    d = 1.66; x = T(d); up = [(0, .05), (.5, .3), (1.3, .8), (d, 1)]
    dr = sum(tone(d, [(0, 41*q), (d, 98*q)], up, 'saw') for q in (1, 1.007, 1.5, 2.01)); dr = lp(drive(dr*.5, 2.5), 900)*(1+.35*np.sin(2*np.pi*np.cumsum(np.interp(x, [0, d], [6, 26]))/SR))
    nz = paint(d, [(0, 300), (d, 4200)], [(0, .5), (d, .8)], [(0, .05), (d, .9)]); wh = tone(d, [(0, 300), (d, 1500)], [(0, 0), (.8, .1), (d, .5)], 'sine', 1.3, 1.5)
    el = grains(d, lambda t: 15+90*t/d, 1800, 9000, up, (.002, .010)); b = [(q, thump(.32, 130+40*i, 46+8*i, 2.2), .6+.15*i) for i, q in enumerate((.51, .95, 1.33))]
    return mixl((0, dr, .5), (0, nz, .55), (0, wh, .16), (0, el, .9), *b)
S['charge'] = charge
S['hush'] = lambda: verb(mixl((0, paint(.26, [(0, 6000), (.26, 500)], [(0, .6)], [(0, .1), (.05, 1), (.26, 0)]), .6), (.15, metal(.5, 3300, 5, 9, .8), .5)), .3, HALL, .1)
def roar(d, f, a, hi=.5):
    x = T(d); lo = sum(tone(d, [(0, f*q*1.25), (.12, f*q), (d, f*q*.94)], a, 'saw', .8, .5) for q in (1, 1.01, 1.49, 2.02, 3.0)); lo = lp(drive(lo*.5*(1+.4*np.sin(2*np.pi*31*x)), 4), 1700)
    n = drive(paint(d, [(0, 900), (.2, 420), (d, 340)], [(0, 1.4)], a, .015), 3); h = paint(d, [(0, 5200), (d, 3400)], [(0, .7)], a); sc = tone(d, [(0, 1900), (.15, 1240), (d, 1100)], a, 'sine', 2.4, .37); return mixl((0, lo, .75), (0, n, .85), (0, h, .30*hi), (0, sc, .10*hi), (0, grains(d, 120, 1500, 8000, a, (.002, .012)), .7))
S['fire'] = lambda: verb(mixl((0, crack_(.05), 1.4), (0, thump(1.0, 190, 32, 3), 1.4), (0, roar(2.0, 52, [(0, 1), (.7, .62), (1.9, .7), (2., 0)]), .9), (0, metal(.5, 900, 7, 8, .9), .2)), .22, HALL, .5)
S['invert'] = lambda: verb(mixl((0, crack_(.05), 1.2), (0, thump(1.1, 120, 24, 3.4), 1.6), (0, roar(1.3, 37, [(0, 1), (1.2, .85), (1.3, 0)], .9), .9), (0, tone(.3, [(0, 2600), (.3, 70)], [(0, .6), (.3, 0)], 'saw'), .35)), .22, HALL, .5)
S['cutoff'] = lambda: verb(mixl((0, tone(.30, [(0, 700), (.30, 48)], [(0, .8), (.30, 0)], 'saw'), .4), (0, paint(.24, [(0, 5000), (.24, 260)], [(0, .6)], [(0, 1), (.24, 0)]), 1)), .3, HALL, .3)
S['steam'] = lambda: paint(1.3, [(0, 5200), (1.3, 3000)], [(0, .8)], [(0, 0), (.08, 1), (.5, .5), (1.3, 0)])+fire(1.3, [(0, .3), (1.3, 0)], 30)*.4
S['coil'] = lambda: mixl((0, metal(.6, 1250, 6, 5, .85), .2), (0, whoosh(.55, .85, 200, 1500), .9), (0, tone(.5, [(0, 60), (.5, 190)], [(0, .1), (.48, .9), (.5, 0)], 'saw', 1, .5), .3), (0, fire(.52, [(0, .2), (.5, 1), (.52, 0)]), .5))
S['vanish'] = lambda: verb(mixl((0, crack_(.015), .8), (0, tone(.18, [(0, 2400), (.05, 700), (.18, 90)], [(0, .8), (.18, 0)], 'sine', 2, .5), .45), (0, whoosh(.36, .12, 900, 5200, .6), 1.1), (0, thump(.3, 170, 50), .8)), .2)
S['cut'] = lambda: verb(mixl((0, whoosh(.18, .15, 2400, 7600, .5), 1), (.004, metal(.42, 3100, 9, 10, .92), .45), (0, crack_(.008), .5), (0, thump(.12, 240, 80), .55)), .22, ROOM, .3)
S['slide'] = lambda: paint(.55, [(0, 2100), (.55, 700)], [(0, .8)], [(0, 0), (.03, 1), (.3, .4), (.55, 0)])+grains(.55, 130, 500, 3500, [(0, 1), (.55, 0)])*.9
S['tension'] = lambda: verb(sum(tone(.82, [(0, f), (.82, f*1.02)], [(0, 0), (.7, .8), (.80, 1), (.82, 0)])*g for f, g in ((1760, .4), (1865, .4), (2637, .25), (110, .8), (116.5, .8))), .5, HALL, .05)
S['snick'] = lambda: verb(mixl((0, metal(.5, 2400, 8, 14, .95), .8), (0, crack_(.004), .7), (.045, metal(.7, 3300, 8, 8, .92), .7), (.045, thump(.08, 300, 140), .5)), .35, HALL, .5)
S['rift'] = lambda: verb(mixl((0, crack_(.05), 1.2), (0, thump(1.0, 160, 28, 3), 1.4), (0, drive(paint(.6, [(0, 7000), (.1, 2200), (.6, 700)], [(0, .9)], [(0, 1), (.12, .8), (.6, 0)]), 4), .9), (0, metal(1.0, 1100, 12, 5, .95), .35), *[(i*.028, metal(.35, 2400+i*260, 7, 11, .9), .20) for i in range(8)], (.04, grains(.5, 260, 900, 6000, [(0, 1), (.5, .3)], (.003, .02)), .9), (.05, roar(.48, 44, [(0, .4), (.4, .9), (.48, 0)]), .5)), .3, HALL, .7)
S['gather'] = lambda: mixl((0, paint(1.34, [(0, 260), (1.34, 3600)], [(0, .6)], [(0, .03), (.7, .3), (1.30, 1), (1.34, 0)]), .9), (0, lp(sum(tone(1.34, [(0, 46*q), (1.34, 82*q)], [(0, .1), (1.3, 1), (1.34, 0)], 'saw') for q in (1, 1.01, 1.5)), 500), .5), (0, grains(1.3, lambda t: 12+70*t, 600, 5000, [(0, .3), (1.3, 1)]), .7), (.35, thump(.3, 110, 48), .5), (.80, thump(.3, 125, 50), .7))
def scream():
    d = 1.35; a = [(0, 0), (.05, 1), (.8, .75), (d, 0)]; x = T(d); src = sum(tone(d, [(0, 82*q), (.15, 128*q), (.9, 104*q), (d, 66*q)], a, 'saw', 1.5, .5) for q in (1, .503, 1.012, .252)); src = src*(1+.5*np.sin(2*np.pi*43*x+3*np.sin(2*np.pi*19*x))) + paint(d, [(0, 1500)], [(0, 1.6)], a)*.9
    o = sum(sosfilt(butter(2, [f*.82, f*1.2], 'band', fs=SR, output='sos'), src)*g for f, g in ((480, 1.2), (980, 1.), (2300, .7), (3400, .35))); return drive(o*1.6, 3)
S['awaken'] = lambda: verb(mixl((0, big(1.5, 28, 1., .8, .3), 1), (.03, scream(), .75), (.0, metal(.9, 420, 9, 4, .9), .25)), .28, HALL, .9)
S['down'] = lambda: verb(mixl((0, paint(.7, [(0, 1800), (.7, 160)], [(0, .8)], [(0, 1), (.7, 0)]), 1), (0, tone(.7, [(0, 150), (.7, 36)], [(0, .8), (.7, 0)], 'saw'), .3)), .3, HALL, .5)
def aura():                                                # seamless loop
    d = 5.; x = 1.; a = [(0, 1), (d+x, 1)]; y = fire(d+x, a, 34)*1.1+lp(sum(tone(d+x, [(0, 44*q), (d+x, 44*q)], a, 'saw') for q in (1, 1.013)), 210)*.28; y = y*(1+.22*np.sin(2*np.pi*T(d+x)*.8)*np.sin(2*np.pi*T(d+x)*2.6)); k = n_(x); w = np.sqrt(np.linspace(0, 1, k)); y[:, :k] = y[:, :k]*w+y[:, -k:]*w[::-1]; return y[:, :n_(d)]
S['aura'] = aura
if __name__ == '__main__':
    for k in (sys.argv[1:] or S): save(k, S[k](), fade=.001 if k in ('aura', 'charge') else .05)
