# LuminOS trailer source

- `film.html` + `film.js` — deterministic timeline (`window.__frame(t)`), 177 s at 24 fps, 2.39:1.
- `lap.js` — the three.js laptop (lid open / ignite / close).
- `score.py` — synthesized score, sound design, voice placement and ducking.
- `vo-lines.tsv` — narration lines with start times (Piper voice `en_US-ryan-high`, pitched down ~9%).

Frames are rendered with Playwright (SwiftShader WebGL) and encoded with ffmpeg.
