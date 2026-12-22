# Garg Flyer animation and combat moveset

A gargoyle that perches like a statue until someone comes close. It fights with claws and wing claws, turns to stone to fall like a boulder, and hunts from the air.

## How to read the numbers

- 60 frames per second. Seconds = frame ÷ 60.
- Studs are measured from the ground point under the root: ahead, to its left, up. In code, A ahead and U up is `CFrame.new(0, U, -A)`.
- Left and right are the creature’s own.
- Damage and cooldowns are starting values for play testing. Reach and timing were measured on the posed model.
- Travel is on the `Root` bone. Move the character by the same distance when the clip ends, or strip the Root track and move it by script.

## All states

| State | File | Frames | Seconds | Loops | Travel |
|---|---|---|---|---|---|
| Idle | `GargFlyer_Idle.fbx` | 240 | 4.00 | yes | none |
| Stalk | `GargFlyer_Stalk.fbx` | 68 | 1.13 | yes | 1.9 studs/s |
| Flying Chase | `GargFlyer_FlyingChase.fbx` | 30 | 0.50 | yes | 22.0 studs/s |
| Flinch | `GargFlyer_Flinch.fbx` | 38 | 0.63 | no | none |
| Stagger | `GargFlyer_Stagger.fbx` | 140 | 2.33 | no | -3.9 studs |
| Death | `GargFlyer_Death.fbx` | 188 | 3.13 | no | none |
| Stone Wake | `GargFlyer_StoneWake.fbx` | 146 | 2.43 | no | none |
| Gravel Maul | `GargFlyer_GravelMaul.fbx` | 148 | 2.47 | no | +10.0 studs |
| Gargoyle Drop | `GargFlyer_GargoyleDrop.fbx` | 166 | 2.77 | no | +15.0 studs |
| Wing Scythe | `GargFlyer_WingScythe.fbx` | 134 | 2.23 | no | +10.0 studs |
| Skyhook Slam | `GargFlyer_SkyhookSlam.fbx` | 178 | 2.97 | no | +12.0 studs |
| Skyhook Slam, missed | `GargFlyer_SkyhookSlam_Miss.fbx` | 132 | 2.20 | no | +19.5 studs |
| Strafing Cero | `GargFlyer_StrafingCero.fbx` | 176 | 2.93 | no | +26.0 studs |
| Enraged Idle | `GargFlyer_EnragedIdle.fbx` | 96 | 1.60 | yes | none |

When enraged, play every attack at 1.2× speed.

## Idle

Perched like a statue. Only the head turns, then snaps the other way. Shakes its wings out once and folds them again.

| Phase | Kind | Frames | Length |
|---|---|---|---|
| Loop | hold | 0 to 240 | 240 |

**Key poses**

| Frame | Pose |
|---|---|
| 0 | Perched like a statue |
| 50 | Only the head turns |
| 92 | Head snaps round |
| 150 | Shakes its wings out |
| 204 | Folds them again |

**Hitboxes**

None.

**Sound**

| Frame | Sound |
|---|---|
| 88 | Stone scrape as the head snaps |
| 150 | Leathery wing shake |

## Stalk

Stalks low, knuckles close to the sand, wings folded.

| Phase | Kind | Frames | Length |
|---|---|---|---|
| Loop | hold | 0 to 68 | 68 |

**Key poses**

| Frame | Pose |
|---|---|
| 0 | Left foot lands |
| 34 | Right foot lands |

**Hitboxes**

None.

**Effects**

| Frame | Effect |
|---|---|
| 0, 34 | Small dust at each foot |

**Sound**

| Frame | Sound |
|---|---|
| 0, 34 | Heavy foot, light stone rattle |

## Flying Chase

Chases in the air with hard wing beats, claws ready.

| Phase | Kind | Frames | Length |
|---|---|---|---|
| Loop | hold | 0 to 30 | 30 |

**Key poses**

| Frame | Pose |
|---|---|
| 0 | Beats hard, claws ready |

**Hitboxes**

None.

**Effects**

| Frame | Effect |
|---|---|
| 6, 14 | Dust pushed down by the wings |

**Sound**

| Frame | Sound |
|---|---|
| 12 | Deep wing beat |

## Flinch

The mask snaps aside and the wings flare for balance.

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
| 0 | Bone crack, short growl |

**Camera:** Freeze 3 frames at frame 0.

## Stagger

Thrown back, wings flung open, drops on one knee. The main damage window.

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
| 26 | Heavy knee drop |
| 40 to 95 | Rough breathing |

**Camera:** Freeze 5 frames at frame 0. shake 0.16 studs for 10 frames from frame 0. shake 0.28 studs for 16 frames from frame 26.

## Death

The mask splits, it screams at the sky, falls on its knees and then on its face. Mask first, then body, turn to black ash and pale spirit particles.

| Phase | Kind | Frames | Length |
|---|---|---|---|
| Last blow | startup | 0 to 36 | 36 |
| Falls | active | 36 to 86 | 50 |
| Breaks into spirit dust | recovery | 84 to 188 | 104 |

**Key poses**

| Frame | Pose |
|---|---|
| 6 | Mask is split |
| 20 | Screams at the sky |
| 46 | Falls on its knees |
| 64 | Sways |
| 82 | Falls on its face |
| 95 | Lies still |
| 188 | Gone |

**Hitboxes**

None.

**Effects**

| Frame | Effect |
|---|---|
| 0 | Mask flash and 20 bone chips |
| 82 | Dust wall, cracked ground |
| 92 to 132 | Mask dissolves |
| 100 to 180 | Body dissolves, ash and spirit particles rise |

**Sound**

| Frame | Sound |
|---|---|
| 20 | Long hollow scream |
| 82 | Body slam |
| 96 | Dry ash wind |

**Camera:** Freeze 7 frames at frame 0. shake 0.2 studs for 12 frames from frame 0. shake 0.24 studs for 14 frames from frame 46. shake 0.36 studs for 20 frames from frame 82.

## Stone Wake

The enrage. Shuts itself in its wings and turns to stone. Cracks glow, then it bursts awake and roars.

| Phase | Kind | Frames | Length |
|---|---|---|---|
| Shuts itself in its wings | startup | 0 to 26 | 26 |
| Stone: hits bounce off | hold | 26 to 60 | 34 |
| Bursts awake | active | 60 to 106 | 46 |
| Settles, enraged | recovery | 106 to 146 | 40 |

**Key poses**

| Frame | Pose |
|---|---|
| 20 | Shuts itself in its wings |
| 26 | Turns to stone |
| 56 | Cracks run through it |
| 66 | Bursts awake and roars |
| 114 | Drops forward |
| 146 | Enraged |

**Hitboxes**

None.

**Starting values:** no damage. Hits do nothing from 26 to 60. Pushes players within 13 studs back 4 studs at 62. Use once at 50% health

**Effects**

| Frame | Effect |
|---|---|
| 18 to 28 | Body turns grey like stone |
| 38, 48, 55 | Stone chips and red sparks, red light grows inside |
| 62 | Red flash, stone shell flies off, cracks 7 studs wide, ground ring, dust wall |
| 66 | 5 rings of bent air from the mouth |
| 64 | Dark red pressure starts to pour off the body |

**Sound**

| Frame | Sound |
|---|---|
| 20 | Stone grinding |
| 38, 48, 55 | Sharp stone cracks |
| 62 | Rock explosion |
| 66 | Long hollow roar |

**Camera:** shake 0.1 studs for 6 frames from frame 38. shake 0.12 studs for 6 frames from frame 48. shake 0.14 studs for 6 frames from frame 55. shake 0.5 studs for 42 frames from frame 62.

## Gravel Maul

Right claw, left claw, then one wing beat throws it up and both claws tear down.

| Phase | Kind | Frames | Length |
|---|---|---|---|
| Winds up | startup | 0 to 22 | 22 |
| Right claw | active | 22 to 31 | 9 |
| Swap | startup | 31 to 44 | 13 |
| Left claw | active | 44 to 53 | 9 |
| Wings lift it | startup | 53 to 78 | 25 |
| Both claws | active | 78 to 86 | 8 |
| Claws stuck, open to hits | hold | 86 to 112 | 26 |
| Recover | recovery | 112 to 148 | 36 |

**Key poses**

| Frame | Pose |
|---|---|
| 16 | Right claw drawn back |
| 27 | Right claw |
| 40 | Left claw drawn back |
| 49 | Left claw |
| 62 | Crouches |
| 68 | One beat throws it up |
| 83 | Both claws tear down |
| 98 | Pulls at its claws |
| 116 | Pulls free |
| 148 | Perches again |

**Hitboxes**

| Active frames | Shape in studs |
|---|---|
| 25 to 31 | Box: 5 to 11.2 ahead, -4 to 4 across, 0 to 7 high |
| 47 to 53 | Box: 8 to 14.4 ahead, -4 to 4 across, 0 to 7 high |
| 81 to 87 | Box: 10.5 to 18 ahead, -4.6 to 4.6 across, 0 to 7 high |

**Starting values:** 12, 12, then 24. 5 second cooldown. Claws stuck, open to hits from 86 to 112

**Effects**

| Frame | Effect |
|---|---|
| 5 to 50 | Red lane, 8 studs wide, 5 to 14 studs ahead |
| 22 to 33, 44 to 55 | Three red claw lines per hand |
| 65 | Dust pushed flat by the wings |
| 56 to 84 | Red circle, 4.8 studs, 14 studs ahead |
| 84 | Red flash, dust wall, 24 stones, cracks 5.6 studs wide |

**Sound**

| Frame | Sound |
|---|---|
| 26, 48 | Claw whoosh |
| 65 | Huge wing beat |
| 83 | Heavy double impact |
| 114 | Claws pull out of sand |

**Camera:** Freeze 3 frames at frame 28. freeze 3 frames at frame 50. freeze 6 frames at frame 84. shake 0.14 studs for 10 frames from frame 27. shake 0.14 studs for 10 frames from frame 49. shake 0.45 studs for 22 frames from frame 83.

## Gargoyle Drop

Climbs over its prey, curls up, turns to stone and falls like a boulder. The stone shell bursts a moment later.

| Phase | Kind | Frames | Length |
|---|---|---|---|
| Takes off | startup | 0 to 46 | 46 |
| Turns to stone | startup | 46 to 64 | 18 |
| Drops | active | 64 to 72 | 8 |
| Stone: hits bounce off | hold | 72 to 96 | 24 |
| Shell bursts | active | 96 to 104 | 8 |
| Recover | recovery | 104 to 166 | 62 |

**Key poses**

| Frame | Pose |
|---|---|
| 12 | Crouches |
| 18 | Leaps |
| 42 | Climbs over its prey |
| 50 | Hangs still |
| 58 | Curls up and turns to stone |
| 72 | Falls like a boulder |
| 94 | Cracks |
| 101 | Shell bursts |
| 136 | Shakes off the grit |
| 166 | Perches again |

**Hitboxes**

| Active frames | Shape in studs |
|---|---|
| 70 to 75 | Cylinder: centre 15 ahead, 0 to its left, radius 7, height 8 |
| 97 to 101 | Cylinder: centre 15 ahead, 0 to its left, radius 10, height 5 |

**Starting values:** 36 inside 7 studs, then 20 inside 10 studs when the shell bursts. 13 second cooldown. Hits do nothing from 58 to 96

**Effects**

| Frame | Effect |
|---|---|
| 16 | Dust pushed flat, stones |
| 28 to 72 | Red circle, 7 studs, 15 studs ahead |
| 50 to 59 | Body turns grey like stone, grit falls off |
| 63 to 73 | Pale speed lines, bent air under the boulder |
| 72 | White flash, 46 stones, two cracks up to 9.5 studs wide, ground ring, dust wall |
| 75 to 97 | Red circle, 10 studs |
| 84, 90, 94 | Stone chips and red sparks |
| 97 | Red flash, shell flies in all directions, ground ring |

**Sound**

| Frame | Sound |
|---|---|
| 16 | Huge wing beat |
| 54 | Stone grinding |
| 64 to 72 | Falling whistle |
| 72 | Boulder impact, very deep |
| 84, 90, 94 | Stone cracks |
| 97 | Rock explosion |

**Camera:** Freeze 8 frames at frame 72. freeze 3 frames at frame 97. shake 0.16 studs for 12 frames from frame 18. shake 0.8 studs for 34 frames from frame 72. shake 0.35 studs for 18 frames from frame 97.

## Wing Scythe

Coils up and spins twice with its wing claws out. It lands dizzy.

| Phase | Kind | Frames | Length |
|---|---|---|---|
| Coils | startup | 0 to 28 | 28 |
| First spin | active | 28 to 46 | 18 |
| Coils again | startup | 46 to 58 | 12 |
| Rising spin | active | 58 to 78 | 20 |
| Dizzy, open to hits | hold | 78 to 104 | 26 |
| Recover | recovery | 104 to 134 | 30 |

**Key poses**

| Frame | Pose |
|---|---|
| 20 | Coils, one wing back |
| 44 | Spins, wing claws out |
| 58 | Coils the other way |
| 76 | Rises as it spins |
| 84 | Lands badly |
| 94 | Dizzy |
| 134 | Perches again |

**Hitboxes**

| Active frames | Shape in studs |
|---|---|
| 30 to 46 | Cylinder: centre 3 ahead, 0 to its left, radius 8.4, height 6.5 |
| 60 to 78 | Cylinder: centre 7 ahead, 0 to its left, radius 8.8, height 8 |

**Starting values:** 16 for the first spin, 20 for the second, both a full circle. 7 second cooldown. Open to hits from 78 to 104

**Effects**

| Frame | Effect |
|---|---|
| 6 to 46 | Red circle, 8.4 studs, 3 studs ahead |
| 30 to 47 | Red blade trails behind both wings, dust circle |
| 46 to 78 | Red circle, 8.8 studs, 7 studs ahead |
| 60 to 78 | Red blade trails, dust circle |
| 83 | Dust where it lands |

**Sound**

| Frame | Sound |
|---|---|
| 30, 62 | Wide, heavy whoosh |
| 83 | Bad landing, claws scrape |

**Camera:** Freeze 4 frames at frame 37. freeze 4 frames at frame 67. shake 0.16 studs for 12 frames from frame 36. shake 0.2 studs for 14 frames from frame 67. shake 0.16 studs for 10 frames from frame 83.

## Skyhook Slam

Launches low over the sand, grabs the player with both hands, climbs, turns upside down and slams them into the ground. If it misses it ploughs face first through the sand.

| Phase | Kind | Frames | Length |
|---|---|---|---|
| Opens its claws | startup | 0 to 28 | 28 |
| Snatch | active | 28 to 39 | 11 |
| Climbs with its prey | startup | 39 to 76 | 37 |
| Turns over | startup | 76 to 86 | 10 |
| Slams it down | active | 86 to 94 | 8 |
| Lets go, open to hits | hold | 94 to 124 | 30 |
| Recover | recovery | 124 to 178 | 54 |

**Key poses**

| Frame | Pose |
|---|---|
| 16 | Crouches, claws open |
| 30 | Launches |
| 37 | Snatches |
| 50 | Beats upward |
| 76 | Hangs |
| 85 | Turns over |
| 92 | Slams it down |
| 106 | Flips off |
| 118 | Lands |
| 140 | Catches its breath |
| 178 | Perches again |

**Hitboxes**

| Active frames | Shape in studs |
|---|---|
| 32 to 40 | Box: 9 to 14.4 ahead, -2.6 to 2.6 across, 0 to 6.5 high |
| 90 to 95 | Cylinder: centre 14.6 ahead, 0 to its left, radius 6.5, height 5 |

**Starting values:** 8 when caught, 34 on the slam, 18 to others inside 6.5 studs. 14 second cooldown. Open to hits from 94 to 124. On a miss, from 46 to 95

**Effects**

| Frame | Effect |
|---|---|
| 6 to 38 | Red lane, 5.4 studs wide, 1.6 to 14.4 studs ahead |
| 38 | White flash, red sparks |
| 47, 55, 63 | Dust from each wing beat |
| 58 to 92 | Red circle, 6.5 studs, 14.6 studs ahead |
| 85 to 93 | Red speed lines |
| 92 | Red flash, 42 stones, two cracks up to 9 studs wide, ground ring, dust wall |
| miss, 45 | Long dust and stone wave ahead of it |

**Sound**

| Frame | Sound |
|---|---|
| 28 | Huge wing beat |
| 38 | Hard grab |
| 47, 55, 63 | Heavy wing beats |
| 85 to 92 | Falling whistle |
| 92 | Very deep impact |

**Camera:** Freeze 4 frames at frame 38. freeze 8 frames at frame 92. shake 0.16 studs for 10 frames from frame 30. shake 0.22 studs for 12 frames from frame 38. shake 0.75 studs for 32 frames from frame 92. shake 0.2 studs for 12 frames from frame 117.

## Strafing Cero

Leaps back into the air, gathers a red Cero in its jaw and flies over the player while the beam cuts a line through the sand.

| Phase | Kind | Frames | Length |
|---|---|---|---|
| Takes off backward | startup | 0 to 34 | 34 |
| Charges in the air | startup | 34 to 62 | 28 |
| Flies over, Cero sweeps the ground | active | 62 to 102 | 40 |
| Lands | recovery | 102 to 122 | 20 |
| Smoking, open to hits | hold | 122 to 146 | 24 |
| Recover | recovery | 146 to 176 | 30 |

**Key poses**

| Frame | Pose |
|---|---|
| 12 | Crouches |
| 18 | Leaps back |
| 28 | Hovers |
| 44 | Gathers spirit energy |
| 58 | Rears back |
| 64 | Fires |
| 84 | Flies over |
| 108 | Snaps its jaw shut |
| 118 | Lands |
| 140 | Smoke pours from its jaw |
| 176 | Perches again |

**Hitboxes**

| Active frames | Shape in studs |
|---|---|
| 64 to 102 | Sphere that follows the projectile |

**Starting values:** 10 every 6 frames on the beam, 12 from each delayed blast. 16 second cooldown. Smoking, open to hits from 122 to 146

**Effects**

| Frame | Effect |
|---|---|
| 15 | Dust pushed flat |
| 22 to 100 | Red lane, 5.6 studs wide, 5 to 32 studs ahead |
| 30 to 63 | Dark-edged red orb pulls in streaks. The scene darkens |
| 63 | One inverted frame, flash, then the beam |
| 64 to 101 | Beam moves from 5.5 to 31 studs ahead, leaves glowing cracks |
| 83 to 113 | Three small delayed blasts along the line |
| 106 to 150 | Dark smoke from the jaw |

**Sound**

| Frame | Sound |
|---|---|
| 15 | Huge wing beat |
| 30 to 62 | Rising hum |
| 63 | Cero blast, 38 frames |
| 83, 94, 105 | Small blasts |
| 117 | Heavy landing |

**Camera:** Freeze 4 frames at frame 63. shake 0.16 studs for 12 frames from frame 17. shake 0.4 studs for 42 frames from frame 63. shake 0.24 studs for 14 frames from frame 117.
