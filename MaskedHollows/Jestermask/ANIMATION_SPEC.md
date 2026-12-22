# Jestermask animation and combat moveset

A thin, loose hollow with a grinning mask. It moves like a puppet: joints hang, the head snaps too far to one side, and then it stands dead still. It would rather trick you than hit you.

## How to read the numbers

- 60 frames per second. Seconds = frame ÷ 60.
- Studs are measured from the ground point under the root: ahead, to its left, up. In code, A ahead and U up is `CFrame.new(0, U, -A)`.
- Left and right are the creature’s own.
- Damage and cooldowns are starting values for play testing. Reach and timing were measured on the posed model.
- Travel is on the `Root` bone. Move the character by the same distance when the clip ends, or strip the Root track and move it by script.

## All states

| State | File | Frames | Seconds | Loops | Travel |
|---|---|---|---|---|---|
| Idle | `Jestermask_Idle.fbx` | 240 | 4.00 | yes | none |
| Walk | `Jestermask_Walk.fbx` | 68 | 1.13 | yes | 3.9 studs/s |
| Run | `Jestermask_Run.fbx` | 30 | 0.50 | yes | 22.5 studs/s |
| Flinch | `Jestermask_Flinch.fbx` | 36 | 0.60 | no | none |
| Stagger | `Jestermask_Stagger.fbx` | 140 | 2.33 | no | -3.4 studs |
| Death | `Jestermask_Death.fbx` | 186 | 3.10 | no | none |
| Last Laugh | `Jestermask_LastLaugh.fbx` | 150 | 2.50 | no | none |
| Five of Me | `Jestermask_FiveOfMe.fbx` | 188 | 3.13 | no | none |
| Cartwheel Drop | `Jestermask_CartwheelDrop.fbx` | 158 | 2.63 | no | +18.6 studs |
| Grin Cards | `Jestermask_GrinCards.fbx` | 164 | 2.73 | no | none |
| Puppet Play | `Jestermask_PuppetPlay.fbx` | 184 | 3.07 | no | none |
| Three Little Ceros | `Jestermask_ThreeLittleCeros.fbx` | 176 | 2.93 | no | none |
| Played Dead | `Jestermask_PlayedDead.fbx` | 190 | 3.17 | no | +2.6 studs |
| Enraged Idle | `Jestermask_EnragedIdle.fbx` | 96 | 1.60 | yes | none |

When enraged, play every attack at 1.2× speed.

## Idle

Hangs in its joints. The head snaps over to one side and stays there without a twitch, then it snickers and the head snaps over to the other side.

| Phase | Kind | Frames | Length |
|---|---|---|---|
| Loop | hold | 0 to 240 | 240 |

**Key poses**

| Frame | Pose |
|---|---|
| 0 | Hangs in its joints |
| 44 | Head snaps over |
| 104 | Still |
| 116 | Snickers |
| 150 | Head snaps the other way |
| 206 | Hip drops back |

**Hitboxes**

None.

**Sound**

| Frame | Sound |
|---|---|
| 44 | Neck clicks |
| 116 | Short dry snicker |
| 150 | Neck clicks twice |

## Walk

A tiptoe stroll. The hip swings out, the wrists flop and the head rocks from side to side.

| Phase | Kind | Frames | Length |
|---|---|---|---|
| Loop | hold | 0 to 68 | 68 |

**Key poses**

| Frame | Pose |
|---|---|
| 0 | Left foot, on tiptoe |
| 34 | Right foot, on tiptoe |

**Hitboxes**

None.

**Effects**

| Frame | Effect |
|---|---|
| each footfall | 3 dust puffs at the foot |

**Sound**

| Frame | Sound |
|---|---|
| 0 and 34 | Light clawed step |

## Run

Bent forward with both arms trailing behind like cloth. The head rolls with every step.

| Phase | Kind | Frames | Length |
|---|---|---|---|
| Loop | hold | 0 to 30 | 30 |

**Key poses**

| Frame | Pose |
|---|---|
| 0 | Left foot lands |
| 15 | Right foot lands |

**Hitboxes**

None.

**Effects**

| Frame | Effect |
|---|---|
| each footfall | 5 dust puffs and 2 stones thrown back |

**Sound**

| Frame | Sound |
|---|---|
| 0 and 15 | Fast light step, claws rattle |

## Flinch

A hit spins the head round to the back. It looks at you backwards for a moment, then snaps it into place.

| Phase | Kind | Frames | Length |
|---|---|---|---|
| Head spins round | startup | 0 to 8 | 8 |
| Snaps back | recovery | 8 to 36 | 28 |

**Key poses**

| Frame | Pose |
|---|---|
| 4 | Head spins round |
| 19 | Looks at you backwards |
| 25 | Snaps back |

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
| 25 | Neck snaps back |

**Camera:** Freeze 3 frames at frame 0.

## Stagger

The strings that hold it up become visible and snap one by one, and it drops in a heap. Players can attack freely from 28 to 92. New strings lift it by the wrists and put it back on its feet.

| Phase | Kind | Frames | Length |
|---|---|---|---|
| Strings snap | startup | 0 to 28 | 28 |
| Lies in a heap, open to hits | hold | 28 to 92 | 64 |
| Pulled back up | recovery | 92 to 140 | 48 |

**Key poses**

| Frame | Pose |
|---|---|
| 5 | Mask thrown back |
| 15 | Strings snap one by one |
| 28 | Drops in a heap |
| 95 | One wrist goes up |
| 104 | Then the other |
| 114 | Pulled onto its feet |
| 140 | Loose again |

**Hitboxes**

None.

**Effects**

| Frame | Effect |
|---|---|
| 0 | White flash and bone chips |
| 12, 16, 20 | Violet strings on both wrists and the head snap and whip away |
| 28 | Dust where it drops |
| 86 to 124 | Strings come down from the sky, go tight and lift it. They let go at 124 |

**Sound**

| Frame | Sound |
|---|---|
| 12, 16, 20 | String snaps |
| 28 | Loose bones hit sand |
| 95 and 104 | String pulls tight, wood creaks |

**Camera:** Freeze 5 frames at frame 0. shake 0.18 studs for 10 frames from frame 0. shake 0.2 studs for 14 frames from frame 28.

## Death

The mask splits. It holds its face and laughs about it, opens its arms and takes a deep bow. One cut goes through all of its strings. It folds and falls on its face.

| Phase | Kind | Frames | Length |
|---|---|---|---|
| Last blow | startup | 0 to 44 | 44 |
| Takes a final bow | hold | 44 to 80 | 36 |
| Strings are cut | active | 80 to 104 | 24 |
| Breaks into spirit dust | recovery | 104 to 186 | 82 |

**Key poses**

| Frame | Pose |
|---|---|
| 6 | Mask is split |
| 20 | Holds its face |
| 40 | Laughs about it |
| 52 | Opens its arms |
| 66 | Takes a final bow |
| 88 | Strings are cut |
| 104 | Falls on its face |
| 186 | Gone |

**Hitboxes**

None.

**Effects**

| Frame | Effect |
|---|---|
| 0 | Mask flash and bone chips |
| 48 to 82 | 4 violet strings pull tight: wrists, head and back |
| 81 | One thin white cut across all strings |
| 88 | Dust under the knees |
| 105 | Dust ring, small cracks |
| 100 to 140 | Mask dissolves |
| 110 to 180 | Body dissolves, ash and spirit particles rise |

**Sound**

| Frame | Sound |
|---|---|
| 0 | Mask splits |
| 26 | Cracked laugh |
| 66 | Silence |
| 81 | One clean blade sound, 4 strings snap |
| 104 | Body hits sand |
| 112 | Dry ash wind |

**Camera:** Freeze 7 frames at frame 0. shake 0.2 studs for 12 frames from frame 0. shake 0.16 studs for 10 frames from frame 88. shake 0.3 studs for 16 frames from frame 104.

## Last Laugh

Last Laugh, the enrage. It doubles over laughing, stops in the middle of a laugh and hangs still. Then the strings throw it upright with the head upside down, and it tears loose.

| Phase | Kind | Frames | Length |
|---|---|---|---|
| Holds its belly and laughs | startup | 0 to 60 | 60 |
| Dead still | startup | 60 to 82 | 22 |
| Head turns over | active | 82 to 116 | 34 |
| Loose and enraged | recovery | 116 to 150 | 34 |

**Key poses**

| Frame | Pose |
|---|---|
| 16 | Snickers |
| 36 | Doubles over laughing |
| 62 | Stops |
| 86 | Thrown upright, head upside down |
| 128 | Head snaps round |
| 150 | Enraged |

**Hitboxes**

None.

**Starting values:** no damage. Pushes players within 14 studs back 3 studs. Use once at 50% health

**Effects**

| Frame | Effect |
|---|---|
| 62 to 80 | 3 violet strings come down and go tight, the scene darkens |
| 86 | Violet flash, 4 rings of bent air from the mouth, cracks 6 studs wide |
| 86 to 118 | Thin violet pressure rises around it |
| 84 | Dark violet pressure starts to pour off the body and stays |
| 122, 126, 130 | The strings snap |

**Sound**

| Frame | Sound |
|---|---|
| 12 to 56 | Laugh that keeps getting louder |
| 60 | Cut to silence |
| 86 | Scream that breaks into a laugh, low pressure hum |
| 122, 126, 130 | String snaps |

**Camera:** shake 0.42 studs for 34 frames from frame 86.

## Five of Me

Gemelos Sonido. It bows, vanishes, and five of them stand around the target. Four are afterimages: they jump one after another and pass through. The fifth is real.

| Phase | Kind | Frames | Length |
|---|---|---|---|
| Bows | startup | 0 to 30 | 30 |
| Gone | startup | 30 to 38 | 8 |
| Five of them, one is real | startup | 38 to 86 | 48 |
| Real one strikes | active | 86 to 104 | 18 |
| Slides past, open to hits | hold | 104 to 126 | 22 |
| Gone, laughs at home | recovery | 126 to 188 | 62 |

**Key poses**

| Frame | Pose |
|---|---|
| 14 | Bows politely |
| 29 | One claw to its grin |
| 44 | Five of them, one is real |
| 92 | Coils |
| 98 | Real one strikes |
| 107 | Slides past |
| 120 | Looks back |
| 136 | Back home |
| 150 | Laughs at you |
| 188 | Loose again |

**Hitboxes**

| Active frames | Shape in studs |
|---|---|
| 91 to 98 | Box: 16.5 to 24 ahead, -5.5 to 2.5 across, 1 to 8 high |

**Starting values:** 24 from the real one. The copies do nothing. 14 second cooldown. Open to hits from 104 to 126. How to tell: only the real one has a shadow and glowing eyes

**Effects**

| Frame | Effect |
|---|---|
| 28 to 39 | Body breaks into slices. Hide the model from 32 to 36 |
| 36 to 62 | 4 copies of the model fade in around the target at 58, 116, 174 and 268 degrees from the real one. Play this same clip on them, without shadows |
| 52, 60, 67, 73 | Each copy starts its jump: play the clip from frame 84. Weak red lane under it |
| 62, 70, 77, 83 | Each copy passes through and breaks into violet mist |
| 72 to 97 | Full red lane, 4.4 studs wide, under the real one |
| 88 to 114 | 3 violet claw lines behind the right hand |
| 94 | One inverted frame, violet flash and sparks |
| 124 to 135 | Vanishes and appears back at home. Hide the model from 128 to 132 |

**Sound**

| Frame | Sound |
|---|---|
| 31 | Sonido: a short static buzz |
| 36 to 40 | 5 quick buzzes, one from every side |
| 62, 70, 77, 83 | Air rush and a giggle |
| 94 | Claws hit |
| 128 | Buzz |
| 150 | Laugh |

**Camera:** Freeze 6 frames at frame 94. shake 0.42 studs for 20 frames from frame 94.

## Cartwheel Drop

Skips sideways, cartwheels at the target, turns the landing into a handspring and brings both heels down. Then it holds its arms up and waits for applause.

| Phase | Kind | Frames | Length |
|---|---|---|---|
| Skips sideways | startup | 0 to 22 | 22 |
| Cartwheel | active | 22 to 52 | 30 |
| Handspring | startup | 52 to 72 | 20 |
| Both heels come down | active | 72 to 80 | 8 |
| Holds its pose, open to hits | hold | 80 to 114 | 34 |
| Recover | recovery | 114 to 158 | 44 |

**Key poses**

| Frame | Pose |
|---|---|
| 10 | Hops sideways |
| 20 | Arms up |
| 28 | Cartwheel |
| 50 | Lands |
| 57 | Turns into a handspring |
| 68 | Feet go over |
| 75 | Both heels come down |
| 80 | Lands in the crater |
| 94 | Arms up for applause |
| 158 | Loose again |

**Hitboxes**

| Active frames | Shape in studs |
|---|---|
| 24 to 50 | Box: -0.8 growing to 7.7 to 6 growing to 14.5 ahead, -2.2 to 4.4 across, 0 to 8 high |
| 72 to 80 | Cylinder: centre 21.4 ahead, 0 to its left, radius 6, height 5 |

**Starting values:** 12 from the cartwheel and a push of 7 studs, 26 from the heels. 9 second cooldown. Open to hits from 80 to 114. Root moves 18.6 studs ahead

**Effects**

| Frame | Effect |
|---|---|
| 3 to 46 | Red lane, 6.8 studs wide, 2 to 15 studs ahead |
| 29, 36, 45, 50, 63 | Dust and small stones under each hand and foot |
| 25 to 55 | Thin violet line behind both feet |
| 46 to 78 | Red circle of 6 studs, 21.4 studs ahead |
| 75 | Violet flash, dust ring, 32 stones, cracks 7.4 studs wide |
| 92 to 116 | Short rays around the head while it poses |

**Sound**

| Frame | Sound |
|---|---|
| 4 and 6 | Two light hops |
| 22 to 50 | Joints click in a fast rhythm |
| 75 | Heavy impact |
| 94 | It hums a small fanfare |

**Camera:** Freeze 5 frames at frame 75. shake 0.1 studs for 8 frames from frame 28. shake 0.1 studs for 8 frames from frame 37. shake 0.12 studs for 8 frames from frame 48. shake 0.12 studs for 8 frames from frame 63. shake 0.5 studs for 26 frames from frame 75.

## Grin Cards

Fans five painted mask cards and throws them wide past both sides of the target. It turns away and admires its claws while they turn round and come back through the middle. It catches all five without looking.

| Phase | Kind | Frames | Length |
|---|---|---|---|
| Fans five cards | startup | 0 to 38 | 38 |
| Throws them wide | active | 38 to 48 | 10 |
| Looks the other way | hold | 48 to 92 | 44 |
| They come back | active | 76 to 106 | 30 |
| Shows its hand | recovery | 106 to 164 | 58 |

**Key poses**

| Frame | Pose |
|---|---|
| 14 | Five cards out of nowhere |
| 33 | Winds up across its body |
| 43 | Throws them wide |
| 64 | Looks the other way |
| 88 | Admires its claws |
| 97 | Hand goes up without looking |
| 120 | Shows its hand |
| 164 | Loose again |

**Hitboxes**

| Active frames | Shape in studs |
|---|---|
| 43 to 62 | Sphere that follows the projectile |
| 76 to 98 | Sphere that follows the projectile |
| 43.6 to 62 | Sphere that follows the projectile |
| 78.5 to 99.6 | Sphere that follows the projectile |
| 44.2 to 62 | Sphere that follows the projectile |
| 81 to 101.2 | Sphere that follows the projectile |
| 44.8 to 62 | Sphere that follows the projectile |
| 83.5 to 102.8 | Sphere that follows the projectile |
| 45.4 to 62 | Sphere that follows the projectile |
| 86 to 104.4 | Sphere that follows the projectile |

**Starting values:** 6 for each card on the way out, 8 for each on the way back. 9 second cooldown. Dodge the way back by stepping out of the middle lane

**Effects**

| Frame | Effect |
|---|---|
| 9 to 42 | 5 cards of 1.7 by 2.5 studs open like a fan in the right hand: grinning mask in front, hollow hole on the back |
| 24 to 50 | 4 thin red lanes to both sides. The middle card goes over the head |
| 43 | Violet flash and sparks |
| 42 to 104 | Cards spin on their loops with a violet trail. They hang far out from 68 to 74 |
| 54 to 101 | Red lane, 6.4 studs wide, 4 to 29 studs ahead |
| 92, 94, 96, 98, 100 | Violet flash for each card that hits from behind |
| 138 to 146 | Cards crumble to sparks |

**Sound**

| Frame | Sound |
|---|---|
| 10 | Card riffle |
| 43 | Five sharp whips |
| 50 to 76 | Spinning cards get quieter |
| 76 to 98 | Spinning cards get louder, now from behind |
| 98 to 105 | Five quick catches |

**Camera:** Freeze 4 frames at frame 100. shake 0.13 studs for 8 frames from frame 92.75. shake 0.13 studs for 8 frames from frame 94.5. shake 0.13 studs for 8 frames from frame 96.25. shake 0.13 studs for 8 frames from frame 98.25. shake 0.13 studs for 8 frames from frame 100. shake 0.3 studs for 16 frames from frame 100.

## Puppet Play

Throws threads from all of its claws, ties up the target and lifts it. It makes the target dance, slams it down on one side and then on the other. At the end it cuts the threads and dusts off its hands.

| Phase | Kind | Frames | Length |
|---|---|---|---|
| Raises its claws | startup | 0 to 24 | 24 |
| Throws ten threads | active | 24 to 34 | 10 |
| Lifts the player | startup | 34 to 58 | 24 |
| Makes the player dance | active | 58 to 96 | 38 |
| Slam left, slam right | active | 96 to 132 | 36 |
| Cuts the threads | recovery | 132 to 184 | 52 |

**Key poses**

| Frame | Pose |
|---|---|
| 16 | Raises its claws |
| 28 | Throws ten threads |
| 52 | Lifts the player |
| 92 | Makes the player dance |
| 98 | Pulls high |
| 104 | Slams left |
| 118 | Pulls high again |
| 126 | Slams right |
| 146 | Cuts the threads |
| 154 | Dusts off its hands |
| 184 | Loose again |

**Hitboxes**

| Active frames | Shape in studs |
|---|---|
| 28 to 35 | Box: 6 to 19 ahead, -2.6 to 2.6 across, 0 to 7 high |
| 104 to 108 | Cylinder: centre 14.7 ahead, 6.4 to its left, radius 4, height 5 |
| 126 to 130 | Cylinder: centre 14.7 ahead, -6.6 to its left, radius 4.6, height 5 |

**Starting values:** grab: 6, then 16 and 22 from the slams. 15 second cooldown. If the threads miss they fall on the sand and it is open to hits from 40 to 110

**Effects**

| Frame | Effect |
|---|---|
| 12 to 28 | Loose violet threads hang from the claws |
| 8 to 35 | Red lane, 5.2 studs wide, 6 to 19 studs ahead |
| 28 to 147 | 8 threads from the finger claws to the arms, legs, head and body of the target. Small lights run along them |
| 35 to 98 | Target is lifted 6.4 studs and swings every 16 frames |
| 80 to 107 | Red circle of 4.2 studs on its left |
| 105 to 129 | Red circle of 4.8 studs on its right |
| 104 and 126 | Dust ring, stones and cracks under the target |
| 147 | Threads snap at the claws |

**Sound**

| Frame | Sound |
|---|---|
| 12 | Threads creak |
| 28 | Whip crack |
| 58 to 98 | Music box, one note on every swing |
| 104 and 126 | Heavy slams |
| 147 | Threads snap |

**Camera:** Freeze 4 frames at frame 104. freeze 6 frames at frame 126. shake 0.1 studs for 8 frames from frame 33. shake 0.45 studs for 22 frames from frame 104. shake 0.6 studs for 28 frames from frame 126.

## Three Little Ceros

Juggles three small Ceros. It throws one overarm, sends one up in a high lob and kicks the last one when it falls back down. The lob lands last.

| Phase | Kind | Frames | Length |
|---|---|---|---|
| Juggles | startup | 0 to 70 | 70 |
| Overarm throw | active | 70 to 82 | 12 |
| High lob | active | 88 to 104 | 16 |
| Waits for the last one | startup | 104 to 118 | 14 |
| Kicks it | active | 118 to 128 | 10 |
| Hops on one leg | recovery | 128 to 176 | 48 |

**Key poses**

| Frame | Pose |
|---|---|
| 10 | Juggles three small Ceros |
| 62 | Watches them go round |
| 71 | Winds up |
| 78 | Overarm throw |
| 92 | Swings the left hand low |
| 100 | High lob |
| 114 | Leg back |
| 121 | Kicks it |
| 130 | Hops on one leg |
| 152 | Finds its feet |
| 176 | Loose again |

**Hitboxes**

| Active frames | Shape in studs |
|---|---|
| 85 to 91 | Cylinder: centre 19.8 ahead, 0 to its left, radius 3.4, height 6 |
| 125 to 131 | Cylinder: centre 20.8 ahead, 0 to its left, radius 3.4, height 6 |
| 135 to 143 | Cylinder: centre 21.8 ahead, 0 to its left, radius 5, height 7 |

**Starting values:** 12, 12, then 20 from the lob. 11 second cooldown. Hit it while it juggles, from 12 to 70, and all three go off in its hands: use the stagger

**Effects**

| Frame | Effect |
|---|---|
| 2 to 32 | 3 dark violet orbs grow in its hands |
| 12 to 67 | One orb leaves a hand every 11 frames and flies for 23 |
| 67 to 118 | The third orb is thrown up 17 studs high |
| 58 to 88 | Red circle of 3.4 studs at the target |
| 77 to 85 | First orb flies |
| 98 to 138 | Red circle of 5 studs for the lob |
| 118 to 125 | Kicked orb flies |
| 85, 125, 135 | Each orb bursts: flash, air ring, dust, stones and cracks |

**Sound**

| Frame | Sound |
|---|---|
| 12 to 67 | Soft hum that passes from hand to hand |
| 77 | Throw |
| 100 | Lob, falling whistle |
| 118 | Kick |
| 85, 125, 135 | Cero burst, the last one deeper |

**Camera:** Freeze 2 frames at frame 85. freeze 3 frames at frame 125. freeze 4 frames at frame 135. shake 0.26 studs for 14 frames from frame 85. shake 0.1 studs for 6 frames from frame 118. shake 0.32 studs for 16 frames from frame 125. shake 0.5 studs for 26 frames from frame 135.

## Played Dead

Clutches its chest, puts a hand to its brow, sinks to its knees and falls on its face. It plays dead. When someone comes close, strings yank it up and both claws rip upward. Then it wags a finger.

| Phase | Kind | Frames | Length |
|---|---|---|---|
| Clutches its chest | startup | 0 to 44 | 44 |
| Falls over | startup | 44 to 62 | 18 |
| Plays dead | hold | 62 to 110 | 48 |
| Yanked up, claws first | active | 110 to 124 | 14 |
| Wags a finger | recovery | 124 to 190 | 66 |

**Key poses**

| Frame | Pose |
|---|---|
| 10 | Clutches its chest |
| 28 | Back of the hand to its brow |
| 48 | Knees give way |
| 62 | Falls on its face |
| 72 | Plays dead |
| 113 | Yanked up by the back |
| 118 | Rips upward with both claws |
| 144 | Wags a finger |
| 190 | Loose again |

**Hitboxes**

| Active frames | Shape in studs |
|---|---|
| 112 to 119 | Box: 2 to 10.5 ahead, -4.4 to 4.4 across, 0 to 12.5 high |

**Starting values:** 34 inside the box and throws the target 11 studs up. 16 second cooldown. Takes double damage from 62 to 108. How to tell: the mask does not dissolve, and one claw drums on the sand at 88

**Effects**

| Frame | Effect |
|---|---|
| 9 | A few bone chips, far too few for a real break |
| 61 | Dust where it falls |
| 68 to 104 | A little ash and a few spirit particles rise, copied from the real death |
| 88 to 97 | 3 tiny dust puffs under the left claw |
| 88 to 117 | Red area, 8.8 studs wide, 2 to 10.6 studs ahead |
| 104 to 124 | 3 violet strings come down to its back and wrists |
| 114 | One inverted frame, 3 violet claw waves going up, 3 cracks, 24 stones |

**Sound**

| Frame | Sound |
|---|---|
| 9 | Badly acted groan |
| 61 | Body hits sand |
| 62 to 88 | Silence |
| 88, 91, 94 | Three claw taps |
| 109 | Strings pull tight |
| 114 | Claws tear upward |
| 150 | Laugh |

**Camera:** Freeze 6 frames at frame 114. shake 0.18 studs for 10 frames from frame 60. shake 0.5 studs for 24 frames from frame 114.
