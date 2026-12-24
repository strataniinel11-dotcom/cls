# Void Goliath animation and combat moveset

A tower in a black cloak. It has no arms, so the cloak, the head and the feet do all the acting. It moves slowly, never wastes a step, and everything it does lands with weight. The cloak was simulated against its own legs and the ground for every clip, so nothing has to be simulated in the game.

## Importing the model and the animations

- 3D Importer: Scale Unit `Stud`, World Forward `Front`, World Up `Top`. The model should come in 26 studs tall and look the same way as other characters.
- Animations: Animation Editor, `Import From FBX Animation`, one file per move. Publish, then use the id.

## The effects as Roblox objects

`Roblox/VoidGoliath_VFX.fbx` holds the pictures and stones, `Roblox/VoidGoliath_VFX.rbxm` holds the particles, beams, move timings and scripts.

1. 3D Importer: `VoidGoliath_VFX.fbx`. Leave it in Workspace.
2. Right-click ReplicatedStorage, `Insert from File`: `VoidGoliath_VFX.rbxm`.
3. Press Play. The buttons on the left play every move.
4. Paste your published animation ids into the `Animations` folder inside it. The effects then follow each animation by themselves.

More is in the `ReadMe` script in that folder.

## The extra files in `effects`

- `VoidGoliath_Tongue_Devour.fbx` and `VoidGoliath_Tongue_Devour_Miss.fbx`: the tongue, rigged, with its own animation. Put its root at the same place as the Goliath's root and start both animations together. Show it only from frame 56 to 120 (56 to 118 on a miss).
- `VoidGoliath_EffectMeshes.fbx`: `TongueCoil` (weld it to the caught player's torso at frame 63), `GroundSlab` and `StoneShard` for Negacion, `StonePlate` for the ground that stands up around a stomp, `LightShaft` for the pillar.
- `GargantaOpen_4x4.png`: 16 pictures of a tear opening, read left to right, top to bottom. Use it on a SurfaceGui image (step `ImageRectOffset`) and run it backwards to close the tear.
- `NegacionShaft_tile.png`: tiles upwards on `LightShaft`. Scroll it slowly upwards.
- The other pictures are the Cero orb and beam, cracks, rings, dust and scorch marks.

## Hiding the body behind a tear

Roblox cannot cut a model at a plane. In the preview the tear does this. In the game, fade the model with `LocalTransparencyModifier` and let the black of the tear hide the change. The frames are written under Garganta Arrival and Garganta Drop.

## How to read the numbers

- 60 frames per second. Seconds = frame ÷ 60.
- Studs are measured from the ground point under the root: ahead, to its left, up. In code, A ahead and U up is `CFrame.new(0, U, -A)`.
- Left and right are the creature’s own.
- Damage and cooldowns are starting values for play testing. Reach and timing were measured on the posed model.
- Travel is on the `Root` bone. Move the character by the same distance when the clip ends, or strip the Root track and move it by script.

## All states

| State | File | Frames | Seconds | Loops | Travel |
|---|---|---|---|---|---|
| Idle | `VoidGoliath_Idle.fbx` | 240 | 4.00 | yes | none |
| Walk | `VoidGoliath_Walk.fbx` | 108 | 1.80 | yes | 7.4 studs/s |
| Run | `VoidGoliath_Run.fbx` | 70 | 1.17 | yes | 16.5 studs/s |
| Flinch | `VoidGoliath_Flinch.fbx` | 44 | 0.73 | no | none |
| Stagger | `VoidGoliath_Stagger.fbx` | 214 | 3.57 | no | -6.0 studs |
| Death | `VoidGoliath_Death.fbx` | 268 | 4.47 | no | none |
| Garganta Arrival | `VoidGoliath_GargantaArrival.fbx` | 290 | 4.83 | no | none |
| Hollow Howl | `VoidGoliath_HollowHowl.fbx` | 220 | 3.67 | no | none |
| Titan Stomp | `VoidGoliath_TitanStomp.fbx` | 214 | 3.57 | no | +7.6 studs |
| Devour | `VoidGoliath_Devour.fbx` | 244 | 4.07 | no | none |
| Devour, missed | `VoidGoliath_Devour_Miss.fbx` | 164 | 2.73 | no | -0.0 studs |
| Cero | `VoidGoliath_Cero.fbx` | 292 | 4.87 | no | -3.0 studs |
| Negacion | `VoidGoliath_Negacion.fbx` | 316 | 5.27 | no | none |
| Garganta Drop | `VoidGoliath_GargantaDrop.fbx` | 290 | 4.83 | no | +27.0 studs |
| Enraged Idle | `VoidGoliath_EnragedIdle.fbx` | 120 | 2.00 | yes | none |

When enraged, play every attack at 1.2× speed.

## Idle

Sways like a tree in the wind. Looks down to its left, lifts its head, and its teeth chatter once. The enraged idle hangs forward with the jaw open and the cloak blown wide, twice as fast.

| Phase | Kind | Frames | Length |
|---|---|---|---|
| Loop | hold | 0 to 240 | 240 |

**Key poses**

| Frame | Pose |
|---|---|
| 0 | Sways in the wind |
| 62 | Looks down to its left |
| 118 | Lifts its head |
| 172 | Teeth chatter |

**Hitboxes**

None.

**Effects**

| Frame | Effect |
|---|---|
| enraged | black pressure rises from under the hem, red eyes |

**Sound**

| Frame | Sound |
|---|---|
| 0 to 240 | Low wind in cloth |
| 140 to 190 | Teeth chatter |

## Walk

Very long, slow steps. The whole body sinks a little after each foot lands.

| Phase | Kind | Frames | Length |
|---|---|---|---|
| Loop | hold | 0 to 108 | 108 |

**Key poses**

| Frame | Pose |
|---|---|
| 0 | Left foot lands |
| 54 | Right foot lands |

**Hitboxes**

None.

**Effects**

| Frame | Effect |
|---|---|
| each footfall | dust, small stones and a pressure ring at the foot |
| whole clip | the train of the cloak drags a little dust |

**Sound**

| Frame | Sound |
|---|---|
| 0 and 54 | Deep footfall with a sub bass |

**Camera:** shake 0.16 studs for 10 frames from frame 1. shake 0.16 studs for 10 frames from frame 55.

## Run

Leans forward and falls from foot to foot.

| Phase | Kind | Frames | Length |
|---|---|---|---|
| Loop | hold | 0 to 70 | 70 |

**Key poses**

| Frame | Pose |
|---|---|
| 0 | Left foot crashes down |
| 35 | Right foot crashes down |

**Hitboxes**

None.

**Effects**

| Frame | Effect |
|---|---|
| each footfall | dust, small stones and a pressure ring at the foot |
| whole clip | the train of the cloak drags a little dust |

**Sound**

| Frame | Sound |
|---|---|
| 0 and 35 | Heavier footfall |
| whole clip | Cloth flapping |

**Camera:** shake 0.3 studs for 11 frames from frame 1. shake 0.3 studs for 11 frames from frame 36.

## Flinch

Only the mask is knocked aside. The body barely answers.

| Phase | Kind | Frames | Length |
|---|---|---|---|
| Mask knocked aside | startup | 0 to 9 | 9 |
| Turns back | recovery | 9 to 44 | 35 |

**Key poses**

| Frame | Pose |
|---|---|
| 5 | Mask knocked aside |
| 26 | Turns back |

**Hitboxes**

None.

**Effects**

| Frame | Effect |
|---|---|
| 1 | bone chips at the mask |

**Sound**

| Frame | Sound |
|---|---|
| 1 | Bone knock |

**Camera:** Freeze 2 frames at frame 1.

## Stagger

Reels back two steps and falls on one knee. The cloak folds around it. Open to hits from frame 58 to 140.

| Phase | Kind | Frames | Length |
|---|---|---|---|
| Reels backward | startup | 0 to 58 | 58 |
| On one knee, open to hits | hold | 58 to 140 | 82 |
| Rises again | recovery | 140 to 214 | 74 |

**Key poses**

| Frame | Pose |
|---|---|
| 7 | Mask thrown back |
| 24 | Reels backward |
| 58 | Knee hits the ground |
| 130 | Heaves for breath |
| 156 | Pushes itself up |

**Hitboxes**

None.

**Effects**

| Frame | Effect |
|---|---|
| 1 | bone chips at the mask |
| 24 | dust at the foot |
| 58 | dust and stones at the knee |

**Sound**

| Frame | Sound |
|---|---|
| 1 | Bone crack |
| 24 | Footfall |
| 58 | Knee hits the ground |
| 66 to 146 | Heavy breathing |

**Camera:** Freeze 4 frames at frame 0. shake 0.2 studs for 10 frames from frame 0. shake 0.3 studs for 14 frames from frame 24. shake 0.55 studs for 20 frames from frame 58.

## Death

The mask splits and it screams at the sky, falls on both knees, sways, then falls forward like a tower. The cloak comes down after the body. It breaks into black ash and pale spirit dust.

| Phase | Kind | Frames | Length |
|---|---|---|---|
| Last blow | startup | 0 to 62 | 62 |
| On its knees | hold | 62 to 126 | 64 |
| Falls like a tower | active | 126 to 156 | 30 |
| Breaks into spirit dust | recovery | 156 to 268 | 112 |

**Key poses**

| Frame | Pose |
|---|---|
| 8 | Mask splits |
| 28 | Screams at the sky |
| 80 | Falls on its knees |
| 108 | Sways |
| 152 | Falls like a tower |
| 168 | Lies still |
| 268 | Gone |

**Hitboxes**

None.

**Effects**

| Frame | Effect |
|---|---|
| 1 | bone chips |
| 80 | dust and a crack under both knees |
| 152 | impact: crack, ring, dust, stones |
| 170 to 262 | ash and spirit particles |

**Sound**

| Frame | Sound |
|---|---|
| 8 | Last scream |
| 80 | Double knee impact |
| 152 | Huge body fall |
| 170 to 262 | Ash in the wind |

**Camera:** Freeze 7 frames at frame 0. shake 0.25 studs for 12 frames from frame 0. shake 0.6 studs for 22 frames from frame 80. shake 1.1 studs for 34 frames from frame 152.

## Garganta Arrival

Spawn. A crooked line appears in the air, the sky pulls apart in uneven slabs and two red eyes light up in the black. The beak comes out first, then a foot, then the whole cloak. It looks down at the players and howls. No damage. The tear stands 8.5 studs behind the point where it ends, facing ahead, 42 studs long and 37 wide when open, centre 8 studs up. Keep the model invisible until frame 78 and fade it in until frame 96. Place the character at the end point from the start: the clip itself begins 21 studs behind it and walks up to it.

| Phase | Kind | Frames | Length |
|---|---|---|---|
| The sky tears open | startup | 0 to 56 | 56 |
| Steps out | active | 56 to 190 | 134 |
| Looks down, howls | hold | 190 to 250 | 60 |
| Settles | recovery | 250 to 290 | 40 |

**Key poses**

| Frame | Pose |
|---|---|
| 50 | Waits in the dark |
| 84 | Beak and foot come out first |
| 121 | Pulls the cloak through |
| 200 | Looks down |
| 222 | Howls |

**Hitboxes**

None.

**Effects**

| Frame | Effect |
|---|---|
| 4 | crooked pale line in the air |
| 26 to 46 | tear opens, black smoke and dust |
| 52 | eyes light up |
| 84, 121 and 158 | footfall: crack, ring, dust |
| 196 to 220 | tear closes |

**Sound**

| Frame | Sound |
|---|---|
| 4 | Glass-like crack |
| 26 | Sky tears open, deep |
| 84, 121 and 158 | Giant footfall |
| 218 | Long hollow howl |
| 214 | Tear snaps shut |

**Camera:** shake 0.25 studs for 24 frames from frame 40. shake 0.32 studs for 14 frames from frame 84. shake 0.32 studs for 14 frames from frame 121. shake 0.32 studs for 14 frames from frame 158. shake 0.4 studs for 30 frames from frame 218.

## Hollow Howl

Folds into its own cloak while the air is pulled in, then stands up all at once and howls at the sky. The cloak is blown outward. Becomes enraged at frame 98.

| Phase | Kind | Frames | Length |
|---|---|---|---|
| Folds into its cloak | startup | 0 to 40 | 40 |
| Pressure builds | startup | 40 to 96 | 56 |
| Howls at the sky | active | 96 to 154 | 58 |
| Smoulders, enraged | recovery | 154 to 220 | 66 |

**Key poses**

| Frame | Pose |
|---|---|
| 38 | Folds into its cloak |
| 80 | Pressure builds |
| 101 | Howls at the sky |
| 172 | Smoulders |

**Hitboxes**

| Active frames | Shape in studs |
|---|---|
| 98 to 108 | Cylinder: centre 0 ahead, 0 to its left, radius 17, height 10 |

**Starting values:** No damage. Pushes players within 17 studs away.

**Effects**

| Frame | Effect |
|---|---|
| 24 to 90 | dust is pulled in along the ground |
| 60 | black pressure under the hem |
| 98 | howl rings, crack, dust, one negative frame |
| 98 to 148 | black pressure rises around it |

**Sound**

| Frame | Sound |
|---|---|
| 24 to 90 | Air pulled in, rising rumble |
| 98 | Hollow howl, two layered voices |
| 150 | Cloth settles |

**Camera:** Freeze 3 frames at frame 98. shake 1 studs for 56 frames from frame 98.

## Titan Stomp

Lifts its left foot and stamps, then lifts the right one higher and holds it. The second stamp breaks the ground open and sends out a ring. Jump over the ring. The foot stays stuck: open to hits from frame 144 to 168.

| Phase | Kind | Frames | Length |
|---|---|---|---|
| Lifts a foot | startup | 0 to 44 | 44 |
| First stomp | active | 44 to 58 | 14 |
| Lifts the other, higher | startup | 58 to 114 | 56 |
| Titan stomp | active | 114 to 144 | 30 |
| Foot stuck, open to hits | hold | 144 to 168 | 24 |
| Recover | recovery | 168 to 214 | 46 |

**Key poses**

| Frame | Pose |
|---|---|
| 28 | Lifts a foot |
| 51 | First stomp |
| 90 | Lifts the other, higher |
| 119 | Titan stomp |
| 162 | Foot stuck in the ground |

**Hitboxes**

| Active frames | Shape in studs |
|---|---|
| 49 to 54 | Cylinder: centre 7.6 ahead, 3.8 to its left, radius 5.5, height 6 |
| 117 to 123 | Cylinder: centre 13.6 ahead, -3.9 to its left, radius 8, height 7 |
| 122 to 149 | Ring on the ground: centre 13.6 ahead, -3.9 to its left, radius 7.4 growing to 25, 2.4 high. Jump over it |

**Starting values:** First stomp: medium. Second stomp: very heavy, knocks away. Ring: medium.

**Effects**

| Frame | Effect |
|---|---|
| 10 | first warning circle |
| 51 | first stomp: crack, stone plates, dust |
| 62 | second warning circle |
| 119 | second stomp: 17 stud crack, 12 stone plates, dust, stones |
| 122 to 149 | ring grows from 4 to 25 studs |

**Sound**

| Frame | Sound |
|---|---|
| 20 | Cloth lifted |
| 51 | Giant stomp |
| 90 | Low creak while it holds |
| 119 | Ground breaks, long bass tail |
| 122 | Stones raining |

**Camera:** Freeze 3 frames at frame 51. freeze 7 frames at frame 119. shake 0.45 studs for 20 frames from frame 51. shake 1.2 studs for 40 frames from frame 119.

## Devour

Draws its head back, the jaw drops far open and a long tongue shoots at the player. It wraps around the prey, lifts it to the mouth, bites three times and spits it out. If it misses, the tongue sticks in the ground: open to hits from frame 64 to 108.

| Phase | Kind | Frames | Length |
|---|---|---|---|
| Jaw opens | startup | 0 to 50 | 50 |
| Tongue shoots out | active | 50 to 64 | 14 |
| Reels its prey in | active | 64 to 116 | 52 |
| Three bites | active | 116 to 158 | 42 |
| Spits it out | active | 158 to 188 | 30 |
| Recover | recovery | 188 to 244 | 56 |

**Key poses**

| Frame | Pose |
|---|---|
| 26 | Head draws back, jaw opens |
| 56 | Tongue shoots out |
| 82 | Prey speared |
| 114 | Reels it in |
| 121 | Bites |
| 138 | Bites |
| 155 | Bites |
| 174 | Draws back |
| 183 | Spits it out |

**Hitboxes**

| Active frames | Shape in studs |
|---|---|
| 57 to 65 | Sphere that follows the projectile |
| 119 to 124 | Sphere of radius 3 that follows `Head` |
| 136 to 141 | Sphere of radius 3 that follows `Head` |
| 153 to 158 | Sphere of radius 3 that follows `Head` |

**Starting values:** Tongue: light, holds the player. Bites: medium each. Spit: light.

**Effects**

| Frame | Effect |
|---|---|
| 14 | thin warning lane, 15 studs long |
| 56 to 63 | tongue shoots 23 studs ahead |
| 63 | coil wraps around the player |
| 82 to 117 | player is lifted to the mouth |
| 121, 138 and 155 | bite: dark red bits, bone sparks |
| 183 | spits the player out |

**Sound**

| Frame | Sound |
|---|---|
| 30 | Jaw creaks open |
| 56 | Wet whip |
| 63 | Slap |
| 121, 138 and 155 | Bone crunch |
| 183 | Spit |
| 108 | Miss: tongue tears loose |

**Camera:** Freeze 4 frames at frame 63. freeze 3 frames at frame 121. freeze 3 frames at frame 138. freeze 4 frames at frame 155. shake 0.3 studs for 12 frames from frame 63. shake 0.25 studs for 9 frames from frame 121. shake 0.25 studs for 9 frames from frame 138. shake 0.35 studs for 11 frames from frame 155. shake 0.3 studs for 12 frames from frame 183.

## Cero

Plants its feet and gathers red light in front of its mouth while stones lift off the ground. It fires down at its own feet and raises the beam to the horizon, sliding backward from the force. After the beam ends, the burnt line breaks open from near to far. Safe spots: far to either side, or behind it. Open to hits from frame 206 to 252.

| Phase | Kind | Frames | Length |
|---|---|---|---|
| Red light gathers at its mouth | startup | 0 to 111 | 111 |
| Cero | active | 111 to 190 | 79 |
| Jaw snaps shut | recovery | 190 to 206 | 16 |
| Smoking, open to hits | hold | 206 to 252 | 46 |
| Recover | recovery | 252 to 292 | 40 |

**Key poses**

| Frame | Pose |
|---|---|
| 28 | Plants its feet |
| 66 | Light gathers |
| 112 | Fires at its own feet |
| 156 | Raises it to the horizon |
| 197 | Jaw snaps shut |
| 214 | Smokes |

**Hitboxes**

| Active frames | Shape in studs |
|---|---|
| 112 to 190 | Sphere that follows the projectile |

**Starting values:** Beam: very heavy. Burnt line: visual only, or light damage.

**Effects**

| Frame | Effect |
|---|---|
| 16 to 106 | red orb grows to 2.7 studs, black sparks crawl over it |
| 30 to 106 | warning lane from 14 to 68 studs |
| 50 to 104 | stones float up |
| 111 | fires, one negative frame, ground ring |
| 111 to 190 | beam end moves from 15 to 68 studs |
| 196 to 212 | 9 bursts along the burnt line |
| 202 to 246 | smoke from the mouth |

**Sound**

| Frame | Sound |
|---|---|
| 16 to 106 | Rising hum with a low pulse |
| 108 | Half a second of silence cut short |
| 111 | Cero, three layers |
| 196 to 212 | Row of explosions, near to far |
| 197 | Jaw clack |

**Camera:** Freeze 3 frames at frame 111. shake 0.75 studs for 88 frames from frame 111.

## Negacion

Lifts its mask and calls. A tear opens high above the player, and a shaft of cold gold falls out of it. The piece of ground under the prey breaks loose and rises to the height of its face. Then it bows, the light goes out and the ground falls. The circle can be left until frame 102. After that nothing gets in or out of the light.

| Phase | Kind | Frames | Length |
|---|---|---|---|
| Calls to the sky | startup | 0 to 96 | 96 |
| The light falls | active | 96 to 110 | 14 |
| The ground rises | active | 110 to 202 | 92 |
| The light goes out | active | 202 to 226 | 24 |
| Recover | recovery | 226 to 316 | 90 |

**Key poses**

| Frame | Pose |
|---|---|
| 34 | Lifts its mask to the sky |
| 68 | Calls to the sky |
| 98 | The light falls |
| 150 | Raises its prey |
| 207 | Lets it drop |
| 262 | Watches it fall |

**Hitboxes**

| Active frames | Shape in studs |
|---|---|
| 103 to 203 | Cylinder: centre 23 ahead, 0 to its left, radius 5.4, height 40 |
| 224 to 231 | Cylinder: centre 23 ahead, 0 to its left, radius 9, height 6 |

**Starting values:** In the light: small damage every half second. Fall: heavy.

**Effects**

| Frame | Effect |
|---|---|
| 34 | pale line in the sky, 46 studs up |
| 44 to 100 | warning circle, 5.4 studs |
| 60 | tear opens |
| 92 to 100 | light falls to the ground |
| 113 | ground breaks loose |
| 113 to 199 | slab rises 19 studs, crumbs fall |
| 203 | light goes thin and out |
| 226 | slab hits the ground: 9 pieces, crack, ring |

**Sound**

| Frame | Sound |
|---|---|
| 40 | Long calling howl |
| 60 | Distant tear |
| 98 | One pure, cold tone |
| 113 | Ground tears loose |
| 113 to 200 | Tone holds |
| 203 | Tone stops at once |
| 226 | Rock impact |

**Camera:** Freeze 3 frames at frame 100. freeze 5 frames at frame 226. shake 0.5 studs for 22 frames from frame 100. shake 0.22 studs for 80 frames from frame 113. shake 0.8 studs for 30 frames from frame 226.

## Garganta Drop

A tear opens behind it. It steps backward into the dark, still looking at the player, until only its eyes are left. Then the sky opens above the player and it falls out feet first. A ring runs out from the landing. Jump over it. Open to hits from frame 144 to 190. First tear: 8.5 studs behind the start, same size as in Garganta Arrival. Second tear: 27.5 studs ahead and 35 up, tilted 16 degrees toward the player side. Fade the model out from frame 72 to 96, keep it invisible until 120, and fade it in until 130. Inside the clip the body jumps to 27 studs ahead and 40 up at frame 108. If the player is somewhere else, move the character by the difference while it is invisible and open the second tear at the same offset from it.

| Phase | Kind | Frames | Length |
|---|---|---|---|
| Tears the air open | startup | 0 to 34 | 34 |
| Steps back into the dark | startup | 34 to 106 | 72 |
| A tear above you | startup | 106 to 118 | 12 |
| Falls out of the sky | active | 118 to 144 | 26 |
| Buried to the ankles, open to hits | hold | 144 to 190 | 46 |
| Rises | recovery | 190 to 290 | 100 |

**Key poses**

| Frame | Pose |
|---|---|
| 24 | A tear opens behind it |
| 42 | Steps back into the dark |
| 72 | Only its eyes are left |
| 108 | Above you |
| 118 | Feet come out first |
| 136 | Falls out of the sky |
| 143 | Lands on you |
| 184 | Buried to the ankles |
| 236 | Rises |

**Hitboxes**

| Active frames | Shape in studs |
|---|---|
| 137 to 146 | Cylinder: centre 27.5 ahead, 0 to its left, radius 9.5, height 12 |
| 145 to 175 | Ring on the ground: centre 27.5 ahead, radius 8.5 growing to 30, 2.6 high. Jump over it |

**Starting values:** Landing: very heavy. Ring: medium.

**Effects**

| Frame | Effect |
|---|---|
| 4 | pale line behind it |
| 18 | tear opens, black smoke |
| 49, 65 and 82 | footfalls |
| 98 to 114 | tear closes |
| 98 | warning circle, 10 studs |
| 106 | tear opens in the sky |
| 143 | landing: 24 stud crack, 16 stone plates, dust wall, one negative frame |
| 145 to 175 | ring grows from 6 to 30 studs |
| 146 to 172 | sky tear closes |

**Sound**

| Frame | Sound |
|---|---|
| 18 | Tear opens |
| 49, 65 and 82 | Footfalls that get duller |
| 100 | Tear shuts, silence |
| 106 | Tear opens overhead |
| 120 | Falling air |
| 143 | Giant impact, long bass tail |
| 150 | Stones raining |

**Camera:** Freeze 8 frames at frame 143. shake 0.2 studs for 10 frames from frame 49. shake 1.7 studs for 48 frames from frame 143.
