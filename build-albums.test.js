// node --test
const test = require('node:test');
const assert = require('node:assert');
const build = require('./build-albums.js');

test('new folder becomes an album, date read from filenames, non-media skipped', () => {
    const [a] = build([], [{ name: 'uk 26', files: ['b.mp4', 'fxn_2026-11-14_x.jpg', 'notes.txt'] }]);
    assert.deepStrictEqual(a, {
        id: 'uk 26', title: 'uk 26', date: '2026-11', place: '',
        photos: [{ file: 'b.mp4', caption: '' }, { file: 'fxn_2026-11-14_x.jpg', caption: '' }],
    });
});

test('re-run keeps typed captions/place/cover, drops removed files and empty folders', () => {
    const old = [{ id: 'uk', title: 'london', date: '2025-01', place: 'uk', cover: 'gone.jpg',
        photos: [{ file: 'a.jpg', caption: 'hi' }, { file: 'gone.jpg', caption: 'x' }] }];
    const albums = build(old, [{ name: 'uk', files: ['a.jpg', 'new.gif'] }, { name: 'empty', files: [] }]);
    assert.deepStrictEqual(albums, [{ id: 'uk', title: 'london', date: '2025-01', place: 'uk',
        photos: [{ file: 'a.jpg', caption: 'hi' }, { file: 'new.gif', caption: '' }] }]);
});
