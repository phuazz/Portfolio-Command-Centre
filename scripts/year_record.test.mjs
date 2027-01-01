// node --test scripts/year_record.test.mjs
import test from 'node:test';
import assert from 'node:assert/strict';
import { barDate, cutSeries } from './year_record.mjs';

// Date.UTC months are 0-indexed: 11 is December, 0 is January.
const s = (...a) => Date.UTC(...a) / 1000;

test('year boundary: a New York session on 31 December stays in, 4 January goes', () => {
  const e = { tz: 'America/New_York', price: 9, history: [
    { d: s(2026, 11, 30, 14, 30), c: 10, ac: 10 }, { d: s(2026, 11, 31, 14, 30), c: 11, ac: 11 }, { d: s(2027, 0, 4, 14, 30), c: 9, ac: 9 }] };
  const r = cutSeries(e, '2026-12-31');
  assert.equal(r.history.length, 2); assert.equal(r.price, 11); assert.equal(r.prevClose, 10);
  assert.equal(e.history.length, 3);
});
test('month boundary: a Sydney open is dated in Sydney, not UTC', () => {
  assert.equal(barDate(s(2026, 10, 30, 23, 0), 'Australia/Sydney'), '2026-12-01');
  assert.equal(barDate(s(2026, 10, 30, 23, 0), 'UTC'), '2026-11-30');
});
test('a later dividend does not change the frozen year', () => {
  const e = { tz: 'UTC', history: [{ d: s(2026, 11, 30), c: 10, ac: 9.5 }, { d: s(2026, 11, 31), c: 12, ac: 11.4 }, { d: s(2027, 0, 4), c: 12, ac: 12 }] };
  const h = cutSeries(e, '2026-12-31').history;
  assert.ok(Math.abs(h[1].ac - 12) < 1e-9); assert.ok(Math.abs(h[0].ac - 10) < 1e-9);
});
