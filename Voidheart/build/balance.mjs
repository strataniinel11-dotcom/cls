// plays the whole fight at different power, with the same file the preview uses, at two frame rates
import { makeFight, ORDER, ATK } from '../preview/balance.js'; let bad = 0;
for (const df of [1, 60 / 144]) for (const p of [.5, .75, 1, 2]) { const F = makeFight(p), S = {}; let last = 10; while (!F.over && F.t < 60 * 300) for (const e of F.step(df)) if (e[0] === 'play' && ATK[e[1]]) { S[e[1]] = (S[e[1]] || 0) + 1; if (ATK[e[1]].from !== F.d) { bad++; console.log('distance wrong', e[1], F.d); } }
  console.log(`power ${p}  ${F.over}  ${(F.t / 60).toFixed(1)} s  health left ${(F.me * 100).toFixed(0)}%  boss ${(F.boss * 100).toFixed(0)}%  hits ${F.hits}`, JSON.stringify(S)); if ((p < .7) !== (F.over === 'lose')) { bad++; console.log('WRONG RESULT'); } }
process.exit(bad ? 1 : 0);
