# trip photos

One folder per album: `photos/<album-id>/<file>`. The site reads `data/albums.json`, so an upload tool only has to do two things: put the file here and add a line to that JSON.

```json
[
  {
    "id": "dublin-2026",
    "title": "dublin",
    "date": "2026-07",
    "place": "dublin, ireland",
    "cover": "img001.jpg",
    "photos": [
      { "file": "img001.jpg", "caption": "first night" }
    ]
  }
]
```

- `id` is the folder name: lowercase, no spaces.
- `cover` is optional. Without it the album uses its first photo.
- Albums are listed newest `date` first.
