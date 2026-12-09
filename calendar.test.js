// node --test
const test = require('node:test');
const assert = require('node:assert');
const busyDays = require('./calendar.js');

// december 2026; times without a zone are read as local time, so this passes in any time zone
const dec = items => [...busyDays(items, 2026, 11)];

test('all-day end date is exclusive', () => {
    assert.deepStrictEqual(dec([{ start: { date: '2026-12-10' }, end: { date: '2026-12-13' } }]), [10, 11, 12]);
});

test('timed and zero-length events mark their start day', () => {
    assert.deepStrictEqual(dec([{ start: { dateTime: '2026-12-05T10:00:00' }, end: { dateTime: '2026-12-05T11:00:00' } }]), [5]);
    assert.deepStrictEqual(dec([{ start: { dateTime: '2026-12-07T10:00:00' }, end: { dateTime: '2026-12-07T10:00:00' } }]), [7]);
});

test('events crossing into or out of the month keep only this month\'s days', () => {
    assert.deepStrictEqual(dec([{ start: { date: '2026-11-29' }, end: { date: '2026-12-03' } }]), [1, 2]);
    assert.deepStrictEqual(dec([{ start: { date: '2026-12-31' }, end: { date: '2027-01-02' } }]), [31]);
});
