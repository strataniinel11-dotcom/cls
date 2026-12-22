# Flutterswarm animation and combat moveset

Half crow, half bat, with a colony living in the hole in its chest. Quick, jerky and a bit clumsy: it hops, pecks, gets its beak stuck, and falls apart into a swarm when you think you have it.

## How to read the numbers

- 60 frames per second. Seconds = frame ÷ 60.
- Studs are measured from the ground point under the root: ahead, to its left, up. In code, A ahead and U up is `CFrame.new(0, U, -A)`.
- Left and right are the creature’s own.
- Damage and cooldowns are starting values for play testing. Reach and timing were measured on the posed model.
- Travel is on the `Root` bone. Move the character by the same distance when the clip ends, or strip the Root track and move it by script.

## All states

| State | File | Frames | Seconds | Loops | Travel |
|---|---|---|---|---|---|
| Idle | `Flutterswarm_Idle.fbx` | 240 | 4.00 | yes | none |
| Hop | `Flutterswarm_Hop.fbx` | 28 | 0.47 | yes | 7.0 studs/s |
| Flutter Chase | `Flutterswarm_FlutterChase.fbx` | 30 | 0.50 | yes | 21.0 studs/s |
| Flinch | `Flutterswarm_Flinch.fbx` | 32 | 0.53 | no | none |
| Stagger | `Flutterswarm_Stagger.fbx` | 132 | 2.20 | no | -3.2 studs |
| Death | `Flutterswarm_Death.fbx` | 168 | 2.80 | no | none |
| Beak Dive | `Flutterswarm_BeakDive.fbx` | 162 | 2.70 | no | +7.2 studs |
| Swarm | `Flutterswarm_Swarm.fbx` | 142 | 2.37 | no | +6.2 studs |
| Dizzy Shriek | `Flutterswarm_DizzyShriek.fbx` | 128 | 2.13 | no | none |
| Peck Frenzy | `Flutterswarm_PeckFrenzy.fbx` | 150 | 2.50 | no | +3.4 studs |
| Peck Frenzy, missed | `Flutterswarm_PeckFrenzy_Miss.fbx` | 132 | 2.20 | no | +14.0 studs |
| Empty Nest | `Flutterswarm_EmptyNest.fbx` | 132 | 2.20 | no | none |
| Enraged Idle | `Flutterswarm_EnragedIdle.fbx` | 96 | 1.60 | yes | none |

When enraged, play every attack at 1.2× speed.

## Idle

Looks round in quick jerks, tilts its head like a crow, shakes its wings out, snaps its beak.

| Phase | Kind | Frames | Length |
|---|---|---|---|
| Loop | hold | 0 to 240 | 240 |

**Key poses**

| Frame | Pose |
|---|---|
| 0 | Looks round in quick jerks |
| 58 | Tilts its head like a crow |
| 112 | Shakes its wings out |
| 144 | Folds them |
| 163 | Snaps its beak |

**Hitboxes**

None.

**Sound**

| Frame | Sound |
|---|---|
| 27, 55, 81 | Tiny neck click |
| 118 | Leathery wing shake |
| 168 | Beak snap |

## Hop

Hops on both feet, wings half open.

| Phase | Kind | Frames | Length |
|---|---|---|---|
| Loop | hold | 0 to 28 | 28 |

**Key poses**

| Frame | Pose |
|---|---|
| 0 | Lands on both feet |
| 14 | Hops |

**Hitboxes**

None.

**Effects**

| Frame | Effect |
|---|---|
| 0, 27 | Small dust at both feet |

**Sound**

| Frame | Sound |
|---|---|
| 0 | Two light feet |
| 14 | Small wing flap |

## Flutter Chase

Chases in the air, body swinging from side to side, beak ahead.

| Phase | Kind | Frames | Length |
|---|---|---|---|
| Loop | hold | 0 to 30 | 30 |

**Key poses**

| Frame | Pose |
|---|---|
| 0 | Beats hard, beak ahead |

**Hitboxes**

None.

**Effects**

| Frame | Effect |
|---|---|
| 6, 21 | Dust pushed down by the wings |

**Sound**

| Frame | Sound |
|---|---|
| 0, 15 | Fast wing beat |

## Flinch

The mask snaps aside and the wings flare.

| Phase | Kind | Frames | Length |
|---|---|---|---|
| Knocked back | startup | 0 to 7 | 7 |
| Recover | recovery | 7 to 32 | 25 |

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
| 0 | Bone crack, squawk |

**Camera:** Freeze 3 frames at frame 0.

## Stagger

Thrown back, drops on one knee, wings hanging. The main damage window.

| Phase | Kind | Frames | Length |
|---|---|---|---|
| Thrown back | startup | 0 to 26 | 26 |
| On one knee, open to hits | hold | 26 to 96 | 70 |
| Gets up | recovery | 96 to 132 | 36 |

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
| 26 | Small body drop |
| 40 to 90 | Quick wheezing |

**Camera:** Freeze 5 frames at frame 0. shake 0.12 studs for 10 frames from frame 0. shake 0.14 studs for 12 frames from frame 26.

## Death

Screams at the sky, tips over on its back, feet in the air. Mask first, then body, turn to black ash and pale spirit particles.

| Phase | Kind | Frames | Length |
|---|---|---|---|
| Last blow | startup | 0 to 36 | 36 |
| Falls | active | 36 to 86 | 50 |
| Breaks into spirit dust | recovery | 84 to 168 | 84 |

**Key poses**

| Frame | Pose |
|---|---|
| 6 | Mask is split |
| 20 | Screams at the sky |
| 44 | Rocks back |
| 64 | Crashes onto its back |
| 80 | Lies still |
| 168 | Gone |

**Hitboxes**

None.

**Effects**

| Frame | Effect |
|---|---|
| 0 | Mask flash and 20 bone chips |
| 64 | Dust wall, small cracks |
| 84 to 122 | Mask dissolves |
| 92 to 160 | Body dissolves, ash and spirit particles rise |

**Sound**

| Frame | Sound |
|---|---|
| 14 | Long hoarse scream |
| 64 | Falls flat |
| 92 | Dry ash wind |

**Camera:** Freeze 7 frames at frame 0. shake 0.16 studs for 12 frames from frame 0. shake 0.2 studs for 14 frames from frame 64.

## Beak Dive

Flutters up, aims down its beak and dives. The beak gets stuck. It pulls, pulls harder with its wings beating, pops out and sits down hard.

| Phase | Kind | Frames | Length |
|---|---|---|---|
| Flutters up | startup | 0 to 40 | 40 |
| Aims | startup | 40 to 50 | 10 |
| Dives | active | 50 to 56 | 6 |
| Beak stuck, open to hits | hold | 56 to 108 | 52 |
| Pops out | recovery | 108 to 162 | 54 |

**Key poses**

| Frame | Pose |
|---|---|
| 10 | Crouches |
| 15 | Flutters up |
| 42 | Aims down its beak |
| 49 | Tips over |
| 55 | Dives |
| 59 | Beak stuck |
| 68 | Feet drop |
| 74 | Pulls |
| 94 | Pulls harder, beating its wings |
| 112 | Pops out |
| 120 | Sits down hard |
| 134 | Shakes its head |
| 162 | Hops up |

**Hitboxes**

| Active frames | Shape in studs |
|---|---|
| 50 to 57 | Box: 6.4 to 12 ahead, -1.5 to 1.5 across, 0 to 6 high |

**Starting values:** 16. 6 second cooldown. Beak stuck, open to hits from 56 to 108, take 1.5 times damage

**Effects**

| Frame | Effect |
|---|---|
| 20 to 59 | Red circle, 2.4 studs, 10.6 studs ahead |
| 48 to 56 | White line and violet claw lines behind the beak, thin lines from wings and ears |
| 55 | White flash, violet sparks, small cracks, ground ring, dust |
| 60 to 112 | Three tiny bats circle over it |
| 74 to 104 | Sand crumbs at the beak |
| 111 | Sand and stones as it pops out |

**Sound**

| Frame | Sound |
|---|---|
| 15 | Wing burst |
| 48 to 55 | Falling whistle |
| 55 | Thud with a wooden twang |
| 74, 94 | Muffled squawk |
| 111 | Cork pop |
| 120 | Sits down |

**Camera:** Freeze 5 frames at frame 55. shake 0.34 studs for 18 frames from frame 55. shake 0.1 studs for 8 frames from frame 111. shake 0.1 studs for 8 frames from frame 120.

## Swarm

Shuts itself in its wings and bursts into a swarm of bone bats. The swarm runs through its prey, gathers above it, turns back into Flutterswarm and stomps with both feet.

| Phase | Kind | Frames | Length |
|---|---|---|---|
| Shuts itself in its wings | startup | 0 to 24 | 24 |
| A swarm of bats, cannot be hit | startup | 24 to 66 | 42 |
| Forms again and stomps | active | 66 to 74 | 8 |
| Out of breath, open to hits | hold | 88 to 116 | 28 |
| Recover | recovery | 116 to 142 | 26 |

**Key poses**

| Frame | Pose |
|---|---|
| 12 | Shuts itself in its wings |
| 24 | Bursts into bats |
| 64 | Forms again above its prey |
| 70 | Stomps with both feet |
| 80 | Hops off |
| 88 | Lands |
| 104 | Pants |

**Hitboxes**

| Active frames | Shape in studs |
|---|---|
| 36 to 54 | Box: 4 to 15 ahead, -2.4 to 2.4 across, 0 to 6.4 high |
| 68 to 73 | Cylinder: centre 10.4 ahead, 0 to its left, radius 3.2, height 3.6 |

**Starting values:** 3 at 40, 44, 48 and 52 inside the swarm, 18 for the stomp. 12 second cooldown. Cannot be hit from 24 to 60. Open to hits from 88 to 116

**Effects**

| Frame | Effect |
|---|---|
| 6 to 57 | Red lane, 4.8 studs wide, 1 to 14 studs ahead |
| 24 | Ring of bent air, dark smoke, dust |
| 23 to 63 | 62 bone bats: 2 beating wings, dark body, pale skull, violet eyes |
| 48 to 74 | Red circle, 3.4 studs, 10.4 studs ahead |
| 60 | Ring of bent air, body flickers in |
| 64 to 71 | Violet claw lines from both feet |
| 70 | White flash, cracks, ground ring, dust |

**Sound**

| Frame | Sound |
|---|---|
| 24 | Pop and a burst of wings |
| 24 to 60 | Swarm of wings, moves with the bats |
| 60 | Reversed pop |
| 70 | Heavy stomp |
| 88 to 110 | Panting |

**Camera:** Freeze 5 frames at frame 70. shake 0.22 studs for 14 frames from frame 24. shake 0.1 studs for 10 frames from frame 58. shake 0.4 studs for 20 frames from frame 70.

## Dizzy Shriek

Turns both ears to its prey, breathes in and shrieks. Players hit by it get dizzy. Ends in a coughing fit.

| Phase | Kind | Frames | Length |
|---|---|---|---|
| Breathes in | startup | 0 to 33 | 33 |
| Shrieks | active | 33 to 77 | 44 |
| Coughing, open to hits | hold | 77 to 101 | 24 |
| Recover | recovery | 101 to 128 | 27 |

**Key poses**

| Frame | Pose |
|---|---|
| 14 | Ears turn to its prey |
| 29 | Breathes in |
| 37 | Shrieks |
| 82 | Coughs |

**Hitboxes**

| Active frames | Shape in studs |
|---|---|
| 36 to 74 | Box: 3 to 15 ahead, -3.6 to 3.6 across, 0 to 6 high |

**Starting values:** 2 every 8 frames from 36 to 74. More than 3 hits makes the player dizzy for 1 second. 10 second cooldown. Open to hits from 77 to 101

**Effects**

| Frame | Effect |
|---|---|
| 6 to 78 | Red cone, 14 studs long, 29 degrees wide |
| 36 to 76 | Broken violet and black sound rings grow along the cone, bent air |
| 38 to 74 | Sand jumps and blows away from the mouth |
| 62 to 120 | Pale sparks circle over the dizzy player |

**Sound**

| Frame | Sound |
|---|---|
| 14 to 33 | Breath in |
| 36 to 76 | Shriek that wavers, add a short low-pass filter on the player |
| 82, 92 | Cough |

**Camera:** shake 0.16 studs for 40 frames from frame 36.

## Peck Frenzy

Flutters up, lands on the shoulders of its prey and pecks its head five times, faster and faster, then kicks off in a backflip. If it misses it falls on its face.

| Phase | Kind | Frames | Length |
|---|---|---|---|
| Eyes the head | startup | 0 to 22 | 22 |
| Grabs hold | active | 22 to 38 | 16 |
| Pecks | active | 38 to 84 | 46 |
| Kicks off | active | 84 to 102 | 18 |
| Lands, open to hits | hold | 102 to 124 | 22 |
| Recover | recovery | 124 to 150 | 26 |

**Key poses**

| Frame | Pose |
|---|---|
| 12 | Crouches, eyes the head |
| 25 | Flutters up at the head |
| 36 | Lands on its shoulders |
| 46 | Pecks |
| 83 | Crouches on the head |
| 88 | Kicks off in a backflip |
| 105 | Lands |
| 124 | Clacks its beak |

**Hitboxes**

| Active frames | Shape in studs |
|---|---|
| 33 to 38 | Box: 7.4 to 11.4 ahead, -1.5 to 1.5 across, 2.6 to 7 high |
| 45 to 48 | Box: 9 to 11.6 ahead, -0.9 to 0.9 across, 4 to 6.4 high |
| 54 to 57 | Box: 9 to 11.6 ahead, -0.9 to 0.9 across, 4 to 6.4 high |
| 62 to 65 | Box: 9 to 11.6 ahead, -0.9 to 0.9 across, 4 to 6.4 high |
| 69 to 72 | Box: 9 to 11.6 ahead, -0.9 to 0.9 across, 4 to 6.4 high |
| 75 to 78 | Box: 9 to 11.6 ahead, -0.9 to 0.9 across, 4 to 6.4 high |

**Starting values:** 4 when it lands, 4 on each peck (46, 55, 63, 70, 76), 10 for the kick. 10 second cooldown. Open to hits from 102 to 124. On a miss, from 46 to 90

**Effects**

| Frame | Effect |
|---|---|
| 5 to 39 | Red lane, 3.2 studs wide, 2 to 11 studs ahead |
| 29 to 38 | Violet claw lines from both feet |
| 46, 55, 63, 70, 76 | White line behind the beak, flash that gets bigger, violet sparks, bone chips |
| 87 | White flash, ring of bent air |
| 84 to 99 | Pale lines from wings and feet draw the backflip |
| miss, 46 to 58 | Dust pushed ahead of the face |

**Sound**

| Frame | Sound |
|---|---|
| 25 | Wing burst |
| 37 | Claws grab |
| 46, 55, 63, 70, 76 | Peck on wood, pitch goes up |
| 87 | Kick |
| 105 | Lands |
| miss, 46 | Face in the sand |

**Camera:** Freeze 2 frames at frame 37. freeze 2 frames at frame 46. freeze 2 frames at frame 55. freeze 2 frames at frame 63. freeze 2 frames at frame 70. freeze 2 frames at frame 76. freeze 4 frames at frame 87. shake 0.12 studs for 6 frames from frame 46. shake 0.12 studs for 6 frames from frame 55. shake 0.12 studs for 6 frames from frame 63. shake 0.12 studs for 6 frames from frame 70. shake 0.12 studs for 6 frames from frame 76. shake 0.24 studs for 12 frames from frame 87.

## Empty Nest

The enrage. Tears its wings open and screams while the colony pours out of the hole in its chest and circles overhead.

| Phase | Kind | Frames | Length |
|---|---|---|---|
| Curls up | startup | 0 to 26 | 26 |
| Bats pour out of its hole | active | 26 to 90 | 64 |
| Lands, enraged | recovery | 90 to 132 | 42 |

**Key poses**

| Frame | Pose |
|---|---|
| 18 | Curls up |
| 31 | Tears its wings open and screams |
| 92 | Drops down |
| 132 | Enraged |

**Hitboxes**

None.

**Starting values:** no damage. Use once at 50% health. Good moment to add two or three small flyers at frame 90

**Effects**

| Frame | Effect |
|---|---|
| 30 | Violet flash in the hole, ground ring, dust |
| 29 to 80 | 54 bone bats fly out one by one and circle |
| 32 to 80 | 6 rings of bent air from the mouth |
| 98 to 120 | The bats scatter |
| 92 | Dust on landing, dark violet pressure starts to pour off the body |

**Sound**

| Frame | Sound |
|---|---|
| 30 | Long hoarse scream, 50 frames |
| 30 to 100 | Hundreds of small wings |
| 92 | Lands |

**Camera:** shake 0.3 studs for 58 frames from frame 30. shake 0.18 studs for 12 frames from frame 92.
