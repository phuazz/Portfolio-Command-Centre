// Exchange holidays read from reference shares.
//
// Yahoo sometimes publishes a price for a London ETF on a day the exchange was
// shut. On Monday 28 December 2026, the substitute Boxing Day holiday, GDX.L
// carried a bar of 87.38 against a last close of 89.31, with 27,803 shares of
// volume, and ISF.L carried one too. The session audit in build.js removes a
// holiday bar only when it has no volume and a flat price, so this one passed,
// and it also cast the vote that made the date look like a session.
//
// The largest shares on the exchange settle the question. A date is closed when
// every reference fetched carries no timestamp for it. The timestamp matters,
// not the close: a session that Yahoo drops keeps its timestamp and loses its
// values, so a feed fault is not mistaken for a holiday. Checked on 2026-12-29
// over two years of weekdays: the three London references lacked a timestamp on
// 18 dates, all of them London Stock Exchange holidays, and on no other.
//
// Only London is covered, because that is where the fault was seen. Another
// exchange is added by listing its references here, after the same check.
const CALENDAR_REFS = {
  'Europe/London': ['HSBA.L', 'AZN.L', 'VOD.L'],
};
const MIN_REFS = 2;          // fewer than this fetched: no verdict, audit unchanged
const LOOKBACK_DAYS = 21;    // calendar days policed, longer than any day window
const OPEN_BY_HOUR = 10;     // local hour by which every reference has printed

// Local calendar date and hour of an epoch second. Intl months are 1-indexed.
function localParts(sec, tz) {
  const o = {};
  const fmt = new Intl.DateTimeFormat('en-CA', { timeZone: tz, hourCycle: 'h23', year: 'numeric', month: '2-digit', day: '2-digit', hour: '2-digit' });
  for (const p of fmt.formatToParts(new Date(sec * 1000))) o[p.type] = p.value;
  return { date: `${o.year}-${o.month}-${o.day}`, hour: +o.hour };
}

// refStamps: one array of epoch seconds per reference (null where the fetch
// failed). nowSec: epoch seconds. Returns the closed weekdays, oldest first.
function closedSessions(refStamps, tz, nowSec) {
  const refs = refStamps.filter(s => Array.isArray(s) && s.length);
  if (refs.length < MIN_REFS) return [];
  const have = new Set();
  let first = '';
  for (const s of refs) {
    const dates = s.map(t => localParts(t, tz).date).sort();
    dates.forEach(d => have.add(d));
    if (dates[0] > first) first = dates[0];      // judge only dates every reference spans
  }
  const now = localParts(nowSec, tz);
  const out = [];
  const today = Date.parse(now.date + 'T00:00:00Z');
  for (let k = LOOKBACK_DAYS; k >= 0; k--) {
    const day = new Date(today - k * 86400000);  // UTC midnights: no daylight-saving step
    const iso = day.toISOString().slice(0, 10);
    const dow = day.getUTCDay();                 // 0 = Sunday, 6 = Saturday
    if (dow === 0 || dow === 6 || iso < first || have.has(iso)) continue;
    if (k === 0 && now.hour < OPEN_BY_HOUR) continue;   // may simply not have opened yet
    out.push(iso);
  }
  return out;
}

// Remove bars dated on a closed session, whatever their volume, and return the
// quote to the last real close when the quote itself was struck on one.
function stripClosed(entry, tz, closed) {
  if (!closed || !closed.length || !entry || !entry.history) return [];
  const shut = new Set(closed);
  const isShut = sec => sec != null && shut.has(localParts(sec, tz).date);
  // Every closed date is recent, so only the tail needs dating.
  const cut = Date.parse(closed[0] + 'T00:00:00Z') / 1000 - 86400;
  const gone = entry.history.filter(b => b.d >= cut && isShut(b.d));
  const kept = gone.length ? entry.history.filter(b => !gone.includes(b)) : entry.history;
  if ((gone.length || isShut(entry.quoteTime)) && kept.length >= 2) {
    entry.history = kept;
    entry.prevClose = kept[kept.length - 2].c;   // it may have been the holiday print
    if (isShut(entry.quoteTime)) {
      const last = kept[kept.length - 1];
      entry.price = last.c;
      entry.quoteTime = last.d;
    }
    return gone;
  }
  return [];
}

module.exports = { CALENDAR_REFS, closedSessions, stripClosed, localParts };
