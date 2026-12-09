// node --test
const test = require('node:test');
const assert = require('node:assert');
const build = require('./build-playlist.js');

test('songs read "Artist - Title" from the file name, non-audio skipped', () => {
    assert.deepStrictEqual(build([], ['b - two - remix.mp3', 'cover.jpg', 'a - one.m4a', 'no dash.mp3']), [
        { file: 'a - one.m4a', artist: 'a', title: 'one' },
        { file: 'b - two - remix.mp3', artist: 'b', title: 'two - remix' },
        { file: 'no dash.mp3', artist: '', title: 'no dash' },
    ]);
});

test('re-run keeps typed order and names, appends new songs, drops removed ones', () => {
    const old = [{ file: 'z - last.mp3', artist: 'Z', title: 'fixed name' }, { file: 'gone.mp3', artist: '', title: 'gone' }];
    assert.deepStrictEqual(build(old, ['a - new.mp3', 'z - last.mp3']), [
        { file: 'z - last.mp3', artist: 'Z', title: 'fixed name' },
        { file: 'a - new.mp3', artist: 'a', title: 'new' },
    ]);
});
