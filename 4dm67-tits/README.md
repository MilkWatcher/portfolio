# 4dm67-tits

Password-protected Team Ireland 4DM27 pages: `index.html` (trials stats), `rivals.html` (rivals & plan) and `countries.html` (every 4DM27 country).

All three are encrypted (AES-256-GCM, key from the password via PBKDF2-SHA256) and decrypt in the browser, so the content can't be read from the repo or the page source without the password.

The readable source (data, build scripts, templates) is kept out of this public repo, in `src/` locally. Rebuild with `TEAM_PW=... ./src/build.sh`.
