// Freeze one calendar year of the dashboard into reviews/<year>_year-record/.
//
//   node scripts/year_record.mjs 2026 provisional
//   node scripts/year_record.mjs 2026 final
//
// Every figure comes from the functions in docs/index.html, run in headless
// Chrome against the published prices and this checkout's book and trades. Nothing is recalculated here. To
// keep the result the same whenever it is run, the input is cut at the last
// session of the year: later bars and later trades are removed, prices are set
// to the last close left, adjusted closes are rescaled so that the last bar
// has adjusted = raw (a later dividend would otherwise lower the whole year),
// and the clock is pinned to the US close on 31 December.
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import http from 'node:http';
import { spawn, execFileSync } from 'node:child_process';
import { fileURLToPath } from 'node:url';

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const LIVE = 'https://phuazz.github.io/Portfolio-Command-Centre/data/';
const CHROME = process.env.CHROME || 'C:/Program Files/Google/Chrome/Application/chrome.exe';

// ISO date of a bar in its own exchange timezone. An ASX session opens on the
// previous UTC date, so the UTC date is wrong for it.
export function barDate(d, tz) {
  return new Intl.DateTimeFormat('en-CA', { timeZone: tz || 'UTC', year: 'numeric', month: '2-digit', day: '2-digit' }).format(new Date(d * 1000));
}

// Cut one feed entry at the cutoff date (inclusive).
export function cutSeries(entry, cutoff) {
  if (!entry || !Array.isArray(entry.history)) return entry;
  const h = entry.history.filter(b => barDate(b.d, entry.tz) <= cutoff).map(b => ({ ...b }));
  if (!h.length) return { ...entry, history: h };
  const last = h[h.length - 1];
  const k = last.ac ? last.c / last.ac : 1;
  if (Math.abs(k - 1) > 1e-9) for (const b of h) if (b.ac != null) b.ac *= k;
  const prev = h.length > 1 ? h[h.length - 2].c : last.c;
  return { ...entry, history: h, price: last.c, prevClose: prev, quoteTime: last.d };
}

// Runs in the page. Returns plain data only.
function collect(year) {
  const ps = state.positions, start = year + '-01-01';
  const R = v => (typeof v === 'number' && isFinite(v)) ? +v.toFixed(6) : v;
  const A = calcYtdAttribution(ps, TRADES_YTD);
  const C = getEquityCurve(ps, TRADES_YTD, start);
  const T = calcTwrr(ps, TRADES_YTD, start);
  const B = buildDailyBook(ps, TRADES_YTD);
  const bench = {};
  for (const s of ['BLEND', ...Object.keys(BENCHMARK_DEFS)]) {
    const b = getBenchmarkCurve(ps, s, start, C.anchorDate);
    if (b) bench[s] = { name: b.name, dates: b.dates, cumReturn: b.cumReturn.map(R), endReturn: R(b.endReturn) };
  }
  const H = calcBetaHistory(C, getBenchmarkCurve(ps, 'BLEND', start, C.anchorDate));
  const plain = o => Object.fromEntries(Object.entries(o).filter(([, v]) => v == null || typeof v !== 'object').map(([k, v]) => [k, R(v)]));
  const adj = {};
  for (const [tk, row] of Object.entries(B.closeRows)) adj[tk] = row.map(R);
  return {
    headline: document.getElementById('headlineSent')?.textContent || null,
    kpiText: [...document.querySelectorAll('.kpi, .kpi-card')].map(e => e.innerText.replace(/\s+/g, ' ')),
    totalValueSGD: R(state.totalValueSGD),
    attribution: {
      ...plain(A), flags: A.flags,
      rows: A.rows.map(r => ({ ticker: r.pos.ticker, name: securityName(r.pos.ticker), account: LEDGER_BOOK.meta[r.pos.ticker]?.account || 'Brokerage', ccy: r.pos.ccy, ...plain(r) })),
      themes: A.themes.map(plain),
    },
    curve: Object.fromEntries(Object.entries(C).map(([k, v]) => [k, Array.isArray(v) ? v.map(R) : v])),
    equityTwrr: plain(T),
    benchmarks: bench,
    beta: H && { dates: H.dates, beta: H.beta.map(R), unexplained: H.unexplained.map(R) },
    positions: ps.map(p => plain(Object.fromEntries(['ticker', 'name', 'account', 'type', 'theme', 'exchange', 'ccy', 'qty', 'costedQty', 'avgPrice', 'invested', 'mktPrice', 'fxRate', 'mktValueSGD', 'availLTV'].map(k => [k, p[k] ?? (k === 'account' ? 'Brokerage' : null)])))),
    fx: { ...FX },
    adjClose: { dates: B.dates, rows: adj },
    equityValue: B.navRow.map(R), equityFlows: B.cfRow.map(R),
  };
}

async function main(year, status) {
  if (!/^\d{4}$/.test(year || '') || !['provisional', 'final'].includes(status)) throw new Error('usage: node scripts/year_record.mjs <year> provisional|final');
  const cutoff = `${year}-12-31`;
  const data = {};
  for (const f of ['book.json', 'trades.json', 'theses.json']) data[f] = JSON.parse(fs.readFileSync(path.join(ROOT, f), 'utf8'));
  for (const f of ['history.json', 'fx.json', 'meta.json']) {
    const r = await fetch(`${LIVE}${f}?cb=${Date.now()}`);
    if (!r.ok) throw new Error(`${f}: HTTP ${r.status}`);
    data[f] = await r.json();
  }
  if (data['book.json'].epoch !== `${year}-01-01`) throw new Error(`book.json epoch is ${data['book.json'].epoch}, not ${year}-01-01`);
  const raw = {};
  for (const f of ['history.json', 'fx.json']) for (const k of Object.keys(data[f])) {
    data[f][k] = cutSeries(data[f][k], cutoff);
    const h = data[f][k].history || [], e = h[h.length - 1];
    if (e) raw[k] = { date: barDate(e.d, data[f][k].tz), close: e.c, rebuilt: !!e.r, provisional: !!e.p };
  }
  const allTrades = data['trades.json'];
  data['trades.json'] = allTrades.filter(t => t.d <= cutoff);

  // Month index is 0-based in Date.UTC: 11 is December. 21:00 UTC is the US close.
  const pin = Date.UTC(+year, 11, 31, 21, 5);
  const head = `<script>localStorage.setItem('pccAutoRefresh','off');(()=>{const D=Date,t=${pin};window.Date=class extends D{constructor(...a){a.length?super(...a):super(t)}static now(){return t}};})()</script>`;
  const tail = `<script>window.addEventListener('error',e=>fetch('/fail',{method:'POST',body:String(e.message)}));(async()=>{const go=${collect};for(let i=0;i<400;i++){if(typeof state!=='undefined'&&state.positions&&state.positions.length&&state.totalValueSGD)break;await new Promise(r=>setTimeout(r,100));}await new Promise(r=>setTimeout(r,1500));try{await fetch('/out',{method:'POST',body:JSON.stringify(go('${year}'))});}catch(e){await fetch('/fail',{method:'POST',body:String(e.stack)});}})()</script>`;
  const html = fs.readFileSync(path.join(ROOT, 'docs/index.html'), 'utf8').replace(/<head>/i, m => m + head).replace(/<\/body>(?![\s\S]*<\/body>)/i, () => tail + '</body>');

  const profile = fs.mkdtempSync(path.join(os.tmpdir(), 'year-record-'));
  let chrome, server, timer;
  const out = await new Promise((resolve, reject) => {
    server = http.createServer((q, s) => {
      const p = new URL(q.url, 'http://x').pathname;
      if (q.method === 'POST') {
        const parts = []; q.on('data', c => parts.push(c));
        q.on('end', () => { s.end(); const b = Buffer.concat(parts).toString('utf8'); p === '/out' ? resolve(JSON.parse(b)) : reject(new Error('page: ' + b)); });
      } else if (p === '/' || p === '/index.html') { s.setHeader('content-type', 'text/html; charset=utf-8'); s.end(html); }
      else if (data[path.basename(p)]) { s.setHeader('content-type', 'application/json'); s.end(JSON.stringify(data[path.basename(p)])); }
      else { s.statusCode = 404; s.end(); }
    }).listen(0, '127.0.0.1', () => {
      chrome = spawn(CHROME, ['--headless=new', '--disable-gpu', '--no-first-run', `--user-data-dir=${profile}`, `http://127.0.0.1:${server.address().port}/`], { stdio: 'ignore' });
      chrome.on('error', reject);
      timer = setTimeout(() => reject(new Error('timed out after 90 seconds')), 90000);
    });
  }).finally(() => { clearTimeout(timer); chrome && chrome.kill(); server.closeAllConnections(); server.close(); });
  try { fs.rmSync(profile, { recursive: true, force: true, maxRetries: 10, retryDelay: 200 }); } catch { /* Chrome can hold its profile for a moment */ }

  const meta = data['meta.json'];
  const inYear = d => d >= `${year}-01-01` && d <= cutoff;
  const record = {
    year: +year, status, cutoff, priceBuild: meta.generatedAt,
    codeCommit: execFileSync('git', ['rev-parse', 'HEAD'], { cwd: ROOT, encoding: 'utf8' }).trim(),
    tradesInYear: data['trades.json'].length, tradesAfterCutoffExcluded: allTrades.length - data['trades.json'].length,
    unofficialBars: (meta.recoveredBars || []).filter(b => inYear(b.date)), dataGaps: meta.dataGaps,
    lastBars: raw, ...out,
  };
  const dir = path.join(ROOT, 'reviews', `${year}_year-record`);
  fs.mkdirSync(dir, { recursive: true });
  const { adjClose, curve, equityValue, equityFlows, beta, benchmarks, ...summary } = record;
  summary.benchmarks = Object.fromEntries(Object.entries(benchmarks).map(([k, v]) => [k, { name: v.name, endReturn: v.endReturn }]));
  summary.curve = Object.fromEntries(Object.entries(curve).filter(([, v]) => !Array.isArray(v)));
  fs.writeFileSync(path.join(dir, `${year}_year-record.json`), JSON.stringify(summary, null, 1) + '\n');
  const at = (s, d) => { let v = null; for (let i = 0; i < s.dates.length && s.dates[i] <= d; i++) v = s.cumReturn[i]; return v; };
  const bk = Object.keys(benchmarks), csv = rows => rows.map(r => r.map(x => x == null ? '' : x).join(',')).join('\n') + '\n';
  fs.writeFileSync(path.join(dir, `${year}_daily.csv`), csv([
    ['date', 'book_value_sgd', 'book_cum_return_pct', 'book_drawdown_pct', 'equity_value_sgd', 'net_purchases_sgd', 'beta_60', ...bk.map(k => `${k.toLowerCase()}_cum_return_pct`)],
    ...curve.dates.map((d, i) => { const j = adjClose.dates.indexOf(d); return [d, curve.nav[i], curve.cumReturn[i], curve.drawdown[i], equityValue[j], equityFlows[j], beta ? beta.beta[beta.dates.indexOf(d)] : null, ...bk.map(k => at(benchmarks[k], d))]; }),
  ]));
  const tks = Object.keys(adjClose.rows).sort();
  fs.writeFileSync(path.join(dir, `${year}_adjusted-closes.csv`), csv([['date', ...tks], ...adjClose.dates.map((d, i) => [d, ...tks.map(t => adjClose.rows[t][i])])]));
  console.log(`${status} record written to ${dir}`);
}

if (process.argv[1] && path.resolve(process.argv[1]) === fileURLToPath(import.meta.url)) {
  main(process.argv[2], process.argv[3]).then(() => process.exit(0), e => { console.error(e.message); process.exit(1); });
}
