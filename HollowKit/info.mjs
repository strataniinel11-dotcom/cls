// node info.mjs <Creature>/preview/moves.js : hitboxes, freeze frames and shakes as data for the spec
const m = (await import('file://' + process.argv[2])).default, F = (v, a, b) => typeof v === 'function' ? [+v(a).toFixed(1), +v(b).toFixed(1)] : typeof v === 'number' ? +v.toFixed(2) : v, o = {};
for (const [k, l] of Object.entries(m.hb)) o[k] = l.map(([a, b, kd, ...p]) => [a, b, kd, ...p.map(v => kd === 'fn' ? 0 : F(v, a, b))]); console.log(JSON.stringify({ hb: o, stop: m.stop, shake: m.shake }));
