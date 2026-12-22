# Hexcrawler animation and combat moveset

A six-legged hollow with a human mask. It hunts low and patient, pins its prey with silk, then opens the hole in its chest and fires.

## How to read the numbers

- 60 frames per second. Seconds = frame ÷ 60.
- Studs are measured from the ground point under the root: ahead, to its left, up. In code, A ahead and U up is `CFrame.new(0, U, -A)`.
- Left and right are the creature’s own.
- Damage and cooldowns are starting values for play testing. Reach and timing were measured on the posed model.
- Travel is on the `Root` bone. Move the character by the same distance when the clip ends, or strip the Root track and move it by script.

## All states

| State | File | Frames | Seconds | Loops | Travel |
|---|---|---|---|---|---|
| Idle | `Hexcrawler_Idle.fbx` | 240 | 4.00 | yes | none |
| Walk | `Hexcrawler_Walk.fbx` | 56 | 0.93 | yes | 5.7 studs/s |
| Run | `Hexcrawler_Run.fbx` | 26 | 0.43 | yes | 22.0 studs/s |
| Flinch | `Hexcrawler_Flinch.fbx` | 34 | 0.57 | no | none |
| Stagger | `Hexcrawler_Stagger.fbx` | 130 | 2.17 | no | -4.6 studs |
| Death | `Hexcrawler_Death.fbx` | 170 | 2.83 | no | -1.6 studs |
| Hollow Roar | `Hexcrawler_HollowRoar.fbx` | 104 | 1.73 | no | none |
| Skewer Combo | `Hexcrawler_SkewerCombo.fbx` | 122 | 2.03 | no | +6.0 studs |
| Crushing Leap | `Hexcrawler_CrushingLeap.fbx` | 128 | 2.13 | no | +17.0 studs |
| Silk Snare | `Hexcrawler_SilkSnare.fbx` | 142 | 2.37 | no | none |
| Hex Spikes | `Hexcrawler_HexSpikes.fbx` | 132 | 2.20 | no | none |
| Hollow Cero | `Hexcrawler_HollowCero.fbx` | 150 | 2.50 | no | -1.6 studs |
| Enraged Idle | `Hexcrawler_EnragedIdle.fbx` | 96 | 1.60 | yes | none |

When enraged, play every attack at 1.2× speed.

## Idle

Heavy breathing through the whole shell. The mask searches left, then tilts, and single legs tap the sand.

| Phase | Kind | Frames | Length |
|---|---|---|---|
| Loop | hold | 0 to 240 | 240 |

**Key poses**

| Frame | Pose |
|---|---|
| 0 | Stands and breathes |
| 84 | Looks to its left |
| 158 | Tilts its mask |

**Hitboxes**

None.

**Sound**

| Frame | Sound |
|---|---|
| 0 | Slow, hollow breath, audible within 40 studs |
| 52 | Dry claw tap |
| 196 | Two quick claw taps |

## Walk

Three legs swing while three carry the body. The tail lags behind the hips.

| Phase | Kind | Frames | Length |
|---|---|---|---|
| Loop | hold | 0 to 56 | 56 |

**Key poses**

| Frame | Pose |
|---|---|
| 0 | One half of the legs swing |
| 28 | The other half swing |

**Hitboxes**

None.

**Effects**

| Frame | Effect |
|---|---|
| each footfall | 2 small dust puffs |

**Sound**

| Frame | Sound |
|---|---|
| 0 and 28 | Three soft claw ticks, a few milliseconds apart |

## Run

The same tripod gait, low and stretched, with the mask held level.

| Phase | Kind | Frames | Length |
|---|---|---|---|
| Loop | hold | 0 to 26 | 26 |

**Key poses**

| Frame | Pose |
|---|---|
| 0 | First three legs reach |
| 13 | Other three legs reach |

**Hitboxes**

None.

**Effects**

| Frame | Effect |
|---|---|
| each footfall | 3 dust puffs and one chip of stone |

**Sound**

| Frame | Sound |
|---|---|
| 0 and 13 | Fast triple claw hit |

**Camera:** shake 0.04 studs for 7 frames from frame 3. shake 0.04 studs for 7 frames from frame 16.

## Flinch

A hit snaps the mask aside.

| Phase | Kind | Frames | Length |
|---|---|---|---|
| Knocked back | startup | 0 to 7 | 7 |
| Recover | recovery | 7 to 34 | 27 |

**Key poses**

| Frame | Pose |
|---|---|
| 4 | Mask snaps aside |
| 18 | Shakes it off |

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

The front end is thrown up, then all six legs give out. Players get a 70 frame window.

| Phase | Kind | Frames | Length |
|---|---|---|---|
| Blown back | startup | 0 to 22 | 22 |
| Down, open to hits | hold | 22 to 92 | 70 |
| Gets up | recovery | 92 to 130 | 38 |

**Key poses**

| Frame | Pose |
|---|---|
| 5 | Front end is thrown up |
| 22 | Legs give out |
| 52 | Heaves for breath |
| 106 | Pushes itself up |
| 130 | Ready again |

**Hitboxes**

None.

**Effects**

| Frame | Effect |
|---|---|
| 0 | White flash, 14 bone chips |
| 22 | Dust ring under the belly |

**Sound**

| Frame | Sound |
|---|---|
| 0 | Heavy bone crack |
| 22 | Shell slams into sand |

**Camera:** Freeze 5 frames at frame 0. shake 0.18 studs for 10 frames from frame 0. shake 0.28 studs for 18 frames from frame 22.

## Death

The mask splits, it screams at the sky and collapses. The mask burns away first, then the body turns to black ash and pale spirit particles.

| Phase | Kind | Frames | Length |
|---|---|---|---|
| Last blow | startup | 0 to 18 | 18 |
| Collapse | active | 18 to 46 | 28 |
| Breaks into spirit dust | recovery | 46 to 170 | 124 |

**Key poses**

| Frame | Pose |
|---|---|
| 6 | Mask is split |
| 18 | Screams at the sky |
| 38 | Crashes down |
| 96 | Legs draw in |
| 170 | Gone |

**Hitboxes**

None.

**Effects**

| Frame | Effect |
|---|---|
| 0 | Mask flash and 20 bone chips |
| 38 | Dust and cracked ground |
| 70 to 118 | Mask dissolves with a pale blue edge |
| 84 to 168 | Body dissolves, black ash and spirit particles rise |

**Sound**

| Frame | Sound |
|---|---|
| 8 | Long hollow scream |
| 38 | Body crash |
| 84 | Dry ash wind that fades out |

**Camera:** Freeze 7 frames at frame 0. shake 0.2 studs for 12 frames from frame 0. shake 0.42 studs for 24 frames from frame 38.

## Hollow Roar

The enrage. It coils, rears on four legs and screams, then stamps down with burning eyes.

| Phase | Kind | Frames | Length |
|---|---|---|---|
| Coils down | startup | 0 to 28 | 28 |
| Roar | active | 28 to 62 | 34 |
| Settles, enraged | recovery | 62 to 104 | 42 |

**Key poses**

| Frame | Pose |
|---|---|
| 18 | Sinks and tucks its mask |
| 33 | Rears up and screams |
| 68 | Front legs stamp down |
| 104 | Enraged |

**Hitboxes**

| Active frames | Shape in studs |
|---|---|
| 34 to 58 | Ring on the ground: centre 0 ahead, radius 4.7 growing to 22.3, 4 high. Jump over it |

**Starting values:** no damage. Pushes players within 14 studs back 4 studs. Use once at 50% health

**Effects**

| Frame | Effect |
|---|---|
| 33 | 4 rings of bent air from the mask, ground ring to 21 studs |
| 40 | Dark red pressure starts to pour off the shell |
| 68 | Cracks under both front claws |

**Sound**

| Frame | Sound |
|---|---|
| 33 | Layered hollow roar, 30 frames |
| 68 | Double stamp |

**Camera:** shake 0.22 studs for 34 frames from frame 33. shake 0.3 studs for 16 frames from frame 68.

## Skewer Combo

Left stab, right stab, then it rears and drives both front legs in. The first two track the target until 4 frames before contact.

| Phase | Kind | Frames | Length |
|---|---|---|---|
| Wind up | startup | 0 to 22 | 22 |
| Stab | active | 22 to 28 | 6 |
| Swap | startup | 28 to 41 | 13 |
| Stab | active | 41 to 47 | 6 |
| Rear up | startup | 47 to 72 | 25 |
| Double stab | active | 72 to 79 | 7 |
| Recover | recovery | 79 to 122 | 43 |

**Key poses**

| Frame | Pose |
|---|---|
| 17 | Draws the left leg back |
| 26 | First stab |
| 41 | Swaps sides |
| 45 | Second stab |
| 66 | Rears for the double |
| 77 | Both legs drive in |
| 96 | Pulls them free |
| 122 | Ready again |

**Hitboxes**

| Active frames | Shape in studs |
|---|---|
| 24 to 30 | Sphere of radius 1.5 that follows `LeftFrontFoot` |
| 43 to 49 | Sphere of radius 1.5 that follows `RightFrontFoot` |
| 75 to 81 | Box: 6.5 to 15.5 ahead, -4.6 to 4.6 across, 0 to 6 high |

**Starting values:** 14, 14, then 26 damage. 4 second cooldown

**Effects**

| Frame | Effect |
|---|---|
| 21, 40, 72 | Red smear behind each claw |
| 26, 45 | Dust, stone chips and sparks at the claw |
| 77 | Cracked ground 5 studs wide, dust ring, sparks |

**Sound**

| Frame | Sound |
|---|---|
| 22, 41 | Air cut |
| 26, 45 | Stab into sand |
| 77 | Heavy double impact |

**Camera:** Freeze 3 frames at frame 26. freeze 3 frames at frame 45. freeze 6 frames at frame 77. shake 0.12 studs for 10 frames from frame 26. shake 0.12 studs for 10 frames from frame 45. shake 0.34 studs for 18 frames from frame 77.

## Crushing Leap

It drops flat, springs 10 studs high with its legs folded and lands on the marked circle.

| Phase | Kind | Frames | Length |
|---|---|---|---|
| Crouch | startup | 0 to 30 | 30 |
| Leap | startup | 30 to 66 | 36 |
| Crush | active | 66 to 74 | 8 |
| Recover | recovery | 74 to 128 | 54 |

**Key poses**

| Frame | Pose |
|---|---|
| 20 | Crouches |
| 34 | Leaves the ground |
| 50 | Top of the jump |
| 62 | Hangs, legs folded |
| 70 | Lands on the target |
| 100 | Peels itself up |
| 128 | Ready again |

**Hitboxes**

| Active frames | Shape in studs |
|---|---|
| 67 to 73 | Cylinder: centre 17 ahead, 0 to its left, radius 6.5, height 6 |
| 72 to 88 | Ring on the ground: centre 17 ahead, radius 7.2 growing to 17.2, 2.2 high. Jump over it |

**Starting values:** 38 inside the circle, 16 from the ring. 9 second cooldown

**Effects**

| Frame | Effect |
|---|---|
| 34 | Take-off dust, thin air trails on the back claws |
| 34 | Red warning circle of 6.5 studs that fills until landing |
| 70 | Cracks 9 studs wide with a red glow, 40 stones, dust wall, ground ring |

**Sound**

| Frame | Sound |
|---|---|
| 34 | Shell creak and spring |
| 62 | Rush of air |
| 70 | Ground slam with a low thump |

**Camera:** Freeze 6 frames at frame 70. shake 0.12 studs for 10 frames from frame 34. shake 0.55 studs for 28 frames from frame 70.

## Silk Snare

The tail arches over its back and spits silk. A caught player is reeled 7.6 studs closer.

| Phase | Kind | Frames | Length |
|---|---|---|---|
| Arches its tail | startup | 0 to 40 | 40 |
| Spits silk | active | 40 to 48 | 8 |
| Web holds | hold | 48 to 86 | 38 |
| Reels in | active | 86 to 100 | 14 |
| Recover | recovery | 100 to 142 | 42 |

**Key poses**

| Frame | Pose |
|---|---|
| 18 | Raises its tail |
| 30 | Tail arches over its back |
| 44 | Spits the web |
| 74 | Thread goes tight |
| 93 | Hauls the target in |
| 142 | Ready again |

**Hitboxes**

| Active frames | Shape in studs |
|---|---|
| 46 to 52 | Cylinder: centre 15 ahead, 0 to its left, radius 3.6, height 3 |

**Starting values:** 8 damage and a 40 frame hold. 11 second cooldown. If the web misses, skip the reel and blend to Idle at frame 74

**Effects**

| Frame | Effect |
|---|---|
| 14 to 38 | Silk gathers at the tail tip |
| 44 | Spinning web in flight, 5 frames |
| 49 | Web 4 studs wide on the ground, four hanging threads that tighten at 74 |
| 93 | Threads snap tight and drag the target |

**Sound**

| Frame | Sound |
|---|---|
| 18 | Wet stretching |
| 44 | Spit and whip |
| 49 | Sticky slap |
| 93 | Rope tension, then a yank |

**Camera:** Freeze 2 frames at frame 93. shake 0.06 studs for 8 frames from frame 44. shake 0.16 studs for 12 frames from frame 93.

## Hex Spikes

All six claws drive into the sand. Red lines race out and draw a hexagon, then a spike erupts from each corner and one from the middle.

| Phase | Kind | Frames | Length |
|---|---|---|---|
| Rises tall | startup | 0 to 32 | 32 |
| Legs drive in | active | 32 to 40 | 8 |
| Six marks close in | startup | 40 to 60 | 20 |
| Spikes erupt | active | 60 to 74 | 14 |
| Recover | recovery | 74 to 132 | 58 |

**Key poses**

| Frame | Pose |
|---|---|
| 22 | Stands up on its claws |
| 37 | Drives its claws into the sand |
| 58 | Pushes power down its legs |
| 64 | Heaves the ground open |
| 96 | Works its claws loose |
| 132 | Ready again |

**Hitboxes**

| Active frames | Shape in studs |
|---|---|
| 60 to 67 | Cylinder: centre 14.6 ahead, 0 to its left, radius 1.5, height 6 |
| 62 to 69 | Cylinder: centre 12.8 ahead, 3.12 to its left, radius 1.5, height 6 |
| 63 to 70 | Cylinder: centre 9.2 ahead, 3.12 to its left, radius 1.5, height 6 |
| 65 to 72 | Cylinder: centre 7.4 ahead, 0 to its left, radius 1.5, height 6 |
| 66 to 73 | Cylinder: centre 9.2 ahead, -3.12 to its left, radius 1.5, height 6 |
| 68 to 75 | Cylinder: centre 12.8 ahead, -3.12 to its left, radius 1.5, height 6 |
| 71 to 78 | Cylinder: centre 11 ahead, 0 to its left, radius 2, height 8 |

**Starting values:** 12 per spike, 24 from the middle one. 10 second cooldown

**Effects**

| Frame | Effect |
|---|---|
| 37 | Dust at all six claws, red energy runs through the sand |
| 60 to 70 | Six chitin spikes, one every 1.6 frames |
| 71 | Centre spike, 8.6 studs tall, with a red flash |
| 94 to 112 | Spikes sink back |

**Sound**

| Frame | Sound |
|---|---|
| 37 | Six claws punch in |
| 40 to 58 | Rising rumble |
| 60 to 71 | Fast series of stone cracks |

**Camera:** Freeze 3 frames at frame 64. shake 0.22 studs for 14 frames from frame 37. shake 0.18 studs for 12 frames from frame 60. shake 0.36 studs for 22 frames from frame 64.

## Hollow Cero

It braces on six legs and gathers power in the hole through its chest, then fires straight ahead for 44 frames.

| Phase | Kind | Frames | Length |
|---|---|---|---|
| Braces and charges | startup | 0 to 58 | 58 |
| Blast | active | 58 to 104 | 46 |
| Smoking, open to hits | hold | 104 to 124 | 20 |
| Recover | recovery | 124 to 150 | 26 |

**Key poses**

| Frame | Pose |
|---|---|
| 16 | Plants all six legs |
| 44 | Power gathers in the hole |
| 61 | Fires from its chest |
| 80 | Holds the blast |
| 110 | Blast cuts out |
| 150 | Ready again |

**Hitboxes**

| Active frames | Shape in studs |
|---|---|
| 60 to 104 | Box: 3 to 3 growing to 43 ahead, -1.7 to 1.7 across, 0.8 to 5 high |

**Starting values:** 9 damage every 6 frames. 16 second cooldown. Open to hits from 104 to 124

**Effects**

| Frame | Effect |
|---|---|
| 12 to 60 | Dark-edged red orb grows in the hole and pulls in streaks. The scene darkens |
| 14 to 60 | Red lane on the ground |
| 60 | One inverted frame, white-red flash, then the beam: white core, red body, torn dark skin |
| 60 to 104 | Lightning around the beam, scorched ground with a hot rim |
| 104 to 140 | Smoke from the hole |

**Sound**

| Frame | Sound |
|---|---|
| 12 to 60 | Rising charge hum |
| 60 | Deep blast |
| 60 to 104 | Beam roar |
| 104 | Hiss |

**Camera:** Freeze 4 frames at frame 60. shake 0.4 studs for 50 frames from frame 60. shake 0.14 studs for 24 frames from frame 84.
