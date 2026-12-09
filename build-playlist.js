// Turns every song in audio/ into data/playlist.json, which the music box reads.
// Run: node build-playlist.js before you push (GitHub Pages has no build step)
// Name files "Artist - Title.mp3". Order and names you change in playlist.json are kept on re-run;
// new songs go to the end, deleted ones drop out.
// Add "modes": ["light"] or ["dark"] to a song to play it only in that theme ([] = hidden).
const fs = require('fs');
const path = require('path');

const AUDIO = /\.(mp3|m4a|ogg|wav)$/i;
const root = path.join(__dirname, 'audio');
const out = path.join(__dirname, 'data', 'playlist.json');

function build(oldList, files) {
    const songs = files.filter(f => AUDIO.test(f));
    const kept = oldList.filter(s => songs.includes(s.file));
    const added = songs.filter(f => !kept.some(s => s.file === f)).sort().map(file => {
        const name = file.replace(AUDIO, '');
        const dash = name.indexOf(' - ');
        return dash < 0 ? { file, artist: '', title: name } : { file, artist: name.slice(0, dash), title: name.slice(dash + 3) };
    });
    return [...kept, ...added];
}

if (require.main === module) {
    const files = fs.existsSync(root) ? fs.readdirSync(root) : [];
    let oldList = [];
    try { oldList = JSON.parse(fs.readFileSync(out, 'utf8')); } catch (e) { if (e.code !== 'ENOENT') throw e; }
    const list = build(oldList, files);
    fs.writeFileSync(out, JSON.stringify(list, null, 2) + '\n');
    console.log(list.map(s => `${s.artist} - ${s.title}`).join('\n') || 'no songs');
} else {
    module.exports = build;
}
