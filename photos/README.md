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
- `.mov` from an iPhone plays in Safari but often not in Chrome. Convert to mp4 if you want everyone to see it.
