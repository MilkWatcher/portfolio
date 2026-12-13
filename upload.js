// Phone upload page (upload.html). Security is the GitHub token, not the page being hidden:
// anyone can load this, but without a token every write is refused by GitHub.
// The helpers at the top are tested in upload.test.js; main() only runs in a browser.
const buildAlbums = typeof module !== 'undefined' ? require('./build-albums.js') : build;

// Same merge as running build-albums.js, so a later run from the laptop changes nothing.
function addPhotos(albums, albumId, uploads) {
    const old = albums.some(a => a.id === albumId) ? albums : [...albums, { id: albumId, photos: [] }];
    const next = old.map(a => a.id === albumId ? { ...a, photos: [...a.photos, ...uploads] } : a);
    return buildAlbums(next, next.map(a => ({ name: a.id, files: a.photos.map(p => p.file) })));
}

// iOS names every picked photo image.jpg, so name by date and bump _n until unused.
function fileName(date, ext, taken) {
    const p = n => String(n).padStart(2, '0');
    const base = `${date.getFullYear()}-${p(date.getMonth() + 1)}-${p(date.getDate())}_${p(date.getHours())}${p(date.getMinutes())}${p(date.getSeconds())}`;
    for (let n = 1; ; n++) {
        const name = `${base}_${n}.${ext}`;
        if (!taken.has(name)) { taken.add(name); return name; }
    }
}

function badAlbumName(name) {
    const n = name.trim();
    if (!n) return 'give the new album a name';
    if (n.length > 60) return 'album name is too long (60 characters max)';
    if (/[/\\\x00-\x1f]/.test(n) || n.startsWith('.')) return 'album name can\'t contain / or \\ or start with a dot';
    return '';
}

function main() {
    const API = 'https://api.github.com/repos/MilkWatcher/portfolio';
    const MAX = 50 * 1024 * 1024; // GitHub refuses blobs near 100 MB; base64 makes them a third bigger
    const SIDE = 1600;
    const $ = id => document.getElementById(id);
    let token = '';
    let picks = []; // { file, skip, caption: <input>, status: <span> }

    const say = (text, ok) => { $('msg').textContent = text; $('msg').className = ok ? 'ok' : 'err'; };

    async function gh(path, opts = {}) {
        const res = await fetch(API + path, {
            ...opts, cache: 'no-store',
            headers: { Authorization: `Bearer ${token}`, Accept: 'application/vnd.github+json', 'X-GitHub-Api-Version': '2022-11-28' },
        });
        if (res.ok) return res.json();
        const err = new Error(
            res.status === 401 ? 'GitHub rejected the token: it is wrong or has expired' :
            res.status === 403 || res.status === 404 ? 'this token can\'t write to the portfolio repo: give it Contents read and write on MilkWatcher/portfolio' :
            `GitHub said ${res.status}: ${(await res.json().catch(() => ({}))).message || res.statusText}`);
        err.status = res.status;
        throw err;
    }
    const post = (path, body, method = 'POST') => gh(path, { method, body: JSON.stringify(body) });

    const fromBase64 = b64 => new TextDecoder().decode(Uint8Array.from(atob(b64.replace(/\s/g, '')), c => c.charCodeAt(0)));
    const toBase64 = blob => new Promise((ok, no) => {
        const r = new FileReader();
        r.onload = () => ok(r.result.slice(r.result.indexOf(',') + 1));
        r.onerror = () => no(r.error);
        r.readAsDataURL(blob);
    });

    // albums.json read at the exact commit we will build on, so the merge never drops a newer edit
    async function load() {
        const sha = (await gh('/git/ref/heads/main')).object.sha;
        const file = await gh(`/contents/data/albums.json?ref=${sha}`);
        return { sha, albums: JSON.parse(fromBase64(file.content)) };
    }

    function showAlbums(albums, selected) {
        const sel = $('album');
        sel.replaceChildren(...[...albums].sort((a, b) => (b.date || '').localeCompare(a.date || ''))
            .map(a => new Option(`${a.title} (${a.photos.length})`, a.id)), new Option('+ new album', ''));
        sel.value = selected ?? sel.options[0].value;
        sel.dispatchEvent(new Event('change'));
    }

    // GIFs and videos go up unchanged; photos (HEIC included) are redrawn as a 1600px JPEG
    const keptAsIs = f => f.type === 'image/gif' || f.type.startsWith('video/');
    async function prepare(file) {
        const ext = (file.name.match(/\.(\w+)$/) || ['', 'bin'])[1].toLowerCase();
        if (keptAsIs(file)) return { blob: file, ext };
        const url = URL.createObjectURL(file);
        try {
            const img = new Image();
            img.src = url;
            await img.decode().catch(() => { throw new Error(`couldn't read ${file.name}`); });
            const k = Math.min(1, SIDE / Math.max(img.naturalWidth, img.naturalHeight));
            const c = document.createElement('canvas');
            c.width = Math.round(img.naturalWidth * k);
            c.height = Math.round(img.naturalHeight * k);
            c.getContext('2d').drawImage(img, 0, 0, c.width, c.height);
            const blob = await new Promise(ok => c.toBlob(ok, 'image/jpeg', 0.85));
            if (!blob) throw new Error(`couldn't shrink ${file.name}`);
            return { blob, ext: 'jpg' };
        } finally {
            URL.revokeObjectURL(url);
        }
    }

    function showPicks(files) {
        picks.forEach(p => URL.revokeObjectURL(p.url));
        picks = [...files].map(file => {
            const media = file.type.startsWith('video/') || file.type === 'image/gif' || file.type.startsWith('image/') || !file.type;
            const skip = !media ? 'not a photo or video' :
                keptAsIs(file) && !buildAlbums.MEDIA.test(file.name) ? 'this file type won\'t play on the site' :
                keptAsIs(file) && file.size > MAX ? 'over 50 MB, too big' : '';
            const url = URL.createObjectURL(file);
            const thumb = document.createElement(file.type.startsWith('video/') ? 'video' : 'img');
            Object.assign(thumb, { src: url, alt: '', muted: true, playsInline: true, preload: 'metadata' });
            const caption = Object.assign(document.createElement('input'), { placeholder: 'caption (optional)', disabled: !!skip, maxLength: 200 });
            caption.setAttribute('aria-label', `caption for ${file.name}`);
            const status = Object.assign(document.createElement('span'), { className: skip ? 'err' : 'muted', textContent: skip || 'ready' });
            const cell = document.createElement('div');
            cell.className = 'cell';
            cell.append(thumb, caption, status);
            return { file, skip, url, cell, caption, status };
        });
        $('picks').replaceChildren(...picks.map(p => p.cell));
    }

    async function upload() {
        const albumId = ($('album').value || $('newname').value).trim();
        const bad = $('album').value ? '' : badAlbumName(albumId);
        if (bad) return say(bad);
        const todo = picks.filter(p => !p.skip);
        if (!todo.length) return say('pick some photos first');
        $('send').disabled = true;
        say('uploading, keep this page open…', true);
        try {
            const { sha, albums } = await load();
            const taken = new Set((albums.find(a => a.id === albumId) || { photos: [] }).photos.map(p => p.file));
            const tree = [];
            const uploads = [];
            for (const p of todo) {
                p.status.textContent = 'shrinking…';
                const { blob, ext } = await prepare(p.file);
                const name = fileName(new Date(p.file.lastModified || Date.now()), ext, taken);
                p.status.textContent = 'uploading…';
                const { sha: blobSha } = await post('/git/blobs', { content: await toBase64(blob), encoding: 'base64' });
                tree.push({ path: `photos/${albumId}/${name}`, mode: '100644', type: 'blob', sha: blobSha });
                uploads.push({ file: name, caption: p.caption.value.trim() });
                p.status.textContent = 'sent';
            }
            const json = JSON.stringify(addPhotos(albums, albumId, uploads), null, 2) + '\n';
            tree.push({ path: 'data/albums.json', mode: '100644', type: 'blob', content: json });
            const base = await gh(`/git/commits/${sha}`);
            const newTree = await post('/git/trees', { base_tree: base.tree.sha, tree });
            const commit = await post('/git/commits', {
                message: `add ${uploads.length} ${uploads.length === 1 ? 'photo' : 'photos'} to ${albumId} (from phone)`,
                tree: newTree.sha, parents: [sha],
            });
            // force: false, so a push made meanwhile (e.g. from the laptop) is never overwritten
            await post('/git/refs/heads/main', { sha: commit.sha, force: false }, 'PATCH').catch(err => {
                throw err.status === 422 ? new Error('the site changed while you were uploading (a push from somewhere else?). Nothing was saved. Tap upload again.') : err;
            });
            showPicks([]);
            $('files').value = '';
            showAlbums(JSON.parse(json), albumId);
            say(`done: ${uploads.length} added to ${albumId}. The site updates in about a minute.`, true);
        } catch (err) {
            say(err.message);
        } finally {
            $('send').disabled = false;
        }
    }

    $('login').addEventListener('submit', async e => {
        e.preventDefault();
        token = $('token').value.trim();
        say('checking token…', true);
        try {
            showAlbums((await load()).albums);
            $('login').hidden = true;
            $('up').hidden = false;
            say('');
        } catch (err) {
            token = '';
            say(err.message);
        }
    });
    $('album').addEventListener('change', () => { $('newrow').hidden = !!$('album').value; });
    $('files').addEventListener('change', () => showPicks($('files').files));
    $('up').addEventListener('submit', e => { e.preventDefault(); upload(); });
}

if (typeof module !== 'undefined') module.exports = { addPhotos, fileName, badAlbumName };
else if (window.top !== window.self) document.body.textContent = 'open this page directly'; // no framing (clickjacking)
else main();
