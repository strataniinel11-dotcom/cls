# Sky Scuttler animation and combat moveset

A wasp hollow that never stops moving. It darts, stings, poisons the ground and carries players into the air.

## How to read the numbers

- 60 frames per second. Seconds = frame ÷ 60.
- Studs are measured from the ground point under the root: ahead, to its left, up. In code, A ahead and U up is `CFrame.new(0, U, -A)`.
- Left and right are the creature’s own.
- Damage and cooldowns are starting values for play testing. Reach and timing were measured on the posed model.
- Travel is on the `Root` bone. Move the character by the same distance when the clip ends, or strip the Root track and move it by script.

## All states

| State | File | Frames | Seconds | Loops | Travel |
|---|---|---|---|---|---|
| Idle | `SkyScuttler_Idle.fbx` | 240 | 4.00 | yes | none |
| Drift | `SkyScuttler_Drift.fbx` | 120 | 2.00 | yes | 10.0 studs/s |
| Pursuit | `SkyScuttler_Pursuit.fbx` | 36 | 0.60 | yes | 26.0 studs/s |
| Flinch | `SkyScuttler_Flinch.fbx` | 40 | 0.67 | no | none |
| Stagger | `SkyScuttler_Stagger.fbx` | 144 | 2.40 | no | -5.0 studs |
| Death | `SkyScuttler_Death.fbx` | 190 | 3.17 | no | +4.0 studs |
| Hive Shriek | `SkyScuttler_HiveShriek.fbx` | 120 | 2.00 | no | none |
| Needle Volley | `SkyScuttler_NeedleVolley.fbx` | 136 | 2.27 | no | -1.5 studs |
| Zigzag Impale | `SkyScuttler_ZigzagImpale.fbx` | 146 | 2.43 | no | +14.5 studs |
| Carrion Lift | `SkyScuttler_CarrionLift.fbx` | 176 | 2.93 | no | +11.5 studs |
| Carrion Lift, missed | `SkyScuttler_CarrionLift_Miss.fbx` | 118 | 1.97 | no | +11.0 studs |
| Acid Rain | `SkyScuttler_AcidRain.fbx` | 160 | 2.67 | no | +28.4 studs |
| Stinger Cero | `SkyScuttler_StingerCero.fbx` | 166 | 2.77 | no | -2.0 studs |
| Enraged Idle | `SkyScuttler_EnragedIdle.fbx` | 96 | 1.60 | yes | none |

When enraged, play every attack at 1.2× speed.

## Idle

Hovers with buzzing wings, darts sideways, turns its mask to stare, then cleans its mandibles with its front legs.

| Phase | Kind | Frames | Length |
|---|---|---|---|
| Loop | hold | 0 to 240 | 240 |

**Key poses**

| Frame | Pose |
|---|---|
| 0 | Hovers, wings a blur |
| 38 | Darts left |
| 74 | Turns its mask at you |
| 92 | Darts right |
| 136 | Cleans its mandibles |
| 196 | Settles |

**Hitboxes**

None.

**Effects**

| Frame | Effect |
|---|---|
| every 40 | Thin draft of dust under it |

**Sound**

| Frame | Sound |
|---|---|
| loop | Low wasp buzz, slightly wavering |
| 46, 92 | Buzz rises for a moment |
| 140 | Dry clicking |

## Drift

Weaves left and right toward its target.

| Phase | Kind | Frames | Length |
|---|---|---|---|
| Loop | hold | 0 to 120 | 120 |

**Key poses**

| Frame | Pose |
|---|---|
| 0 | Weaves toward its prey |
| 60 | Weaves back |

**Hitboxes**

None.

**Sound**

| Frame | Sound |
|---|---|
| loop | Buzz |

## Pursuit

Body flat, legs tucked in, stinger trailing.

| Phase | Kind | Frames | Length |
|---|---|---|---|
| Loop | hold | 0 to 36 | 36 |

**Key poses**

| Frame | Pose |
|---|---|
| 0 | Body flat, stinger trailing |

**Hitboxes**

None.

**Sound**

| Frame | Sound |
|---|---|
| loop | High, angry buzz |

## Flinch

The mask is knocked aside and the wings lose their beat.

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
| 0 | Bone crack, buzz cuts out for 10 frames |

**Camera:** Freeze 3 frames at frame 0.

## Stagger

Wings stop, it drops onto its legs, shakes its head and lifts off again. The main damage window.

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
| 118 | Dust ring on take-off |

**Sound**

| Frame | Sound |
|---|---|
| 0 | Heavy bone crack |
| 27 | Light body hits sand |
| 110 | Buzz starts again |

**Camera:** Freeze 5 frames at frame 0. shake 0.16 studs for 10 frames from frame 0. shake 0.28 studs for 16 frames from frame 27.

## Death

The mask splits, the wings stutter, it goes limp and drops. Mask first, then body, turn to black ash and pale spirit particles.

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
| 92 to 134 | Mask dissolves |
| 100 to 186 | Body dissolves, ash and spirit particles rise |

**Sound**

| Frame | Sound |
|---|---|
| 0 to 56 | Broken, stuttering buzz |
| 44 | Hollow scream |
| 75 | Body crash |
| 96 | Dry ash wind |

**Camera:** Freeze 7 frames at frame 0. shake 0.2 studs for 12 frames from frame 0. shake 0.34 studs for 22 frames from frame 75.

## Hive Shriek

The enrage. Folds its wings and drops, then opens them and makes them scream.

| Phase | Kind | Frames | Length |
|---|---|---|---|
| Folds its wings, drops | startup | 0 to 38 | 38 |
| Wing shriek | active | 38 to 86 | 48 |
| Settles, enraged | recovery | 86 to 120 | 34 |

**Key poses**

| Frame | Pose |
|---|---|
| 14 | Wings snap shut |
| 28 | Falls |
| 41 | Wings open and scream |
| 120 | Enraged |

**Hitboxes**

None.

**Starting values:** no damage. Pushes players within 12 studs back 3.5 studs. Use once at 50% health

**Effects**

| Frame | Effect |
|---|---|
| 29 | Dust where it catches itself |
| 40 | 8 rings of bent air, ground ring, rolling dust |
| 38 to 90 | Air shivers at the wing tips |
| 42 | Dark green pressure starts to pour off the body |

**Sound**

| Frame | Sound |
|---|---|
| 14 | Buzz cuts out |
| 38 | Piercing wing scream, 48 frames |

**Camera:** shake 0.22 studs for 46 frames from frame 40.

## Needle Volley

Curls its stinger forward and fires five bone needles. They stick in the sand, glow, and burst together.

| Phase | Kind | Frames | Length |
|---|---|---|---|
| Curls its stinger forward | startup | 0 to 34 | 34 |
| Five needles | active | 34 to 64 | 30 |
| Needles burst | active | 84 to 92 | 8 |
| Recover | recovery | 92 to 136 | 44 |

**Key poses**

| Frame | Pose |
|---|---|
| 22 | Curls its stinger forward |
| 32 | Aims left |
| 41 | Aims centre |
| 48 | Aims right |
| 78 | Watches them glow |
| 136 | Hovers again |

**Hitboxes**

| Active frames | Shape in studs |
|---|---|
| 38 to 42 | Sphere that follows the projectile |
| 45 to 49 | Sphere that follows the projectile |
| 52 to 56 | Sphere that follows the projectile |
| 59 to 63 | Sphere that follows the projectile |
| 66 to 70 | Sphere that follows the projectile |
| 84 to 87 | Cylinder: centre 15 ahead, 5 to its left, radius 3.4, height 5 |
| 84 to 87 | Cylinder: centre 16 ahead, 0 to its left, radius 3.4, height 5 |
| 84 to 87 | Cylinder: centre 15 ahead, -5 to its left, radius 3.4, height 5 |
| 84 to 87 | Cylinder: centre 20 ahead, 2.6 to its left, radius 3.4, height 5 |
| 84 to 87 | Cylinder: centre 12 ahead, -2.6 to its left, radius 3.4, height 5 |

**Starting values:** 8 for each needle, then 18 inside 3.4 studs of each burst. 9 second cooldown

**Effects**

| Frame | Effect |
|---|---|
| 14 to 84 | A red circle for every needle. It grows from 1.8 to 3.4 studs when the needle lands |
| 34, 41, 48, 55, 62 | Needle leaves the stinger, 6 frames of flight |
| 44 to 84 | Green light swells in each needle |
| 84 | Five bursts: flash, bone splinters, cracks |

**Sound**

| Frame | Sound |
|---|---|
| 34, 41, 48, 55, 62 | Sharp spit |
| 40, 47, 54, 61, 68 | Needle hits sand |
| 64 to 84 | Rising whine |
| 84 | Five overlapping cracks |

**Camera:** Freeze 4 frames at frame 84. shake 0.3 studs for 18 frames from frame 84.

## Zigzag Impale

Three Sonido darts, left, right and up, then it drops stinger first.

| Phase | Kind | Frames | Length |
|---|---|---|---|
| Locks on | startup | 0 to 20 | 20 |
| Three Sonido darts | startup | 20 to 56 | 36 |
| Impale | active | 56 to 66 | 10 |
| Stinger stuck, open to hits | hold | 66 to 106 | 40 |
| Recover | recovery | 106 to 146 | 40 |

**Key poses**

| Frame | Pose |
|---|---|
| 14 | Draws back |
| 24 | Dart left |
| 36 | Dart right |
| 47 | Dart up |
| 54 | Cocks its stinger |
| 60 | Impales |
| 78 | Stinger stuck |
| 90 | Pulls at it |
| 110 | Tears free |
| 146 | Hovers again |

**Hitboxes**

| Active frames | Shape in studs |
|---|---|
| 56 to 64 | Sphere of radius 3.4 that follows `Abdomen3` |

**Starting values:** 30 inside 3.4 studs. 8 second cooldown. Stinger stuck, open to hits from 66 to 106

**Effects**

| Frame | Effect |
|---|---|
| 8 to 60 | Red circle on the target |
| 20, 33, 44 | Body breaks into slices, black and pale speed lines, ring of bent air |
| 55 to 61 | White streak behind the stinger |
| 60 | Cracks 5.4 studs wide, 22 stones, dust wall, acid stain |

**Sound**

| Frame | Sound |
|---|---|
| 20, 33, 44 | Sonido: short static snap |
| 55 | Falling whine |
| 60 | Heavy stab into sand |
| 80, 92 | Stinger grinds |
| 106 | Pulls free |

**Camera:** Freeze 6 frames at frame 60. shake 0.42 studs for 22 frames from frame 60.

## Carrion Lift

Dives, clutches the player with all six legs, climbs, stings twice in the air and throws them down. If it misses it clutches nothing, bowls over and is open to hits.

| Phase | Kind | Frames | Length |
|---|---|---|---|
| Rises, legs open | startup | 0 to 34 | 34 |
| Clutch | active | 34 to 44 | 10 |
| Climbs with its prey | active | 44 to 74 | 30 |
| Stings twice | active | 74 to 100 | 26 |
| Throws it down | active | 100 to 114 | 14 |
| Recover | recovery | 114 to 176 | 62 |

**Key poses**

| Frame | Pose |
|---|---|
| 20 | Rises, legs open |
| 41 | Dives and clutches |
| 46 | Clutches |
| 68 | Climbs with its prey |
| 76 | Draws its stinger back |
| 80 | Stings |
| 92 | Stings again |
| 100 | Swings it up |
| 107 | Throws it down |
| 144 | Sinks back down |
| 176 | Hovers again |

**Hitboxes**

| Active frames | Shape in studs |
|---|---|
| 37 to 44 | Sphere of radius 3.6 that follows `Thorax` |

**Starting values:** 6 on the clutch, 9 for each sting, 16 on the ground. 12 second cooldown. On a miss it is open to hits from 44 to 84

**Effects**

| Frame | Effect |
|---|---|
| 8 to 42 | Red lane, 6 studs wide, 1 to 14 studs ahead |
| 33 to 43 | Pale air behind the wings, white streaks at the claws |
| 42 | Dust, flash |
| 81, 93 | White streak from the stinger, green flash, acid drops |
| 106 to 116 | Falling lines |
| 115 | Player lands: cracks 5.6 studs wide, 20 stones |

**Sound**

| Frame | Sound |
|---|---|
| 33 | Diving whine |
| 42 | Legs snap shut |
| 80, 92 | Sting |
| 107 | Throw |
| 115 | Body hits sand |

**Camera:** Freeze 4 frames at frame 42. freeze 3 frames at frame 80. freeze 3 frames at frame 92. freeze 5 frames at frame 115. shake 0.2 studs for 12 frames from frame 42. shake 0.12 studs for 8 frames from frame 80. shake 0.16 studs for 8 frames from frame 92. shake 0.45 studs for 22 frames from frame 115.

## Acid Rain

Flies over the target and sprays acid. Seven pools stay on the ground until frame 146.

| Phase | Kind | Frames | Length |
|---|---|---|---|
| Climbs, abdomen swells | startup | 0 to 38 | 38 |
| Rains acid along its path | active | 38 to 92 | 54 |
| Drained, open to hits | hold | 92 to 126 | 34 |
| Recover | recovery | 126 to 160 | 34 |

**Key poses**

| Frame | Pose |
|---|---|
| 22 | Climbs |
| 36 | Abdomen swells |
| 44 | Sprays as it flies over |
| 90 | Sprays as it flies over |
| 100 | Brakes |
| 118 | Sinks, drained |
| 160 | Hovers again |

**Hitboxes**

| Active frames | Shape in studs |
|---|---|
| 50 to 146 | Cylinder: centre 4.5 ahead, -1.9 to its left, radius 2.6, height 1.6 |
| 57 to 146 | Cylinder: centre 8.15 ahead, 1.9 to its left, radius 2.6, height 1.6 |
| 64 to 146 | Cylinder: centre 11.8 ahead, -1.9 to its left, radius 2.6, height 1.6 |
| 71 to 146 | Cylinder: centre 15.46 ahead, 1.9 to its left, radius 2.6, height 1.6 |
| 78 to 146 | Cylinder: centre 19.11 ahead, -1.9 to its left, radius 2.6, height 1.6 |
| 85 to 146 | Cylinder: centre 22.76 ahead, 1.9 to its left, radius 2.6, height 1.6 |
| 92 to 146 | Cylinder: centre 26.41 ahead, -1.9 to its left, radius 2.6, height 1.6 |

**Starting values:** 5 every 12 frames while standing in a pool. 12 second cooldown. Drained, open to hits from 92 to 126

**Effects**

| Frame | Effect |
|---|---|
| 8 to 50 | Red lane, 9 studs wide, 4 to 29 studs ahead |
| 14 to 40 | Green glow swells in the abdomen |
| 41 to 105 | Falling drops |
| 50 to 92 | Seven burnt pools with a glowing rim, 2.6 studs each, bubbles and thin smoke |

**Sound**

| Frame | Sound |
|---|---|
| 14 to 38 | Wet swelling sound |
| 41 to 92 | Spraying hiss |
| 50 to 146 | Sizzle |

## Stinger Cero

Three Ceros from the stinger: left, right, then a heavy one straight ahead.

| Phase | Kind | Frames | Length |
|---|---|---|---|
| Charges its stinger | startup | 0 to 54 | 54 |
| First shot | active | 54 to 64 | 10 |
| Second shot | active | 76 to 86 | 10 |
| Last, heavy shot | active | 102 to 118 | 16 |
| Smoke, open to hits | hold | 118 to 142 | 24 |
| Recover | recovery | 142 to 166 | 24 |

**Key poses**

| Frame | Pose |
|---|---|
| 24 | Climbs, stinger forward |
| 50 | Aims left |
| 72 | Aims right |
| 96 | Aims straight ahead |
| 126 | Stinger smokes |
| 166 | Hovers again |

**Hitboxes**

| Active frames | Shape in studs |
|---|---|
| 55 to 59 | Cylinder: centre 14 ahead, 4.6 to its left, radius 2.6, height 6 |
| 77 to 81 | Cylinder: centre 14 ahead, -4.6 to its left, radius 2.6, height 6 |
| 103 to 107 | Cylinder: centre 17 ahead, 0 to its left, radius 4.2, height 6 |

**Starting values:** 12 inside 2.6 studs, 12 inside 2.6 studs, 30 inside 4.2 studs. 15 second cooldown. Open to hits from 118 to 142

**Effects**

| Frame | Effect |
|---|---|
| 28, 50, 76 | Red circle for each shot, 26 frames before it |
| 14 to 54 | Green orb at the stinger pulls in streaks. The scene darkens |
| 54, 76 | Flash and thin beam, 7 frames, cracks 4 studs wide |
| 102 | Flash and thick beam, 13 frames, cracks 6.3 studs wide, 26 stones, ground ring |
| 116 | Smoke from the stinger |

**Sound**

| Frame | Sound |
|---|---|
| 14 to 54 | Rising hum |
| 54, 76 | Short Cero crack |
| 85 to 102 | Deep rising hum |
| 102 | Full Cero blast |

**Camera:** Freeze 2 frames at frame 54. freeze 2 frames at frame 76. freeze 5 frames at frame 102. shake 0.2 studs for 12 frames from frame 54. shake 0.2 studs for 12 frames from frame 76. shake 0.45 studs for 26 frames from frame 102.
