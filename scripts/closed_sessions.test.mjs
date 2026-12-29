// Exchange-holiday guard: scripts/closed_sessions.js and its client mirror
// _dropClosedSessions in template.html.
//
//   node scripts/closed_sessions.test.mjs     (exit 0 on pass, 1 on failure)
//
// Weekdays below were checked with Python datetime.
import { createRequire } from 'node:module';
import { loadTemplate, fn, region, harness } from './template_extract.mjs';
const { closedSessions, stripClosed, quietSessions } = createRequire(import.meta.url)('./closed_sessions.js');
const { check, done } = harness();
const TZ = 'Europe/London';
const at = iso => Date.parse(iso) / 1000;
// 08:00 London opens for the listed dates; the offset is written out.
const opens = (days, off = 'Z') => days.map(d => at(`${d}T08:00:00${off}`));
const eq = (a, b, l) => check(JSON.stringify(a) === JSON.stringify(b), l, JSON.stringify(a));

// The incident. Friday 25 and Monday 28 December 2026 were holidays.
const dec = opens(['2026-12-14','2026-12-15','2026-12-16','2026-12-17','2026-12-18','2026-12-21','2026-12-22','2026-12-23','2026-12-24']);
const now = at('2026-12-29T02:30:00Z');
eq(closedSessions([dec, dec, dec], TZ, now), ['2026-12-25','2026-12-28'], 'both Christmas holidays found, today not judged before the open');
eq(closedSessions([dec, null, null], TZ, now), [], 'one reference is not enough for a verdict');
eq(closedSessions([null, null, null], TZ, now), [], 'no references, no verdict');
eq(closedSessions([dec, [...dec, at('2026-12-28T08:00:00Z')], dec], TZ, now), ['2026-12-25'], 'any reference with a stamp keeps the date open');
eq(closedSessions([dec, dec], TZ, at('2026-12-28T09:59:00Z')), ['2026-12-25'], 'today is not judged before 10:00 London');
eq(closedSessions([dec, dec], TZ, at('2026-12-28T10:01:00Z')), ['2026-12-25','2026-12-28'], 'today is judged after 10:00 London');
// Year boundary: Friday 1 January 2027 closed, 31 December and 4 January open.
const ny = opens(['2026-12-29','2026-12-30','2026-12-31','2027-01-04']);
eq(closedSessions([ny, ny], TZ, at('2027-01-05T02:00:00Z')), ['2027-01-01'], 'year boundary');
// Month boundary under British Summer Time: Monday 31 August 2026 closed.
const aug = opens(['2026-08-27','2026-08-28','2026-09-01','2026-09-02'], '+01:00');
eq(closedSessions([aug, aug], TZ, at('2026-09-03T02:00:00Z')), ['2026-08-31'], 'month boundary, British Summer Time');

// The GDX.L payload of 29 December 2026.
const gdx = () => ({ price: 87.38, prevClose: 89.31, quoteTime: 1798473985, tz: TZ, history: [
  { d: 1798012800, c: 87.28, v: 79517 }, { d: 1798099200, c: 89.31, v: 23391 }, { d: 1798473985, c: 87.38, v: 27803 }] });
const closed = ['2026-12-25','2026-12-28'];
const e = gdx(); const gone = stripClosed(e, TZ, closed);
check(gone.length === 1 && e.history.length === 2 && e.price === 89.31 && e.prevClose === 87.28 && e.quoteTime === 1798099200, 'bake: holiday bar removed and quote returned to 24 December');
const f = gdx(); check(stripClosed(f, TZ, ['2026-12-25']).length === 0 && f.price === 87.38 && f.history.length === 3, 'bake: nothing changes when the date is open');

const src = loadTemplate();
const code = region(src, '// ─── Exchange-local session dates', '// Period return on the adjclose series') + '\n' + fn(src, '_dropClosedSessions');
const drop = new Function('CLOSED_SESSIONS', `${code}; return _dropClosedSessions;`)({ [TZ]: closed });
const c = drop(gdx(), 'GDX.L');
eq([c.price, c.prevClose, c.quoteTime, c.history], [e.price, e.prevClose, e.quoteTime, e.history], 'page agrees with the bake');
const next = gdx(); next.history.push({ d: at('2026-12-29T08:00:00Z'), c: 88 }); next.quoteTime = at('2026-12-29T10:00:00Z'); next.price = 88; next.prevClose = 87.38;
const n = drop(next, 'GDX.L');
check(n.price === 88 && n.history.length === 3 && n.history[2].c === 88 && n.prevClose === 89.31, 'page: the next real session keeps its live price, against the 24 December close');
const nb = { ...next, history: [...next.history] }; stripClosed(nb, TZ, closed);
check(nb.price === 88 && nb.prevClose === 89.31 && nb.history.length === 3, 'bake: the same on the next real session');
check(drop(gdx(), 'USDSGD=X').history.length === 3, 'page: FX crosses are left alone');
check(drop({ ...gdx(), tz: 'America/New_York' }, 'GDX').history.length === 3, 'page: other exchanges are left alone');
check(drop(null, 'GDX.L') === null, 'page: a failed fetch stays null');

// Hong Kong half-days. Closes are Yahoo's for 0700.HK, 0992.HK, 3010.HK and
// 2338.HK; rows are [date, close, volume].
const iso = b => new Date(b.d * 1000).toISOString().slice(0, 10);
const hk = rows => rows.map(([d, c, v]) => ({ d: at(`${d}T09:30:00+08:00`), c, v }));
const half = [
  hk([['2026-12-23', 360.6, 39753549], ['2026-12-24', 358.8, 0], ['2026-12-28', 351.8, 15691431]]),
  hk([['2026-12-23', 18.12, 65359182], ['2026-12-24', 18.92, 0], ['2026-12-28', 18.35, 38180110]]),
  hk([['2026-12-23', 74.4, 134664], ['2026-12-24', 75.14, 0]]),
];
eq(quietSessions(half, iso, 3), ['2026-12-24'], 'half-day kept: every name moved without volume');
const holiday = half.map(h => h.map(b => ({ ...b })));
holiday.forEach(h => { h[1].c = h[0].c; });
eq(quietSessions(holiday, iso, 3), [], 'filled holiday: every name repeats its last close');
eq(quietSessions([half[0], half[1], holiday[2]], iso, 3), [], 'two movers are not enough');
eq(quietSessions([...half, ...holiday], iso, 3), [], 'half the names moving is not enough');
eq(quietSessions([half[0].map(b => ({ ...b, p: true })), half[1], half[2]], iso, 3), [], 'a provisional bar does not count');
const eve = [100, 50, 10].map(p => hk([['2026-12-30', p, 9], ['2026-12-31', p * 1.01, 0], ['2027-01-04', p, 9]]));
eq(quietSessions(eve, iso, 3), ['2026-12-31'], 'year boundary: 31 December half-day kept');
const lunar = [100, 50, 10].map(p => hk([['2022-01-28', p, 9], ['2022-01-31', p * 0.99, 0], ['2022-02-04', p, 9]]));
eq(quietSessions(lunar, iso, 3), ['2022-01-31'], 'month boundary: Lunar New Year eve kept');
done();
