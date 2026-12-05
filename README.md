# Orbit Hop

A one-thumb arcade game for your phone. Tap to fling your comet off a planet and land on the next one before the ring runs out.

**Play:** https://hottercxnt.github.io/Heavy-Blank/

- Black holes bend your path; shields and slow-mo help you out
- Land planets to earn stars, then spend them on permanent boosts and comet skins
- A daily challenge with the same layout for everyone
- Installable: in your phone's browser, use **Add to Home Screen** and it runs full screen, even offline

## Files

| Path | What it is |
|---|---|
| `index.html` | The whole game (source) |
| `docs/` | The public website copy served by GitHub Pages: built from `index.html`, with an app manifest, icons and an offline service worker |
| `tools/build_site.py` | Rebuilds `docs/` after the game changes: `python3 tools/build_site.py` |
| `tools/icon.svg` | The app icon |
