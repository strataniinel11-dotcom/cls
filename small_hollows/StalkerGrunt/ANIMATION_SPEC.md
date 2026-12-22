# StalkerGrunt animation and combat moveset

A small pack hunter, half hyena and half boar. It smells a soul, stays low, bites and shakes, and comes out of sonido at your side. Weak alone, nasty in threes.

## How to read the numbers

- 60 frames per second. Seconds = frame ÷ 60.
- Studs are measured from the ground point under the root: ahead, to its left, up. In code, A ahead and U up is `CFrame.new(0, U, -A)`.
- Left and right are the creature’s own.
- Damage and cooldowns are starting values for play testing. Reach and timing were measured on the posed model.
- Travel is on the `Root` bone. Move the character by the same distance when the clip ends, or strip the Root track and move it by script.

## All states

| State | File | Frames | Seconds | Loops | Travel |
|---|---|---|---|---|---|
| Idle | `StalkerGrunt_Idle.fbx` | 240 | 4.00 | yes | none |
| Prowl | `StalkerGrunt_Prowl.fbx` | 56 | 0.93 | yes | 3.1 studs/s |
| Gallop | `StalkerGrunt_Gallop.fbx` | 26 | 0.43 | yes | 20.6 studs/s |
| Flinch | `StalkerGrunt_Flinch.fbx` | 34 | 0.57 | no | none |
| Stagger | `StalkerGrunt_Stagger.fbx` | 130 | 2.17 | no | -3.4 studs |
| Death | `StalkerGrunt_Death.fbx` | 176 | 2.93 | no | none |
| Triple Snap | `StalkerGrunt_TripleSnap.fbx` | 112 | 1.87 | no | +9.0 studs |
| Rag Doll | `StalkerGrunt_RagDoll.fbx` | 154 | 2.57 | no | +6.4 studs |
| Rag Doll, missed | `StalkerGrunt_RagDoll_Miss.fbx` | 128 | 2.13 | no | +12.0 studs |
| Sonido Flank | `StalkerGrunt_SonidoFlank.fbx` | 144 | 2.40 | no | +7.2 studs |
| Low Road | `StalkerGrunt_LowRoad.fbx` | 146 | 2.43 | no | +10.0 studs |
| Pack Howl | `StalkerGrunt_PackHowl.fbx` | 150 | 2.50 | no | none |
| Enraged Idle | `StalkerGrunt_EnragedIdle.fbx` | 96 | 1.60 | yes | none |

When enraged, play every attack at 1.2× speed.

## Idle

Waits with its head low, sniffs the sand, then smells a soul and snaps its head up.

| Phase | Kind | Frames | Length |
|---|---|---|---|
| Loop | hold | 0 to 240 | 240 |

**Key poses**

| Frame | Pose |
|---|---|
| 0 | Waits, head low |
| 62 | Sniffs the sand |
| 124 | Smells a soul, head snaps up |
| 196 | Licks its teeth |

**Hitboxes**

None.

**Sound**

| Frame | Sound |
|---|---|
| 60 to 104 | Quick sniffing |
| 120 | Short growl |

## Prowl

Prowls low, head swinging, paws set down one after the other.

| Phase | Kind | Frames | Length |
|---|---|---|---|
| Loop | hold | 0 to 56 | 56 |

**Key poses**

| Frame | Pose |
|---|---|
| 0 | Left hind foot lands |

**Hitboxes**

None.

**Effects**

| Frame | Effect |
|---|---|
| 0, 14, 28, 42 | Small dust at each paw |

**Sound**

| Frame | Sound |
|---|---|
| 0, 14, 28, 42 | Soft paw |

## Gallop

Gallops: gathers the hind legs under its body, throws itself forward, lands on the front paws.

| Phase | Kind | Frames | Length |
|---|---|---|---|
| Loop | hold | 0 to 26 | 26 |

**Key poses**

| Frame | Pose |
|---|---|
| 0 | Hind legs strike |
| 13 | Lands on its front paws |

**Hitboxes**

None.

**Effects**

| Frame | Effect |
|---|---|
| 0, 3, 11, 14 | Dust and one stone thrown back at each paw |

**Sound**

| Frame | Sound |
|---|---|
| 0, 3, 11, 14 | Paw beats, two and two |
| 8 | Panting |

## Flinch

The mask snaps aside.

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
| 0 | Bone crack, yelp |

**Camera:** Freeze 3 frames at frame 0.

## Stagger

Thrown up on its hind legs, then the front legs buckle and the chest drops low. The main damage window.

| Phase | Kind | Frames | Length |
|---|---|---|---|
| Thrown back | startup | 0 to 26 | 26 |
| Front legs buckle, open to hits | hold | 26 to 92 | 66 |
| Gets up | recovery | 92 to 130 | 38 |

**Key poses**

| Frame | Pose |
|---|---|
| 5 | Mask thrown back |
| 26 | Front legs buckle |
| 50 | Heaves for breath |
| 70 | Shakes the blood out of its mask |
| 104 | Pushes itself up |

**Hitboxes**

None.

**Effects**

| Frame | Effect |
|---|---|
| 0 | White flash, 14 bone chips |
| 26 | Dust under the chest |

**Sound**

| Frame | Sound |
|---|---|
| 0 | Heavy bone crack |
| 26 | Body drop |
| 32 to 90 | Wheezing |

**Camera:** Freeze 5 frames at frame 0. shake 0.12 studs for 10 frames from frame 0. shake 0.18 studs for 14 frames from frame 26.

## Death

Rears up and screams, sways, falls on its side. Mask first, then body, turn to black ash and pale spirit particles.

| Phase | Kind | Frames | Length |
|---|---|---|---|
| Last blow | startup | 0 to 42 | 42 |
| Falls | active | 42 to 80 | 38 |
| Breaks into spirit dust | recovery | 80 to 176 | 96 |

**Key poses**

| Frame | Pose |
|---|---|
| 6 | Mask is split |
| 20 | Screams at the sky |
| 50 | Front legs hit the sand |
| 62 | Sways |
| 80 | Falls on its side |
| 94 | Lies still |

**Hitboxes**

None.

**Effects**

| Frame | Effect |
|---|---|
| 0 | Mask flash and 20 bone chips |
| 80 | Dust wall, small cracks |
| 84 to 124 | Mask dissolves |
| 92 to 168 | Body dissolves, ash and spirit particles rise |

**Sound**

| Frame | Sound |
|---|---|
| 14 | High hollow scream |
| 80 | Body slam |
| 92 | Dry ash wind |

**Camera:** Freeze 7 frames at frame 0. shake 0.16 studs for 12 frames from frame 0. shake 0.14 studs for 10 frames from frame 50. shake 0.24 studs for 16 frames from frame 80.

## Triple Snap

Bites from the right, bites from the left, then leaps into a third bite.

| Phase | Kind | Frames | Length |
|---|---|---|---|
| Lowers itself | startup | 0 to 16 | 16 |
| Bite | active | 16 to 24 | 8 |
| Bite | active | 30 to 38 | 8 |
| Gathers | startup | 38 to 50 | 12 |
| Leaping bite | active | 50 to 58 | 8 |
| Jaw stuck shut, open to hits | hold | 60 to 80 | 20 |
| Recover | recovery | 80 to 112 | 32 |

**Key poses**

| Frame | Pose |
|---|---|
| 12 | Lowers itself |
| 20 | Bites from the right |
| 33 | Bites from the left |
| 46 | Gathers |
| 55 | Leaps |
| 58 | Jaws slam shut |
| 64 | Lands |
| 72 | Worries its bite |

**Hitboxes**

| Active frames | Shape in studs |
|---|---|
| 18 to 23 | Box: 3.4 to 7.2 ahead, -1.7 to 1.7 across, 0 to 4 high |
| 31 to 36 | Box: 5.6 to 9.4 ahead, -1.7 to 1.7 across, 0 to 4 high |
| 54 to 59 | Box: 7.4 to 12.4 ahead, -1.8 to 1.8 across, 0 to 5.4 high |

**Starting values:** 6, 6, then 14. 3 second cooldown. Open to hits from 64 to 84

**Effects**

| Frame | Effect |
|---|---|
| 4 to 57 | Red lane, 3.4 studs wide, 3 to 12 studs ahead |
| 17 to 23, 30 to 36, 51 to 60 | Four thin fang cuts that close, red claw lines |
| 21, 34 | Small white flash, red sparks |
| 57 | Big flash, ring of bent air |
| 18, 31, 51, 64 | Dust from the paws |

**Sound**

| Frame | Sound |
|---|---|
| 21, 34 | Jaw snap |
| 50 | Growl |
| 57 | Hard jaw snap |
| 64 | Paws land |

**Camera:** Freeze 2 frames at frame 21. freeze 2 frames at frame 34. freeze 5 frames at frame 57. shake 0.1 studs for 8 frames from frame 21. shake 0.1 studs for 8 frames from frame 34. shake 0.26 studs for 16 frames from frame 57.

## Rag Doll

Springs, clamps on an arm, shakes its prey like a rag doll and flings it away. If it misses it lands on its chin and slides.

| Phase | Kind | Frames | Length |
|---|---|---|---|
| Crouches | startup | 0 to 27 | 27 |
| Springs | active | 27 to 39 | 12 |
| Shakes its prey | active | 39 to 93 | 54 |
| Flings it away | active | 93 to 101 | 8 |
| Pants, open to hits | hold | 101 to 125 | 24 |
| Recover | recovery | 125 to 154 | 29 |

**Key poses**

| Frame | Pose |
|---|---|
| 16 | Crouches, tail up |
| 26 | Wiggles its rump |
| 30 | Springs |
| 38 | Jaws close on an arm |
| 45 | Lands with its prey |
| 88 | Shakes it like a rag doll |
| 94 | Winds up |
| 100 | Flings it away |
| 118 | Pants |

**Hitboxes**

| Active frames | Shape in studs |
|---|---|
| 32 to 40 | Box: 6 to 10.6 ahead, -2.1 to 2.1 across, 0 to 5 high |

**Starting values:** 6 when it bites, 3 on each of 6 shakes (49, 56, 63, 70, 77, 84), 10 when thrown. 9 second cooldown. Open to hits from 101 to 125. On a miss, from 46 to 92

**Effects**

| Frame | Effect |
|---|---|
| 6 to 40 | Red lane, 4.2 studs wide, 2 to 11 studs ahead |
| 31 to 39 | Four fang cuts, red claw lines |
| 38 | White flash, red sparks, bone chips |
| 49 to 91 | Bent air behind the head on every shake, red sparks, dust at the front paws |
| 99 | Flash, red claw line, dust |
| miss, 46 to 60 | Dust pushed ahead of the chin |

**Sound**

| Frame | Sound |
|---|---|
| 27 | Bark |
| 38 | Hard bite |
| 49 to 91 | Growl that shakes with the head |
| 99 | Whoosh |
| 122 | Player lands |

**Camera:** Freeze 5 frames at frame 38. freeze 4 frames at frame 99. shake 0.2 studs for 12 frames from frame 38. shake 0.16 studs for 10 frames from frame 45. shake 0.3 studs for 16 frames from frame 99.

## Sonido Flank

Breaks into black lines and is gone. Comes from the left, then from the right, biting in passing, then from above.

| Phase | Kind | Frames | Length |
|---|---|---|---|
| Lowers itself | startup | 0 to 22 | 22 |
| Gone | startup | 22 to 30 | 8 |
| From the left | active | 30 to 42 | 12 |
| From the right | active | 50 to 62 | 12 |
| Gone | startup | 62 to 72 | 10 |
| From above | active | 72 to 86 | 14 |
| Skids, open to hits | hold | 88 to 112 | 24 |
| Recover | recovery | 112 to 144 | 32 |

**Key poses**

| Frame | Pose |
|---|---|
| 14 | Lowers itself |
| 24 | Sonido |
| 30 | Out of nowhere, from the left |
| 34 | Bites in passing |
| 50 | From the right |
| 54 | Bites in passing |
| 73 | Hangs above its prey |
| 82 | Drops on it, jaws first |
| 98 | Skids round, panting |

**Hitboxes**

| Active frames | Shape in studs |
|---|---|
| 30 to 36 | Box: 7 to 11 ahead, -3 to 3.4 across, 0 to 5 high |
| 50 to 56 | Box: 7 to 11 ahead, -3.4 to 3 across, 0 to 5 high |
| 79 to 84 | Cylinder: centre 10 ahead, 0 to its left, radius 3.6, height 5 |

**Starting values:** 8, 8, then 16. 12 second cooldown. Do nothing to it while it is gone (24 to 28, 43 to 48, 63 to 69). Open to hits from 88 to 112

**Effects**

| Frame | Effect |
|---|---|
| 6 to 82 | Red circle, 4 studs, 9 studs ahead |
| 24, 28, 43, 48, 63, 69 | Sonido: flat black lines, ring of bent air, cold sparks |
| 29 to 42, 49 to 62 | Fang cuts cross the target, torn air behind the back |
| 33, 53 | White flash, red sparks |
| 82 | Big flash, cracks 4 studs wide, ground ring, dust |

**Sound**

| Frame | Sound |
|---|---|
| 24, 43, 63 | Sonido: short dull boom |
| 28, 48, 69 | Sonido, higher |
| 33, 53 | Bite |
| 82 | Bite and body impact |

**Camera:** Freeze 3 frames at frame 33. freeze 3 frames at frame 53. freeze 6 frames at frame 82. shake 0.16 studs for 10 frames from frame 33. shake 0.16 studs for 10 frames from frame 53. shake 0.4 studs for 22 frames from frame 82.

## Low Road

Slides under its prey on one shoulder, hooks it into the air, leaps after it, bites it out of the air and spikes it into the sand.

| Phase | Kind | Frames | Length |
|---|---|---|---|
| Lowers one shoulder | startup | 0 to 22 | 22 |
| Slides under | active | 22 to 36 | 14 |
| Hooks upward | active | 36 to 43 | 7 |
| Follows | startup | 43 to 60 | 17 |
| Catches it in the air | active | 60 to 68 | 8 |
| Spikes it down | active | 68 to 76 | 8 |
| Lands, open to hits | hold | 78 to 108 | 30 |
| Recover | recovery | 108 to 146 | 38 |

**Key poses**

| Frame | Pose |
|---|---|
| 16 | Lowers one shoulder |
| 34 | Slides under its prey |
| 40 | Hooks it upward |
| 48 | Watches it fly |
| 58 | Leaps after it |
| 63 | Bites it out of the air |
| 75 | Spikes it into the sand |
| 92 | Catches its breath |

**Hitboxes**

| Active frames | Shape in studs |
|---|---|
| 28 to 40 | Box: 6.2 to 10.6 ahead, -1.9 to 1.9 across, 0 to 6.4 high |
| 74 to 78 | Cylinder: centre 12.2 ahead, 0 to its left, radius 4.2, height 3 |

**Starting values:** 10 on the hook, 6 on the bite, 16 on the spike, 12 to others inside 4.2 studs. 11 second cooldown. Open to hits from 80 to 108

**Effects**

| Frame | Effect |
|---|---|
| 5 to 40 | Red lane, 3.8 studs wide, 2 to 11 studs ahead |
| 23 to 36 | Dust and stones along the slide |
| 34 to 42 | Red claw lines and pale lines go up |
| 38 | Flash, dust goes up, ring of bent air rises |
| 50 to 76 | Red circle, 4.2 studs, 12.2 studs ahead |
| 57 to 64 | Fang cuts in the air |
| 76 | Red flash, 24 stones, cracks 4.8 studs wide, ground ring, dust wall |

**Sound**

| Frame | Sound |
|---|---|
| 22 to 34 | Sand slide |
| 38 | Uppercut hit |
| 55 | Leap |
| 63 | Bite |
| 76 | Body impact |

**Camera:** Freeze 5 frames at frame 38. freeze 3 frames at frame 63. freeze 6 frames at frame 76. shake 0.28 studs for 16 frames from frame 38. shake 0.14 studs for 8 frames from frame 63. shake 0.45 studs for 24 frames from frame 76.

## Pack Howl

The enrage. Sits down and howls. Five small tears open behind it and the eyes of its pack look out.

| Phase | Kind | Frames | Length |
|---|---|---|---|
| Sits down | startup | 0 to 36 | 36 |
| Howls for its pack | active | 36 to 100 | 64 |
| Rises, enraged | recovery | 100 to 150 | 50 |

**Key poses**

| Frame | Pose |
|---|---|
| 22 | Sits down |
| 42 | Howls for its pack |
| 112 | Snaps forward |
| 150 | Enraged |

**Hitboxes**

None.

**Starting values:** no damage. Use once at 50% health. Good moment to spawn two more grunts at the tears, at frame 90

**Effects**

| Frame | Effect |
|---|---|
| 42 to 98 | 7 rings of bent air go up from the mouth |
| 42 | Ring over the ground, dust |
| 50 to 74 | Five tears open one by one, red eyes blink inside |
| 108 to 134 | The tears close |
| 100 | Dark red pressure starts to pour off the body |

**Sound**

| Frame | Sound |
|---|---|
| 42 | Long howl, 50 frames, hollow echo |
| 50, 56, 62, 68, 74 | Short cloth-like tear |
| 108 | Growl |

**Camera:** shake 0.28 studs for 54 frames from frame 42.
