# portfolio (sojumilk.ie)

- Static site served from `main` via GitHub Pages (CNAME sojumilk.ie). Keep the minimal look: Verdana, boxed sections, plain links.
- `4dm67-tits/`: password-protected Team Ireland 4DM27 stats (served at sojumilk.ie/4dm67-tits). `index.html` and `rivals.html` are encrypted builds; never hand-edit them and never commit readable data, the build source or the password. The source lives in `4dm67-tits/src/` (gitignored, kept locally); rebuild with `TEAM_PW=... ./4dm67-tits/src/build.sh`, taking the password from the user, not from any file.
- Workflow: commit automatically after every iteration (each finished change gets its own commit with a short message saying what changed), on the `team-ireland-4dm67` branch, and push it. Merging to `main` publishes, so only merge when asked.
