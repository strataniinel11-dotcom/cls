# Scuttler animation and combat moveset

A low beetle hollow with an iron shell. It hides: in its shell, under the sand, behind its own scalding steam. Slow to turn, hard to crack from the front.

## How to read the numbers

- 60 frames per second. Seconds = frame ÷ 60.
- Studs are measured from the ground point under the root: ahead, to its left, up. In code, A ahead and U up is `CFrame.new(0, U, -A)`.
- Left and right are the creature’s own.
- Damage and cooldowns are starting values for play testing. Reach and timing were measured on the posed model.
- Travel is on the `Root` bone. Move the character by the same distance when the clip ends, or strip the Root track and move it by script.

## All states

| State | File | Frames | Seconds | Loops | Travel |
|---|---|---|---|---|---|
| Idle | `Scuttler_Idle.fbx` | 240 | 4.00 | yes | none |
| Creep | `Scuttler_Creep.fbx` | 40 | 0.67 | yes | 3.2 studs/s |
| Scuttle | `Scuttler_Scuttle.fbx` | 16 | 0.27 | yes | 14.5 studs/s |
| Flinch | `Scuttler_Flinch.fbx` | 32 | 0.53 | no | none |
| Stagger | `Scuttler_Stagger.fbx` | 126 | 2.10 | no | -3.0 studs |
| Death | `Scuttler_Death.fbx` | 170 | 2.83 | no | -0.4 studs |
| Crusher Clamp | `Scuttler_CrusherClamp.fbx` | 108 | 1.80 | no | +5.8 studs |
| Shell Top | `Scuttler_ShellTop.fbx` | 158 | 2.63 | no | +9.6 studs |
| Under the Sand | `Scuttler_UnderTheSand.fbx` | 154 | 2.57 | no | +11.0 studs |
| Boiling Spray | `Scuttler_BoilingSpray.fbx` | 144 | 2.40 | no | none |
| Shell Rattle | `Scuttler_ShellRattle.fbx` | 132 | 2.20 | no | none |
| Enraged Idle | `Scuttler_EnragedIdle.fbx` | 96 | 1.60 | yes | none |

When enraged, play every attack at 1.2× speed.

## Idle

Sits low, tilts its mask, clacks its mandibles, cleans a front leg. The shell lifts a little with every breath.

| Phase | Kind | Frames | Length |
|---|---|---|---|
| Loop | hold | 0 to 240 | 240 |

**Key poses**

| Frame | Pose |
|---|---|
| 0 | Sits low on six legs |
| 84 | Clacks its mandibles |
| 160 | Tilts its mask |
| 200 | Cleans a front leg |

**Hitboxes**

None.

**Sound**

| Frame | Sound |
|---|---|
| 100 to 116 | Mandibles clack |
| 206 to 218 | Mandibles clack |

## Creep

Creeps. Three legs swing while the other three hold.

| Phase | Kind | Frames | Length |
|---|---|---|---|
| Loop | hold | 0 to 40 | 40 |

**Key poses**

| Frame | Pose |
|---|---|
| 0 | Three legs swing |
| 20 | The other three swing |

**Hitboxes**

None.

**Effects**

| Frame | Effect |
|---|---|
| 17 to 19, 37 to 39 | Tiny dust at the three feet |

**Sound**

| Frame | Sound |
|---|---|
| 17 to 19, 37 to 39 | Dry tapping |

## Scuttle

Fast scuttle, legs a blur, body level.

| Phase | Kind | Frames | Length |
|---|---|---|---|
| Loop | hold | 0 to 16 | 16 |

**Key poses**

| Frame | Pose |
|---|---|
| 0 | Three legs reach |
| 8 | The other three reach |

**Hitboxes**

None.

**Effects**

| Frame | Effect |
|---|---|
| 7, 15 | Dust and small stones thrown back |

**Sound**

| Frame | Sound |
|---|---|
| every 2 frames | Quick tapping |

## Flinch

The mask snaps aside.

| Phase | Kind | Frames | Length |
|---|---|---|---|
| Knocked back | startup | 0 to 7 | 7 |
| Recover | recovery | 7 to 32 | 25 |

**Key poses**

| Frame | Pose |
|---|---|
| 4 | Mask snaps aside |
| 17 | Shakes it off |

**Hitboxes**

None.

**Effects**

| Frame | Effect |
|---|---|
| 0 | White flash on the mask, 8 bone chips |

**Sound**

| Frame | Sound |
|---|---|
| 0 | Bone crack, click |

**Camera:** Freeze 3 frames at frame 0.

## Stagger

Thrown up at the front, then all six legs slide out and it lies flat, trying to stand. The main damage window.

| Phase | Kind | Frames | Length |
|---|---|---|---|
| Blown back | startup | 0 to 24 | 24 |
| Legs splayed, open to hits | hold | 24 to 88 | 64 |
| Gets up | recovery | 88 to 126 | 38 |

**Key poses**

| Frame | Pose |
|---|---|
| 5 | Thrown up at the front |
| 24 | Legs slide out |
| 56 | Tries to stand |
| 104 | Pushes itself up |
| 126 | Ready again |

**Hitboxes**

None.

**Effects**

| Frame | Effect |
|---|---|
| 0 | White flash, 14 bone chips |
| 24 | Dust around the belly |

**Sound**

| Frame | Sound |
|---|---|
| 0 | Heavy bone crack |
| 24 | Shell hits the ground |
| 56 | Scraping |

**Camera:** Freeze 5 frames at frame 0. shake 0.12 studs for 10 frames from frame 0. shake 0.16 studs for 12 frames from frame 24.

## Death

Rears up, tips over on its back, kicks at the sky, then the legs curl up. Mask first, then body, turn to black ash and pale spirit particles.

| Phase | Kind | Frames | Length |
|---|---|---|---|
| Last blow | startup | 0 to 34 | 34 |
| Tips over | active | 34 to 52 | 18 |
| Legs curl up, turns to spirit dust | recovery | 52 to 170 | 118 |

**Key poses**

| Frame | Pose |
|---|---|
| 6 | Mask is split |
| 20 | Screams on its hind legs |
| 34 | Loses its balance |
| 52 | Lands on its back |
| 76 | Kicks at the sky |
| 114 | Legs curl up |

**Hitboxes**

None.

**Effects**

| Frame | Effect |
|---|---|
| 0 | Mask flash and 20 bone chips |
| 52 | Dust wall, small cracks |
| 90 to 128 | Mask dissolves |
| 98 to 162 | Body dissolves, ash and spirit particles rise |

**Sound**

| Frame | Sound |
|---|---|
| 14 | Hissing hollow scream |
| 52 | Shell slams down |
| 58 to 100 | Legs clicking |
| 98 | Dry ash wind |

**Camera:** Freeze 7 frames at frame 0. shake 0.16 studs for 12 frames from frame 0. shake 0.22 studs for 14 frames from frame 52. shake 0.08 studs for 8 frames from frame 63.

## Crusher Clamp

Rushes in on six legs, clamps its mandibles on a leg, lifts and twists, then drops its prey.

| Phase | Kind | Frames | Length |
|---|---|---|---|
| Clacks its mandibles | startup | 0 to 24 | 24 |
| Rushes in | active | 24 to 38 | 14 |
| Clamps | active | 38 to 46 | 8 |
| Twists | active | 46 to 68 | 22 |
| Tired jaw, open to hits | hold | 68 to 86 | 18 |
| Recover | recovery | 86 to 108 | 22 |

**Key poses**

| Frame | Pose |
|---|---|
| 16 | Opens its mandibles wide |
| 28 | Rushes in |
| 40 | Clamps |
| 46 | Lifts its prey |
| 64 | Twists |
| 70 | Drops it |
| 78 | Works its jaw |

**Hitboxes**

| Active frames | Shape in studs |
|---|---|
| 36 to 42 | Box: 7 to 10 ahead, -1.7 to 1.7 across, 0 to 3.6 high |

**Starting values:** 8 on the clamp, 3 on each of 5 twists (50, 53, 57, 60, 64). 5 second cooldown. Open to hits from 68 to 88

**Effects**

| Frame | Effect |
|---|---|
| 5 to 42 | Red lane, 3.4 studs wide, 2 to 10 studs ahead |
| 24 to 40 | Dust from the feet |
| 35 to 42 | Two bone-white and two green cuts close |
| 39 | Flash, green sparks, bone chips, ring of bent air |
| 50 to 64 | Green sparks on each twist |

**Sound**

| Frame | Sound |
|---|---|
| 6 to 24 | Mandibles clack faster and faster |
| 39 | Heavy crunch |
| 50 to 64 | Grinding |
| 70 | Player drops |

**Camera:** Freeze 5 frames at frame 39. shake 0.24 studs for 14 frames from frame 39. shake 0.14 studs for 10 frames from frame 70.

## Shell Top

Pulls in its legs, drops on its belly and spins like a top. Shoots at its prey, bounces off, cuts back and goes through again. Ends dizzy.

| Phase | Kind | Frames | Length |
|---|---|---|---|
| Pulls in its legs | startup | 0 to 22 | 22 |
| Spins up, hits bounce off | startup | 22 to 38 | 16 |
| Shoots forward | active | 38 to 56 | 18 |
| Ricochets | active | 56 to 102 | 46 |
| Dizzy, open to hits | hold | 102 to 134 | 32 |
| Recover | recovery | 134 to 158 | 24 |

**Key poses**

| Frame | Pose |
|---|---|
| 12 | Pulls in its legs |
| 18 | Drops on its belly |
| 38 | Spins on the spot |
| 56 | Shoots at its prey |
| 68 | Bounces off |
| 84 | Cuts back |
| 98 | And through again |
| 108 | Runs out of speed |
| 116 | Legs pop out |
| 134 | Sways |

**Hitboxes**

| Active frames | Shape in studs |
|---|---|
| 42 to 104 | Sphere that follows the projectile |

**Starting values:** 8 at 56 and 10 at 92, once each. 10 second cooldown. Hits bounce off from 22 to 102. Open to hits from 108 to 134, take 1.5 times damage

**Effects**

| Frame | Effect |
|---|---|
| 10 to 60 | Red lane, 4.4 studs wide, up to 12.8 studs ahead |
| 50 to 104 | Red circle, 5.2 studs, 10.4 studs ahead |
| 22 to 106 | Green lines and dark lines circle the shell, dust and stones thrown out |
| 56, 68, 92 | White flash, green sparks, ring of bent air |
| 108 to 138 | Three pale sparks circle its head |

**Sound**

| Frame | Sound |
|---|---|
| 18 | Shell drops |
| 22 to 102 | Spinning hum, pitch follows the speed |
| 56, 68, 92 | Iron clang |
| 108 to 130 | Wobble |

**Camera:** Freeze 4 frames at frame 56. freeze 3 frames at frame 92. shake 0.12 studs for 8 frames from frame 18. shake 0.06 studs for 30 frames from frame 24. shake 0.3 studs for 14 frames from frame 56. shake 0.16 studs for 8 frames from frame 68. shake 0.26 studs for 12 frames from frame 92.

## Under the Sand

Digs in and is gone. A ridge of sand runs at its prey, then it erupts under it jaws first.

| Phase | Kind | Frames | Length |
|---|---|---|---|
| Digs in | startup | 0 to 34 | 34 |
| Under the sand, cannot be hit | startup | 34 to 72 | 38 |
| Erupts | active | 72 to 86 | 14 |
| Lands, open to hits | hold | 96 to 126 | 30 |
| Recover | recovery | 126 to 154 | 28 |

**Key poses**

| Frame | Pose |
|---|---|
| 10 | Digs |
| 34 | Gone |
| 62 | Tunnels toward its prey |
| 70 | Coils |
| 76 | Erupts under its prey |
| 80 | Jaws close |
| 86 | Hangs |
| 96 | Lands on six legs |
| 112 | Shakes off the sand |

**Hitboxes**

| Active frames | Shape in studs |
|---|---|
| 72 to 80 | Cylinder: centre 11 ahead, 0 to its left, radius 3.2, height 8 |

**Starting values:** 18 inside 3.2 studs at 73, throws the player up. 11 second cooldown. Cannot be hit from 34 to 72. Open to hits from 98 to 126

**Effects**

| Frame | Effect |
|---|---|
| 10 to 34 | Sand and stones thrown back by the front legs |
| 38 to 72 | A broken ridge of sand runs from 1 to 11 studs ahead |
| 46 to 78 | Red circle, 3.2 studs, 11 studs ahead |
| 73 | Sand column, 30 stones, cracks with a green glow, ground ring |
| 70 to 82 | Green and white cuts from the mandibles |
| 96 | Dust on landing |

**Sound**

| Frame | Sound |
|---|---|
| 10 to 34 | Digging |
| 38 to 70 | Rumble that comes closer |
| 73 | Sand burst |
| 79 | Jaw snap |
| 96 | Shell lands |

**Camera:** Freeze 5 frames at frame 75. freeze 3 frames at frame 96. shake 0.06 studs for 20 frames from frame 12. shake 0.08 studs for 34 frames from frame 36. shake 0.42 studs for 22 frames from frame 75. shake 0.2 studs for 12 frames from frame 96.

## Boiling Spray

Turns its back, lifts its rear and the shell, and fires four boiling jets. Works like a bombardier beetle.

| Phase | Kind | Frames | Length |
|---|---|---|---|
| Turns its back | startup | 0 to 26 | 26 |
| Pressure builds | startup | 26 to 48 | 22 |
| Four boiling jets | active | 48 to 80 | 32 |
| Empty, open to hits | hold | 80 to 104 | 24 |
| Turns round | recovery | 104 to 144 | 40 |

**Key poses**

| Frame | Pose |
|---|---|
| 8 | Turns its back |
| 30 | Lifts its rear |
| 46 | Pressure builds |
| 50 | Boiling jets |
| 88 | Empty |
| 111 | Turns round |

**Hitboxes**

| Active frames | Shape in studs |
|---|---|
| 48 to 54 | Box: 2.4 to 14 ahead, -3.2 to 3.2 across, 0 to 5 high |
| 56 to 62 | Box: 2.4 to 14 ahead, -3.2 to 3.2 across, 0 to 5 high |
| 64 to 70 | Box: 2.4 to 14 ahead, -3.2 to 3.2 across, 0 to 5 high |
| 72 to 78 | Box: 2.4 to 14 ahead, -3.2 to 3.2 across, 0 to 5 high |

**Starting values:** 5 for each jet (50, 58, 66, 74) and a burn of 2 every half second for 3 seconds. Puddles burn for 1 second. 9 second cooldown. Open to hits from 80 to 104

**Effects**

| Frame | Effect |
|---|---|
| 14 to 82 | Red cone, 14 studs long, 30 degrees wide |
| 30 to 48 | Green streaks pulled in, steam, a green glow under the shell |
| 48, 56, 64, 72 | Green flash, jet of hot drops and dirty steam |
| 53 to 134 | Dark green puddles on the sand |
| 80 to 108 | Steam rises |

**Sound**

| Frame | Sound |
|---|---|
| 26 to 48 | Kettle about to boil |
| 48, 56, 64, 72 | Wet pop and hiss |
| 80 to 104 | Steam runs out |

**Camera:** shake 0.18 studs for 34 frames from frame 48.

## Shell Rattle

The enrage. Rears up, lifts its shell and rattles it like a warning.

| Phase | Kind | Frames | Length |
|---|---|---|---|
| Crouches | startup | 0 to 22 | 22 |
| Rears up and rattles its shell | active | 22 to 90 | 68 |
| Drops, enraged | recovery | 90 to 132 | 42 |

**Key poses**

| Frame | Pose |
|---|---|
| 16 | Crouches |
| 30 | Rears up |
| 96 | Drops down |
| 132 | Enraged |

**Hitboxes**

| Active frames | Shape in studs |
|---|---|
| 96 to 99 | Cylinder: centre 0 ahead, 0 to its left, radius 4, height 2 |

**Starting values:** no damage. Small push inside 4 studs at frame 96. Use once at 50% health

**Effects**

| Frame | Effect |
|---|---|
| 30 to 90 | Thin rings of bent air and green sparks leave the shell |
| 96 | Ground ring, dust |
| 88 | Dark green pressure starts to pour off the body |

**Sound**

| Frame | Sound |
|---|---|
| 28 to 90 | Rattle, like a rattlesnake in an iron pot |
| 96 | Six feet land |

**Camera:** shake 0.12 studs for 58 frames from frame 30. shake 0.2 studs for 14 frames from frame 96.
