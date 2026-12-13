// node --test
const test = require('node:test');
const assert = require('node:assert');
const { addPhotos, fileName, badAlbumName } = require('./upload.js');

test('new album: title from name, date from the dated file names', () => {
    const albums = addPhotos([], 'japan 27', [{ file: '2027-03-02_101500_1.jpg', caption: 'tokyo 🗼' }]);
    assert.deepStrictEqual(albums, [{ id: 'japan 27', title: 'japan 27', date: '2027-03', place: '',
        photos: [{ file: '2027-03-02_101500_1.jpg', caption: 'tokyo 🗼' }] }]);
});

test('existing album keeps its fields and captions, new photos are added sorted', () => {
    const old = [
        { id: 'uk', title: 'london', date: '2025-01', place: 'uk', cover: 'IMG_1.jpg', photos: [{ file: 'IMG_1.jpg', caption: 'hi' }] },
        { id: 'other', title: 'other', date: '2024-01', place: '', photos: [{ file: 'a.jpg', caption: '' }] },
    ];
    const albums = addPhotos(old, 'uk', [{ file: '2025-01-05_120000_1.jpg', caption: 'new' }]);
    assert.deepStrictEqual(albums, [
        { id: 'uk', title: 'london', date: '2025-01', place: 'uk', cover: 'IMG_1.jpg',
            photos: [{ file: '2025-01-05_120000_1.jpg', caption: 'new' }, { file: 'IMG_1.jpg', caption: 'hi' }] },
        old[1],
    ]);
});

test('fileName uses local date/time and never repeats a taken name', () => {
    const taken = new Set(['2026-12-13_090507_1.jpg']);
    const d = new Date(2026, 11, 13, 9, 5, 7);
    assert.strictEqual(fileName(d, 'jpg', taken), '2026-12-13_090507_2.jpg');
    assert.strictEqual(fileName(d, 'jpg', taken), '2026-12-13_090507_3.jpg');
    assert.strictEqual(fileName(d, 'mov', taken), '2026-12-13_090507_1.mov');
});

test('album names that would escape photos/ or are empty are rejected', () => {
    for (const bad of ['', '   ', 'a/b', 'a\\b', '..', '.hidden', 'x'.repeat(61)]) assert.ok(badAlbumName(bad), bad);
    for (const ok of ['uk 26', 'miku expo-ldn 26', 'café ☕']) assert.strictEqual(badAlbumName(ok), '', ok);
});
