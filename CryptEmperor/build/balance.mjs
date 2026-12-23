// Standing still and attacking at four powers. node balance.mjs
import { makeFight, ATK } from '../preview/balance.js';
const want = { .5: 'must lose', .75: 'must win, only just', 1: 'about 40 s, about half health left', 2: 'about 20 s, almost 90% left' };
for (const p of [.5, .75, 1, 1.5, 2, 5, 50]) { const F = makeFight(p); while (!F.over) F.step(1); console.log(`power ${p}x`.padEnd(12), F.over.padEnd(5), (F.t / 60).toFixed(1).padStart(5) + ' s', 'health left ' + (F.me * 100).toFixed(0) + '%', 'boss left ' + (F.boss * 100).toFixed(0) + '%', '  ' + (want[p] || '')); }
console.log('hardest single attack at recommended power:', Math.max(...Object.values(ATK).map(a => a.hits.reduce((s, h) => s + h[1], 0))) * 100 + '% of health');
