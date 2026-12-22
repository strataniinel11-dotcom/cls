# Spinebreaker animation and combat moveset

The boss. A mountain of muscle with a dinosaur skull, bone fists and a hollow hole straight through its chest. Slow to start, impossible to stop.

## How to read the numbers

- 60 frames per second. Seconds = frame ÷ 60.
- Studs are measured from the ground point under the root: ahead, to its left, up. In code, A ahead and U up is `CFrame.new(0, U, -A)`.
- Left and right are the creature’s own.
- Damage and cooldowns are starting values for play testing. Reach and timing were measured on the posed model.
- Travel is on the `Root` bone. Move the character by the same distance when the clip ends, or strip the Root track and move it by script.

## All states

| State | File | Frames | Seconds | Loops | Travel |
|---|---|---|---|---|---|
| Idle | `Spinebreaker_Idle.fbx` | 240 | 4.00 | yes | none |
| Walk | `Spinebreaker_Walk.fbx` | 76 | 1.27 | yes | 3.2 studs/s |
| Charge Run | `Spinebreaker_ChargeRun.fbx` | 42 | 0.70 | yes | 11.8 studs/s |
| Flinch | `Spinebreaker_Flinch.fbx` | 38 | 0.63 | no | none |
| Stagger | `Spinebreaker_Stagger.fbx` | 140 | 2.33 | no | -3.6 studs |
| Death | `Spinebreaker_Death.fbx` | 186 | 3.10 | no | none |
| Bonequake Roar | `Spinebreaker_BonequakeRoar.fbx` | 124 | 2.07 | no | none |
| Bonecrusher | `Spinebreaker_Bonecrusher.fbx` | 150 | 2.50 | no | +10.1 studs |
| Bull Rush | `Spinebreaker_BullRush.fbx` | 156 | 2.60 | no | +27.0 studs |
| Spine Eruption | `Spinebreaker_SpineEruption.fbx` | 158 | 2.63 | no | none |
| Spinebreak | `Spinebreaker_Spinebreak.fbx` | 186 | 3.10 | no | +4.9 studs |
| Spinebreak, missed | `Spinebreaker_Spinebreak_Miss.fbx` | 116 | 1.93 | no | +4.9 studs |
| Titan Cero | `Spinebreaker_TitanCero.fbx` | 180 | 3.00 | no | -3.2 studs |
| Enraged Idle | `Spinebreaker_EnragedIdle.fbx` | 96 | 1.60 | yes | none |

When enraged, play every attack at 1.2× speed.

## Idle

Huge slow breathing. Rolls its shoulders, looks for prey, opens and closes its fists.

| Phase | Kind | Frames | Length |
|---|---|---|---|
| Loop | hold | 0 to 240 | 240 |

**Key poses**

| Frame | Pose |
|---|---|
| 0 | Huge, slow breathing |
| 56 | Shoulders roll |
| 100 | Looks for prey |
| 150 | Opens and closes its fists |

**Hitboxes**

None.

**Sound**

| Frame | Sound |
|---|---|
| 0 and 120 | Deep breath, audible within 70 studs |
| 150, 200 | Bone knuckles crack |

## Walk

Heavy rolling steps, fists swinging low.

| Phase | Kind | Frames | Length |
|---|---|---|---|
| Loop | hold | 0 to 76 | 76 |

**Key poses**

| Frame | Pose |
|---|---|
| 0 | Left foot lands |
| 38 | Right foot lands |

**Hitboxes**

None.

**Effects**

| Frame | Effect |
|---|---|
| 0 and 38 | 6 dust puffs and 2 stones at the foot, very small camera shake |

**Sound**

| Frame | Sound |
|---|---|
| 0 and 38 | Ground-shaking footstep |

**Camera:** shake 0.1 studs for 10 frames from frame 0. shake 0.1 studs for 10 frames from frame 38.

## Charge Run

Low gorilla charge with the skull forward.

| Phase | Kind | Frames | Length |
|---|---|---|---|
| Loop | hold | 0 to 42 | 42 |

**Key poses**

| Frame | Pose |
|---|---|
| 0 | Left foot lands |
| 21 | Right foot lands |

**Hitboxes**

None.

**Effects**

| Frame | Effect |
|---|---|
| 0 and 21 | 8 dust puffs and 5 stones thrown back, small camera shake |

**Sound**

| Frame | Sound |
|---|---|
| 0 and 21 | Heavier footstep, grunt every second step |

**Camera:** shake 0.16 studs for 9 frames from frame 0. shake 0.16 studs for 9 frames from frame 21.

## Flinch

The skull is knocked aside. Use only for big hits.

| Phase | Kind | Frames | Length |
|---|---|---|---|
| Knocked back | startup | 0 to 7 | 7 |
| Recover | recovery | 7 to 38 | 31 |

**Key poses**

| Frame | Pose |
|---|---|
| 4 | Mask snaps aside |
| 19 | Shakes it off |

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

Knocked back, drops on one knee and one fist. The main damage window of the fight.

| Phase | Kind | Frames | Length |
|---|---|---|---|
| Thrown back | startup | 0 to 26 | 26 |
| On one knee, open to hits | hold | 26 to 96 | 70 |
| Gets up | recovery | 96 to 140 | 44 |

**Key poses**

| Frame | Pose |
|---|---|
| 5 | Mask thrown back |
| 26 | Drops on one knee |
| 52 | Heaves for breath |
| 109 | Pushes itself up |

**Hitboxes**

None.

**Effects**

| Frame | Effect |
|---|---|
| 0 | White flash, 14 bone chips |
| 26 | Dust under the knee |

**Sound**

| Frame | Sound |
|---|---|
| 0 | Heavy bone crack |
| 26 | Knee hits sand |

**Camera:** Freeze 6 frames at frame 0. shake 0.22 studs for 12 frames from frame 0. shake 0.4 studs for 16 frames from frame 26.

## Death

The mask splits, it roars at the sky, drops on both knees and crashes on its chest. Mask first, then body, turn to black ash and pale spirit particles.

| Phase | Kind | Frames | Length |
|---|---|---|---|
| Last blow | startup | 0 to 36 | 36 |
| Falls | active | 36 to 86 | 50 |
| Breaks into spirit dust | recovery | 84 to 186 | 102 |

**Key poses**

| Frame | Pose |
|---|---|
| 6 | Mask is split |
| 20 | Screams at the sky |
| 46 | Falls on its knees |
| 64 | Sways |
| 82 | Falls on its face |
| 95 | Lies still |
| 186 | Gone |

**Hitboxes**

None.

**Effects**

| Frame | Effect |
|---|---|
| 0 | Mask flash and 20 bone chips |
| 46 | Dust and stones under both knees |
| 82 | Dust wall, cracks 9 studs wide, 26 stones |
| 98 to 140 | Mask dissolves |
| 106 to 182 | Body dissolves, ash and spirit particles rise |

**Sound**

| Frame | Sound |
|---|---|
| 8 | Long hollow scream |
| 46 | Knees hit sand |
| 82 | Massive crash |
| 100 | Dry ash wind |

**Camera:** Freeze 8 frames at frame 0. shake 0.25 studs for 14 frames from frame 0. shake 0.4 studs for 16 frames from frame 46. shake 0.7 studs for 28 frames from frame 82.

## Bonequake Roar

The enrage. Four blows on its own chest, a roar, then both fists into the ground.

| Phase | Kind | Frames | Length |
|---|---|---|---|
| Beats its chest | startup | 0 to 46 | 46 |
| Roar | active | 46 to 90 | 44 |
| Fists hit the ground | active | 90 to 100 | 10 |
| Settles, enraged | recovery | 100 to 124 | 24 |

**Key poses**

| Frame | Pose |
|---|---|
| 12 | Rears up |
| 18 | Right fist hits its chest |
| 25 | Left fist |
| 32 | Right fist |
| 39 | Left fist |
| 47 | Breathes in |
| 53 | Roars |
| 88 | Lifts both fists |
| 94 | Hammers the ground |
| 124 | Enraged |

**Hitboxes**

| Active frames | Shape in studs |
|---|---|
| 96 to 100 | Cylinder: centre 9.8 ahead, 0 to its left, radius 13, height 5 |

**Starting values:** 22 within 13 studs of the fists. Roar pushes players 5 studs. Use once at 50% health

**Effects**

| Frame | Effect |
|---|---|
| 20, 27, 34, 41 | Air ring and dust at the chest |
| 53 to 95 | 6 rings of bent air, ground ring, dust and stones jump off the ground |
| 55 | Dark amber pressure starts to pour off the body |
| 96 | Cracks 12 studs wide with an amber glow, 38 stones, dust wall |

**Sound**

| Frame | Sound |
|---|---|
| 20, 27, 34, 41 | Deep drum-like chest blow |
| 53 | Layered hollow roar, 34 frames |
| 96 | Huge impact |

**Camera:** Freeze 6 frames at frame 96. shake 0.16 studs for 7 frames from frame 20. shake 0.16 studs for 7 frames from frame 27. shake 0.16 studs for 7 frames from frame 34. shake 0.2 studs for 7 frames from frame 41. shake 0.5 studs for 34 frames from frame 54. shake 0.8 studs for 30 frames from frame 96.

## Bonecrusher

Right hook, left hook, then both fists come down.

| Phase | Kind | Frames | Length |
|---|---|---|---|
| Winds up | startup | 0 to 26 | 26 |
| Right hook | active | 26 to 35 | 9 |
| Swap | startup | 35 to 54 | 19 |
| Left hook | active | 54 to 63 | 9 |
| Lifts both fists | startup | 63 to 91 | 28 |
| Hammer | active | 91 to 100 | 9 |
| Recover | recovery | 100 to 150 | 50 |

**Key poses**

| Frame | Pose |
|---|---|
| 19 | Right fist cocks back |
| 31 | Right hook |
| 47 | Left fist cocks back |
| 59 | Left hook |
| 82 | Lifts both fists |
| 96 | Hammers down |
| 120 | Lifts its fists out |
| 150 | Stands again |

**Hitboxes**

| Active frames | Shape in studs |
|---|---|
| 31 to 36 | Box: 6 to 16 ahead, -8 to 7 across, 0 to 9 high |
| 59 to 64 | Box: 10 to 20.5 ahead, -7 to 8 across, 0 to 9 high |
| 96 to 101 | Cylinder: centre 19.6 ahead, 0 to its left, radius 9, height 6 |

**Starting values:** 20, 20, then 40 inside 9 studs. 5 second cooldown. Open to hits from 101 to 125

**Effects**

| Frame | Effect |
|---|---|
| 28 to 38, 56 to 66, 92 to 98 | Pale air dragged behind the fist with thin amber scrapes |
| 33, 61 | Flash, air ring, dust and stones thrown sideways |
| 98 | Cracks 9.5 studs wide with an amber glow, 38 stones, dust wall, ground ring |

**Sound**

| Frame | Sound |
|---|---|
| 28, 56, 92 | Heavy swing |
| 33, 61 | Bone fist hit |
| 98 | Huge impact |

**Camera:** Freeze 4 frames at frame 33. freeze 4 frames at frame 61. freeze 8 frames at frame 98. shake 0.3 studs for 14 frames from frame 33. shake 0.3 studs for 14 frames from frame 61. shake 0.8 studs for 32 frames from frame 98.

## Bull Rush

Drops on its knuckles, scrapes the ground like a bull, charges 25 studs and throws its skull up.

| Phase | Kind | Frames | Length |
|---|---|---|---|
| Drops on its knuckles | startup | 0 to 38 | 38 |
| Rush | active | 38 to 74 | 36 |
| Skull toss | active | 74 to 82 | 8 |
| Skids, open to hits | hold | 82 to 116 | 34 |
| Recover | recovery | 116 to 156 | 40 |

**Key poses**

| Frame | Pose |
|---|---|
| 18 | Drops on its knuckles |
| 24 | Scrapes the ground |
| 44 | Charges |
| 79 | Tosses its skull up |
| 94 | Skids to a stop |
| 114 | Out of breath |
| 156 | Stands again |

**Hitboxes**

| Active frames | Shape in studs |
|---|---|
| 42 to 82 | Box: 5 growing to 32.6 to 14 growing to 41.6 ahead, -5 to 5 across, 0 to 10 high |

**Starting values:** 15 on contact, 25 for the toss. 9 second cooldown. Open to hits from 82 to 116

**Effects**

| Frame | Effect |
|---|---|
| 6 to 40 | Red lane, 10 studs wide, 6 to 40 studs ahead |
| 30 | Dust and 10 stones kicked back |
| 42 to 80 | Bent air around the skull, speed lines, a wall of dust behind |
| 78 | Air ring upwards, 22 stones |
| 81 to 94 | Skid dust in front of both feet |
| 100 | Breath steam |

**Sound**

| Frame | Sound |
|---|---|
| 24, 30 | Foot scrapes sand |
| 40 to 76 | Gallop, faster and faster |
| 70 | Hit |
| 78 | Skull toss, roar |
| 82 | Skid |

**Camera:** Freeze 3 frames at frame 70. freeze 6 frames at frame 79. shake 0.2 studs for 36 frames from frame 40. shake 0.4 studs for 14 frames from frame 70. shake 0.5 studs for 20 frames from frame 79.

## Spine Eruption

Both fists break the ground and four rows of its own spines burst out in front of it, each row bigger.

| Phase | Kind | Frames | Length |
|---|---|---|---|
| Lifts both fists | startup | 0 to 38 | 38 |
| Slam | active | 38 to 46 | 8 |
| Spines erupt | active | 46 to 82 | 36 |
| Fists stuck, open to hits | hold | 82 to 116 | 34 |
| Recover | recovery | 116 to 158 | 42 |

**Key poses**

| Frame | Pose |
|---|---|
| 24 | Lifts both fists |
| 43 | Fists break the ground |
| 78 | Drives power into the ground |
| 98 | Fists stuck |
| 124 | Pulls free |
| 158 | Stands again |

**Hitboxes**

| Active frames | Shape in studs |
|---|---|
| 45 to 48 | Cylinder: centre 9.8 ahead, 0 to its left, radius 8, height 5 |
| 48 to 56 | Box: 11.9 to 16.9 ahead, -3.36 to 3.36 across, 0 to 5.5 high |
| 54 to 62 | Box: 16.4 to 21.4 ahead, -5.6 to 5.6 across, 0 to 7 high |
| 60 to 68 | Box: 21.4 to 26.4 ahead, -5.6 to 5.6 across, 0 to 8.5 high |
| 66 to 74 | Box: 26.9 to 31.9 ahead, -7.84 to 7.84 across, 0 to 10.5 high |

**Starting values:** 18 near the fists, 30 per spine row, one hit per player. 11 second cooldown. Fists stuck, open to hits from 82 to 116

**Effects**

| Frame | Effect |
|---|---|
| 8 to 46 | Red lane, 13 studs wide, 7 to 34 studs ahead |
| 45 | Cracks with an amber glow, dust wall |
| 48, 54, 60, 66 | Bone spines 5.5, 7, 8.5 and 10.5 studs high at 14.5, 19, 24 and 29.5 studs ahead, stones and dust |
| 46 to 82 | Amber light and small lightning run along the ground |
| 90 to 107 | Spines sink and crumble |

**Sound**

| Frame | Sound |
|---|---|
| 45 | Huge impact |
| 48, 54, 60, 66 | Bone bursts through rock, rising in pitch |
| 92 | Bone crumbles |
| 120 | Fists pull free |

**Camera:** Freeze 6 frames at frame 45. shake 0.7 studs for 20 frames from frame 45. shake 0.5 studs for 20 frames from frame 54. shake 0.7 studs for 30 frames from frame 66.

## Spinebreak

Opens its arms and snatches. Hit: lifts the player over its head, roars, breaks them over its knee and drops them. Miss: stumbles forward.

| Phase | Kind | Frames | Length |
|---|---|---|---|
| Opens its arms | startup | 0 to 31 | 31 |
| Snatch | active | 31 to 41 | 10 |
| Lifts prey | startup | 41 to 94 | 53 |
| Over the knee | active | 94 to 106 | 12 |
| Drops it | recovery | 106 to 186 | 80 |

**Key poses**

| Frame | Pose |
|---|---|
| 22 | Opens its arms |
| 36 | Snatches |
| 62 | Lifts its prey high |
| 86 | Roars at it |
| 94 | Raises its knee |
| 99 | Breaks it over the knee |
| 128 | Drops it |
| 150 | Stands over it |
| 186 | Stands again |

**Hitboxes**

| Active frames | Shape in studs |
|---|---|
| 38 to 43 | Box: 9 to 17 ahead, -5 to 5 across, 0 to 7 high |

**Starting values:** 45 at frame 100. 14 second cooldown. On a miss, open to hits from 41 to 83. Weld the player between both hands from 40 to 126

**Effects**

| Frame | Effect |
|---|---|
| 6 to 40 | Red cone of 17 studs |
| 40 | Dust, stones, small flash |
| 66 to 100 | 3 rings of bent air from the mouth |
| 100 | White flash, two air rings, bone splinters |
| 138 | Dust where the player lands |

**Sound**

| Frame | Sound |
|---|---|
| 33 | Double swing |
| 40 | Grab |
| 66 | Roar |
| 100 | Dry, deep crack |
| 138 | Body drops |

**Camera:** Freeze 3 frames at frame 40. freeze 10 frames at frame 100. shake 0.25 studs for 12 frames from frame 40. shake 0.3 studs for 30 frames from frame 66. shake 0.8 studs for 26 frames from frame 100.

## Titan Cero

Pulls power into the hole in its chest, tears its arms open and fires a giant amber Cero. The blast pushes it back.

| Phase | Kind | Frames | Length |
|---|---|---|---|
| Charges | startup | 0 to 67 | 67 |
| Blast | active | 67 to 115 | 48 |
| Smoking, open to hits | hold | 115 to 145 | 30 |
| Recover | recovery | 145 to 180 | 35 |

**Key poses**

| Frame | Pose |
|---|---|
| 24 | Pulls power into its chest |
| 54 | Hands hold it back |
| 68 | Tears its arms open |
| 112 | Pushed back by the blast |
| 122 | Blast cuts out |
| 180 | Stands again |

**Hitboxes**

| Active frames | Shape in studs |
|---|---|
| 68 to 113 | Sphere that follows the projectile |

**Starting values:** 14 every 6 frames inside 4.4 studs of the impact and on the beam. 20 second cooldown. Open to hits from 115 to 145

**Effects**

| Frame | Effect |
|---|---|
| 12 to 67 | Dark-edged amber orb in the hole, streaks pulled in, stones float up. The scene darkens |
| 12 to 67 | Red lane, 9 studs wide, 5 to 40 studs ahead |
| 68 | Two inverted frames, flash, beam 4 studs thick |
| 70 to 110 | Impact moves from 13 to 36 studs ahead, burnt line behind it, dust at the sliding feet |
| 113 | Final explosion, cracks 9 studs wide |
| 114 | Smoke out of the hole |

**Sound**

| Frame | Sound |
|---|---|
| 12 to 62 | Rising hum with a heartbeat |
| 68 | Cero blast |
| 69 to 112 | Roaring beam |
| 113 | Explosion |
| 116 | Hiss of smoke |

**Camera:** Freeze 5 frames at frame 68. shake 0.65 studs for 52 frames from frame 68.
