// Tests for calcBetaHistory (Risk Analysis tab), run on the shipped source.
//   node scripts/beta_history.test.mjs
import { loadTemplate, fn, line, harness } from './template_extract.mjs';
const src = loadTemplate();
const calc = new Function(`${line(src, 'const BETA_STEP')}\n${fn(src, 'calcBetaHistory')}\nreturn calcBetaHistory;`)();
const { check, close, done } = harness();

// Session labels crossing a month end and a year end (JavaScript Date.UTC
// months are 0-indexed: 10 = November).
const N = 140, dates = [];
for (let i = 0; i < N; i++) dates.push(new Date(Date.UTC(2025, 10, 3 + i)).toISOString().slice(0, 10));
const m = [], r = i => 0.01 * Math.sin(i * 1.7) + 0.006 * Math.cos(i * 0.31);
let s = 0; for (let i = 0; i < N; i++) { if (i) s += r(i); m.push(s); }
const pct = a => a.map(x => (Math.exp(x) - 1) * 100);
const bench = { dates, cumReturn: pct(m) };

let h = calc({ dates, cumReturn: pct(m.map(x => 1.3 * x)) }, bench);
check(dates.includes('2025-11-30') && dates.includes('2025-12-31') && dates.includes('2026-01-01'), 'axis crosses a month end and a year end');
check(h.beta.findIndex(v => v != null) === 62, 'first beta needs 60 full 3-session returns', String(h.beta.findIndex(v => v != null)));
close(h.beta[N - 1], 1.3, 1e-9, 'beta of a 1.3x book is 1.3');
check(h.unexplained.findIndex(v => v != null) === 94, 'unexplained needs three 30-session sums after the first beta', String(h.unexplained.findIndex(v => v != null)));
close(h.unexplained[N - 1], 0, 1e-9, 'a pure-beta book has nothing unexplained');

h = calc({ dates, cumReturn: pct(m.map((x, i) => x - 0.001 * i)) }, bench);
close(h.beta[N - 1], 1, 1e-9, 'a steady drag leaves beta at 1');
close(h.unexplained[N - 1], -3, 1e-9, 'a 0.1-point daily drag reads -3.0 over 30 sessions');

// A shock on the last day must not change the beta it is judged against.
const shocked = m.slice(); shocked[N - 1] -= 0.05;
h = calc({ dates, cumReturn: pct(shocked) }, bench);
close(h.unexplained[N - 1], -5 / 3, 1e-9, 'beta is lagged one session; a one-day gap shows at a third');

// The book records a move one session before the benchmark, 29 sessions back:
// the daily gap and its reversal must not jump the line as they leave.
const early = m.slice(); early[N - 31] -= 0.03;
h = calc({ dates, cumReturn: pct(early) }, bench);
check(Math.abs(h.unexplained[N - 1] - h.unexplained[N - 2]) < 1.2, 'a one-session timing gap does not jump the line', String(h.unexplained[N - 1] - h.unexplained[N - 2]));

// Benchmark holiday: its last close carries forward, never a later one.
const cut = dates.indexOf('2026-01-01');
const hol = { dates: dates.filter((_, i) => i !== cut), cumReturn: bench.cumReturn.filter((_, i) => i !== cut) };
h = calc({ dates, cumReturn: pct(m) }, hol);
check(h.beta[N - 1] != null && Math.abs(h.beta[N - 1] - 1) < 0.1, 'a benchmark holiday carries the previous close');
check(calc({ dates: dates.slice(0, 50), cumReturn: pct(m.slice(0, 50)) }, bench).beta.every(v => v == null), 'short history plots nothing');
check(calc(null, bench) === null && calc({ dates, cumReturn: pct(m) }, null) === null, 'missing inputs return null');
done();
