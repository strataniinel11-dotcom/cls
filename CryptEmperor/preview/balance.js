// The fight, in numbers. The preview and the balance test both run this file. Time is in frames, 60 a second.
// hits: [frame, share of the player's health at recommended power]
export const ATK = {
  flick: { n: 66, hits: [[27, .03]] }, cut: { n: 66, hits: [[31, .03]], push: 3 }, spears: { n: 102, hits: [[36, .04]] },
  slam: { n: 84, hits: [[43, .04]], push: 3 }, storm: { n: 104, hits: [[64, .04]] }, light: { n: 160, hits: [[60, .02], [80, .02], [100, .02]] },
};
export const ORDER = { 1: ['flick', 'cut', 'spears'], 2: ['slam', 'storm', 'light'] }, GAP = { 1: 90, 2: 75 }, SECONDS = 40, CHANGE = 150, ENTER = 120;
// power 1 is the recommended power. Half the power means half the damage and half the health.
export function makeFight(power, enter = true) {
  const F = { boss: 1, me: 1, phase: 1, st: enter ? 'entrance' : 'idle1', f: 0, t: 0, i: 0, over: '', taken: 0, last: '', hits: 0 };
  const go = s => { F.st = s; F.f = 0; };
  F.step = df => { // returns what happened: ['play', clip] or ['hit', share, push]
    const ev = []; if (F.over) return ev; F.t += df; F.boss = Math.max(0, F.boss - power * df / (SECONDS * 60)); const f0 = F.f; F.f += df;
    if (F.boss <= 0) { F.over = 'win'; ev.push(['play', 'death', F.phase === 1 || F.st === 'change' ? 80 : 0]); return ev; }
    if (F.phase === 1 && F.boss <= .5 && F.st !== 'change') { go('change'); F.phase = 2; F.i = 0; ev.push(['play', 'change']); return ev; }
    const a = ATK[F.st]; if (a) for (const [q, d] of a.hits) if (f0 < q && F.f >= q) { F.me = Math.max(0, F.me - d / power); F.hits++; ev.push(['hit', d / power, a.push || 0]); if (F.me <= 0) { F.over = 'lose'; go('idle' + F.phase); ev.push(['play', F.st]); return ev; } }
    const end = a ? a.n : F.st === 'entrance' ? ENTER : F.st === 'change' ? CHANGE : GAP[F.phase];
    if (F.f >= end) { if (F.st.startsWith('idle')) { go(ORDER[F.phase][F.i % 3]); F.i++; } else go('idle' + F.phase); ev.push(['play', F.st]); }
    return ev; };
  return F;
}
