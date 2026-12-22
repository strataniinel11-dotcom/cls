# Rootling animation and combat moveset

A squat, thorny hollow that fights through the ground. It rarely comes to you: roots, thorns and even its cero travel under the sand and come up at your feet. Watch the ground, not its fists.

## How to read the numbers

- 60 frames per second. Seconds = frame ÷ 60.
- Studs are measured from the ground point under the root: ahead, to its left, up. In code, A ahead and U up is `CFrame.new(0, U, -A)`.
- Left and right are the creature’s own.
- Damage and cooldowns are starting values for play testing. Reach and timing were measured on the posed model.
- Travel is on the `Root` bone. Move the character by the same distance when the clip ends, or strip the Root track and move it by script.

## All states

| State | File | Frames | Seconds | Loops | Travel |
|---|---|---|---|---|---|
| Idle | `Rootling_Idle.fbx` | 240 | 4.00 | yes | none |
| Knuckle Walk | `Rootling_KnuckleWalk.fbx` | 46 | 0.77 | yes | 2.1 studs/s |
| Scramble | `Rootling_Scramble.fbx` | 24 | 0.40 | yes | 8.5 studs/s |
| Flinch | `Rootling_Flinch.fbx` | 34 | 0.57 | no | none |
| Stagger | `Rootling_Stagger.fbx` | 132 | 2.20 | no | -3.4 studs |
| Death | `Rootling_Death.fbx` | 174 | 2.90 | no | none |
| Root Snare | `Rootling_RootSnare.fbx` | 152 | 2.53 | no | none |
| Root Snare, missed | `Rootling_RootSnare_Miss.fbx` | 148 | 2.47 | no | -1.5 studs |
| Knuckle Drag | `Rootling_KnuckleDrag.fbx` | 126 | 2.10 | no | +5.0 studs |
| Thorn Burst | `Rootling_ThornBurst.fbx` | 142 | 2.37 | no | none |
| Horn Toss | `Rootling_HornToss.fbx` | 134 | 2.23 | no | +11.0 studs |
| Stump March | `Rootling_StumpMarch.fbx` | 134 | 2.23 | no | +1.4 studs |
| Buried Cero | `Rootling_BuriedCero.fbx` | 158 | 2.63 | no | none |
| Overgrowth | `Rootling_Overgrowth.fbx` | 136 | 2.27 | no | none |
| Enraged Idle | `Rootling_EnragedIdle.fbx` | 96 | 1.60 | yes | none |

When enraged, play every attack at 1.2× speed.

## Idle

Sways like an old tree, scratches the thorns on its back, smells its own claws.

| Phase | Kind | Frames | Length |
|---|---|---|---|
| Loop | hold | 0 to 240 | 240 |

**Key poses**

| Frame | Pose |
|---|---|
| 0 | Sways like an old tree |
| 94 | Scratches the thorns on its back |
| 176 | Smells its own claws |

**Hitboxes**

None.

**Sound**

| Frame | Sound |
|---|---|
| 0, 75, 150 | Slow creak of wood |
| 88 to 128 | Dry scratching |
| 172 to 206 | Sniffing |

## Knuckle Walk

Rolls from side to side with its knuckles near the sand.

| Phase | Kind | Frames | Length |
|---|---|---|---|
| Loop | hold | 0 to 46 | 46 |

**Key poses**

| Frame | Pose |
|---|---|
| 0 | Left foot lands |
| 23 | Right foot lands |

**Hitboxes**

None.

**Effects**

| Frame | Effect |
|---|---|
| 0, 23 | Dust under each foot |

**Sound**

| Frame | Sound |
|---|---|
| 0, 23 | Heavy foot, wood creak |

## Scramble

Scrambles low, arms throwing the body forward.

| Phase | Kind | Frames | Length |
|---|---|---|---|
| Loop | hold | 0 to 24 | 24 |

**Key poses**

| Frame | Pose |
|---|---|
| 0 | Left foot lands |
| 12 | Right foot lands |

**Hitboxes**

None.

**Effects**

| Frame | Effect |
|---|---|
| 0, 12 | Dust and two stones thrown back at each foot |

**Sound**

| Frame | Sound |
|---|---|
| 0, 12 | Quick heavy foot |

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
| 0 | Bone crack, grunt |

**Camera:** Freeze 3 frames at frame 0.

## Stagger

Thrown back, drops on one knee, heaves for breath. The main damage window.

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
| 26 | Body drop |
| 40 to 90 | Hoarse breathing |

**Camera:** Freeze 5 frames at frame 0. shake 0.12 studs for 10 frames from frame 0. shake 0.14 studs for 12 frames from frame 26.

## Death

Screams at the sky, falls on its knees, sways, falls on its face. Mask first, then body, turn to black ash and pale spirit particles.

| Phase | Kind | Frames | Length |
|---|---|---|---|
| Last blow | startup | 0 to 36 | 36 |
| Falls | active | 36 to 86 | 50 |
| Breaks into spirit dust | recovery | 84 to 174 | 90 |

**Key poses**

| Frame | Pose |
|---|---|
| 6 | Mask is split |
| 20 | Screams at the sky |
| 46 | Falls on its knees |
| 64 | Sways |
| 82 | Falls on its face |
| 95 | Lies still |
| 174 | Gone |

**Hitboxes**

None.

**Effects**

| Frame | Effect |
|---|---|
| 0 | Mask flash and 20 bone chips |
| 82 | Dust wall, small cracks |
| 84 to 122 | Mask dissolves |
| 92 to 164 | Body dissolves, ash and spirit particles rise |

**Sound**

| Frame | Sound |
|---|---|
| 14 | Long scream |
| 46 | Knees hit |
| 82 | Falls flat, wood splits |
| 92 | Dry ash wind |

**Camera:** Freeze 7 frames at frame 0. shake 0.16 studs for 12 frames from frame 0. shake 0.12 studs for 10 frames from frame 46. shake 0.22 studs for 14 frames from frame 82.

## Root Snare

Digs both hands in. Roots crawl under the sand to its prey, wrap it, squeeze three times, then slam it into the ground. If it misses, its hands are stuck and it falls on its rump.

| Phase | Kind | Frames | Length |
|---|---|---|---|
| Rears up | startup | 0 to 20 | 20 |
| Hands in the sand | startup | 20 to 46 | 26 |
| Roots catch and squeeze | active | 46 to 96 | 50 |
| Tears them down | active | 96 to 106 | 10 |
| Pants, open to hits | hold | 106 to 130 | 24 |
| Recover | recovery | 130 to 152 | 22 |

**Key poses**

| Frame | Pose |
|---|---|
| 14 | Rears up |
| 24 | Hands into the sand |
| 43 | Feels for its prey |
| 48 | Roots burst out |
| 92 | Gathers its strength |
| 99 | Tears the roots down |
| 118 | Catches its breath |

**Hitboxes**

| Active frames | Shape in studs |
|---|---|
| 46 to 52 | Cylinder: centre 10.2 ahead, 0 to its left, radius 2.5, height 5 |
| 102 to 106 | Cylinder: centre 10.2 ahead, 0 to its left, radius 3, height 4 |

**Starting values:** 4 when caught, 5 on each squeeze (58, 70, 82), 14 for the slam. 11 second cooldown. Holds the player from 47 to 104. Open to hits from 106 to 130. On a miss, from 60 to 124

**Effects**

| Frame | Effect |
|---|---|
| 12 to 51 | Red circle, 2.5 studs, 10.2 studs ahead |
| 24 | Cracks at the hands, dust |
| 26 to 58 | 9 root humps rise and sink one after the other toward the player |
| 47 | 8 thorny roots spiral up around the player, cracks, ground ring, stones |
| 58, 70, 82 | Roots tighten, green sparks, splinters |
| 94 to 101 | Green lines from both hands |
| 104 | Roots pull down, white flash, ground ring, dust |

**Sound**

| Frame | Sound |
|---|---|
| 24 | Hands dig in |
| 26 to 46 | Rumble that moves toward the player |
| 47 | Wood bursts out |
| 58, 70, 82 | Wood creaks tight |
| 104 | Heavy slam |
| miss, 92 | Two hands pop out |
| miss, 101 | Sits down hard |

**Camera:** Freeze 4 frames at frame 104. shake 0.18 studs for 10 frames from frame 24. shake 0.05 studs for 16 frames from frame 30. shake 0.3 studs for 14 frames from frame 47. shake 0.14 studs for 8 frames from frame 58. shake 0.14 studs for 8 frames from frame 70. shake 0.14 studs for 8 frames from frame 82. shake 0.34 studs for 18 frames from frame 104.

## Knuckle Drag

Drags one claw through the sand and rakes up, does the same with the other, then brings both fists down.

| Phase | Kind | Frames | Length |
|---|---|---|---|
| Drags a claw | startup | 0 to 20 | 20 |
| Rakes up | active | 20 to 30 | 10 |
| Rakes with the other | active | 32 to 44 | 12 |
| Lifts both fists | startup | 46 to 62 | 16 |
| Slams | active | 62 to 70 | 8 |
| Leans on its fists, open to hits | hold | 70 to 96 | 26 |
| Recover | recovery | 96 to 126 | 30 |

**Key poses**

| Frame | Pose |
|---|---|
| 15 | Drags a claw through the sand |
| 25 | Rakes up |
| 35 | The other claw |
| 41 | Rakes with the other |
| 58 | Lifts both fists |
| 65 | Slams |
| 92 | Leans on its fists |

**Hitboxes**

| Active frames | Shape in studs |
|---|---|
| 22 to 28 | Box: 3.2 to 7.2 ahead, -2.2 to 2.2 across, 0 to 5.6 high |
| 38 to 44 | Box: 5.4 to 9.4 ahead, -2.2 to 2.2 across, 0 to 5.6 high |
| 63 to 67 | Cylinder: centre 7.9 ahead, 0 to its left, radius 2.6, height 4 |

**Starting values:** 7, 7, then 15. 4 second cooldown. Open to hits from 70 to 96

**Effects**

| Frame | Effect |
|---|---|
| 3 to 46 | Red lane, 4.2 studs wide, 3 to 9.5 studs ahead |
| 7 to 23 | Dust and stones along the dragged claw |
| 20 to 28, 36 to 44 | Three green claw lines from the real fingertips, sand thrown at the player |
| 44 to 69 | Red circle, 2.6 studs, 7.9 studs ahead |
| 65 | Flash, cracks, ground ring, 7 short roots around the fists |

**Sound**

| Frame | Sound |
|---|---|
| 7 to 23 | Claw scraping sand |
| 25, 41 | Rake |
| 65 | Double fist slam, wood |

**Camera:** Freeze 3 frames at frame 25. freeze 3 frames at frame 41. freeze 5 frames at frame 65. shake 0.14 studs for 8 frames from frame 24. shake 0.16 studs for 8 frames from frame 40. shake 0.36 studs for 18 frames from frame 65.

## Thorn Burst

Curls up like a bud, its thorns quiver and fly out in every direction. It closes its fists, and every thorn that landed sprouts into a root.

| Phase | Kind | Frames | Length |
|---|---|---|---|
| Curls up | startup | 0 to 18 | 18 |
| Thorns quiver | startup | 18 to 46 | 28 |
| Thorns fly | active | 46 to 58 | 12 |
| Clenches its fists | startup | 58 to 84 | 26 |
| Thorns sprout | active | 84 to 96 | 12 |
| Drained, open to hits | hold | 96 to 120 | 24 |
| Recover | recovery | 120 to 142 | 22 |

**Key poses**

| Frame | Pose |
|---|---|
| 17 | Curls up like a bud |
| 44 | Thorns quiver |
| 49 | Thorns fly |
| 80 | Closes its fists slowly |
| 86 | Tears them up |
| 108 | Drained |

**Hitboxes**

| Active frames | Shape in studs |
|---|---|
| 50 to 60 | Cylinder: centre 0 ahead, 0 to its left, radius 9, height 3.4 |
| 86 to 92 | Cylinder: centre 0 ahead, 0 to its left, radius 9.4, height 3 |

**Starting values:** 8 for a thorn, 14 for a root. 12 second cooldown. Safe outside 9.4 studs. Open to hits from 96 to 120

**Effects**

| Frame | Effect |
|---|---|
| 12 to 53 | Red circle, 9 studs |
| 18 to 48 | Thorns grow and tremble, green sparks |
| 49 | 30 bone thorns fly out, land 3.6 to 8.8 studs away and stay stuck |
| 62 to 90 | Red circle, 9.4 studs, the stuck thorns begin to glow green |
| 86 | Every thorn becomes a root 1.7 to 2.8 studs tall |
| 104 to 118 | Roots sink back |

**Sound**

| Frame | Sound |
|---|---|
| 18 to 46 | Creaking, faster and faster |
| 49 | Burst, then many small hits in sand up to 62 |
| 86 | 30 roots burst out together |

**Camera:** Freeze 3 frames at frame 49. shake 0.26 studs for 14 frames from frame 49. shake 0.3 studs for 16 frames from frame 86.

## Horn Toss

Scrapes the sand twice, runs head down and throws its prey high with its horns. Skids to a stop and sees double.

| Phase | Kind | Frames | Length |
|---|---|---|---|
| Scrapes the sand | startup | 0 to 32 | 32 |
| Charges, horns down | active | 32 to 52 | 20 |
| Throws its prey up | active | 52 to 62 | 10 |
| Skids, sees double, open to hits | hold | 62 to 100 | 38 |
| Recover | recovery | 100 to 134 | 34 |

**Key poses**

| Frame | Pose |
|---|---|
| 10 | Lowers its horns |
| 16 | Scrapes the sand |
| 27 | Scrapes again |
| 38 | Charges |
| 56 | Throws its prey up |
| 68 | Skids |
| 84 | Sees double |

**Hitboxes**

| Active frames | Shape in studs |
|---|---|
| 50 to 58 | Box: 9.4 to 13 ahead, -1.6 to 1.6 across, 0 to 6 high |

**Starting values:** 20 and throws the player 7 studs up. 8 second cooldown. Open to hits from 68 to 100

**Effects**

| Frame | Effect |
|---|---|
| 6 to 56 | Red lane, 3.4 studs wide, 1 to 13 studs ahead |
| 16, 27 | Sand thrown back by the foot |
| 33 to 56 | Dust and stones behind the run |
| 50 to 60 | Green lines and bent air between the horns |
| 55 | White flash, ring of bent air, sparks |
| 68 to 104 | Four pale sparks circle over its head |

**Sound**

| Frame | Sound |
|---|---|
| 16, 27 | Scrape, snort |
| 33 to 52 | Fast heavy steps |
| 55 | Bone on armor |
| 61 | Long skid |

**Camera:** Freeze 6 frames at frame 55. shake 0.38 studs for 18 frames from frame 55.

## Stump March

One stomp sends a row of roots forward. Then it jumps and lands with both feet: three rows.

| Phase | Kind | Frames | Length |
|---|---|---|---|
| Lifts a foot | startup | 0 to 18 | 18 |
| Stomp, one row | active | 18 to 28 | 10 |
| Crouches | startup | 30 to 44 | 14 |
| Jumps | startup | 44 to 54 | 10 |
| Lands, three rows | active | 54 to 66 | 12 |
| Legs numb, open to hits | hold | 66 to 100 | 34 |
| Recover | recovery | 100 to 134 | 34 |

**Key poses**

| Frame | Pose |
|---|---|
| 14 | Lifts a foot |
| 22 | Stomp |
| 42 | Crouches |
| 48 | Jumps |
| 56 | Lands with everything |
| 78 | Legs numb |

**Hitboxes**

| Active frames | Shape in studs |
|---|---|
| 24 to 44 | Sphere that follows the projectile |
| 58 to 78 | Sphere that follows the projectile |
| 58 to 78 | Sphere that follows the projectile |
| 58 to 78 | Sphere that follows the projectile |

**Starting values:** 10 for the first row, 14 for the second. 7 second cooldown. Between the rows is safe. Open to hits from 66 to 100

**Effects**

| Frame | Effect |
|---|---|
| 4 to 40 | Red lane, 2.8 studs wide, 2 to 15.6 studs ahead |
| 24 to 42 | 9 roots, one every 2.2 frames, each a little taller |
| 36 to 72 | Red cone, 15.6 studs long, 60 degrees wide |
| 56 | Cracks, ground ring, dust |
| 58 to 76 | Three rows of 9 roots at -24, 0 and 24 degrees |
| 80 to 110 | Roots sink back |

**Sound**

| Frame | Sound |
|---|---|
| 22 | Stomp |
| 24 to 42 | Wood bursts, moving away |
| 56 | Double stomp |
| 58 to 76 | Three times as many wood bursts |

**Camera:** Freeze 2 frames at frame 22. freeze 4 frames at frame 56. shake 0.24 studs for 14 frames from frame 22. shake 0.4 studs for 22 frames from frame 56.

## Buried Cero

Gathers a cero in its mouth, buries its face and fires it into the sand. The light runs under the ground and comes up as a pillar under its prey. Its head stays stuck.

| Phase | Kind | Frames | Length |
|---|---|---|---|
| Gathers a cero | startup | 0 to 32 | 32 |
| Buries its face | startup | 32 to 40 | 8 |
| The light runs under the sand | startup | 40 to 70 | 30 |
| Comes up under its prey | active | 70 to 96 | 26 |
| Head stuck, then coughs sand, open to hits | hold | 96 to 134 | 38 |
| Recover | recovery | 134 to 158 | 24 |

**Key poses**

| Frame | Pose |
|---|---|
| 16 | Gathers a cero |
| 37 | Buries its face |
| 68 | Pushes the light through the sand |
| 72 | It comes up |
| 100 | Pulls |
| 108 | Head pops out |
| 116 | Coughs sand |

**Hitboxes**

| Active frames | Shape in studs |
|---|---|
| 70 to 94 | Cylinder: centre 10 ahead, 0 to its left, radius 2.2, height 14 |

**Starting values:** 6 every 6 frames from 70 to 94. 14 second cooldown. Lock the target place at frame 40. Open to hits from 96 to 134

**Effects**

| Frame | Effect |
|---|---|
| 8 to 37 | Green spirit light drawn into the mouth, cero ball grows |
| 37 | Face hits the sand, cracks, dust |
| 41 to 70 | Green light and glowing cracks run 2.6 to 10 studs ahead, sand jumps |
| 38 to 73 | Red circle, 2.4 studs, 10 studs ahead |
| 70 to 100 | Green cero pillar, 1.6 studs wide, 34 studs tall, stones thrown up, 8 charred roots around it |
| 108 | Head pops out with sand |
| 114, 125 | Coughs sand |

**Sound**

| Frame | Sound |
|---|---|
| 8 to 34 | Cero charge, rising |
| 37 | Muffled hit |
| 40 to 70 | Low hum that moves toward the player |
| 70 | Cero blast from below, 26 frames |
| 108 | Pop |
| 114, 125 | Cough |

**Camera:** Freeze 3 frames at frame 70. shake 0.18 studs for 10 frames from frame 37. shake 0.06 studs for 28 frames from frame 42. shake 0.36 studs for 34 frames from frame 70.

## Overgrowth

The enrage. Fists into the sand, roots grow up around it, then it rears up and roars while three rings of roots break out. The thorns on its back and shoulders stay long for the rest of the fight.

| Phase | Kind | Frames | Length |
|---|---|---|---|
| Fists up | startup | 0 to 20 | 20 |
| Into the sand | startup | 20 to 48 | 28 |
| Roots break out | active | 48 to 94 | 46 |
| Enraged | recovery | 94 to 136 | 42 |

**Key poses**

| Frame | Pose |
|---|---|
| 16 | Fists up |
| 25 | Into the sand |
| 46 | Roots grow up its arms |
| 53 | Roars, thorns grow |

**Hitboxes**

None.

**Starting values:** no damage. Use once at 50% health. Push players out of 9 studs at frame 53

**Effects**

| Frame | Effect |
|---|---|
| 25 | Cracks with green light, dust |
| 28 to 50 | 9 roots grow up around the body, green light underneath |
| 53 | Green flash, ground ring, roots bend outward |
| 53, 57, 61 | Rings of 10, 14 and 18 roots at 3.6, 5.7 and 7.8 studs |
| 55 to 91 | 6 rings of bent air from the mouth |
| 50 to 60 | 18 long thorns grow on back, shoulders and elbows and stay |
| 88 to 112 | Roots sink back |
| 96 | Dark green pressure starts to pour off the body |

**Sound**

| Frame | Sound |
|---|---|
| 25 | Two fists in sand |
| 28 to 50 | Wood stretching, rising |
| 53 | Roar, 40 frames |
| 53, 57, 61 | Wood bursts out, three times, wider each time |

**Camera:** shake 0.24 studs for 12 frames from frame 25. shake 0.08 studs for 20 frames from frame 30. shake 0.34 studs for 46 frames from frame 53.

## Root meshes

`Rootling_roots.fbx` holds four effect shapes in studs (seven meshes, because the thorns are separate). Import it once and clone the parts from a script.

| Mesh | Size | Use |
|---|---|---|
| `RootLance` | 2.4 studs tall, starts 0.3 studs under the ground, leans one way | Stump March, Thorn Burst, Knuckle Drag slam, Buried Cero, Overgrowth. Turn it away from the creature. |
| `RootWrap` | 4.7 studs tall spiral around its own middle | Root Snare. Place 8, turned 45 degrees apart, every second one mirrored. |
| `RootArch` | 1.7 studs long hump | The humps that crawl under the sand in Root Snare and Buried Cero. |
| `RootLance_Thorns`, `RootWrap_Thorns`, `RootArch_Thorns` | the bone thorns of each root | Separate meshes, because Roblox takes one material per mesh. Group each with its root in one Model right after importing, then move and scale the Model. |
| `Thorn` | 1 stud long, 0.22 studs thick | Thorn Burst, and the long thorns while enraged. |

To grow a root, start it one full height under the ground and tween it up in 5 frames (Back, Out). To take it away, tween it down in 14 frames (Quad, In).
Colors: bark RGB (95, 87, 69), thorn RGB (195, 185, 160). Material: Wood or SmoothPlastic, no texture needed.
