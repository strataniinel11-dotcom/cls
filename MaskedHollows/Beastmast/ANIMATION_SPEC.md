# Beastmast animation and combat moveset

A big four-legged Hollow built like a bear with a boar mask: heavy bone plates, tusks and a hole through its chest. It moves slowly until it does not, and then it does not stop. It uses the desert itself as a weapon and carries its Cero in its chest instead of its mouth. Its spirit energy is cold blue. 60 frames per second, sizes in studs. The box player is about 5.5 studs tall.

## How to read the numbers

- 60 frames per second. Seconds = frame ÷ 60.
- Studs are measured from the ground point under the root: ahead, to its left, up. In code, A ahead and U up is `CFrame.new(0, U, -A)`.
- Left and right are the creature’s own.
- Damage and cooldowns are starting values for play testing. Reach and timing were measured on the posed model.
- Travel is on the `Root` bone. Move the character by the same distance when the clip ends, or strip the Root track and move it by script.

## All states

| State | File | Frames | Seconds | Loops | Travel |
|---|---|---|---|---|---|
| Idle | `Beastmast_Idle.fbx` | 240 | 4.00 | yes | none |
| Heavy Walk | `Beastmast_HeavyWalk.fbx` | 80 | 1.33 | yes | 3.4 studs/s |
| Heavy Gallop | `Beastmast_HeavyGallop.fbx` | 36 | 0.60 | yes | 25.3 studs/s |
| Flinch | `Beastmast_Flinch.fbx` | 42 | 0.70 | no | none |
| Stagger | `Beastmast_Stagger.fbx` | 156 | 2.60 | no | -2.8 studs |
| Death | `Beastmast_Death.fbx` | 206 | 3.43 | no | +3.7 studs |
| Dune Breaker | `Beastmast_DuneBreaker.fbx` | 184 | 3.07 | no | +12.3 studs |
| Eight Scars | `Beastmast_EightScars.fbx` | 154 | 2.57 | no | +2.5 studs |
| Under the Paw | `Beastmast_UnderThePaw.fbx` | 196 | 3.27 | no | +5.6 studs |
| Under the Paw, missed | `Beastmast_UnderThePaw_Miss.fbx` | 158 | 2.63 | no | +5.6 studs |
| Cero Doble | `Beastmast_CeroDoble.fbx` | 204 | 3.40 | no | +0.4 studs |
| Bury the Bones | `Beastmast_BuryTheBones.fbx` | 206 | 3.43 | no | +2.0 studs |
| Raise the Mane | `Beastmast_RaiseTheMane.fbx` | 186 | 3.10 | no | none |
| Enraged Idle | `Beastmast_EnragedIdle.fbx` | 96 | 1.60 | yes | none |

When enraged, play every attack at 1.2× speed.

## Idle

It stands wide and breathes with its whole back. It pulls one paw through the sand and leaves four small claw lines, then it snorts and shakes the mask.

| Phase | Kind | Frames | Length |
|---|---|---|---|
| Loop | hold | 0 to 240 | 240 |

**Key poses**

| Frame | Pose |
|---|---|
| 0 | Breathes, weight on the left paw |
| 48 | Looks to one side |
| 96 | Claws at the sand |
| 150 | Looks to the other side |
| 190 | Snorts, shakes its mask |

**Hitboxes**

None.

**Starting values:** None. Loop.

**Effects**

| Frame | Effect |
|---|---|
| 118 to 150 | sand under the claws, four lines stay for a while |
| 188 | breath from the nose |

**Sound**

| Frame | Sound |
|---|---|
| 96 to 150 | claws in dry sand |
| 188 | snort |

## Heavy Walk

A heavy four-beat walk. The shoulders roll and each front paw lands flat.

| Phase | Kind | Frames | Length |
|---|---|---|---|
| Loop | hold | 0 to 80 | 80 |

**Key poses**

| Frame | Pose |
|---|---|
| 0 | Left hind foot lands |

**Hitboxes**

None.

**Starting values:** None. Loop.

**Effects**

| Frame | Effect |
|---|---|
| 0, 20, 40, 60 | dust at the paw that lands |

**Sound**

| Frame | Sound |
|---|---|
| 0, 20, 40, 60 | heavy soft step, the front paws lower |

**Camera:** shake 0.035 studs for 6 frames from frame 0. shake 0.035 studs for 6 frames from frame 40.

## Heavy Gallop

A gallop: the hind legs push together, the front paws catch the weight one after the other.

| Phase | Kind | Frames | Length |
|---|---|---|---|
| Loop | hold | 0 to 36 | 36 |

**Key poses**

| Frame | Pose |
|---|---|
| 0 | Hind legs strike |
| 18 | Lands on its front paws |

**Hitboxes**

None.

**Starting values:** None. Loop. Add a push of 5 if it runs into somebody.

**Effects**

| Frame | Effect |
|---|---|
| 0 and 5 | sand kicked backwards by the hind paws |
| 16 and 22 | dust and small stones at the front paws |

**Sound**

| Frame | Sound |
|---|---|
| 0 and 18 | double thud |
| 22 | breath pushed out |

**Camera:** shake 0.1 studs for 7 frames from frame 0. shake 0.12 studs for 8 frames from frame 18.

## Flinch

A short jerk of the mask. The body hardly moves, it is too heavy for that.

| Phase | Kind | Frames | Length |
|---|---|---|---|
| Mask knocked aside | startup | 0 to 8 | 8 |
| Growls and settles | recovery | 8 to 42 | 34 |

**Key poses**

| Frame | Pose |
|---|---|
| 4 | Mask knocked aside |
| 10 | One shoulder dips |
| 24 | Growls |

**Hitboxes**

None.

**Starting values:** None.

**Effects**

| Frame | Effect |
|---|---|
| 0 | chips and a crack of light on the mask |

**Sound**

| Frame | Sound |
|---|---|
| 0 | knock on hollow bone |

**Camera:** Freeze 4 frames at frame 0.

## Stagger

The mask is thrown up, both elbows give way and hit the sand. It slips back, shakes its head and pushes itself up.

| Phase | Kind | Frames | Length |
|---|---|---|---|
| Thrown back | startup | 0 to 34 | 34 |
| On its elbows, open to hits | hold | 34 to 106 | 72 |
| Gets up | recovery | 106 to 156 | 50 |

**Key poses**

| Frame | Pose |
|---|---|
| 5 | Mask thrown back |
| 15 | Stumbles back |
| 25 | Right leg gives way |
| 34 | Drops on its elbows |
| 52 | Heaves for breath |
| 78 | Pushes up |
| 86 | Slips back down |
| 128 | Gets up, one leg at a time |

**Hitboxes**

None.

**Starting values:** None. It is open from 34 to 128.

**Effects**

| Frame | Effect |
|---|---|
| 0 | mask chips |
| 34 | sand at both elbows |
| 86 | sand as it slips back |

**Sound**

| Frame | Sound |
|---|---|
| 0 | bone crack |
| 34 | two heavy thuds |
| 100 | angry breath |

**Camera:** Freeze 6 frames at frame 0. shake 0.18 studs for 12 frames from frame 0. shake 0.34 studs for 16 frames from frame 34. shake 0.2 studs for 12 frames from frame 86.

## Death

It reels, takes one more step and one leg gives way. Lying down it still hooks a claw into the sand and pulls itself towards you. The light in its chest goes out, then the head falls.

| Phase | Kind | Frames | Length |
|---|---|---|---|
| Last blow | startup | 0 to 30 | 30 |
| Refuses to fall | startup | 30 to 72 | 42 |
| Falls | active | 72 to 124 | 52 |
| Breaks into spirit dust | recovery | 124 to 206 | 82 |

**Key poses**

| Frame | Pose |
|---|---|
| 5 | Mask is split |
| 16 | Reels |
| 30 | Looks up at its prey |
| 46 | Takes one more step |
| 56 | The leg gives way |
| 64 | Holds itself up |
| 73 | Both front legs fold |
| 84 | Hooks one paw into the sand |
| 106 | Drags itself forward |
| 126 | The head falls |
| 138 | Lies still |

**Hitboxes**

None.

**Starting values:** None.

**Effects**

| Frame | Effect |
|---|---|
| 0 to 126 | the light in the chest hole flickers and dies |
| 86 to 106 | four claw lines as it drags itself |
| 126 | dust under the mask |
| 130 to 168 | the mask breaks first |
| 142 to 202 | the body turns to ash and spirit particles |

**Sound**

| Frame | Sound |
|---|---|
| 0 | crack |
| 73 | the body falls |
| 86 to 106 | dragging and a weak growl |
| 126 | last thud |
| 142 | ash in the wind |

**Camera:** Freeze 7 frames at frame 0. shake 0.2 studs for 14 frames from frame 0. shake 0.16 studs for 10 frames from frame 55. shake 0.36 studs for 18 frames from frame 73. shake 0.24 studs for 14 frames from frame 126.

## Dune Breaker

It sets its tusks into the sand and walks. A dune grows in front of the mask and carries everything with it. Then it throws the whole dune: a wave of sand rolls on for 13 studs. Step aside early, the wave is wider than the dune.

| Phase | Kind | Frames | Length |
|---|---|---|---|
| Sinks its tusks into the sand | startup | 0 to 32 | 32 |
| Ploughs the dune | active | 32 to 90 | 58 |
| Loads up | startup | 90 to 98 | 8 |
| Throws the dune | active | 98 to 128 | 30 |
| Blind with sand, open to hits | hold | 128 to 154 | 26 |
| Recover | recovery | 154 to 184 | 30 |

**Key poses**

| Frame | Pose |
|---|---|
| 14 | Lifts its mask |
| 29 | Tusks into the sand |
| 48 | Pushes, one leg after the other |
| 97 | Loads up |
| 103 | Throws the dune |
| 114 | Paws crash down |
| 150 | Shakes the sand out of its eyes |

**Hitboxes**

| Active frames | Shape in studs |
|---|---|
| 32 to 97 | Box: 3.9 growing to 15.6 to 8.7 growing to 20.4 ahead, -3.1 to 3.1 across, 0 to 0.8 growing to 4.3 high |
| 100 to 130 | Box: 16.7 growing to 29.6 to 20.5 growing to 33.4 ahead, -5 to 5 across, 0 to 3 growing to 1.6 high |

**Starting values:** Pushed by the dune 6 (frames 32 to 97, carried along). Wave 22 and knocked down (frames 100 to 130). It is open from 128 to 154.

**Effects**

| Frame | Effect |
|---|---|
| 29 | tusks go in, stones fly |
| 34 to 97 | the dune grows, a furrow stays behind |
| 100 | the dune is thrown and becomes a wave with a leaning crest |
| 126 | the wave breaks |

**Sound**

| Frame | Sound |
|---|---|
| 29 | tusks into sand |
| 34 to 97 | deep grinding that gets lower as the dune grows |
| 100 | roar and a rush of sand |
| 126 | the wave falls |

**Camera:** Freeze 4 frames at frame 100. shake 0.22 studs for 12 frames from frame 29. shake 0.09 studs for 62 frames from frame 34. shake 0.55 studs for 20 frames from frame 100. shake 0.4 studs for 18 frames from frame 114. shake 0.35 studs for 18 frames from frame 126.

## Eight Scars

It drags its claws through the ground and the lines fill with blue light. Then it rips them out: four blades run along the middle. The other paw sends four more to the sides, and these leave the middle free. So: out first, then back in.

| Phase | Kind | Frames | Length |
|---|---|---|---|
| Digs its right claws in | startup | 0 to 48 | 48 |
| Four blades down the middle | active | 48 to 60 | 12 |
| Digs its left claws in | startup | 60 to 88 | 28 |
| Four blades to the sides | active | 88 to 102 | 14 |
| Leans on its paws, open to hits | hold | 102 to 126 | 24 |
| Recover | recovery | 126 to 154 | 28 |

**Key poses**

| Frame | Pose |
|---|---|
| 12 | Lifts the right paw |
| 19 | Claws into the sand |
| 46 | Drags them back |
| 54 | Rips them out |
| 63 | Paw lands across |
| 71 | Left claws into the sand |
| 87 | Drags them back |
| 95 | Rips them out |
| 103 | Paw lands |
| 118 | Pants |

**Hitboxes**

| Active frames | Shape in studs |
|---|---|
| 52 to 82 | Sphere that follows the projectile |
| 52 to 82 | Sphere that follows the projectile |
| 52 to 82 | Sphere that follows the projectile |
| 52 to 82 | Sphere that follows the projectile |
| 93 to 123 | Sphere that follows the projectile |
| 93 to 123 | Sphere that follows the projectile |
| 93 to 123 | Sphere that follows the projectile |
| 93 to 123 | Sphere that follows the projectile |

**Starting values:** Each blade 14, at most one of each set (first set frames 52 to 82, second set 93 to 123). Open from 102 to 126.

**Effects**

| Frame | Effect |
|---|---|
| 20 to 46 | four glowing lines behind the right claws |
| 52 | four upright blades of light with a dark edge, they cut lines into the sand |
| 72 to 87 | the left claws do the same |
| 93 | four blades to the sides |

**Sound**

| Frame | Sound |
|---|---|
| 20 to 46 | claws on stone, rising hum |
| 52 | tearing sound, four cuts close together |
| 72 to 87 | claws again, shorter |
| 93 | second tear, higher |

**Camera:** Freeze 3 frames at frame 52. freeze 4 frames at frame 66. freeze 3 frames at frame 93. shake 0.14 studs for 9 frames from frame 19. shake 0.4 studs for 18 frames from frame 52. shake 0.14 studs for 9 frames from frame 71. shake 0.45 studs for 20 frames from frame 93. shake 0.2 studs for 12 frames from frame 103.

## Under the Paw

Grab. It jumps and lands with one paw on its prey. It sniffs, leans in twice with all its weight, breathes in a little of the soul and roars straight into the face. On a miss it sniffs its paw, lifts it, looks under it, and looks round for you.

| Phase | Kind | Frames | Length |
|---|---|---|---|
| Goes low | startup | 0 to 31 | 31 |
| Leaps on its prey | active | 31 to 45 | 14 |
| Holds it under one paw | active | 45 to 102 | 57 |
| Roars into its face | active | 102 to 138 | 36 |
| Out of breath, open to hits | hold | 138 to 166 | 28 |
| Recover | recovery | 166 to 196 | 30 |

**Key poses**

| Frame | Pose |
|---|---|
| 18 | Goes low, one paw lifted |
| 32 | Throws its weight forward |
| 43 | One paw on its chest |
| 56 | Lowers its mask |
| 66 | Smells it |
| 72 | Leans on it |
| 86 | Leans on it again |
| 103 | Breathes in |
| 109 | Roars into its face |
| 146 | Out of breath |

**Hitboxes**

| Active frames | Shape in studs |
|---|---|
| 41 to 47 | Cylinder: centre 9.6 ahead, 0 to its left, radius 3.4, height 4 |
| 71 to 75 | Cylinder: centre 9.6 ahead, 0 to its left, radius 2.6, height 3 |
| 85 to 89 | Cylinder: centre 9.6 ahead, 0 to its left, radius 2.6, height 3 |
| 109 to 116 | Box: 8.8 to 19 ahead, -3 to 3 across, 0 to 6 high |

**Starting values:** Landing 10 (frames 41 to 47). If it hits: 6 on frame 72, 6 on frame 86, roar 16 and thrown 14 studs (frame 109). Teammates in front of it are hit by the roar too. Open from 138 to 166, on a miss from 46 to 125.

**Effects**

| Frame | Effect |
|---|---|
| 43 | sand ring and cracks |
| 72 and 86 | the ground gives way under the paw |
| 92 to 109 | thin blue threads go from the prey between its teeth |
| 109 to 134 | torn lines of air and a fan of sand |
| miss, 43 to 60 | only sand under the paw |

**Sound**

| Frame | Sound |
|---|---|
| 31 | push off |
| 43 | heavy landing |
| 58 | two short sniffs |
| 72 and 86 | weight and cracking ground |
| 92 to 109 | long breath in |
| 109 | full roar, everything else goes quiet for a moment |
| miss, 74 to 90 | puzzled grunt |

**Camera:** Freeze 6 frames at frame 43. freeze 3 frames at frame 72. freeze 3 frames at frame 86. freeze 4 frames at frame 109. shake 0.6 studs for 24 frames from frame 43. shake 0.3 studs for 14 frames from frame 72. shake 0.34 studs for 14 frames from frame 86. shake 0.42 studs for 30 frames from frame 109.

## Cero Doble

It gathers a Cero in front of its mouth, bites it and swallows it. You see the light go down its throat into the hole in its chest while the plates on its back catch fire. It digs both paws in and fires twice: a thin beam to make you move, then a thick one with two bands of light around it.

| Phase | Kind | Frames | Length |
|---|---|---|---|
| Gathers a Cero | startup | 0 to 50 | 50 |
| Swallows it | startup | 50 to 100 | 50 |
| Gives it back | active | 100 to 120 | 20 |
| Gives it back twice | active | 120 to 150 | 30 |
| Smoking, open to hits | hold | 150 to 178 | 28 |
| Recover | recovery | 178 to 204 | 26 |

**Key poses**

| Frame | Pose |
|---|---|
| 14 | Opens its jaws |
| 44 | Gathers a Cero |
| 53 | Bites it |
| 62 | Swallows |
| 84 | Left paw digs in |
| 95 | Right paw digs in |
| 101 | Gives it back |
| 122 | And once more |
| 158 | Jaws fall shut |
| 164 | Coughs smoke |

**Hitboxes**

| Active frames | Shape in studs |
|---|---|
| 102 to 120 | Box: 6 to 37 ahead, -1 to 1 across, 0.6 to 3.2 high |
| 120 to 150 | Box: 6 to 37 ahead, -2.6 to 2.6 across, 0 to 5 high |

**Starting values:** First beam 12 (frames 102 to 120, 2 studs wide). Second beam 34 (frames 120 to 150, 5 studs wide). Reach 37. Open from 150 to 178.

**Effects**

| Frame | Effect |
|---|---|
| 14 to 50 | ball of blue light, sparks run to the tusks |
| 53 | it bites the ball, light between the teeth |
| 56 to 76 | the light travels down the throat into the chest hole |
| 64 to 95 | fire climbs along its back, plate by plate |
| 100 | thin beam |
| 120 | thick beam, colours flip for one frame, burnt track in the sand |
| 164 | it coughs out a ring of smoke |

**Sound**

| Frame | Sound |
|---|---|
| 14 to 50 | rising hum |
| 53 | bite, the hum stops |
| 62 and 71 | two gulps |
| 84 and 95 | paws dig in |
| 100 | sharp crack and a thin tone |
| 120 | deep blast |
| 164 | cough |

**Camera:** Freeze 5 frames at frame 53. freeze 4 frames at frame 100. freeze 4 frames at frame 120. shake 0.25 studs for 12 frames from frame 53. shake 0.16 studs for 9 frames from frame 82. shake 0.16 studs for 9 frames from frame 93. shake 0.28 studs for 20 frames from frame 100. shake 0.55 studs for 34 frames from frame 120.

## Bury the Bones

It turns its back on you as if you were not worth it, looks over its shoulder and kicks with both hind legs. Then it buries you like a bone, three scratches of sand, and has a satisfied look at the result.

| Phase | Kind | Frames | Length |
|---|---|---|---|
| Turns its back on its prey | startup | 0 to 58 | 58 |
| Kicks with both hind legs | active | 58 to 76 | 18 |
| Lands | startup | 76 to 84 | 8 |
| Buries it | active | 84 to 130 | 46 |
| Admires its work, open to hits | hold | 130 to 156 | 26 |
| Turns round | recovery | 156 to 206 | 50 |

**Key poses**

| Frame | Pose |
|---|---|
| 10 | Snorts |
| 23 | Turns its back |
| 47 | Looks over its shoulder |
| 57 | Loads its hind legs |
| 65 | Kicks with both hind legs |
| 80 | Lands |
| 88 | Scratches sand over it |
| 140 | Admires its work |
| 170 | Turns round |

**Hitboxes**

| Active frames | Shape in studs |
|---|---|
| 62 to 68 | Box: 6.5 to 11.6 ahead, -2.8 to 2.8 across, 1.2 to 5.4 high |
| 98 to 106 | Cylinder: centre 18.8 ahead, 0 to its left, radius 3.4, height 3 |
| 112 to 120 | Cylinder: centre 18.8 ahead, 0 to its left, radius 3.4, height 3 |
| 126 to 134 | Cylinder: centre 18.8 ahead, 0 to its left, radius 3.4, height 3 |

**Starting values:** Kick 24 and thrown 9 studs (frames 62 to 68). Sand 3 for each scratch (frames 98, 112, 126), whoever lies there is held until frame 150. Open from 140 to 164.

**Effects**

| Frame | Effect |
|---|---|
| 63 | kick, two pushed rings of air |
| 92, 106 and 120 | sheets of sand that fly in an arc and fall on the prey |
| 100 to 200 | a small mound grows, then runs apart |

**Sound**

| Frame | Sound |
|---|---|
| 50 | short snort |
| 63 | double kick |
| 92, 106 and 120 | claws and thrown sand |
| 145 | pleased grunt |

**Camera:** Freeze 7 frames at frame 63. shake 0.5 studs for 20 frames from frame 63. shake 0.24 studs for 14 frames from frame 79. shake 0.1 studs for 8 frames from frame 92. shake 0.1 studs for 8 frames from frame 106. shake 0.1 studs for 8 frames from frame 120.

## Raise the Mane

Enrage. For a moment it stands quite still, eyes dark. Then it shakes itself like a wet dog, from the mask to the tail, and all the old sand and chips of bone fly out. Plate by plate its back catches fire from the hips to the neck, it rears up, stamps and roars.

| Phase | Kind | Frames | Length |
|---|---|---|---|
| Goes still | startup | 0 to 22 | 22 |
| Shakes itself from mask to tail | active | 22 to 88 | 66 |
| Its mane wakes up | active | 88 to 116 | 28 |
| Stamps and roars | active | 116 to 152 | 36 |
| Rises, enraged | recovery | 152 to 186 | 34 |

**Key poses**

| Frame | Pose |
|---|---|
| 16 | Goes still |
| 26 | Shakes itself from mask to tail |
| 86 | Its mane wakes up |
| 109 | Rises |
| 116 | Stamps and roars |
| 186 | Enraged |

**Hitboxes**

| Active frames | Shape in studs |
|---|---|
| 116 to 124 | Cylinder: centre 1.5 ahead, 0 to its left, radius 5 growing to 10.6, height 4 |

**Starting values:** Push of 8 around it, up to 10 studs (frames 116 to 124). It cannot be stopped from 88 on. Afterwards: 25 percent faster, 20 percent more damage.

**Effects**

| Frame | Effect |
|---|---|
| 24 to 86 | sand and bone chips to both sides |
| 85 to 104 | blue fire jumps from plate to plate |
| 116 | glowing cracks, ring of air, the fire shoots up |
| 116 to 186 | the mane stays |

**Sound**

| Frame | Sound |
|---|---|
| 0 to 20 | silence |
| 24 to 86 | rattling plates |
| 85 to 104 | eight small ignitions, rising |
| 116 | stamp and roar |

**Camera:** Freeze 6 frames at frame 116. shake 0.07 studs for 56 frames from frame 24. shake 0.65 studs for 40 frames from frame 116.
