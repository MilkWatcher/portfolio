// Turns every folder in photos/ into an album in data/albums.json.
// Run: node build-albums.js before you push (GitHub Pages has no build step)
// Captions, place, date and cover you type into albums.json are kept on re-run.
// upload.html also loads this file in the browser, where build is a global.
const MEDIA = /\.(jpe?g|png|gif|webp|mp4|webm|mov)$/i;

function build(oldAlbums, folders) {
    const old = Object.fromEntries(oldAlbums.map(a => [a.id, a]));
    return folders.map(({ name, files }) => {
        const prev = old[name] || {};
        const caps = Object.fromEntries((prev.photos || []).map(p => [p.file, p.caption]));
        const media = files.filter(f => MEDIA.test(f)).sort();
        const dated = media.join(' ').match(/(20\d\d)-(\d\d)/); // e.g. fxn_2026-11-14_...
        return {
            id: name,
            title: prev.title || name,
            date: prev.date || (dated ? `${dated[1]}-${dated[2]}` : ''),
            place: prev.place || '',
            ...(prev.cover && media.includes(prev.cover) ? { cover: prev.cover } : {}),
            photos: media.map(file => ({ file, caption: caps[file] || '' })),
        };
    }).filter(a => a.photos.length);
}
build.MEDIA = MEDIA;

if (typeof module === 'undefined') {
    // browser: nothing to run
} else if (require.main === module) {
    const fs = require('fs');
    const path = require('path');
    const root = path.join(__dirname, 'photos');
    const out = path.join(__dirname, 'data', 'albums.json');
    const folders = fs.readdirSync(root, { withFileTypes: true })
        .filter(d => d.isDirectory())
        .map(d => ({ name: d.name, files: fs.readdirSync(path.join(root, d.name)) }));
    let oldAlbums = [];
    try { oldAlbums = JSON.parse(fs.readFileSync(out, 'utf8')); } catch (e) { if (e.code !== 'ENOENT') throw e; }
    const albums = build(oldAlbums, folders);
    fs.writeFileSync(out, JSON.stringify(albums, null, 2) + '\n');
    console.log(albums.map(a => `${a.id}: ${a.photos.length} files`).join('\n') || 'no albums');
} else {
    module.exports = build;
}
