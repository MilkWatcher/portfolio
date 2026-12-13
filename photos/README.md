# trip photos

Each folder in here is one album: `photos/uk 26/IMG_1566.jpg`. The folder name is the album title.

Add a folder, then run `node build-albums.js` before you push. GitHub Pages does not run it for you. It rewrites `data/albums.json`, which is what the site reads.

- Photos, gifs and videos: jpg, png, gif, webp, mp4, webm, mov. Other files are ignored.
- Shrink photos before adding them (about 1600px on the long side). Phone originals are 1-3 MB each and make albums slow on mobile.
- The date comes from the first `YYYY-MM` found in the file names, or set it yourself.
- To add captions, a place, a date or a cover, edit `data/albums.json`. Re-running the script keeps those edits.

```json
{ "id": "uk 26", "title": "uk 26", "date": "2026-11", "place": "london", "cover": "IMG_1566.jpg",
  "photos": [{ "file": "IMG_1566.jpg", "caption": "first night" }] }
```

- Albums are listed newest `date` first.

## from your phone

Open `sojumilk.ie/upload.html` (not linked anywhere; add it to your home screen). Pick an album or name a new one, pick photos, add captions, and tap upload. Photos are shrunk to 1600px JPEG (HEIC too) and committed with `albums.json` in one commit, so you don't run the script. The site updates about a minute later. Run `git pull` on the laptop before your next push.

The page is public; the token is the lock. Make one at GitHub → Settings → Developer settings → Fine-grained tokens: repository access **only portfolio**, permission **Contents: read and write**, with an expiry. Let iOS save it as a password for sojumilk.ie. If it ever leaks, delete the token on GitHub and revert the commit.
- `.mov` from an iPhone plays in Safari but often not in Chrome. Convert to mp4 if you want everyone to see it.
