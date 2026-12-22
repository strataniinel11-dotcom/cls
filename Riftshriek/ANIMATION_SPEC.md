# Riftshriek animation and combat moveset

A hunched, long-armed hollow with a horse skull and small torn wings. It claws space open, walks through it and screams.

## How to read the numbers

- 60 frames per second. Seconds = frame ÷ 60.
- Studs are measured from the ground point under the root: ahead, to its left, up. In code, A ahead and U up is `CFrame.new(0, U, -A)`.
- Left and right are the creature’s own.
- Damage and cooldowns are starting values for play testing. Reach and timing were measured on the posed model.
- Travel is on the `Root` bone. Move the character by the same distance when the clip ends, or strip the Root track and move it by script.

## All states

| State | File | Frames | Seconds | Loops | Travel |
|---|---|---|---|---|---|
| Idle | `Riftshriek_Idle.fbx` | 240 | 4.00 | yes | none |
| Walk | `Riftshriek_Walk.fbx` | 64 | 1.07 | yes | 5.3 studs/s |
| Run | `Riftshriek_Run.fbx` | 34 | 0.57 | yes | 23.8 studs/s |
| Flinch | `Riftshriek_Flinch.fbx` | 34 | 0.57 | no | none |
| Stagger | `Riftshriek_Stagger.fbx` | 132 | 2.20 | no | -4.6 studs |
| Death | `Riftshriek_Death.fbx` | 176 | 2.93 | no | none |
| Hollow Scream | `Riftshriek_HollowScream.fbx` | 108 | 1.80 | no | none |
| Rending Claws | `Riftshriek_RendingClaws.fbx` | 132 | 2.20 | no | +10.4 studs |
| Rift Cutter | `Riftshriek_RiftCutter.fbx` | 126 | 2.10 | no | -0.8 studs |
| Soul Shriek | `Riftshriek_SoulShriek.fbx` | 140 | 2.33 | no | none |
| Rift Step | `Riftshriek_RiftStep.fbx` | 176 | 2.93 | no | +14.0 studs |
| Raking Cero | `Riftshriek_RakingCero.fbx` | 158 | 2.63 | no | none |
| Enraged Idle | `Riftshriek_EnragedIdle.fbx` | 96 | 1.60 | yes | none |

When enraged, play every attack at 1.2× speed.

## Idle

Hunched breathing. It tilts its skull to listen, clicks its jaw twice and flexes one claw at a time.

| Phase | Kind | Frames | Length |
|---|---|---|---|
| Loop | hold | 0 to 240 | 240 |

**Key poses**

| Frame | Pose |
|---|---|
| 0 | Hunched, breathing |
| 44 | Head tilts to listen |
| 108 | Jaw clicks |
| 150 | Flexes its claws |

**Hitboxes**

None.

**Sound**

| Frame | Sound |
|---|---|
| 0 and 120 | Slow rattling breath, audible within 40 studs |
| 96, 103, 196 | Jaw click |
| 58, 140, 214 | Claws scrape together |

## Walk

Long stalking steps with the arms hanging. The skull stays level.

| Phase | Kind | Frames | Length |
|---|---|---|---|
| Loop | hold | 0 to 64 | 64 |

**Key poses**

| Frame | Pose |
|---|---|
| 0 | Left foot lands |
| 32 | Right foot lands |

**Hitboxes**

None.

**Effects**

| Frame | Effect |
|---|---|
| each footfall | 3 dust puffs at the foot |

**Sound**

| Frame | Sound |
|---|---|
| 0 and 32 | Heavy clawed footstep |

## Run

Low sprint, arms swept back, both feet off the sand for a moment in every step.

| Phase | Kind | Frames | Length |
|---|---|---|---|
| Loop | hold | 0 to 34 | 34 |

**Key poses**

| Frame | Pose |
|---|---|
| 0 | Left foot lands |
| 17 | Right foot lands |

**Hitboxes**

None.

**Effects**

| Frame | Effect |
|---|---|
| each footfall | 5 dust puffs and 2 stones thrown back |

**Sound**

| Frame | Sound |
|---|---|
| 0 and 17 | Fast heavy footstep, short snarl every second step |

## Flinch

A hit snaps the skull aside.

| Phase | Kind | Frames | Length |
|---|---|---|---|
| Knocked back | startup | 0 to 7 | 7 |
| Recover | recovery | 7 to 34 | 27 |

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

Thrown back two steps, drops on one knee. Players get a 70 frame window.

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
| 26 | Knee hits sand |

**Camera:** Freeze 5 frames at frame 0. shake 0.18 studs for 10 frames from frame 0. shake 0.22 studs for 14 frames from frame 26.

## Death

The mask splits, it screams at the sky, falls on its knees and then on its face. Mask first, then body, turn to black ash and pale spirit particles.

| Phase | Kind | Frames | Length |
|---|---|---|---|
| Last blow | startup | 0 to 36 | 36 |
| Falls | active | 36 to 86 | 50 |
| Breaks into spirit dust | recovery | 84 to 176 | 92 |

**Key poses**

| Frame | Pose |
|---|---|
| 6 | Mask is split |
| 20 | Screams at the sky |
| 46 | Falls on its knees |
| 64 | Sways |
| 82 | Falls on its face |
| 95 | Lies still |
| 176 | Gone |

**Hitboxes**

None.

**Effects**

| Frame | Effect |
|---|---|
| 0 | Mask flash and 20 bone chips |
| 82 | Dust wall, cracked ground, ground ring |
| 92 to 132 | Mask dissolves |
| 100 to 172 | Body dissolves, ash and spirit particles rise |

**Sound**

| Frame | Sound |
|---|---|
| 8 | Long hollow scream |
| 46 | Knees hit sand |
| 82 | Body crash |
| 96 | Dry ash wind |

**Camera:** Freeze 7 frames at frame 0. shake 0.2 studs for 12 frames from frame 0. shake 0.24 studs for 14 frames from frame 46. shake 0.34 studs for 20 frames from frame 82.

## Hollow Scream

The enrage. It curls in, throws itself open and screams until space cracks behind it.

| Phase | Kind | Frames | Length |
|---|---|---|---|
| Curls in | startup | 0 to 30 | 30 |
| Scream | active | 30 to 72 | 42 |
| Settles, enraged | recovery | 72 to 108 | 36 |

**Key poses**

| Frame | Pose |
|---|---|
| 20 | Curls in, claws over its chest |
| 35 | Throws itself open and screams |
| 82 | Drops into a killing crouch |
| 108 | Enraged |

**Hitboxes**

None.

**Starting values:** no damage. Pushes players within 14 studs back 4 studs. Use once at 50% health

**Effects**

| Frame | Effect |
|---|---|
| 34 | 5 rings of bent air from the mouth, ground ring, dust wave |
| 36 to 80 | Five small rifts tear open around it |
| 36 | Dark violet pressure starts to pour off the body |
| 82 | Dust and stones under both feet |

**Sound**

| Frame | Sound |
|---|---|
| 34 | Layered hollow roar, 34 frames |
| 36 to 46 | Five glass-like cracks |
| 82 | Double stomp |

**Camera:** shake 0.4 studs for 34 frames from frame 34. shake 0.25 studs for 14 frames from frame 82.

## Rending Claws

Right claw, left claw, then it rears up and tears both claws down.

| Phase | Kind | Frames | Length |
|---|---|---|---|
| Winds up | startup | 0 to 23 | 23 |
| Right claw | active | 23 to 31 | 8 |
| Swap | startup | 31 to 44 | 13 |
| Left claw | active | 44 to 52 | 8 |
| Rears up | startup | 52 to 76 | 24 |
| Both claws | active | 76 to 84 | 8 |
| Recover | recovery | 84 to 132 | 48 |

**Key poses**

| Frame | Pose |
|---|---|
| 17 | Right arm cocks back |
| 28 | Right claw rips across |
| 42 | Left arm cocks back |
| 49 | Left claw rips back |
| 70 | Rears up, both claws high |
| 80 | Both claws tear down |
| 100 | Pulls its claws free |
| 132 | Hunched again |

**Hitboxes**

| Active frames | Shape in studs |
|---|---|
| 25 to 31 | Box: 3.5 to 10.5 ahead, -5 to 5 across, 0 to 7 high |
| 46 to 52 | Box: 7.5 to 14.5 ahead, -5 to 5 across, 0 to 7 high |
| 77 to 84 | Box: 11 to 17.5 ahead, -3.6 to 3.6 across, 0 to 8 high |

**Starting values:** 13, 13, then 28. 4 second cooldown

**Effects**

| Frame | Effect |
|---|---|
| 24 to 32, 45 to 53, 76 to 84 | Three violet scratches behind each claw, pale air behind the arm |
| 28, 49 | Flash, sparks and dust |
| 80 | Cracks 5 studs wide with a violet glow, 22 stones, ground ring |

**Sound**

| Frame | Sound |
|---|---|
| 24, 45, 76 | Air rip |
| 28, 49 | Claw hit |
| 80 | Claws dig into sand |

**Camera:** Freeze 3 frames at frame 28. freeze 3 frames at frame 49. freeze 6 frames at frame 80. shake 0.14 studs for 10 frames from frame 28. shake 0.14 studs for 10 frames from frame 49. shake 0.42 studs for 22 frames from frame 80.

## Rift Cutter

Two rising cuts and one crossed cut. Each leaves a tear in the air that flies on.

| Phase | Kind | Frames | Length |
|---|---|---|---|
| Winds up | startup | 0 to 20 | 20 |
| Rising cut | active | 20 to 28 | 8 |
| Swap | startup | 28 to 42 | 14 |
| Rising cut | active | 42 to 50 | 8 |
| Crosses its arms | startup | 50 to 68 | 18 |
| Cross cut | active | 68 to 76 | 8 |
| Recover | recovery | 76 to 126 | 50 |

**Key poses**

| Frame | Pose |
|---|---|
| 15 | Right claw drops low |
| 25 | Cuts upward |
| 38 | Left claw drops low |
| 47 | Cuts upward |
| 62 | Crosses both arms |
| 73 | Tears them apart |
| 126 | Hunched again |

**Hitboxes**

| Active frames | Shape in studs |
|---|---|
| 24 to 44 | Sphere that follows the projectile |
| 46 to 66 | Sphere that follows the projectile |
| 72 to 92 | Sphere that follows the projectile |

**Starting values:** 12, 12, then 22 for the cross. 7 second cooldown. The crescents travel 1.7 studs per frame for 26 frames

**Effects**

| Frame | Effect |
|---|---|
| 24, 46, 72 | Violet crescent leaves the claws, light on the sand, dust and sparks in its wake |
| 4 to 72 | Red lane before each cut |

**Sound**

| Frame | Sound |
|---|---|
| 24, 46 | Sharp tearing cut |
| 72 | Double tearing cut |
| 31, 53, 79 | Hit |

**Camera:** Freeze 3 frames at frame 72. shake 0.12 studs for 10 frames from frame 24. shake 0.12 studs for 10 frames from frame 46. shake 0.3 studs for 16 frames from frame 72.

## Soul Shriek

Breathes in with open ribs and wings, then shrieks for 41 frames. It gasps for air afterwards.

| Phase | Kind | Frames | Length |
|---|---|---|---|
| Breathes in | startup | 0 to 37 | 37 |
| Shriek | active | 37 to 78 | 41 |
| Out of breath, open to hits | hold | 78 to 102 | 24 |
| Recover | recovery | 102 to 140 | 38 |

**Key poses**

| Frame | Pose |
|---|---|
| 24 | Breathes in, ribs open |
| 40 | Shrieks |
| 86 | Gasps |
| 140 | Hunched again |

**Hitboxes**

| Active frames | Shape in studs |
|---|---|
| 40 to 76 | Sphere that follows the projectile |

**Starting values:** 5 every 8 frames inside the cone, and pushes 6.5 studs. 10 second cooldown. Open to hits from 78 to 102

**Effects**

| Frame | Effect |
|---|---|
| 8 to 40 | Red cone of 24 studs |
| 6 to 34 | Air streaks pulled into the mouth |
| 40 to 80 | Nine rings of bent air, sand and stones blown away |
| 82 | Breath steam |

**Sound**

| Frame | Sound |
|---|---|
| 6 | Long rattling inhale |
| 40 | Piercing shriek with an echo |
| 80 | Gasping |

**Camera:** Freeze 3 frames at frame 40. shake 0.34 studs for 40 frames from frame 40.

## Rift Step

Hooks its claws into the air, tears a rift open, dives in and drops out of a second rift above the target.

| Phase | Kind | Frames | Length |
|---|---|---|---|
| Grips the air | startup | 0 to 28 | 28 |
| Tears it open | startup | 28 to 44 | 16 |
| Gone | active | 44 to 78 | 34 |
| Drops out above | active | 78 to 90 | 12 |
| Claws stuck, open to hits | hold | 90 to 124 | 34 |
| Recover | recovery | 124 to 176 | 52 |

**Key poses**

| Frame | Pose |
|---|---|
| 18 | Hooks its claws into the air |
| 34 | Tears a rift open |
| 50 | Dives in |
| 89 | Lands claws first |
| 106 | Claws stuck in the sand |
| 130 | Pulls free |
| 176 | Hunched again |

**Hitboxes**

| Active frames | Shape in studs |
|---|---|
| 86 to 91 | Cylinder: centre 17 ahead, 0 to its left, radius 6.5, height 7 |

**Starting values:** 36 inside the circle. 12 second cooldown. Open to hits from 90 to 124

**Effects**

| Frame | Effect |
|---|---|
| 28 to 62 | Black rift with a jagged violet-white edge, small lightning around it |
| 45 to 52 | Body breaks into slices. Hide the model from 51 to 78 |
| 64 to 96 | Second rift 17 studs up, lying flat |
| 54 to 89 | Red circle of 6.5 studs |
| 89 | Cracks 8 studs wide with a violet glow, 32 stones, dust wall, ground ring |

**Sound**

| Frame | Sound |
|---|---|
| 16 | Claws scrape on glass |
| 30 | Space tears open |
| 48 | Swallowed, silence until 64 |
| 66 | Second tear |
| 89 | Heavy impact |

**Camera:** Freeze 3 frames at frame 34. freeze 6 frames at frame 89. shake 0.22 studs for 14 frames from frame 33. shake 0.55 studs for 28 frames from frame 89.

## Raking Cero

Closes both claws around its maw, gathers a red Cero and rakes it outward along the ground.

| Phase | Kind | Frames | Length |
|---|---|---|---|
| Charges | startup | 0 to 58 | 58 |
| Blast rakes outward | active | 58 to 104 | 46 |
| Smoking, open to hits | hold | 104 to 128 | 24 |
| Recover | recovery | 128 to 158 | 30 |

**Key poses**

| Frame | Pose |
|---|---|
| 20 | Claws close around its maw |
| 46 | Power gathers between them |
| 60 | Fires |
| 100 | Rakes it outward |
| 108 | Blast cuts out |
| 158 | Hunched again |

**Hitboxes**

| Active frames | Shape in studs |
|---|---|
| 60 to 104 | Sphere that follows the projectile |

**Starting values:** 9 every 6 frames on the beam. 16 second cooldown. Open to hits from 104 to 128

**Effects**

| Frame | Effect |
|---|---|
| 10 to 59 | Dark-edged red orb between the claws pulls in streaks. The scene darkens |
| 10 to 59 | Red lane, 5 studs wide, 6 to 35 studs ahead |
| 59 | One inverted frame, flash, then the beam |
| 60 to 103 | Orb, dust and stones where the beam meets the sand, 9 to 33 studs out, burnt line behind it |
| 105 | Smoke from the mouth |

**Sound**

| Frame | Sound |
|---|---|
| 10 to 56 | Rising hum |
| 59 | Cero blast |
| 60 to 104 | Roaring beam |
| 106 | Power cuts out |

**Camera:** Freeze 4 frames at frame 59. shake 0.4 studs for 48 frames from frame 59.
