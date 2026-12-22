// Sound player. Files are our own synthesised effects (tools/sfx.py).
const Snd = (() => {
  const N = ['swing1', 'swing2', 'swing3', 'swing4', 'hit1', 'hit2', 'hit4', 'slam', 'dash', 'stomp', 'charge', 'hush', 'fire', 'invert', 'cutoff', 'boom', 'steam', 'coil', 'vanish', 'cut', 'slide', 'tension', 'snick', 'rift', 'gather', 'awaken', 'down', 'aura']; let ac, out, B = {}, k = 1, muted = false, loop;
  return {
    init() { const X = window.AudioContext || window.webkitAudioContext; if (!X) return; ac = new X(); const c = ac.createDynamicsCompressor(); c.threshold.value = -12; c.ratio.value = 5; c.attack.value = .004; c.release.value = .18; out = ac.createGain(); out.gain.value = .85; out.connect(c); c.connect(ac.destination); N.forEach(n => { fetch('sfx/' + n + '.mp3').then(r => r.arrayBuffer()).then(b => ac.decodeAudioData(b, a => { B[n] = a; }, () => { })).catch(() => { }); }); },
    play(n, v = 1, r = 1) { if (!ac || !B[n]) return; const s = ac.createBufferSource(), g = ac.createGain(); s.buffer = B[n]; s.playbackRate.value = r * k; g.gain.value = v; s.connect(g); g.connect(out); s.start(); return s; },
    aura(on) { if (!ac) return; if (loop) { const l = loop; loop = null; l.g.gain.setTargetAtTime(0, ac.currentTime, .25); setTimeout(() => l.s.stop(), 1400); } if (on && B.aura) { const s = ac.createBufferSource(), g = ac.createGain(); s.buffer = B.aura; s.loop = true; s.loopStart = .05; s.loopEnd = B.aura.duration - .05; g.gain.value = 0; g.gain.setTargetAtTime(.34, ac.currentTime + .4, .5); s.connect(g); g.connect(out); s.start(); loop = { s, g }; } },
    rate(v) { k = v; if (loop) loop.s.playbackRate.value = v; }, mute(m) { muted = m; if (out) out.gain.value = m ? 0 : .85; }
  };
})();
