# Flying Hollows

Four rigged aerial creatures built from `ref/sheet.jpg`. 1 unit = 1 stud, same scale as the 5-stud avatar on the sheet.

| Folder | Import into Studio | Triangles | Bones | Size (W x H studs) |
|---|---|---|---|---|
| WingedSeeker | `WingedSeeker.fbx` | 54.3k in 6 meshes | 28 | 16.0 x 12.1 |
| SkyScuttler | `SkyScuttler.fbx` | 63.5k in 7 meshes | 34 | 11.3 x 9.5 |
| AerialDrifter | `AerialDrifter.fbx` | 38.8k in 5 meshes | 27 | 13.2 x 11.7 |
| GargFlyer | `GargFlyer.fbx` | 72.3k in 6 meshes | 47 | 17.5 x 11.0 |

Every mesh is under 20k triangles. Textures are embedded in the FBX and also stored in `textures/`.
The `.blend` files hold the same model plus an ink outline (collection INK), which is not exported.
Scuttler wings: set Transparency of `SkyScuttler_Wing.L` / `.R` to about 0.25 for the glassy look.

Rebuild: `cd build && python3 bake.py <name> && python3 paint.py <name> && python3 export.py <name> && python3 check.py <name> out.png` with name = seeker, scuttler, drifter or garg.
