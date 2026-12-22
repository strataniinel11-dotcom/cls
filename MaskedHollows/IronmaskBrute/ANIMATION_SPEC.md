# Ironmask Brute animation and combat moveset

A slow, enormously heavy hollow with a furnace behind its mask. The body always moves first and the fists follow. Its feet sink into the sand, hits hardly move it, and heat and steam leave through its teeth.

## How to read the numbers

- 60 frames per second. Seconds = frame ÷ 60.
- Studs are measured from the ground point under the root: ahead, to its left, up. In code, A ahead and U up is `CFrame.new(0, U, -A)`.
- Left and right are the creature’s own.
- Damage and cooldowns are starting values for play testing. Reach and timing were measured on the posed model.
- Travel is on the `Root` bone. Move the character by the same distance when the clip ends, or strip the Root track and move it by script.

## All states

| State | File | Frames | Seconds | Loops | Travel |
|---|---|---|---|---|---|
| Idle | `IronmaskBrute_Idle.fbx` | 240 | 4.00 | yes | none |
| Walk | `IronmaskBrute_Walk.fbx` | 84 | 1.40 | yes | 3.7 studs/s |
| Run | `IronmaskBrute_Run.fbx` | 40 | 0.67 | yes | 12.9 studs/s |
| Flinch | `IronmaskBrute_Flinch.fbx` | 32 | 0.53 | no | none |
| Stagger | `IronmaskBrute_Stagger.fbx` | 154 | 2.57 | no | -2.6 studs |
| Death | `IronmaskBrute_Death.fbx` | 190 | 3.17 | no | -0.3 studs |
| Stoke the Furnace | `IronmaskBrute_StokeTheFurnace.fbx` | 176 | 2.93 | no | none |
| Three Tolls | `IronmaskBrute_ThreeTolls.fbx` | 164 | 2.73 | no | +2.4 studs |
| Grave Slab | `IronmaskBrute_GraveSlab.fbx` | 176 | 2.93 | no | +1.8 studs |
| Grave March | `IronmaskBrute_GraveMarch.fbx` | 214 | 3.57 | no | +11.4 studs |
| Iron Embrace | `IronmaskBrute_IronEmbrace.fbx` | 192 | 3.20 | no | +3.2 studs |
| Iron Embrace, missed | `IronmaskBrute_IronEmbrace_Miss.fbx` | 118 | 1.97 | no | +2.6 studs |
| Furnace Cero | `IronmaskBrute_FurnaceCero.fbx` | 212 | 3.53 | no | -1.8 studs |
| Enraged Idle | `IronmaskBrute_EnragedIdle.fbx` | 96 | 1.60 | yes | none |

When enraged, play every attack at 1.2× speed.

## Idle

Breathes like a bellows, tightens one fist, rolls its neck. The enraged idle sits lower and breathes twice as fast.

| Phase | Kind | Frames | Length |
|---|---|---|---|
| Loop | hold | 0 to 240 | 240 |

**Key poses**

| Frame | Pose |
|---|---|
| 0 | Breathes in |
| 52 | Breathes out |
| 104 | Tightens a fist |
| 172 | Rolls its neck |

**Hitboxes**

None.

**Effects**

| Frame | Effect |
|---|---|
| 58 | steam and embers from the teeth |
| 176 | steam and embers from the teeth |

**Sound**

| Frame | Sound |
|---|---|
| 58 and 176 | Deep slow breath |
| 104 | Knuckles creak |

## Walk

Heavy walk, the body sinks after every step.

| Phase | Kind | Frames | Length |
|---|---|---|---|
| Loop | hold | 0 to 84 | 84 |

**Key poses**

| Frame | Pose |
|---|---|
| 0 | Left foot sinks in |
| 42 | Right foot sinks in |

**Hitboxes**

None.

**Effects**

| Frame | Effect |
|---|---|
| each footfall | 6 (walk) or 9 (run) dust puffs and small stones at the foot |

**Sound**

| Frame | Sound |
|---|---|
| 0 and 42 | Thud on each footfall |

**Camera:** shake 0.05 studs for 7 frames from frame 1. shake 0.05 studs for 7 frames from frame 43.

## Run

Short, unstoppable jog with the shoulders forward.

| Phase | Kind | Frames | Length |
|---|---|---|---|
| Loop | hold | 0 to 40 | 40 |

**Key poses**

| Frame | Pose |
|---|---|
| 0 | Left foot pounds |
| 20 | Right foot pounds |

**Hitboxes**

None.

**Effects**

| Frame | Effect |
|---|---|
| each footfall | 6 (walk) or 9 (run) dust puffs and small stones at the foot |

**Sound**

| Frame | Sound |
|---|---|
| 0 and 20 | Hard thud on each footfall |
| 5 and 25 | Grunt on each breath |

**Camera:** shake 0.1 studs for 7 frames from frame 1. shake 0.1 studs for 7 frames from frame 21.

## Flinch

Hardly moves. The mask hums and it snorts steam.

| Phase | Kind | Frames | Length |
|---|---|---|---|
| Hardly moves | startup | 0 to 8 | 8 |
| Snorts | recovery | 8 to 32 | 24 |

**Key poses**

| Frame | Pose |
|---|---|
| 4 | The mask takes it |
| 18 | Snorts |

**Hitboxes**

None.

**Effects**

| Frame | Effect |
|---|---|
| 1 | sparks and one small ring at the mask |
| 17 | steam from the teeth |

**Sound**

| Frame | Sound |
|---|---|
| 1 | Short iron clang |
| 17 | Snort |

**Camera:** Freeze 2 frames at frame 1.

## Stagger

One heavy step back, then one knee and one fist in the sand. Open to hits from frame 26 to 98.

| Phase | Kind | Frames | Length |
|---|---|---|---|
| Rocked back | startup | 0 to 26 | 26 |
| On one knee, open to hits | hold | 26 to 98 | 72 |
| Forces itself up | recovery | 98 to 154 | 56 |

**Key poses**

| Frame | Pose |
|---|---|
| 5 | Mask knocked back |
| 14 | One heavy step back |
| 26 | Knee hits the sand |
| 92 | Heaves for breath |
| 106 | Pushes itself up |

**Hitboxes**

None.

**Effects**

| Frame | Effect |
|---|---|
| 1 | two rings at the mask |
| 26 | dust at the knee |
| 38 and 74 | breath into the sand |
| 108 | steam from the back |

**Sound**

| Frame | Sound |
|---|---|
| 1 | Iron clang |
| 26 | Knee thud |
| 106 | Strained growl while it gets up |

**Camera:** Freeze 4 frames at frame 0. shake 0.16 studs for 10 frames from frame 0. shake 0.16 studs for 10 frames from frame 14. shake 0.32 studs for 16 frames from frame 27.

## Death

Tries to hold the cracked mask together, falls on its knees, tries to rise, then falls on the mask. The mask rings one last time, weaker each time.

| Phase | Kind | Frames | Length |
|---|---|---|---|
| Last blow | startup | 0 to 42 | 42 |
| On its knees | hold | 42 to 94 | 52 |
| Falls on its mask | active | 94 to 112 | 18 |
| Breaks into spirit dust | recovery | 112 to 190 | 78 |

**Key poses**

| Frame | Pose |
|---|---|
| 6 | Mask is split |
| 20 | Holds the mask together |
| 46 | Falls on its knees |
| 70 | Sways |
| 84 | Tries to rise anyway |
| 104 | Falls on its mask |
| 114 | Body drops flat |
| 122 | Lies still |
| 190 | Gone |

**Hitboxes**

None.

**Effects**

| Frame | Effect |
|---|---|
| 6 to 100 | light leaks out of the cracks |
| 47 | dust under both knees |
| 105 | three fading bell rings on the ground |
| 114 | body drops flat, dust |
| 118 to 186 | ash and spirit particles |

**Sound**

| Frame | Sound |
|---|---|
| 1 | Iron cracks |
| 46 | Two knee thuds |
| 105 | Last bell toll with a long tail |
| 118 | Wind |

**Camera:** Freeze 7 frames at frame 0. shake 0.2 studs for 12 frames from frame 0. shake 0.34 studs for 16 frames from frame 47. shake 0.5 studs for 22 frames from frame 105. shake 0.3 studs for 14 frames from frame 114.

## Stoke the Furnace

Drives both fists into the sand and takes two breaths into the hollow in its belly until it glows, then the furnace opens. Becomes enraged at frame 93.

| Phase | Kind | Frames | Length |
|---|---|---|---|
| Drives its fists into the sand | startup | 0 to 28 | 28 |
| Two deep breaths | startup | 28 to 88 | 60 |
| Furnace roar | active | 88 to 130 | 42 |
| Smoulders, enraged | recovery | 130 to 176 | 46 |

**Key poses**

| Frame | Pose |
|---|---|
| 17 | Lifts both fists |
| 27 | Fists in the sand |
| 44 | Breathes in |
| 56 | Out |
| 80 | Breathes in until it glows |
| 94 | Furnace roar |
| 148 | Smoulders |

**Hitboxes**

None.

**Effects**

| Frame | Effect |
|---|---|
| 27 | dust, stones and a crack at the fists |
| 30 to 80 | embers and air are pulled into the hollow and the mouth |
| 93 | roar rings, flash, crack, dust |
| 93 to 128 | steam jets from back and shoulders |

**Sound**

| Frame | Sound |
|---|---|
| 27 | Double ground hit |
| 30 and 58 | Two huge breaths in |
| 93 | Furnace roar |
| 93 to 128 | Steam hiss |

**Camera:** shake 0.4 studs for 18 frames from frame 27. shake 0.5 studs for 44 frames from frame 93.

## Three Tolls

Strikes its own mask with the left fist, then with the right fist. The third toll is a headbutt, and a shock ring runs out over the ground. Jump over the ring.

| Phase | Kind | Frames | Length |
|---|---|---|---|
| First toll | startup | 0 to 30 | 30 |
| Second toll | startup | 30 to 58 | 28 |
| Leans back | startup | 58 to 88 | 30 |
| Third toll | active | 88 to 100 | 12 |
| Mask still ringing, open to hits | hold | 100 to 130 | 30 |
| Recover | recovery | 130 to 164 | 34 |

**Key poses**

| Frame | Pose |
|---|---|
| 14 | Lifts a fist |
| 23 | First toll |
| 39 | The other fist |
| 49 | Second toll |
| 76 | Leans back |
| 96 | Third toll |
| 116 | Mask still ringing |

**Hitboxes**

| Active frames | Shape in studs |
|---|---|
| 93 to 98 | Box: 5.5 to 11 ahead, -1.9 to 1.9 across, 0 to 7.5 high |
| 98 to 118 | Sphere that follows the projectile |
| 98 to 118 | Sphere that follows the projectile |
| 98 to 118 | Sphere that follows the projectile |

**Starting values:** Headbutt: heavy, knocks away. Ring: medium.

**Effects**

| Frame | Effect |
|---|---|
| 24 | first toll: sparks, small rings |
| 50 | second toll: sparks, larger rings |
| 96 | headbutt: flash, crack, standing rings |
| 96 to 122 | ground ring grows from 2 to 15 studs |

**Sound**

| Frame | Sound |
|---|---|
| 24 | Bell toll, low |
| 50 | Bell toll, louder |
| 96 | Bell toll with a deep boom and a long ring |

**Camera:** Freeze 2 frames at frame 24. freeze 2 frames at frame 50. freeze 6 frames at frame 96. shake 0.12 studs for 10 frames from frame 24. shake 0.2 studs for 12 frames from frame 50. shake 0.55 studs for 30 frames from frame 96.

## Grave Slab

Digs its hands in, tears a slab out of the ground, lifts it overhead and throws it with the whole body.

| Phase | Kind | Frames | Length |
|---|---|---|---|
| Digs its hands in | startup | 0 to 38 | 38 |
| Tears the ground loose | startup | 38 to 68 | 30 |
| Lifts the slab | startup | 68 to 96 | 28 |
| Throws | active | 96 to 124 | 28 |
| Recover | recovery | 124 to 176 | 52 |

**Key poses**

| Frame | Pose |
|---|---|
| 20 | Bends down |
| 32 | Digs its hands in |
| 60 | Pulls |
| 68 | Tears it loose |
| 84 | Lifts the slab |
| 105 | Throws |
| 130 | Watches it land |

**Hitboxes**

| Active frames | Shape in studs |
|---|---|
| 101 to 121 | Sphere that follows the projectile |
| 121 to 126 | Cylinder: centre 22 ahead, 0 to its left, radius 5, height 5 |

**Starting values:** Slab: heavy. Burst where it lands: medium.

**Effects**

| Frame | Effect |
|---|---|
| 33 to 62 | sand breaks open around the hands |
| 65 | slab comes loose, a hole stays |
| 68 to 101 | crumbs fall from the slab |
| 101 | lets go |
| 121 | slab breaks into 9 pieces |

**Sound**

| Frame | Sound |
|---|---|
| 33 | Sand dug up |
| 65 | Rock tears |
| 84 | Strained growl |
| 121 | Rock impact |

**Camera:** Freeze 5 frames at frame 121. shake 0.16 studs for 10 frames from frame 33. shake 0.32 studs for 18 frames from frame 66. shake 0.55 studs for 26 frames from frame 121.

## Grave March

Two stomps send a row of broken ground toward the player, the second one reaches farther and holds the player. Then it jumps and lands on its belly.

| Phase | Kind | Frames | Length |
|---|---|---|---|
| First stomp | startup | 0 to 30 | 30 |
| Second stomp | active | 30 to 62 | 32 |
| Crouches | startup | 62 to 88 | 26 |
| Belly flop | active | 88 to 116 | 28 |
| Lies there, open to hits | hold | 116 to 148 | 32 |
| Pushes itself up | recovery | 148 to 214 | 66 |

**Key poses**

| Frame | Pose |
|---|---|
| 15 | Lifts one leg |
| 27 | First stomp |
| 45 | Lifts the other |
| 58 | Second stomp |
| 80 | Crouches |
| 94 | Jumps |
| 103 | Hangs in the air |
| 112 | Belly flop |
| 146 | Lies there |
| 164 | Pushes itself up |
| 181 | Finds its feet |

**Hitboxes**

| Active frames | Shape in studs |
|---|---|
| 29.6 to 34.6 | Cylinder: centre 5.27 ahead, 1.95 to its left, radius 1.7, height 3 |
| 32.2 to 37.2 | Cylinder: centre 7.25 ahead, 2.3 to its left, radius 1.7, height 3 |
| 34.8 to 39.8 | Cylinder: centre 9.22 ahead, 1.25 to its left, radius 1.7, height 3 |
| 37.4 to 42.4 | Cylinder: centre 11.2 ahead, 1.3 to its left, radius 1.7, height 3 |
| 60.1 to 65.1 | Cylinder: centre 6.43 ahead, -2.99 to its left, radius 2, height 4 |
| 62.2 to 67.2 | Cylinder: centre 8.36 ahead, -1.62 to its left, radius 2, height 4 |
| 64.3 to 69.3 | Cylinder: centre 10.29 ahead, -2.07 to its left, radius 2, height 4 |
| 66.4 to 71.4 | Cylinder: centre 12.21 ahead, -0.88 to its left, radius 2, height 4 |
| 68.5 to 73.5 | Cylinder: centre 14.14 ahead, -1.14 to its left, radius 2, height 4 |
| 70.6 to 75.6 | Cylinder: centre 16.07 ahead, -0.15 to its left, radius 2, height 4 |
| 72.7 to 77.7 | Cylinder: centre 18 ahead, -0.22 to its left, radius 2, height 4 |
| 109 to 116 | Cylinder: centre 13.6 ahead, 0 to its left, radius 8, height 5 |

**Starting values:** Rows: light, the second holds the player until the landing. Belly flop: very heavy.

**Effects**

| Frame | Effect |
|---|---|
| 27 to 38 | first row, 4 steps |
| 58 to 73 | second row, 7 steps |
| 91 | jump dust |
| 112 | landing: crack, ring, stones |

**Sound**

| Frame | Sound |
|---|---|
| 27 | Stomp |
| 28 | Row of cracks |
| 58 | Louder stomp |
| 60 | Longer row of cracks |
| 91 | Air |
| 112 | Huge body slam |

**Camera:** Freeze 2 frames at frame 27. freeze 3 frames at frame 58. freeze 7 frames at frame 112. shake 0.32 studs for 16 frames from frame 27. shake 0.42 studs for 18 frames from frame 58. shake 0.2 studs for 10 frames from frame 94. shake 0.75 studs for 34 frames from frame 112.

## Iron Embrace

Opens its arms and closes both iron fists on the player, lifts, crushes three times, then slams the player into the ground. If it misses, the fists hit each other and bounce apart.

| Phase | Kind | Frames | Length |
|---|---|---|---|
| Opens its arms | startup | 0 to 38 | 38 |
| Fists close | active | 38 to 50 | 12 |
| Lifts and crushes | active | 50 to 120 | 70 |
| Into the ground | active | 120 to 134 | 14 |
| Leans on its fists, open to hits | hold | 134 to 156 | 22 |
| Recover | recovery | 156 to 192 | 36 |

**Key poses**

| Frame | Pose |
|---|---|
| 20 | Opens its arms |
| 45 | Fists close |
| 66 | Lifts the player |
| 108 | Crushes |
| 120 | Swings the player up |
| 133 | Into the ground |
| 154 | Leans on its fists |

**Hitboxes**

| Active frames | Shape in studs |
|---|---|
| 42 to 47 | Box: 4.5 to 10 ahead, -3.6 to 3.6 across, 0 to 7 high |
| 131 to 137 | Cylinder: centre 8.4 ahead, 0 to its left, radius 5, height 4 |

**Starting values:** Three crushes: light each. Slam: very heavy.

**Effects**

| Frame | Effect |
|---|---|
| 46 | fists close, on a miss: sparks and rings |
| 73, 88 and 103 | crush: sparks at the fists, steam, one ring |
| 133 | slam: crack, dust ring, stones |

**Sound**

| Frame | Sound |
|---|---|
| 46 | Heavy clap, on a miss: iron clang |
| 73, 88 and 103 | Three iron groans with steam |
| 133 | Ground slam |

**Camera:** Freeze 4 frames at frame 46. freeze 7 frames at frame 133. shake 0.28 studs for 12 frames from frame 46. shake 0.12 studs for 8 frames from frame 73. shake 0.12 studs for 8 frames from frame 88. shake 0.12 studs for 8 frames from frame 103. shake 0.7 studs for 30 frames from frame 133.

## Furnace Cero

Holds its mask shut while light leaks out, then three flat beams burst through the eye holes and the teeth and burn three tracks away from it. Stand between two tracks. The jaw snaps shut and it steams.

| Phase | Kind | Frames | Length |
|---|---|---|---|
| Holds the mask shut | startup | 0 to 74 | 74 |
| Beams burst out of the slits | active | 74 to 138 | 64 |
| Jaw snaps shut | recovery | 138 to 152 | 14 |
| Steams, open to hits | hold | 152 to 186 | 34 |
| Recover | recovery | 186 to 212 | 26 |

**Key poses**

| Frame | Pose |
|---|---|
| 18 | Heat rises |
| 30 | Holds the mask shut |
| 77 | Beams burst out |
| 142 | Jaw snaps shut |
| 158 | Steams |

**Hitboxes**

| Active frames | Shape in studs |
|---|---|
| 78 to 134 | Sphere that follows the projectile |
| 78 to 134 | Sphere that follows the projectile |
| 78 to 134 | Sphere that follows the projectile |

**Starting values:** Beams: heavy, one hit.

**Effects**

| Frame | Effect |
|---|---|
| 26 to 76 | thin leaks of light through the slits |
| 76 | beams burst out, one negative frame |
| 77 to 130 | beam ends move from 6 to 39 studs |
| 77 to 210 | three tracks glow, then cool |
| 144 to 200 | steam from the mask |

**Sound**

| Frame | Sound |
|---|---|
| 26 | Rising hum |
| 60 | Metal under strain |
| 76 | Three layered Cero beams |
| 142 | Jaw clang |
| 144 to 200 | Long steam hiss |

**Camera:** shake 0.4 studs for 60 frames from frame 76.
