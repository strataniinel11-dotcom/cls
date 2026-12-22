# Bellwraith animation and combat moveset

A floating bell with a skull and ten jointed tentacles. It drifts like a jellyfish, tolls like a bell, and drinks the spirit of whatever it catches.

## How to read the numbers

- 60 frames per second. Seconds = frame ÷ 60.
- Studs are measured from the ground point under the root: ahead, to its left, up. In code, A ahead and U up is `CFrame.new(0, U, -A)`.
- Left and right are the creature’s own.
- Damage and cooldowns are starting values for play testing. Reach and timing were measured on the posed model.
- Travel is on the `Root` bone. Move the character by the same distance when the clip ends, or strip the Root track and move it by script.

## All states

| State | File | Frames | Seconds | Loops | Travel |
|---|---|---|---|---|---|
| Idle | `Bellwraith_Idle.fbx` | 240 | 4.00 | yes | none |
| Drift | `Bellwraith_Drift.fbx` | 96 | 1.60 | yes | 5.5 studs/s |
| Chase | `Bellwraith_Chase.fbx` | 40 | 0.67 | yes | 17.0 studs/s |
| Flinch | `Bellwraith_Flinch.fbx` | 40 | 0.67 | no | none |
| Stagger | `Bellwraith_Stagger.fbx` | 140 | 2.33 | no | -4.6 studs |
| Death | `Bellwraith_Death.fbx` | 190 | 3.17 | no | -2.0 studs |
| Death Toll | `Bellwraith_DeathToll.fbx` | 110 | 1.83 | no | none |
| Tentacle Lash | `Bellwraith_TentacleLash.fbx` | 134 | 2.23 | no | +11.0 studs |
| Soul Snatch | `Bellwraith_SoulSnatch.fbx` | 164 | 2.73 | no | +4.4 studs |
| Soul Snatch, missed | `Bellwraith_SoulSnatch_Miss.fbx` | 110 | 1.83 | no | +4.4 studs |
| Bell Drop | `Bellwraith_BellDrop.fbx` | 150 | 2.50 | no | +12.5 studs |
| Stinging Whirl | `Bellwraith_StingingWhirl.fbx` | 140 | 2.33 | no | none |
| Phantom Cero | `Bellwraith_PhantomCero.fbx` | 160 | 2.67 | no | none |
| Enraged Idle | `Bellwraith_EnragedIdle.fbx` | 96 | 1.60 | yes | none |

When enraged, play every attack at 1.2× speed.

## Idle

Hangs in the air while the bell opens and closes. Every tentacle has its own wave, and the skull slowly looks around.

| Phase | Kind | Frames | Length |
|---|---|---|---|
| Loop | hold | 0 to 240 | 240 |

**Key poses**

| Frame | Pose |
|---|---|
| 0 | Floats, bell breathing |
| 60 | Looks to its left |
| 130 | Sinks and leans in |

**Hitboxes**

None.

**Effects**

| Frame | Effect |
|---|---|
| always | Faint cold light under the bell, a few drifting spirit specks |

**Sound**

| Frame | Sound |
|---|---|
| 0 and 120 | Low breath through the bell, audible within 40 studs |

## Drift

The bell opens, squeezes and pushes the body on. Tentacles trail.

| Phase | Kind | Frames | Length |
|---|---|---|---|
| Loop | hold | 0 to 96 | 96 |

**Key poses**

| Frame | Pose |
|---|---|
| 0 | Bell opens and glides |
| 40 | Bell squeezes, body lifts |

**Hitboxes**

None.

**Effects**

| Frame | Effect |
|---|---|
| every 16 | One spirit speck from a tentacle tip |

**Sound**

| Frame | Sound |
|---|---|
| 40 | Soft wet pulse |

## Chase

Tips forward and jets ahead with each snap of the bell.

| Phase | Kind | Frames | Length |
|---|---|---|---|
| Loop | hold | 0 to 40 | 40 |

**Key poses**

| Frame | Pose |
|---|---|
| 0 | Bell wide open |
| 13 | Snaps shut and shoots ahead |

**Hitboxes**

None.

**Effects**

| Frame | Effect |
|---|---|
| 14 and 17 | 3 dust puffs on the sand below |

**Sound**

| Frame | Sound |
|---|---|
| 13 | Sharp pulse of air |

## Flinch

The skull snaps aside, the bell folds back and swings through.

| Phase | Kind | Frames | Length |
|---|---|---|---|
| Knocked back | startup | 0 to 7 | 7 |
| Recover | recovery | 7 to 40 | 33 |

**Key poses**

| Frame | Pose |
|---|---|
| 5 | Mask snaps aside |
| 24 | Steadies itself |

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

Blown back, then it sags onto its own tentacles and heaves for breath. Players get a 70 frame window.

| Phase | Kind | Frames | Length |
|---|---|---|---|
| Blown back | startup | 0 to 26 | 26 |
| Sags, open to hits | hold | 26 to 96 | 70 |
| Lifts off | recovery | 96 to 140 | 44 |

**Key poses**

| Frame | Pose |
|---|---|
| 5 | Bell folds back |
| 26 | Drops onto its tentacles |
| 62 | Bell heaves for breath |
| 112 | Bell snaps shut and lifts it |
| 140 | Floating again |

**Hitboxes**

None.

**Effects**

| Frame | Effect |
|---|---|
| 0 | White flash, 14 bone chips |
| 26 | Dust ring as it touches the sand |

**Sound**

| Frame | Sound |
|---|---|
| 0 | Bone crack, bell rings off key |
| 26 | Soft heavy flop |
| 112 | Pulse of air |

**Camera:** Freeze 5 frames at frame 0. shake 0.18 studs for 10 frames from frame 0. shake 0.2 studs for 14 frames from frame 26.

## Death

Every tentacle goes rigid, it drops out of the air and the bell sags flat. The mask burns away first, then the body turns to black ash and teal spirit particles.

| Phase | Kind | Frames | Length |
|---|---|---|---|
| Last blow | startup | 0 to 18 | 18 |
| Collapse | active | 18 to 60 | 42 |
| Breaks into spirit dust | recovery | 60 to 190 | 130 |

**Key poses**

| Frame | Pose |
|---|---|
| 6 | Mask is split |
| 22 | Every tentacle goes rigid |
| 58 | Falls out of the air |
| 120 | Bell sags flat |
| 190 | Gone |

**Hitboxes**

None.

**Effects**

| Frame | Effect |
|---|---|
| 0 | Mask flash and 20 bone chips |
| 58 | Dust wall and cracked ground |
| 84 to 132 | Mask dissolves |
| 96 to 186 | Body dissolves, ash and spirit particles rise |

**Sound**

| Frame | Sound |
|---|---|
| 8 | Long scream falling in pitch |
| 58 | Body lands |
| 84 | Dry ash wind |

**Camera:** Freeze 7 frames at frame 0. shake 0.2 studs for 12 frames from frame 0. shake 0.38 studs for 22 frames from frame 58.

## Death Toll

The enrage. It curls into a ball, bursts open and rings its own bell three times.

| Phase | Kind | Frames | Length |
|---|---|---|---|
| Curls in | startup | 0 to 30 | 30 |
| Three tolls | active | 30 to 62 | 32 |
| Settles, enraged | recovery | 62 to 110 | 48 |

**Key poses**

| Frame | Pose |
|---|---|
| 22 | Curls in, bell tucked |
| 35 | First toll |
| 47 | Second toll |
| 59 | Third toll |
| 76 | Lets the sound die out |
| 110 | Enraged |

**Hitboxes**

| Active frames | Shape in studs |
|---|---|
| 35 to 55 | Ring on the ground: centre 0 ahead, radius 4 growing to 24, 5 high. Jump over it |
| 47 to 67 | Ring on the ground: centre 0 ahead, radius 4 growing to 24, 5 high. Jump over it |
| 59 to 79 | Ring on the ground: centre 0 ahead, radius 4 growing to 24, 5 high. Jump over it |

**Starting values:** 8 per ring, and each one pushes 1.6 studs. Jump over the ground ring to avoid it. Use once at 50% health

**Effects**

| Frame | Effect |
|---|---|
| 35, 47, 59 | Flash on top of the bell, bent-air ring at bell height, ground ring to 26 studs, dust running with it |
| 36 | Dark pressure starts to pour off the body |

**Sound**

| Frame | Sound |
|---|---|
| 35, 47, 59 | Deep bell toll, each a tone lower, with a hollow roar underneath |

**Camera:** shake 0.3 studs for 14 frames from frame 35. shake 0.3 studs for 14 frames from frame 47. shake 0.4 studs for 20 frames from frame 59.

## Tentacle Lash

Left pair cuts across, right pair cuts back, then all four draw back and spear forward.

| Phase | Kind | Frames | Length |
|---|---|---|---|
| Coils left | startup | 0 to 23 | 23 |
| Lash | active | 23 to 31 | 8 |
| Swap | startup | 31 to 45 | 14 |
| Lash | active | 45 to 53 | 8 |
| Draws all four back | startup | 53 to 73 | 20 |
| Spear | active | 73 to 81 | 8 |
| Recover | recovery | 81 to 134 | 53 |

**Key poses**

| Frame | Pose |
|---|---|
| 18 | Left tentacles coil back |
| 28 | Left lash cuts across |
| 43 | Right tentacles coil back |
| 50 | Right lash cuts back |
| 69 | Draws all four back |
| 77 | Spears forward |
| 106 | Drags them back |
| 134 | Floating again |

**Hitboxes**

| Active frames | Shape in studs |
|---|---|
| 25 to 33 | Box: 5 to 14 ahead, -8 to 8 across, 0 to 7 high |
| 47 to 55 | Box: 8 to 17 ahead, -8 to 8 across, 0 to 7 high |
| 74 to 81 | Box: 13 to 23 ahead, -3.5 to 3.5 across, 0 to 7 high |

**Starting values:** 12, 12, then 24. 4 second cooldown

**Effects**

| Frame | Effect |
|---|---|
| 23 to 33, 45 to 55, 72 to 78 | Teal smears along the outer third of each striking tentacle |
| 28, 50 | Flash, sparks and dust thrown sideways |
| 77 | Bent-air ring, stones, dust thrown forward |

**Sound**

| Frame | Sound |
|---|---|
| 24, 46 | Whip crack |
| 28, 50 | Hit |
| 77 | Heavy stab |

**Camera:** Freeze 3 frames at frame 28. freeze 3 frames at frame 50. freeze 5 frames at frame 77. shake 0.14 studs for 10 frames from frame 28. shake 0.14 studs for 10 frames from frame 50. shake 0.3 studs for 16 frames from frame 77.

## Soul Snatch

Opens four tentacles, snatches, lifts the player to the skull, drinks for 54 frames and throws them away.

| Phase | Kind | Frames | Length |
|---|---|---|---|
| Opens its arms | startup | 0 to 30 | 30 |
| Snatch | active | 30 to 40 | 10 |
| Lifts prey | startup | 40 to 56 | 16 |
| Drains | active | 56 to 110 | 54 |
| Throw | active | 110 to 122 | 12 |
| Recover | recovery | 122 to 164 | 42 |

**Key poses**

| Frame | Pose |
|---|---|
| 20 | Opens its arms |
| 35 | Snatches |
| 40 | Wraps its prey |
| 56 | Lifts it to the mask |
| 72 | Drinks its spirit |
| 114 | Swings back |
| 120 | Throws it away |
| 164 | Floating again |

**Hitboxes**

| Active frames | Shape in studs |
|---|---|
| 32 to 40 | Box: 7 to 16 ahead, -3 to 3 across, 0 to 7 high |

**Starting values:** 6 every 9 frames while draining (36 in total) and 12 on the throw. Heals the boss by the drained amount. 14 second cooldown. If the snatch misses, play the miss version: it tangles and stays open for 40 frames

**Effects**

| Frame | Effect |
|---|---|
| 37 | Flash at the catch |
| 56 to 110 | Braided stream of teal spirit runs from the player into the mouth |
| 120 | Flash on release |

**Sound**

| Frame | Sound |
|---|---|
| 35 | Four wet slaps |
| 56 to 110 | Rising inhale |
| 120 | Throw |

**Camera:** Freeze 4 frames at frame 37. freeze 3 frames at frame 120. shake 0.16 studs for 12 frames from frame 37. shake 0.2 studs for 14 frames from frame 120.

## Bell Drop

Gulps air, shoots 11 studs up, hangs above the target and falls with its tentacles spread.

| Phase | Kind | Frames | Length |
|---|---|---|---|
| Sinks and squeezes | startup | 0 to 24 | 24 |
| Shoots up | startup | 24 to 58 | 34 |
| Falls | active | 58 to 68 | 10 |
| Pinned, open to hits | hold | 68 to 108 | 40 |
| Recover | recovery | 108 to 150 | 42 |

**Key poses**

| Frame | Pose |
|---|---|
| 18 | Bell gulps air |
| 32 | Jets upward |
| 48 | Hangs over its target |
| 66 | Slams down, tentacles spread |
| 94 | Pushes off the sand |
| 150 | Floating again |

**Hitboxes**

| Active frames | Shape in studs |
|---|---|
| 62 to 70 | Cylinder: centre 12.5 ahead, 0 to its left, radius 7, height 8 |
| 68 to 86 | Ring on the ground: centre 12.5 ahead, radius 8.4 growing to 21, 2.4 high. Jump over it |

**Starting values:** 34 inside the circle, 14 from the ring. 10 second cooldown. Open to hits from 68 to 108

**Effects**

| Frame | Effect |
|---|---|
| 30 | Jet of dust below |
| 30 to 66 | Red warning circle of 7 studs that fills until landing |
| 66 | Cracks 10 studs wide with a teal glow, 36 stones, dust wall, ground ring to 26 studs |

**Sound**

| Frame | Sound |
|---|---|
| 28 | Big gulp of air and jet |
| 60 | Falling whistle |
| 66 | Deep impact and one bell toll |

**Camera:** Freeze 6 frames at frame 66. shake 0.12 studs for 12 frames from frame 30. shake 0.6 studs for 30 frames from frame 66.

## Stinging Whirl

Winds up the other way, then makes four full turns with the tentacles flung out. It is dizzy afterwards.

| Phase | Kind | Frames | Length |
|---|---|---|---|
| Winds up | startup | 0 to 30 | 30 |
| Spins | active | 30 to 84 | 54 |
| Dizzy, open to hits | hold | 84 to 108 | 24 |
| Recover | recovery | 108 to 140 | 32 |

**Key poses**

| Frame | Pose |
|---|---|
| 20 | Twists the other way |
| 42 | Tentacles fly out |
| 56 | Full speed |
| 86 | Slows down |
| 98 | Sways, dizzy |
| 140 | Floating again |

**Hitboxes**

| Active frames | Shape in studs |
|---|---|
| 40 to 84 | Cylinder: centre 0 ahead, 0 to its left, radius 10.5, height 6.5 |

**Starting values:** 9 every 13 frames inside 10.5 studs. 9 second cooldown

**Effects**

| Frame | Effect |
|---|---|
| 6 to 42 | Red circle on the ground |
| 40 to 84 | Teal disc of tentacle smears, small lightning between the tips, sand swirl on the ground |

**Sound**

| Frame | Sound |
|---|---|
| 32 | Rising spin |
| 43, 56, 69 | Stings |
| 86 | Spin winds down |

**Camera:** shake 0.08 studs for 40 frames from frame 42.

## Phantom Cero

The tentacles curl toward the hole above the skull. A violet Cero burns down into the sand and sweeps from its left to its right.

| Phase | Kind | Frames | Length |
|---|---|---|---|
| Charges | startup | 0 to 56 | 56 |
| Sweeping blast | active | 56 to 104 | 48 |
| Smoking, open to hits | hold | 104 to 128 | 24 |
| Recover | recovery | 128 to 160 | 32 |

**Key poses**

| Frame | Pose |
|---|---|
| 18 | Tentacles curl toward the hole |
| 44 | Power gathers above the mask |
| 59 | Fires |
| 100 | Sweeps across |
| 110 | Blast cuts out |
| 160 | Floating again |

**Hitboxes**

| Active frames | Shape in studs |
|---|---|
| 62 to 104 | Sphere that follows the projectile |

**Starting values:** 9 every 6 frames on the beam. 16 second cooldown. Open to hits from 104 to 128

**Effects**

| Frame | Effect |
|---|---|
| 10 to 59 | Dark-edged violet orb grows in the hole and pulls in streaks. The scene darkens |
| 10 to 59 | Red cone of 24 studs |
| 59 | One inverted frame, flash, then a beam 2.5 studs thick |
| 60 to 103 | Orb, dust and stones where the beam meets the sand, a burnt line stays behind |
| 104 | Smoke from the hole |

**Sound**

| Frame | Sound |
|---|---|
| 10 to 56 | Rising hum |
| 59 | Cero blast |
| 60 to 104 | Roaring beam |
| 106 | Power cuts out |

**Camera:** Freeze 4 frames at frame 59. shake 0.4 studs for 48 frames from frame 59.
