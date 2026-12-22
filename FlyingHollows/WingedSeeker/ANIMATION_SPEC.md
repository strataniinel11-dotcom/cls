# Winged Seeker animation and combat moveset

A vulture-skulled hollow that circles, waits and dives. Always in the air, and only really open after it has hit the sand.

## How to read the numbers

- 60 frames per second. Seconds = frame ÷ 60.
- Studs are measured from the ground point under the root: ahead, to its left, up. In code, A ahead and U up is `CFrame.new(0, U, -A)`.
- Left and right are the creature’s own.
- Damage and cooldowns are starting values for play testing. Reach and timing were measured on the posed model.
- Travel is on the `Root` bone. Move the character by the same distance when the clip ends, or strip the Root track and move it by script.

## All states

| State | File | Frames | Seconds | Loops | Travel |
|---|---|---|---|---|---|
| Idle | `WingedSeeker_Idle.fbx` | 240 | 4.00 | yes | none |
| Glide | `WingedSeeker_Glide.fbx` | 160 | 2.67 | yes | 9.0 studs/s |
| Chase | `WingedSeeker_Chase.fbx` | 28 | 0.47 | yes | 24.0 studs/s |
| Flinch | `WingedSeeker_Flinch.fbx` | 40 | 0.67 | no | none |
| Stagger | `WingedSeeker_Stagger.fbx` | 144 | 2.40 | no | -5.0 studs |
| Death | `WingedSeeker_Death.fbx` | 190 | 3.17 | no | +4.0 studs |
| Carrion Screech | `WingedSeeker_CarrionScreech.fbx` | 116 | 1.93 | no | none |
| Grave Swoop | `WingedSeeker_GraveSwoop.fbx` | 140 | 2.33 | no | +29.0 studs |
| Coffin Drop | `WingedSeeker_CoffinDrop.fbx` | 138 | 2.30 | no | +14.0 studs |
| Hollow Gale | `WingedSeeker_HollowGale.fbx` | 130 | 2.17 | no | -3.0 studs |
| Sonido Beak | `WingedSeeker_SonidoBeak.fbx` | 132 | 2.20 | no | +14.0 studs |
| Strafing Cero | `WingedSeeker_StrafingCero.fbx` | 160 | 2.67 | no | none |
| Enraged Idle | `WingedSeeker_EnragedIdle.fbx` | 96 | 1.60 | yes | none |

When enraged, play every attack at 1.2× speed.

## Idle

Hovers with a beat every 48 frames, body rising on each push. Tilts its skull like a vulture, clacks its beak and stretches its talons.

| Phase | Kind | Frames | Length |
|---|---|---|---|
| Loop | hold | 0 to 240 | 240 |

**Key poses**

| Frame | Pose |
|---|---|
| 0 | Hovers, tail trims its balance |
| 70 | Tilts its skull like a vulture |
| 120 | Clacks its beak |
| 190 | Stretches its talons |

**Hitboxes**

None.

**Effects**

| Frame | Effect |
|---|---|
| 12, 60, 108, 156, 204 | Thin dust under the wings |

**Sound**

| Frame | Sound |
|---|---|
| 12, 60, 108, 156, 204 | Leather wing beat |
| 128, 146 | Beak clack |

## Glide

Two beats, then a long glide on still wings that leans from side to side.

| Phase | Kind | Frames | Length |
|---|---|---|---|
| Loop | hold | 0 to 160 | 160 |

**Key poses**

| Frame | Pose |
|---|---|
| 0 | Two beats |
| 74 | Two beats |
| 96 | Glides on still wings |

**Hitboxes**

None.

**Sound**

| Frame | Sound |
|---|---|
| 10, 50 | Wing beat |
| 96 to 134 | Soft wind |

## Chase

Body flat, one hard beat every 28 frames, skull locked on the target.

| Phase | Kind | Frames | Length |
|---|---|---|---|
| Loop | hold | 0 to 28 | 28 |

**Key poses**

| Frame | Pose |
|---|---|
| 0 | Beats hard, skull locked on |

**Hitboxes**

None.

**Sound**

| Frame | Sound |
|---|---|
| 7 | Hard wing beat |

## Flinch

The skull is knocked aside and one wing drops.

| Phase | Kind | Frames | Length |
|---|---|---|---|
| Knocked back | startup | 0 to 7 | 7 |
| Recover | recovery | 7 to 40 | 33 |

**Key poses**

| Frame | Pose |
|---|---|
| 5 | Mask snaps aside |
| 26 | Steadies itself |

**Hitboxes**

None.

**Effects**

| Frame | Effect |
|---|---|
| 0 | White flash on the mask, 8 bone chips |

**Sound**

| Frame | Sound |
|---|---|
| 0 | Bone crack |

**Camera:** Freeze 3 frames at frame 0.

## Stagger

Knocked out of the air, lands on its feet and one wing, shakes its head and takes off with one hard beat. The main damage window.

| Phase | Kind | Frames | Length |
|---|---|---|---|
| Knocked out of the air | startup | 0 to 30 | 30 |
| Grounded, open to hits | hold | 30 to 100 | 70 |
| Takes off | recovery | 100 to 144 | 44 |

**Key poses**

| Frame | Pose |
|---|---|
| 5 | Thrown back |
| 17 | Tumbles |
| 27 | Hits the sand |
| 64 | Fights for breath |
| 102 | Shakes its head |
| 110 | Crouches |
| 118 | One hard beat lifts it |
| 144 | Back in the air |

**Hitboxes**

None.

**Effects**

| Frame | Effect |
|---|---|
| 0 | White flash, 14 bone chips |
| 27 | Dust where it lands |
| 118 | Dust ring from the beat |

**Sound**

| Frame | Sound |
|---|---|
| 0 | Heavy bone crack |
| 27 | Body and wings hit sand |
| 118 | Huge wing beat |

**Camera:** Freeze 5 frames at frame 0. shake 0.16 studs for 10 frames from frame 0. shake 0.3 studs for 16 frames from frame 27.

## Death

The mask splits, it beats its wings in vain, screams, goes limp and drops out of the sky. Mask first, then body, turn to black ash and pale spirit particles.

| Phase | Kind | Frames | Length |
|---|---|---|---|
| Last blow | startup | 0 to 20 | 20 |
| Falls | active | 20 to 74 | 54 |
| Turns to ash | recovery | 74 to 190 | 116 |

**Key poses**

| Frame | Pose |
|---|---|
| 6 | Mask splits |
| 24 | Beats its wings in vain |
| 44 | Screams at the sky |
| 56 | Goes limp |
| 74 | Drops out of the sky |
| 88 | Skids to a stop |
| 104 | Lies still |
| 190 | Gone |

**Hitboxes**

None.

**Effects**

| Frame | Effect |
|---|---|
| 0 | Mask flash and 20 bone chips |
| 75 | Dust wall, cracked ground |
| 88 | Skid dust |
| 92 to 134 | Mask dissolves |
| 100 to 186 | Body dissolves, ash and spirit particles rise |

**Sound**

| Frame | Sound |
|---|---|
| 20 | Broken, uneven wing beats |
| 44 | Long hollow scream |
| 75 | Body crash |
| 96 | Dry ash wind |

**Camera:** Freeze 7 frames at frame 0. shake 0.2 studs for 12 frames from frame 0. shake 0.36 studs for 22 frames from frame 75.

## Carrion Screech

The enrage. Wraps itself in its wings, then tears them open and screeches.

| Phase | Kind | Frames | Length |
|---|---|---|---|
| Wraps itself in its wings | startup | 0 to 34 | 34 |
| Screech | active | 34 to 80 | 46 |
| Settles, enraged | recovery | 80 to 116 | 36 |

**Key poses**

| Frame | Pose |
|---|---|
| 22 | Wraps itself in its wings |
| 37 | Tears them open and screeches |
| 116 | Enraged |

**Hitboxes**

None.

**Starting values:** no damage. Pushes players within 14 studs back 4 studs. Use once at 50% health

**Effects**

| Frame | Effect |
|---|---|
| 8 to 32 | Air streaks pulled in |
| 36 | 6 rings of bent air, ground ring, dust |
| 40 | Dark cold pressure starts to pour off the body |

**Sound**

| Frame | Sound |
|---|---|
| 10 | Leather wraps tight |
| 36 | Layered vulture and hollow screech, 40 frames |

**Camera:** shake 0.32 studs for 42 frames from frame 36.

## Grave Swoop

Climbs, folds its wings, levels out over the sand and cuts through everything with both wings. Ends 29 studs ahead.

| Phase | Kind | Frames | Length |
|---|---|---|---|
| Climbs | startup | 0 to 32 | 32 |
| Swoop | active | 32 to 72 | 40 |
| Pulls up, open to hits | hold | 72 to 106 | 34 |
| Recover | recovery | 106 to 140 | 34 |

**Key poses**

| Frame | Pose |
|---|---|
| 18 | Climbs with two hard beats |
| 30 | Hangs in the air, picks its prey |
| 38 | Folds and drops |
| 48 | Levels out over the sand |
| 58 | Wings cut through |
| 70 | Pulls up |
| 84 | Brakes with both wings |
| 104 | Catches its breath |
| 140 | Hovers again |

**Hitboxes**

| Active frames | Shape in studs |
|---|---|
| 46 to 68 | Box: 6 growing to 27 to 13 growing to 34 ahead, -7.5 to 7.5 across, 0 to 5 high |

**Starting values:** 24. 7 second cooldown. Open to hits from 72 to 106

**Effects**

| Frame | Effect |
|---|---|
| 10 to 57 | Red lane, 13 studs wide, 4 to 28 studs ahead |
| 38 to 66 | Pale air behind the wings, bone-white blades at the wing tips |
| 45 to 70 | Two walls of dust, stones thrown forward |
| 57 | Flash, sparks and air ring |

**Sound**

| Frame | Sound |
|---|---|
| 8, 20 | Climbing wing beats |
| 38 | Wings fold, falling whistle |
| 48 | Rushing wind |
| 57 | Cut |

**Camera:** Freeze 5 frames at frame 57. shake 0.3 studs for 16 frames from frame 57.

## Coffin Drop

Climbs over the target, hangs still for a moment, then drops talons first.

| Phase | Kind | Frames | Length |
|---|---|---|---|
| Climbs over the target | startup | 0 to 46 | 46 |
| Drop | active | 46 to 62 | 16 |
| Talons stuck, open to hits | hold | 62 to 98 | 36 |
| Tears free | recovery | 98 to 138 | 40 |

**Key poses**

| Frame | Pose |
|---|---|
| 26 | Climbs over its prey |
| 40 | Holds still, talons open |
| 57 | Drops talons first |
| 72 | Talons stuck |
| 84 | Pulls |
| 104 | Tears free |
| 138 | Hovers again |

**Hitboxes**

| Active frames | Shape in studs |
|---|---|
| 57 to 62 | Cylinder: centre 14 ahead, 0 to its left, radius 5.5, height 6 |

**Starting values:** 32 inside 5.5 studs. 9 second cooldown. Talons stuck, open to hits from 62 to 98

**Effects**

| Frame | Effect |
|---|---|
| 20 to 59 | Red circle, 5.5 studs |
| 51 to 60 | White streaks from the talons |
| 59 | Cracks 7 studs wide, 28 stones, dust wall, ground ring |
| 84, 104 | Dust while it pulls free |

**Sound**

| Frame | Sound |
|---|---|
| 40 | Silence, one wing beat |
| 51 | Falling whistle |
| 59 | Heavy impact |
| 84, 104 | Talons scrape free |

**Camera:** Freeze 6 frames at frame 59. shake 0.5 studs for 26 frames from frame 59.

## Hollow Gale

Two giant wing beats. The first is a wall of air, the second a whirlwind that walks forward.

| Phase | Kind | Frames | Length |
|---|---|---|---|
| Rears back | startup | 0 to 28 | 28 |
| First beat | active | 28 to 40 | 12 |
| Rears back | startup | 40 to 58 | 18 |
| Great beat | active | 58 to 72 | 14 |
| Recover | recovery | 72 to 130 | 58 |

**Key poses**

| Frame | Pose |
|---|---|
| 20 | Rears back |
| 34 | Slams the air forward |
| 52 | Rears back further |
| 64 | Second, greater beat |
| 90 | Shakes its wings out |
| 130 | Hovers again |

**Hitboxes**

| Active frames | Shape in studs |
|---|---|
| 34 to 40 | Box: 3 to 15 ahead, -6 to 6 across, 0 to 9 high |
| 66 to 110 | Sphere that follows the projectile |

**Starting values:** 8 and pushes 3 studs, then 26 and lifts the player. 10 second cooldown

**Effects**

| Frame | Effect |
|---|---|
| 6 to 34 | Red lane, 12 studs wide, 2 to 16 studs ahead |
| 40 to 66 | Red lane, 8 studs wide, 7 to 37 studs ahead |
| 34 to 60 | 4 rings of bent air, rolling dust |
| 66 to 110 | Whirlwind 12 studs high, moves .62 studs per frame from 9 studs ahead |

**Sound**

| Frame | Sound |
|---|---|
| 34, 64 | Huge wing beat |
| 66 to 108 | Howling wind |

**Camera:** Freeze 2 frames at frame 35. freeze 3 frames at frame 65. shake 0.18 studs for 12 frames from frame 35. shake 0.35 studs for 22 frames from frame 65.

## Sonido Beak

Sonido: folds up, disappears, appears in front of the target. Three fast stabs, one big one.

| Phase | Kind | Frames | Length |
|---|---|---|---|
| Vanishes | startup | 0 to 30 | 30 |
| Four stabs | active | 30 to 76 | 46 |
| Jaw stuck open, tired | hold | 76 to 100 | 24 |
| Recover | recovery | 100 to 132 | 32 |

**Key poses**

| Frame | Pose |
|---|---|
| 14 | Folds its wings |
| 20 | Sonido |
| 29 | Appears in front of its prey |
| 38 | Beak stabs |
| 48 | Beak stabs |
| 58 | Beak stabs |
| 66 | Winds up the last one |
| 74 | Drives its beak in |
| 90 | Beak stuck in the sand |
| 102 | Pulls free |
| 132 | Hovers again |

**Hitboxes**

| Active frames | Shape in studs |
|---|---|
| 37 to 40 | Sphere of radius 2.2 that follows `Head` |
| 47 to 50 | Sphere of radius 2.2 that follows `Head` |
| 57 to 60 | Sphere of radius 2.2 that follows `Head` |
| 73 to 78 | Sphere of radius 3.2 that follows `Head` |

**Starting values:** 7, 7, 7, then 20. 8 second cooldown. Beak stuck, open to hits from 78 to 100

**Effects**

| Frame | Effect |
|---|---|
| 17 to 22, 27 to 31 | Body breaks into slices, hide the model from 22 to 27 |
| 20, 28 | Air ring and black speed lines |
| 38, 48, 58, 75 | White streak behind the beak, small flash, cold sparks, air ring |
| 75 | Cracks 4.4 studs wide, 16 stones |

**Sound**

| Frame | Sound |
|---|---|
| 20 | Sonido: short static snap |
| 28 | Second snap |
| 38, 48, 58 | Beak stab |
| 75 | Deep stab into sand |
| 102 | Pulls free |

**Camera:** Freeze 2 frames at frame 38. freeze 2 frames at frame 48. freeze 2 frames at frame 58. freeze 5 frames at frame 75. shake 0.1 studs for 8 frames from frame 38. shake 0.1 studs for 8 frames from frame 48. shake 0.1 studs for 8 frames from frame 58. shake 0.32 studs for 16 frames from frame 75.

## Strafing Cero

Climbs, gathers a red Cero in its open beak and slides across the sky while the beam rakes the ground from its left to its right.

| Phase | Kind | Frames | Length |
|---|---|---|---|
| Climbs and charges | startup | 0 to 60 | 60 |
| Strafing beam | active | 60 to 106 | 46 |
| Smoke, open to hits | hold | 106 to 132 | 26 |
| Recover | recovery | 132 to 160 | 28 |

**Key poses**

| Frame | Pose |
|---|---|
| 24 | Climbs |
| 48 | Gathers light in its open beak |
| 62 | Fires while it slides across the sky |
| 104 | Fires while it slides across the sky |
| 110 | Beam cuts out |
| 128 | Coughs smoke |
| 160 | Hovers again |

**Hitboxes**

| Active frames | Shape in studs |
|---|---|
| 62 to 104 | Sphere that follows the projectile |

**Starting values:** 8 every 6 frames on the beam. 15 second cooldown. Open to hits from 106 to 132

**Effects**

| Frame | Effect |
|---|---|
| 14 to 60 | Red orb pulls in streaks. The scene darkens |
| 12 to 60 | Red lane across, 5 studs deep, 21 wide, 17 studs ahead |
| 61 | One inverted frame, flash, beam |
| 62 to 104 | Impact moves from 8.5 studs left to 8.5 studs right, burnt line behind it |
| 106 | Smoke from the beak |

**Sound**

| Frame | Sound |
|---|---|
| 14 to 58 | Rising hum |
| 61 | Cero blast |
| 62 to 104 | Roaring beam |
| 118 | Cough |

**Camera:** Freeze 4 frames at frame 61. shake 0.35 studs for 48 frames from frame 61.
