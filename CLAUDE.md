# portfolio (sojumilk.ie)

- Static site served from `main` via GitHub Pages (CNAME sojumilk.ie). Keep the minimal look: Verdana, boxed sections, plain links.
- `teamireland/`: Team Ireland 4DM27 stats. Edit `teamireland/src/` (data, build scripts, templates), then run `./teamireland/src/build.sh` to regenerate `teamireland/index.html` and `teamireland/rivals.html`. Never hand-edit the generated HTML.
- Workflow: commit automatically after every iteration (each finished change gets its own commit with a short message saying what changed), on the `team-ireland-stats` branch, and push it. Merging to `main` publishes, so only merge when asked.
