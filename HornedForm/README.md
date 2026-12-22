# Horned Form effects

Playable 3D preview of an evolution form's effects on a plain grey R6 placeholder. Open `web/index.html` through a local web server.

| Move | Key | What happens |
|---|---|---|
| Slash combo | J, Space or tap | Four hits: rising cut, return cut, spin, overhead ground splitter |
| Horn Cannon | 1 | Black sun charges between the horns, white-hot blast, then the core turns black and the beam doubles |
| Rift Reaper | 2 | Vanish, eight accelerating cuts that hang in the air, blade flick, an X-shaped rift tears open |
| Awakening | R | Turns the aura on; press again to turn it off |

WASD or the stick moves, dragging turns the camera. The top buttons switch daylight, slow motion, cinematic camera and sound.

- `web/js/clips.js`: every animation as R6 keyframes (torso, head, arms, foot targets), same axes as Roblox: facing -Z, right +X
- `web/js/fx.js`: the effect pieces; `web/js/game.js`: the timing of each move
- `web/tex/`: noise, brush strokes, cracks, and 8x8 flipbooks simulated for this project (`lick`, `burst_heat`, `burst_smoke`)
- `web/sfx/`: sound effects, all synthesised by `tools/sfx.py`
- `tools/textures.py`, `tools/crack.py`: rebuild the textures

Third party: three.js r128 (MIT), Anton font (OFL, see `web/fonts`).
