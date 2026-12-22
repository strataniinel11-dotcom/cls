# Masked Sentinel animation and combat moveset

An upright, armored hollow with a horned skull mask. It fights like a trained guard: closed stance, short strikes, and it always returns to its guard.

## How to read the numbers

- 60 frames per second. Seconds = frame ÷ 60.
- Studs are measured from the ground point under the root: ahead, to its left, up. In code, A ahead and U up is `CFrame.new(0, U, -A)`.
- Left and right are the creature’s own.
- Damage and cooldowns are starting values for play testing. Reach and timing were measured on the posed model.
- Travel is on the `Root` bone. Move the character by the same distance when the clip ends, or strip the Root track and move it by script.

## All states

| State | File | Frames | Seconds | Loops | Travel |
|---|---|---|---|---|---|
| Idle | `MaskedSentinel_Idle.fbx` | 240 | 4.00 | yes | none |
| Walk | `MaskedSentinel_Walk.fbx` | 60 | 1.00 | yes | 4.2 studs/s |
| Run | `MaskedSentinel_Run.fbx` | 32 | 0.53 | yes | 20.4 studs/s |
| Flinch | `MaskedSentinel_Flinch.fbx` | 32 | 0.53 | no | none |
| Stagger | `MaskedSentinel_Stagger.fbx` | 132 | 2.20 | no | -3.1 studs |
| Death | `MaskedSentinel_Death.fbx` | 176 | 2.93 | no | -0.3 studs |
| Guardian Pressure | `MaskedSentinel_GuardianPressure.fbx` | 120 | 2.00 | no | none |
| Sonido Palm | `MaskedSentinel_SonidoPalm.fbx` | 142 | 2.37 | no | +12.6 studs |
| Bala Volley | `MaskedSentinel_BalaVolley.fbx` | 134 | 2.23 | no | none |
| Reishi Lance | `MaskedSentinel_ReishiLance.fbx` | 206 | 3.43 | no | +9.4 studs |
| Hierro Guard | `MaskedSentinel_HierroGuard.fbx` | 138 | 2.30 | no | none |
| Negation Light | `MaskedSentinel_NegationLight.fbx` | 178 | 2.97 | no | none |
| Horn Cero | `MaskedSentinel_HornCero.fbx` | 170 | 2.83 | no | none |
| Enraged Idle | `MaskedSentinel_EnragedIdle.fbx` | 96 | 1.60 | yes | none |

When enraged, play every attack at 1.2× speed.

## Idle

Stands guard with the left hand open in front and the right fist at the hip. Only the skull moves, watching left, then right.

| Phase | Kind | Frames | Length |
|---|---|---|---|
| Loop | hold | 0 to 240 | 240 |

**Key poses**

| Frame | Pose |
|---|---|
| 0 | Stands guard |
| 52 | Watches the left |
| 132 | Watches the right |

**Hitboxes**

None.

**Sound**

| Frame | Sound |
|---|---|
| 0 and 120 | Slow deep breath, audible within 30 studs |
| 60, 150 | Bone plates creak |

## Walk

A measured march. The trunk stays upright and the skull stays level.

| Phase | Kind | Frames | Length |
|---|---|---|---|
| Loop | hold | 0 to 60 | 60 |

**Key poses**

| Frame | Pose |
|---|---|
| 0 | Left foot lands |
| 30 | Right foot lands |

**Hitboxes**

None.

**Effects**

| Frame | Effect |
|---|---|
| each footfall | 3 dust puffs at the foot |

**Sound**

| Frame | Sound |
|---|---|
| 0 and 30 | Heavy armored footstep |

## Run

Leans in behind its shoulder and charges with short, strong steps.

| Phase | Kind | Frames | Length |
|---|---|---|---|
| Loop | hold | 0 to 32 | 32 |

**Key poses**

| Frame | Pose |
|---|---|
| 0 | Left foot lands |
| 16 | Right foot lands |

**Hitboxes**

None.

**Effects**

| Frame | Effect |
|---|---|
| each footfall | 5 dust puffs and 2 stones thrown back |

**Sound**

| Frame | Sound |
|---|---|
| 0 and 16 | Fast heavy footstep, plates rattle |

## Flinch

A hit turns the skull aside. The guard stays up.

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
| 0 | White flash on the mask, bone chips |

**Sound**

| Frame | Sound |
|---|---|
| 0 | Bone crack |

**Camera:** Freeze 3 frames at frame 0.

## Stagger

The guard breaks. It is driven back and drops low with one hand on the sand. Players can attack freely until it stands up.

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
| 0 | White flash and bone chips |
| 26 | Dust where it drops |

**Sound**

| Frame | Sound |
|---|---|
| 0 | Heavy bone crack |
| 26 | Weight hits sand |

**Camera:** Freeze 5 frames at frame 0. shake 0.18 studs for 10 frames from frame 0. shake 0.2 studs for 14 frames from frame 26.

## Death

The mask splits. It holds the crack with one hand, falls on both knees, straightens its back one last time and bows its head. It breaks up kneeling and never falls over.

| Phase | Kind | Frames | Length |
|---|---|---|---|
| Last blow | startup | 0 to 34 | 34 |
| Falls on its knees | active | 34 to 62 | 28 |
| Breaks into spirit dust | recovery | 84 to 176 | 92 |

**Key poses**

| Frame | Pose |
|---|---|
| 6 | Mask is split |
| 20 | Clutches its mask |
| 44 | Falls on its knees |
| 66 | Sits up straight |
| 88 | Bows its head |
| 176 | Gone |

**Hitboxes**

None.

**Effects**

| Frame | Effect |
|---|---|
| 0 | Mask flash and bone chips |
| 44 | Dust ring under the knees |
| 92 to 134 | Mask dissolves |
| 100 to 172 | Body dissolves, ash and spirit particles rise |

**Sound**

| Frame | Sound |
|---|---|
| 0 | Mask splits |
| 44 | Both knees hit sand |
| 92 | Long quiet breath out |
| 100 | Dry ash wind |

**Camera:** Freeze 7 frames at frame 0. shake 0.2 studs for 12 frames from frame 0. shake 0.32 studs for 18 frames from frame 44.

## Guardian Pressure

The enrage. It knocks its fists together, opens its arms and lets its spiritual pressure out. Then it steps back into its stance.

| Phase | Kind | Frames | Length |
|---|---|---|---|
| Fists meet | startup | 0 to 31 | 31 |
| Pressure breaks out | active | 31 to 78 | 47 |
| Steps into its stance | recovery | 78 to 120 | 42 |

**Key poses**

| Frame | Pose |
|---|---|
| 17 | Fists meet in front of its chest |
| 35 | Pressure breaks out |
| 91 | Stamps into its stance |
| 120 | Enraged |

**Hitboxes**

None.

**Starting values:** no damage. Pushes players within 14 studs back 3.5 studs. Use once at 50% health

**Effects**

| Frame | Effect |
|---|---|
| 16 | Flash and sparks between the fists |
| 34 to 80 | Thin blue pressure lines rise around it, stones lift off the ground |
| 34 | 5 rings of bent air from the mouth, cracks 6.5 studs wide with a blue glow |
| 36 | Dark blue pressure starts to pour off the body and stays |
| 91 | Dust and stones under the left foot |

**Sound**

| Frame | Sound |
|---|---|
| 16 | Bone on bone |
| 34 | Deep hollow roar with a low pressure hum |
| 91 | Heavy stomp |

**Camera:** shake 0.12 studs for 8 frames from frame 17. shake 0.4 studs for 40 frames from frame 34. shake 0.3 studs for 16 frames from frame 91.

## Sonido Palm

Sinks into its stance, vanishes with Sonido and appears in front of the target with a palm strike. The palm hits first. The force goes through the target 12 frames later.

| Phase | Kind | Frames | Length |
|---|---|---|---|
| Sinks into its stance | startup | 0 to 26 | 26 |
| Gone | active | 26 to 38 | 12 |
| Palm strike | active | 38 to 50 | 12 |
| Force goes through | active | 50 to 60 | 10 |
| Holds the strike, open to hits | hold | 60 to 90 | 30 |
| Recover | recovery | 90 to 142 | 52 |

**Key poses**

| Frame | Pose |
|---|---|
| 18 | Draws its palm back |
| 29 | Vanishes |
| 41 | Palm strikes |
| 53 | Force goes through |
| 88 | Holds the strike |
| 110 | Draws back, palm in front |
| 142 | Stands guard |

**Hitboxes**

| Active frames | Shape in studs |
|---|---|
| 39 to 43 | Box: 15 to 21 ahead, -2.2 to 2.2 across, 1 to 7 high |
| 51 to 60 | Box: 18 to 33 ahead, -2.6 to 2.6 across, 0 to 7 high |

**Starting values:** 12 for the palm, 24 for the force. 8 second cooldown. Open to hits from 60 to 90

**Effects**

| Frame | Effect |
|---|---|
| 6 to 24 | Blue light gathers in the right palm |
| 6 to 44 | Red lane, 5 studs wide, 7 to 34 studs ahead |
| 28 to 39 | Body breaks into slices. Hide the model from 31 to 36 |
| 41 | Palm flash and sparks |
| 53 | One inverted frame, flash, then 6 rings of air and a dust corridor from 18 to 33 studs |

**Sound**

| Frame | Sound |
|---|---|
| 28 | Sonido: a short static buzz |
| 36 | Second buzz |
| 41 | Dull palm hit |
| 53 | Air cannon |

**Camera:** Freeze 4 frames at frame 41. freeze 5 frames at frame 53. shake 0.2 studs for 12 frames from frame 41. shake 0.5 studs for 24 frames from frame 53.

## Bala Volley

Plants its feet and fires Bala from the left fist, the right fist, then both at once.

| Phase | Kind | Frames | Length |
|---|---|---|---|
| Plants its feet | startup | 0 to 22 | 22 |
| Bala | active | 22 to 30 | 8 |
| Bala | active | 38 to 46 | 8 |
| Draws both fists back | startup | 46 to 64 | 18 |
| Twin Bala | active | 64 to 74 | 10 |
| Recover | recovery | 74 to 134 | 60 |

**Key poses**

| Frame | Pose |
|---|---|
| 15 | Plants its feet |
| 26 | Left fist |
| 42 | Right fist |
| 58 | Both fists back |
| 68 | Twin Bala |
| 104 | Lowers its fists |
| 134 | Stands guard |

**Hitboxes**

| Active frames | Shape in studs |
|---|---|
| 26 to 42 | Sphere that follows the projectile |
| 42 to 58 | Sphere that follows the projectile |
| 68 to 84 | Sphere that follows the projectile |

**Starting values:** 10, 10, then 20. 7 second cooldown. The shots travel 1.75 studs per frame

**Effects**

| Frame | Effect |
|---|---|
| 14 to 25, 30 to 41, 56 to 67 | Red orb gathers on the fist |
| 6 to 76 | Red lane, 4.6 studs wide, 5 to 35 studs ahead |
| 26, 42, 68 | Red flash on the fist, shot with a short tail and air rings |
| 34, 50, 76 | Red flash, sparks, dust and stones on hit |

**Sound**

| Frame | Sound |
|---|---|
| 26, 42 | Short hard shot |
| 68 | Double shot, deeper |
| 34, 50, 76 | Hit |

**Camera:** Freeze 2 frames at frame 68. shake 0.1 studs for 8 frames from frame 26. shake 0.1 studs for 8 frames from frame 42. shake 0.24 studs for 14 frames from frame 68.

## Reishi Lance

Pulls a lance of reishi out of its own hollow hole. Thrust, wide sweep, then an overhead strike that gets stuck in the ground.

| Phase | Kind | Frames | Length |
|---|---|---|---|
| Draws the lance from its hollow hole | startup | 0 to 48 | 48 |
| Thrust | active | 48 to 58 | 10 |
| Turns the lance | startup | 58 to 82 | 24 |
| Sweep | active | 82 to 94 | 12 |
| Lifts it | startup | 94 to 118 | 24 |
| Overhead strike | active | 118 to 128 | 10 |
| Lance stuck, open to hits | hold | 128 to 160 | 32 |
| Recover | recovery | 160 to 206 | 46 |

**Key poses**

| Frame | Pose |
|---|---|
| 16 | Reaches into its hollow hole |
| 32 | Draws a lance out |
| 42 | Takes its stance |
| 53 | Thrusts |
| 74 | Carries it round |
| 91 | Sweeps |
| 110 | Lifts it overhead |
| 123 | Brings it down |
| 142 | Lance stuck in the sand |
| 178 | Lets it fade |
| 206 | Stands guard |

**Hitboxes**

| Active frames | Shape in studs |
|---|---|
| 51 to 57 | Box: 8 to 17 ahead, -1.6 to 1.6 across, 2.6 to 7.4 high |
| 84 to 93 | Sphere that follows the projectile |
| 122 to 128 | Box: 11 to 22 ahead, -2.4 to 2.4 across, 0 to 9 high |

**Starting values:** 16, 16, then 30. 11 second cooldown. Open to hits from 128 to 160

**Effects**

| Frame | Effect |
|---|---|
| 10 to 36 | Blue light gathers in the hollow hole and the shaft grows out of it |
| 34 to 176 | Lance 9.2 studs long from the right hand, with small lightning. Attach it to the right hand and point it from the right to the left hand |
| 53 | Flash at the tip |
| 83 to 103 | Blue arc behind the sweep |
| 119 to 135 | Blue arc behind the overhead strike |
| 124 | Cracks 6 studs wide with a blue glow, then 3 smaller cracks running on, stones, ground ring |
| 160 to 176 | Lance breaks up into particles |

**Sound**

| Frame | Sound |
|---|---|
| 20 | Rising glassy hum |
| 36 | Lance locks |
| 53 | Thrust |
| 84 | Long air cut |
| 124 | Heavy impact, stones |
| 162 | Lance crumbles |

**Camera:** Freeze 4 frames at frame 53. freeze 3 frames at frame 88. freeze 6 frames at frame 124. shake 0.2 studs for 12 frames from frame 53. shake 0.16 studs for 10 frames from frame 88. shake 0.5 studs for 26 frames from frame 124.

## Hierro Guard

Crosses its forearms and hardens its skin. Hits bounce off. Then it throws its arms open and everything it held back breaks out.

| Phase | Kind | Frames | Length |
|---|---|---|---|
| Raises its guard | startup | 0 to 14 | 14 |
| Iron skin: hits bounce off | active | 14 to 64 | 50 |
| Breaks out | active | 64 to 74 | 10 |
| Recover | recovery | 74 to 138 | 64 |

**Key poses**

| Frame | Pose |
|---|---|
| 12 | Crosses its forearms |
| 56 | Iron skin |
| 69 | Breaks out |
| 108 | Lowers its arms |
| 138 | Stands guard |

**Hitboxes**

| Active frames | Shape in studs |
|---|---|
| 66 to 73 | Cylinder: centre 0 ahead, 0 to its left, radius 11, height 6 |

**Starting values:** takes no damage from 14 to 64. The burst deals 28 inside the circle. 13 second cooldown

**Effects**

| Frame | Effect |
|---|---|
| 12 to 72 | Skin turns dark blue steel |
| 32 and 46 | Example of a blocked hit: flash, gold sparks and a ring of air on the forearm. Play it on every blocked hit |
| 46 to 69 | Red circle of 11 studs |
| 67 | White flash, 2 rings of air, dust wall, cracks 7.6 studs wide, 34 stones |

**Sound**

| Frame | Sound |
|---|---|
| 12 | Metal rings once |
| 32, 46 | Blade on steel |
| 50 | Rising pressure |
| 67 | Burst |

**Camera:** Freeze 2 frames at frame 32. freeze 2 frames at frame 46. freeze 5 frames at frame 67. shake 0.1 studs for 8 frames from frame 32. shake 0.1 studs for 8 frames from frame 46. shake 0.45 studs for 24 frames from frame 67.

## Negation Light

Raises one hand and gives three short orders. Each one opens the sky and a column of Negación light comes down.

| Phase | Kind | Frames | Length |
|---|---|---|---|
| Points at the sky | startup | 0 to 44 | 44 |
| Light falls | active | 44 to 64 | 20 |
| Light falls | active | 64 to 82 | 18 |
| Light falls | active | 82 to 100 | 18 |
| Recover | recovery | 100 to 178 | 78 |

**Key poses**

| Frame | Pose |
|---|---|
| 20 | Points at the sky |
| 43 | The sky opens |
| 49 | Brings its hand down |
| 67 | Sweeps it out |
| 85 | Sweeps it across |
| 102 | Hand held out |
| 128 | Closes its fist |
| 178 | Stands guard |

**Hitboxes**

| Active frames | Shape in studs |
|---|---|
| 50 to 70 | Cylinder: centre 17 ahead, 0 to its left, radius 3.8, height 14 |
| 68 to 88 | Cylinder: centre 14.5 ahead, -9 to its left, radius 3.8, height 14 |
| 86 to 106 | Cylinder: centre 19 ahead, 8.5 to its left, radius 3.8, height 14 |

**Starting values:** 22 for each column and lifts the target 5.5 studs. 14 second cooldown

**Effects**

| Frame | Effect |
|---|---|
| 14 to 40 | Gold light gathers in the right hand, the scene darkens |
| 28 to 85 | Red circles of 3.8 studs, each 22 frames before its column |
| 44, 54, 72 | Flat black rifts with a gold edge open 23 studs up |
| 50, 68, 86 | Column of light for 28 frames. Stones and the target rise in it |
| 50, 68, 86 | Dark scorched circle with a glowing edge |

**Sound**

| Frame | Sound |
|---|---|
| 20 | Low bell |
| 44, 54, 72 | Sky tears |
| 50, 68, 86 | Column hits, choir-like hum |

**Camera:** Freeze 4 frames at frame 50. shake 0.38 studs for 22 frames from frame 50. shake 0.28 studs for 18 frames from frame 68. shake 0.28 studs for 18 frames from frame 86.

## Horn Cero

Gathers a Cero between its horns, bows its head and cuts one level line across the ground. It turns its back to the line before it goes up.

| Phase | Kind | Frames | Length |
|---|---|---|---|
| Gathers between its horns | startup | 0 to 58 | 58 |
| Cuts across | active | 58 to 102 | 44 |
| The line bursts | active | 102 to 132 | 30 |
| Recover | recovery | 132 to 170 | 38 |

**Key poses**

| Frame | Pose |
|---|---|
| 20 | Fists to its hips |
| 44 | Power gathers between its horns |
| 60 | Bows its horns and fires |
| 100 | Cuts across |
| 110 | Turns its back to the blast line |
| 132 | The line bursts |
| 170 | Stands guard |

**Hitboxes**

| Active frames | Shape in studs |
|---|---|
| 60 to 101 | Sphere that follows the projectile |
| 106 to 132 | Box: 16 to 22 ahead, -14 to 14 across, 0 to 7 high |

**Starting values:** 14 from the beam, 30 from the blast line. 16 second cooldown. Open to hits from 134 to 160

**Effects**

| Frame | Effect |
|---|---|
| 12 to 59 | Red orb between the horns, lightning from both horn tips. The scene darkens |
| 12 to 134 | Red strip across, 29 studs wide and 5.6 deep, 19 studs ahead |
| 60 | One inverted frame, flash, then the beam |
| 61 to 100 | Beam cuts from its right to its left and leaves a burnt line |
| 106 to 130 | 9 red blasts along the line, one every 3 frames |

**Sound**

| Frame | Sound |
|---|---|
| 12 to 56 | Rising hum |
| 60 | Cero blast |
| 61 to 100 | Roaring beam |
| 103 | Silence |
| 106 to 130 | Blasts run along the line |

**Camera:** Freeze 4 frames at frame 60. shake 0.32 studs for 44 frames from frame 60. shake 0.4 studs for 34 frames from frame 106.
