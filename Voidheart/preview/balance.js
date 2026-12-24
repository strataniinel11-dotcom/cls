// The fight, in numbers. The preview and the balance test both run this file. Time is in frames, 60 a second.
// hits: [frame, share of the player's health at recommended power]. from: how far away the player stands when the move starts. to: how far away it ends.
export const ATK = {
  swipe: { n: 122, hits: [[28, .014], [51, .014], [81, .022]], from: 10, to: 10 }, smash: { n: 116, hits: [[46, .042]], from: 10, to: 10 },
  grab: { n: 156, hits: [[33, .012], [133, .037]], from: 10, to: 31 }, charge: { n: 150, hits: [[87, .042]], from: 31, to: 10 },
  roar: { n: 138, hits: [[41, .010]], from: 10, to: 28 }, cero: { n: 210, hits: [[100, .047]], from: 28, to: 28 }, leap: { n: 134, hits: [[68, .047]], from: 28, to: 10 },
};
// phase 2 always opens with the roar, and the roar is always followed by the Cero and the leap: every move ends where the next one starts
export const ORDER = { 1: ['swipe', 'smash', 'grab', 'charge'], 2: ['roar', 'cero', 'leap', 'swipe', 'smash', 'grab', 'charge'] }, GAP = { 1: 50, 2: 26 }, SECONDS = 18, ENTER = 250;
const HELD = { leap: 1, charge: 1, grab: 1 }; // moves it always finishes, even with no health left: it is in the air, running, or holding the player
// power 1 is the recommended power. Half the power means half the damage and half the health. The player only deals damage up close: SECONDS is the time that takes.
export function makeFight(power, enter = true) {
  const F = { boss: 1, me: 1, phase: 1, st: enter ? 'entrance' : 'idle', f: 0, t: 0, i: 0, over: '', d: 10, hits: 0 };
  const go = s => { F.st = s; F.f = 0; };
  F.near = () => F.st === 'entrance' ? F.f > 200 : F.d === 10 && !(F.st === 'grab' && F.f > 30) && !(F.st === 'roar' && F.f > 38);
  F.step = df => { // returns what happened: ['play', clip] or ['hit', share]
    const ev = []; if (F.over) return ev; F.t += df; if (F.near()) F.boss = Math.max(0, F.boss - power * df / (SECONDS * 60)); const f0 = F.f; F.f += df;
    if (F.boss <= 0 && !HELD[F.st]) { F.over = 'win'; ev.push(['play', 'death']); return ev; }
    const a = ATK[F.st]; if (a) for (const [q, d] of a.hits) if (f0 < q && F.f >= q) { F.me = Math.max(0, F.me - d / power); F.hits++; ev.push(['hit', d / power]); }
    const end = a ? a.n : F.st === 'entrance' ? ENTER : GAP[F.phase]; if (F.me <= 0 && (!a || F.f >= end || !HELD[F.st])) { if (a && F.f < end) return ev; F.over = 'lose'; go('idle'); ev.push(['play', 'idle']); return ev; }
    if (F.f >= end) { if (F.st !== 'idle') { if (a) F.d = a.to; go('idle'); } else { if (F.phase === 1 && F.boss <= .5 && F.d === 10) { F.phase = 2; F.i = 0; } const o = ORDER[F.phase]; go(o[F.i++ % o.length]); } ev.push(['play', F.st]); }
    return ev; };
  return F;
}
