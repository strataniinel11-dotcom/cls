# Luremaw animation and combat moveset

Six core states and five attacks, timed at 60 frames per second and posed on the finished model. Red volumes in the pictures are the hitboxes at their real size. The grey figure is a 5 stud player.

## How to read the numbers

- Frames count at 60 per second. If your animation editor runs at 30, halve every frame number: all of them are even. Seconds = frame ÷ 60.
- Studs are measured from the ground point under the boss’s HumanoidRootPart: ahead, to its left, up. In code, a place that is A ahead and U up is CFrame.new(0, U, −A) from that point.
- Angles are changes from the rest pose of the supplied model. Left and right are the monster’s own.
- Damage, cooldowns and push distances are starting values for play testing. Reach, heights and contact points were measured on the posed model.

## Rules for every state

- Freeze frames: 3 on a swipe, 4 on the whip catch, 6 on the bite, slam and pounce landing.
- One hit per player per hitbox. Check hits on the server from the event frames.
- Each anticipation pose loads the part that will strike: claw behind the body, fists overhead, lure behind the hump, chest to the floor. The attack reads without any effects.
- Every attack except the roar ends on the first Idle key, so Idle starts with no blend jump. Use an 8 frame crossfade.

## All states

| State | Phases (frames) | Total | Seconds |
|---|---|---|---|
| Idle | blend in 12, loop 180, blend out 12 | 180 | 3.00 |
| Walk / Stalk | blend in 14, loop 56, blend out 16 | 56 | 0.93 |
| Run / Chase | blend in 10, loop 36, blend out 18 | 36 | 0.60 |
| Hit React: Flinch | startup 4, active 8, recovery 12 | 24 | 0.40 |
| Hit React: Stagger | startup 14, active 46, recovery 24 | 84 | 1.40 |
| Death | startup 36, active 114, dissolve 90 | 240 | 4.00 |
| Attack 1: Heavy Claw Swipe | startup 24, active 8, link 14, active 8, recovery 32 | 86 | 1.43 |
| Attack 2: Ground Pound Slam | startup 54, active 30, recovery 48 | 132 | 2.20 |
| Attack 3: Lure Ambush Whip | startup 42, active 8, reel 22, bite 6, recovery 48 | 126 | 2.10 |
| Attack 4: Predator Pounce | startup 44, leap 36, landing 6, pin 30, recovery 42 | 158 | 2.63 |
| Attack 5: Mimic Bait and Decoy Roar | startup 48, bait 84, inhale 22, roar 30, recovery 68 | 252 | 4.20 |

For looping states the total is one loop, without the blends.

# Locomotion and core states

## Idle

A slow, heavy breath. The whole mass rises from the hips, so it reads as alive even at 150 studs.

| Frame 0 | Frame 44 | Frame 90 | Frame 132 |
|---|---|---|---|
| ![Exhale, weight low](spec/poses/idle_000.webp) | ![Breath rising](spec/poses/idle_044.webp) | ![Inhale top, shoulders up](spec/poses/idle_090.webp) | ![Jaw twitch on the way down](spec/poses/idle_132.webp) |
| Exhale, weight low | Breath rising | Inhale top, shoulders up | Jaw twitch on the way down |


| Phase | Frames | Length |
|---|---|---|
| Blend in | crossfade | 12 |
| Loop | 0 to 179 | 180 |
| Blend out | crossfade | 12 |


- **Timing:** 180 frame loop (3.00 s), last frame equals the first. Any attack can interrupt it on any frame.
- **Silhouette:** Low rounded hump, arms hanging clear of the body, lure as a hook above the mask. The shoulder line travels about 1 stud between exhale and inhale.
- **Easing:** Sine in and out on every key. The lure lags the torso by 8 frames.
- **Camera:** No camera effect. Idle has no telegraph, so nothing glows and nothing flashes.
- **Priority:** Idle, looped

**Hitboxes**

None. This state never deals damage.

**Visual effects**

| Frame | Effect |
|---|---|
| 0 | Thin grey breath mist from the mouth, 6 particles, 40 frames, drifting down. |
| 132 | Jaw twitch: two quick opens of 9° and 4°, 6 frames apart. No particles. |


**Sound**

| Frame | Sound |
|---|---|
| 0 | Long, wet exhale, low volume, audible within 40 studs. |
| 90 | Short nasal inhale. |
| 132 | Dry double tooth click. |


**Animation events:** 0 `Exhale`, 90 `Inhale`, 132 `JawTwitch`

**Joint angles**

| Frame | Pose | Root height (studs) | Torso | Mask and jaw | Left arm | Right arm | Legs | Lure 1 to 5 |
|---|---|---|---|---|---|---|---|---|
| 0 | Exhale, weight low | 0 | 7° forward | 4° down | 4° forward, 1° out | 4° forward, 1° out | L: neutral. R: neutral | 4 / 3 / 3 / -8 / -4 |
| 44 | Breath rising | 0 | 3° forward, 2° lean left | 2° down, 2° turn left | 2° forward, 4° out | 2° forward, 4° out | L: neutral. R: neutral | 0 / -2 / -3 / 0 / 2, sway 4° left |
| 90 | Inhale top, shoulders up | 0 | 3° back | 2° up | 2° back, 7° out, claws 6° closed | 2° back, 7° out, claws 6° closed | L: neutral. R: neutral | -4 / -5 / -5 / 8 / 5 |
| 132 | Jaw twitch on the way down | 0 | 3° forward, 2° lean right | 3° down, 3° turn right, 2° tilt left, jaw 9° open | 2° forward, 4° out | 2° forward, 4° out | L: neutral. R: neutral | 2 / 2 / 3 / -4 / -6, sway 5° right |


## Walk / Stalk

A lumbering ape gait. The opposite hand swings low as each foot lands.

| Frame 0 | Frame 14 | Frame 28 | Frame 42 |
|---|---|---|---|
| ![Left foot plants, right hand low](spec/poses/walk_000.webp) | ![Weight passes over left leg](spec/poses/walk_014.webp) | ![Right foot plants, left hand low](spec/poses/walk_028.webp) | ![Weight passes over right leg](spec/poses/walk_042.webp) |
| Left foot plants, right hand low | Weight passes over left leg | Right foot plants, left hand low | Weight passes over right leg |


| Phase | Frames | Length |
|---|---|---|
| Blend in | crossfade | 14 |
| Loop | 0 to 55 | 56 |
| Blend out | crossfade | 16 |


- **Timing:** 56 frame loop (0.93 s), two steps. Moves at 8 studs per second: at any other speed, scale playback by speed ÷ 8 so the feet do not slide.
- **Silhouette:** Torso pitched about 30°, mask leading, claws 0.5 to 2.5 studs off the ground. The hips sway side to side over the planted foot.
- **Easing:** Quad in to each foot plant, sine out. The lure drops 3 frames after each plant and rebounds once.
- **Camera:** Shake 0.08 studs for 6 frames on each foot plant, only for players within 30 studs.
- **Priority:** Movement, looped

**Hitboxes**

None. This state never deals damage.

**Visual effects**

| Frame | Effect |
|---|---|
| 0 | Left foot dust puff, 8 particles, 1.5 studs wide. |
| 28 | Right foot dust puff, same size. |


**Sound**

| Frame | Sound |
|---|---|
| 0 | Heavy padded thud with a claw scrape. |
| 14 | Low chest rumble, every second loop. |
| 28 | Heavy padded thud, slightly lower pitch. |


**Animation events:** 0 `StepL`, 28 `StepR`

**Joint angles**

| Frame | Pose | Root height (studs) | Torso | Mask and jaw | Left arm | Right arm | Legs | Lure 1 to 5 |
|---|---|---|---|---|---|---|---|---|
| 0 | Left foot plants, right hand low | -0.1 | 28° forward, 7° turn right, 3° lean left | 13° up, 5° turn left | 6° forward, 6° out, wrist 8° forward | 46° forward, 6° out, wrist 6° forward | L: 27° forward, 2° out. R: 27° back, 2° out, heel up 8° | 8 / 6 / 5 / -22 / -12 |
| 14 | Weight passes over left leg | 0 | 32° forward, 6° lean left | 15° up, 3° tilt right | 26° forward, 7° out | 26° forward, 10° out | L: 2° out. R: 4° back, 27° out | -6 / -6 / -6 / -4 / -8 |
| 28 | Right foot plants, left hand low | -0.1 | 28° forward, 7° turn left, 3° lean right | 13° up, 5° turn right | 46° forward, 6° out, wrist 6° forward | 6° forward, 6° out, wrist 8° forward | L: 27° back, 2° out, heel up 8°. R: 27° forward, 2° out | 8 / 6 / 5 / -22 / -12 |
| 42 | Weight passes over right leg | 0 | 32° forward, 6° lean right | 15° up, 3° tilt left | 26° forward, 10° out | 26° forward, 7° out | L: 4° back, 27° out. R: 2° out | -6 / -6 / -6 / -4 / -8 |


## Run / Chase

A four-limb bound: knuckles hit, hind legs swing through, both feet drive, the body flies.

| Frame 0 | Frame 10 | Frame 18 | Frame 28 |
|---|---|---|---|
| ![Knuckles hit](spec/poses/run_000.webp) | ![Hind legs swing through](spec/poses/run_010.webp) | ![Hind legs drive](spec/poses/run_018.webp) | ![Flight, claws reaching](spec/poses/run_028.webp) |
| Knuckles hit | Hind legs swing through | Hind legs drive | Flight, claws reaching |


| Phase | Frames | Length |
|---|---|---|
| Blend in | crossfade | 10 |
| Loop | 0 to 35 | 36 |
| Blend out | crossfade | 18 |


- **Timing:** 36 frame loop (0.60 s). Moves at 20 studs per second, 12 studs per bound. Scale playback by speed ÷ 20.
- **Silhouette:** Alternates between a low wedge on its knuckles and a long stretched shape in the air. Teeth stay bared and the lure streams above the back.
- **Easing:** Frames 0 to 10 quad in, 10 to 18 cubic in, 18 to 28 quad out, 28 to 36 quad in.
- **Camera:** Shake 0.15 studs for 8 frames on each knuckle landing within 40 studs. Widen the chased player’s view by 4° while it is within 25 studs, over 20 frames.
- **Priority:** Movement, looped

**Hitboxes**

None. This state never deals damage.

**Visual effects**

| Frame | Effect |
|---|---|
| 0 | Two knuckle dust bursts, 14 particles each, with 4 small dirt chips. |
| 18 | Dirt kicked straight back from both feet, 12 particles. |
| 28 | Two faint speed lines at the shoulders, 8 frames. |


**Sound**

| Frame | Sound |
|---|---|
| 0 | Double knuckle slam, 2 frames apart. |
| 18 | Grunt on the leg drive. |
| 28 | Fur and air whoosh. |


**Animation events:** 0 `KnucklesDown`, 18 `LegDrive`, 28 `Airborne`

**Joint angles**

| Frame | Pose | Root height (studs) | Torso | Mask and jaw | Left arm | Right arm | Legs | Lure 1 to 5 |
|---|---|---|---|---|---|---|---|---|
| 0 | Knuckles hit | +1.2 | 50° forward | 24° up, jaw 10° open | 66° forward, 8° out, wrist 14° back, claws 30° closed | 60° forward, 8° out, wrist 14° back, claws 30° closed | L: 30° back, 4° out, heel up 40°. R: 24° back, 4° out, heel up 40° | -26 / -20 / -16 / -26 / -18 |
| 10 | Hind legs swing through | -0.1 | 38° forward | 18° up, jaw 6° open | 22° forward, 12° out, wrist 10° forward, claws 30° closed | 16° forward, 12° out, wrist 10° forward, claws 30° closed | L: 38° forward, 8° out, toes up 10°. R: 30° forward, 8° out, toes up 10° | -14 / -10 / -8 / -40 / -24 |
| 18 | Hind legs drive | +0.9 | 26° forward | 10° up, jaw 14° open | 40° forward, 10° out | 34° forward, 10° out | L: 34° back, 4° out, heel up 34°. R: 28° back, 4° out, heel up 34° | -30 / -24 / -18 / -36 / -24 |
| 28 | Flight, claws reaching | +2.4 | 34° forward | 14° up, jaw 20° open | 98° forward, 8° out, wrist 10° back | 90° forward, 8° out, wrist 10° back | L: 52° back, 6° out, heel up 60°. R: 46° back, 6° out, heel up 60° | -36 / -28 / -22 / -30 / -20 |


## Hit React: Flinch

A light hit snaps the head round. It never cancels an attack that has already reached its active frames.

| Frame 0 | Frame 6 | Frame 24 |
|---|---|---|
| ![Impact, mask flash](spec/poses/flinch_000.webp) | ![Head reels](spec/poses/flinch_006.webp) | ![Settled](spec/poses/flinch_024.webp) |
| Impact, mask flash | Head reels | Settled |


| Phase | Frames | Length |
|---|---|---|
| Startup | 0 to 3 | 4 |
| Active | 4 to 11 | 8 |
| Recovery | 12 to 23 | 12 |


- **Timing:** 24 frames (0.40 s). Plays when one hit deals 2% or more of its health, at most once every 90 frames.
- **Silhouette:** The head and mask whip off to one side while the feet stay planted. Mirror it when the hit comes from its other side.
- **Easing:** Constant for the first 2 frames, expo out to frame 6, quad in and out to the end.
- **Camera:** No shake. The mask flash is the cue.
- **Priority:** Action2

**Hitboxes**

None. This state never deals damage.

**Visual effects**

| Frame | Effect |
|---|---|
| 0 | Mask flash: white Highlight on the Mask part only, fill transparency 0.15 to 1 over 6 frames. |
| 0 | 5 bone chips from the struck side of the mask. |


**Sound**

| Frame | Sound |
|---|---|
| 0 | Hard ceramic crack. |
| 4 | Short pained huff. |


**Animation events:** 0 `MaskFlash`

**Joint angles**

| Frame | Pose | Root height (studs) | Torso | Mask and jaw | Left arm | Right arm | Legs | Lure 1 to 5 |
|---|---|---|---|---|---|---|---|---|
| 0 | Impact, mask flash | 0 | 10° back, 8° turn left, 4° lean right | 12° up, 14° turn left, 10° tilt right, jaw 12° open | 8° forward, 16° out | 6° back, 20° out | L: 6° forward, 4° out. R: 8° back, 4° out | 18 / 16 / 14 / 20 / 10 |
| 6 | Head reels | +0.5 | 16° back, 14° turn left, 8° lean right | 12° up, 20° turn left, 14° tilt right, jaw 16° open | 24° forward, 22° out | 14° back, 28° out | L: 14° forward, 5° out. R: 16° back, 5° out, heel up 16° | -20 / -22 / -20 / -16 / -10 |
| 24 | Settled | 0 | 5° forward | 3° down | neutral | neutral | L: neutral. R: neutral | 2 / 2 / 2 / -4 / -4 |


## Hit React: Stagger

A heavy hit throws it back, then it folds over and covers the chest hole with its left hand.

| Frame 0 | Frame 14 | Frame 34 | Frame 60 | Frame 84 |
|---|---|---|---|---|
| ![Impact, mask flash](spec/poses/stagger_000.webp) | ![Thrown back](spec/poses/stagger_014.webp) | ![Folds over the chest hole](spec/poses/stagger_034.webp) | ![Holds the hole, sways](spec/poses/stagger_060.webp) | ![Idle](spec/poses/stagger_084.webp) |
| Impact, mask flash | Thrown back | Folds over the chest hole | Holds the hole, sways | Idle |


| Phase | Frames | Length |
|---|---|---|
| Startup | 0 to 13 | 14 |
| Active | 14 to 59 | 46 |
| Recovery | 60 to 83 | 24 |


- **Timing:** 84 frames (1.40 s). Plays when it loses 12% of its health within 6 seconds. It cancels any state except the roar and death. Immune to another stagger for 8 seconds.
- **Silhouette:** Two opposite shapes: arched back with open arms, then folded small around the hole. The open window is frames 14 to 59.
- **Easing:** Hold frames 0 to 3, cubic out to frame 14, quad in and out to frame 34, sine to the end.
- **Camera:** Shake 0.35 studs for 10 frames within 60 studs. No screen flash.
- **Priority:** Action3

**Hitboxes**

None. This state never deals damage.

**Visual effects**

| Frame | Effect |
|---|---|
| 0 | Mask flash as in the flinch, 10 frames, plus a brighter line along the painted cracks. |
| 14 | Both feet slide back 4 studs over 14 frames and leave two dust trails. |
| 34 | Slow dark mist from the chest hole until frame 60. |


**Sound**

| Frame | Sound |
|---|---|
| 0 | Deep bone crack with a low thump. |
| 14 | Choked roar that breaks off. |
| 34 | Three laboured breaths. |


**Animation events:** 0 `MaskFlash`, 14 `OpenWindowOn`, 60 `OpenWindowOff`

**Joint angles**

| Frame | Pose | Root height (studs) | Torso | Mask and jaw | Left arm | Right arm | Legs | Lure 1 to 5 |
|---|---|---|---|---|---|---|---|---|
| 0 | Impact, mask flash | 0 | 12° back | 12° up, 8° tilt left, jaw 20° open | 20° forward, 14° out | 14° forward, 14° out | L: 8° forward, 4° out. R: 8° back, 4° out | 20 / 18 / 16 / 24 / 12 |
| 14 | Thrown back | 0 | 24° back, 4° lean left | 12° up, 8° turn right, 12° tilt left, jaw 26° open | 36° forward, 34° out | 30° forward, 40° out | L: 24° forward, 5° out. R: 14° back, 5° out | -18 / -20 / -18 / -20 / -10 |
| 34 | Folds over the chest hole | 0 | 30° forward, 6° turn right, 4° lean right | 4° down, 6° tilt right, jaw 8° open | 2° forward, 36° out, 116° across, wrist 4° forward, claws 40° closed | 26° forward, 16° out | L: 12° forward, 8° out. R: 14° back, 8° out | 14 / 12 / 10 / -24 / -14 |
| 60 | Holds the hole, sways | 0 | 24° forward, 4° turn left, 4° lean left | 4° down, 6° turn left, 4° tilt left, jaw 4° open | 34° out, 116° across, wrist 4° forward, claws 40° closed | 20° forward, 12° out | L: 10° forward, 6° out. R: 10° back, 6° out | 8 / 6 / 6 / -18 / -10 |
| 84 | Idle | 0 | 7° forward | 4° down | 4° forward, 1° out | 4° forward, 1° out | L: neutral. R: neutral | 4 / 3 / 3 / -8 / -4 |


## Death

One knee, one last reach, then the lure dies before the body does.

| Frame 10 | Frame 36 | Frame 72 | Frame 118 | Frame 150 |
|---|---|---|---|---|
| ![Final hit, rocks back](spec/poses/death_010.webp) | ![Knee hits the floor](spec/poses/death_036.webp) | ![Reaches out with one claw](spec/poses/death_072.webp) | ![Lure goes limp, arm drops](spec/poses/death_118.webp) | ![Falls on its front, mask cracks](spec/poses/death_150.webp) |
| Final hit, rocks back | Knee hits the floor | Reaches out with one claw | Lure goes limp, arm drops | Falls on its front, mask cracks |


| Phase | Frames | Length |
|---|---|---|
| Startup | 0 to 35 | 36 |
| Active | 36 to 149 | 114 |
| Dissolve | 150 to 239 | 90 |


- **Timing:** 240 frames (4.00 s). No recovery: hold the last frame until the body has faded, then remove it. Hitboxes and touch damage switch off on frame 0.
- **Silhouette:** Each beat is lower than the last: standing, kneeling, reaching, hanging, flat. The reach is held for 20 frames so it registers.
- **Easing:** Bounce out on the knee (frame 36), sine to the reach, cubic in to the fall (118 to 150), then hold.
- **Camera:** Shake 0.3 studs for 10 frames on frame 36 and 0.6 studs for 18 frames on frame 150, within 80 studs. Slow the scene to 60% for frames 0 to 10 only if the game is single player.
- **Priority:** Action4, no loop

**Hitboxes**

None. This state never deals damage.

**Visual effects**

| Frame | Effect |
|---|---|
| 0 | Mask flash, 10 frames. |
| 36 | Dust ring under the right knee, 5 studs wide. |
| 118 | The lure tag light fades to nothing over 20 frames and the stalk hangs loose. |
| 150 | Dust ring 14 studs wide. The mask splits along its painted cracks: 24 bone shards. |
| 156 | Mask, Teeth and Eyes fade out over 54 frames while dark mist pours up from them. |
| 210 | Body, limbs and lure fade out over 30 frames in the same mist. |


**Sound**

| Frame | Sound |
|---|---|
| 0 | Roar cut short. |
| 36 | Heavy knee impact. |
| 72 | Long rattling breath. |
| 118 | Cord creak, then silence for 20 frames. |
| 150 | Full body impact with splintering bone. |
| 156 | Soft hiss, fading out by frame 240. |


**Animation events:** 36 `Knee`, 118 `LureOff`, 150 `BodyDown`, 156 `MaskDissolve`, 210 `BodyDissolve`

**Joint angles**

| Frame | Pose | Root height (studs) | Torso | Mask and jaw | Left arm | Right arm | Legs | Lure 1 to 5 |
|---|---|---|---|---|---|---|---|---|
| 10 | Final hit, rocks back | 0 | 20° back, 4° lean left | 12° up, 10° tilt left, jaw 24° open | 24° forward, 34° out | 18° forward, 34° out | L: 16° forward, 5° out. R: 14° back, 5° out | 20 / 18 / 16 / 24 / 10 |
| 36 | Knee hits the floor | -1.5 | 24° forward, 5° lean right | 4° down, 4° tilt right, jaw 10° open | 34° forward, 20° out | 18° forward, 34° out | L: 72° forward, 14° out. R: 94° back, 8° out, heel up 84° | 18 / 16 / 12 / -26 / -10 |
| 72 | Reaches out with one claw | -1.5 | 18° forward, 14° turn left, 6° lean right | 10° up, jaw 16° open | 34° forward, 22° out | 98° forward, 4° out, 6° across, wrist 24° back, claws 14° spread | L: 72° forward, 14° out. R: 94° back, 8° out, heel up 84° | 8 / 6 / 6 / -20 / -8 |
| 118 | Lure goes limp, arm drops | -1.5 | 34° forward, 6° turn left, 6° lean right | 4° down, 6° tilt right, jaw 8° open | 40° forward, 22° out | 46° forward, 24° out | L: 72° forward, 14° out. R: 94° back, 8° out, heel up 84° | 34 / 34 / 26 / -34 / -28 |
| 150 | Falls on its front, mask cracks | -0.6 | 68° forward | 16° up, 4° tilt left, jaw 12° open | 105° forward, 26° out, wrist 10° back | 109° forward, 22° out, wrist 10° back | L: 74° back, 8° out, heel up 76°. R: 78° back, 8° out, heel up 76° | 10 / 20 / 30 / 10 / 0 |


# Attack moveset

## Attack 1: Heavy Claw Swipe

The basic combo: left claw, then right claw, each crossing the full front.

| Frame 0 | Frame 20 | Frame 28 | Frame 42 | Frame 50 | Frame 64 | Frame 86 |
|---|---|---|---|---|---|---|
| ![Reads the target](spec/poses/swipe_000.webp) | ![Left claw wound back](spec/poses/swipe_020.webp) | ![First slash, mid arc](spec/poses/swipe_028.webp) | ![Right claw loaded by the follow-through](spec/poses/swipe_042.webp) | ![Second slash, mid arc](spec/poses/swipe_050.webp) | ![Overswing, open side showing](spec/poses/swipe_064.webp) | ![Idle](spec/poses/swipe_086.webp) |
| Reads the target | Left claw wound back | First slash, mid arc | Right claw loaded by the follow-through | Second slash, mid arc | Overswing, open side showing | Idle |


| Phase | Frames | Length |
|---|---|---|
| Startup | 0 to 23 | 24 |
| Active | 24 to 31 | 8 |
| Link | 32 to 45 | 14 |
| Active | 46 to 53 | 8 |
| Recovery | 54 to 85 | 32 |


- **When:** Target within 12 studs. Cooldown 1.5 s.
- **Timing:** 86 frames (1.43 s): startup 24, slash one 8, link 14, slash two 8, recovery 32. It turns toward the target until frame 18, then again from 34 to 40 by up to 35°.
- **Silhouette:** The wound-back arm sticks out behind the hump on both windups. That raised claw shows which side is coming.
- **Easing:** Quad out into each windup, 2 frame hold, expo in through the slash, quad out on the follow-through.
- **Telegraph:** Frame 20: left claw at full wind-back, a dull red glint runs along the claw tips for 6 frames. Frame 42 repeats it on the right claw.
- **Camera:** Shake 0.2 studs for 6 frames only when a slash lands. Freeze attacker and target for 3 frames on contact.
- **After:** Frame 64 leaves its left side open. Safe punish window: frames 54 to 85.
- **Priority:** Action

**Hitboxes**

| Hitbox | Frames | Shape | Place | Effect |
|---|---|---|---|---|
| Left slash | 24 to 31 | Box, 10 deep × 14 wide × 7 tall | Centre 7 ahead, 3.5 up | 12% damage, pushed 3 studs to its right and back, 12 frame flinch |
| Right slash | 46 to 53 | Box, 10 deep × 14 wide × 7 tall | Centre 7 ahead, 3.5 up | 14% damage, pushed 6 studs to its left and back, 18 frame flinch |


**Visual effects**

| Frame | Effect |
|---|---|
| 24 | Red-brown smear arc from its left side to its right: outer radius 11.5, width 3, 170° sweep, at height 4, gone by frame 36. |
| 46 | Mirrored arc, slightly wider (3.5) and darker red at the edge, gone by frame 58. |
| 28 | On hit: three short parallel claw streaks across the target, 10 frames. |


**Sound**

| Frame | Sound |
|---|---|
| 12 | Rising breath in. |
| 24 | Heavy air rip. |
| 28 | On hit: wet slash with a low thump. |
| 46 | Second air rip, lower pitch. |
| 64 | Claws dragging back. |


**Animation events:** 24 `Slash1_On`, 32 `Slash1_Off`, 46 `Slash2_On`, 54 `Slash2_Off`

**Joint angles**

| Frame | Pose | Root height (studs) | Torso | Mask and jaw | Left arm | Right arm | Legs | Lure 1 to 5 |
|---|---|---|---|---|---|---|---|---|
| 0 | Reads the target | 0 | 12° forward | 4° up | 10° forward, 8° out | 10° forward, 8° out | L: neutral. R: neutral | 0 / 0 / 0 / 0 / 0 |
| 20 | Left claw wound back | 0 | 8° forward, 40° turn left, 6° lean right | 6° up, 20° turn right, jaw 8° open | 20° forward, 82° out, wrist 16° back, claws 14° spread | 26° forward, 4° out | L: 20° back, 5° out. R: 22° forward, 5° out | -10 / -8 / -6 / -10 / -8, sway 14° right |
| 28 | First slash, mid arc | 0 | 40° forward, 10° turn right, 4° lean left | 14° up, 8° turn left, jaw 18° open | 80° forward, 18° out, 10° across, wrist 6° forward, claws 10° spread | 8° back, 20° out | L: 24° forward, 5° out. R: 22° back, 5° out | -6 / -8 / -8 / -14 / -10, sway 16° left |
| 42 | Right claw loaded by the follow-through | 0 | 22° forward, 46° turn right, 4° lean left | 10° up, 24° turn left, jaw 6° open | 40° forward, 42° across | 20° forward, 84° out, wrist 16° back, claws 14° spread | L: 20° forward, 5° out. R: 20° back, 5° out | -8 / -8 / -6 / -10 / -8, sway 16° left |
| 50 | Second slash, mid arc | -0.1 | 40° forward, 10° turn left, 4° lean right | 14° up, 8° turn right, jaw 22° open | 8° back, 20° out | 80° forward, 18° out, 10° across, wrist 6° forward, claws 10° spread | L: 22° back, 5° out. R: 26° forward, 5° out | -6 / -8 / -8 / -14 / -10, sway 16° right |
| 64 | Overswing, open side showing | 0 | 28° forward, 38° turn left, 6° lean right | 10° up, 18° turn right, jaw 4° open | 4° forward, 14° out | 44° forward, 40° across | L: 16° back, 5° out. R: 20° forward, 5° out | 4 / 2 / 2 / -18 / -10, sway 10° right |
| 86 | Idle | 0 | 7° forward | 4° down | 4° forward, 1° out | 4° forward, 1° out | L: neutral. R: neutral | 4 / 3 / 3 / -8 / -4 |


## Attack 2: Ground Pound Slam

The tallest pose it has, followed by the lowest.

| Frame 12 | Frame 30 | Frame 46 | Frame 54 | Frame 70 | Frame 132 |
|---|---|---|---|---|---|
| ![Gathers low](spec/poses/slam_012.webp) | ![Rears up tall](spec/poses/slam_030.webp) | ![Held at the top](spec/poses/slam_046.webp) | ![Fists hit the floor](spec/poses/slam_054.webp) | ![Ring runs out, fists stuck](spec/poses/slam_070.webp) | ![Idle](spec/poses/slam_132.webp) |
| Gathers low | Rears up tall | Held at the top | Fists hit the floor | Ring runs out, fists stuck | Idle |


| Phase | Frames | Length |
|---|---|---|
| Startup | 0 to 53 | 54 |
| Active | 54 to 83 | 30 |
| Recovery | 84 to 131 | 48 |


- **When:** Target within 14 studs, or two or more players close by. Cooldown 7 s.
- **Timing:** 132 frames (2.20 s): startup 54, active 30 (fists 4, ring 26), recovery 48. It turns toward the target until frame 30.
- **Silhouette:** Both claws 16 studs up, body arched back, chest hole fully visible. The top is held for 8 frames so nobody misses it.
- **Easing:** Quad in and out to the gather, cubic out to the top, hold 46 to 48, expo in to the hit on frame 54.
- **Telegraph:** Frame 30: a dark red circle, radius 6, appears on the ground 7.5 studs ahead and fills by frame 54.
- **Camera:** Shake 0.7 studs for 16 frames on frame 54 within 60 studs, falling off with distance.
- **After:** The fists are stuck from frame 58 to 83, then it rises slowly. Safe punish window: frames 84 to 131, or earlier for a player who jumped the ring.
- **Priority:** Action

**Hitboxes**

| Hitbox | Frames | Shape | Place | Effect |
|---|---|---|---|---|
| Fists | 54 to 57 | Cylinder, radius 6, 6 tall | Centre 7.5 ahead, on the ground | 28% damage, knocked down for 40 frames |
| Shockwave ring | 58 to 83 | Moving ring, 3 wide, 2.5 tall. Outer radius = 6 + 0.72 × (frame − 58), ending at 24 | Centre 7.5 ahead, on the ground | 14% damage, thrown 8 studs outward. One hit per player. A normal jump clears it |


**Visual effects**

| Frame | Effect |
|---|---|
| 54 | Impact flash on the ground, 4 frames, then 16 rock chips and a crack decal 9 studs wide that fades after 3 s. |
| 58 | Dust ring with a pale leading edge that follows the hitbox ring exactly. |
| 84 | Fists pull free: two small dirt bursts. |


**Sound**

| Frame | Sound |
|---|---|
| 12 | Low growl building. |
| 46 | Growl stops: 8 frames of silence. |
| 54 | Very deep ground boom. |
| 58 | Rolling rumble that fades by frame 100. |
| 84 | Rubble falling. |


**Animation events:** 30 `GroundMark`, 54 `Fists_On`, 58 `Ring_Start`, 84 `Ring_End`

**Joint angles**

| Frame | Pose | Root height (studs) | Torso | Mask and jaw | Left arm | Right arm | Legs | Lure 1 to 5 |
|---|---|---|---|---|---|---|---|---|
| 12 | Gathers low | -0.1 | 30° forward | 8° up | 20° forward, 12° out | 20° forward, 12° out | L: 20° forward, 16° out. R: 16° back, 16° out | 6 / 6 / 6 / -20 / -10 |
| 30 | Rears up tall | 0 | 20° back | 4° up, jaw 12° open | 168° forward, 12° out, wrist 12° forward, claws 56° closed | 168° forward, 12° out, wrist 12° forward, claws 56° closed | L: 10° forward, 6° out. R: 8° back, 6° out | -10 / -10 / -8 / 10 / 6 |
| 46 | Held at the top | +1.0 | 25° back | 6° up, jaw 24° open | 178° forward, 8° out, wrist 18° forward, claws 60° closed | 178° forward, 8° out, wrist 18° forward, claws 60° closed | L: 12° forward, 6° out, heel up 20°. R: 6° back, 6° out, heel up 20° | -16 / -14 / -12 / 8 / 6 |
| 54 | Fists hit the floor | 0 | 56° forward | 24° up, jaw 6° open | 62° forward, 4° out, 8° across, wrist 6° back, claws 60° closed | 62° forward, 4° out, 8° across, wrist 6° back, claws 60° closed | L: 18° forward, 20° out. R: 14° back, 20° out | 26 / 24 / 18 / -10 / 0 |
| 70 | Ring runs out, fists stuck | 0 | 55° forward | 20° up, jaw 2° open | 60° forward, 4° out, 8° across, wrist 6° back, claws 60° closed | 60° forward, 4° out, 8° across, wrist 6° back, claws 60° closed | L: 18° forward, 20° out. R: 14° back, 20° out | 10 / 8 / 6 / -26 / -12 |
| 132 | Idle | 0 | 7° forward | 4° down | 4° forward, 1° out | 4° forward, 1° out | L: neutral. R: neutral | 4 / 3 / 3 / -8 / -4 |


## Attack 3: Lure Ambush Whip

The stalk is cast like a fishing line. A catch reels the target into the bite.

| Frame 18 | Frame 36 | Frame 46 | Frame 62 | Frame 74 | Frame 96 | Frame 126 |
|---|---|---|---|---|---|---|
| ![Leans away, lure winds back](spec/poses/whip_018.webp) | ![Cocked, jaw clenched](spec/poses/whip_036.webp) | ![Full cast, stalk straight](spec/poses/whip_046.webp) | ![On hit: reels the target in](spec/poses/whip_062.webp) | ![Snap bite](spec/poses/whip_074.webp) | ![Shakes its head, chews](spec/poses/whip_096.webp) | ![Idle](spec/poses/whip_126.webp) |
| Leans away, lure winds back | Cocked, jaw clenched | Full cast, stalk straight | On hit: reels the target in | Snap bite | Shakes its head, chews | Idle |


**On hit**

| Phase | Frames | Length |
|---|---|---|
| Startup | 0 to 41 | 42 |
| Active | 42 to 49 | 8 |
| Reel | 50 to 71 | 22 |
| Bite | 72 to 77 | 6 |
| Recovery | 78 to 125 | 48 |


**On miss**

| Phase | Frames | Length |
|---|---|---|
| Startup | 0 to 41 | 42 |
| Active | 42 to 49 | 8 |
| Recovery | 50 to 97 | 48 |


- **When:** Target 8 to 18 studs away with a clear line. Cooldown 9 s.
- **Timing:** On hit 126 frames (2.10 s): startup 42, whip 8, reel 22, bite 6, recovery 48. On miss 98 frames (1.63 s): startup 42, whip 8, recovery 48. The aim locks on frame 32.
- **Silhouette:** The body leans back while the stalk bends far behind the hump. On the cast the body, stalk and cord make one line toward the target.
- **Easing:** Sine to frame 18, quad out to 36, hold 4 frames, expo in to the full cast on 46. Each lure bone starts 2 frames after the one before it. Reel quad in, bite expo in.
- **Telegraph:** Frame 18: the lure tag lights up. Frame 32: a thin pale line, 4 studs wide and 18 long, shows the locked lane.
- **Camera:** Shake 0.25 studs for 6 frames on the catch and 0.5 for 10 on the bite. For the caught player only, pull the camera 3 studs closer during the reel and release it by frame 90.
- **After:** On a miss, go from frame 50 to frame 98 straight back to Idle while the lure recoils. Safe punish window after a miss: frames 50 to 97.
- **Priority:** Action

**Hitboxes**

| Hitbox | Frames | Shape | Place | Effect |
|---|---|---|---|---|
| Lure whip | 42 to 49 | Box, 12 deep × 4 wide × 8 tall | Centre 12 ahead, 4 up | 8% damage. First player hit is caught: moved to 8.5 studs ahead by frame 72, cannot act |
| Snap bite | 72 to 77, only after a catch | Box, 7 deep × 7 wide × 8 tall | Centre 7.5 ahead, 4 up | 26% damage, thrown 10 studs back, 30 frame knockdown |


**Visual effects**

| Frame | Effect |
|---|---|
| 18 | Pale yellow glow on the lure tag, light range 8. |
| 42 | Thin white crack line along the stalk path, 6 frames. |
| 50 | On catch: the cord stays taut to the target and dust drags behind them. |
| 74 | On bite: white tooth-shaped flash with 10 dark red flecks. No blood pool. |


**Sound**

| Frame | Sound |
|---|---|
| 18 | Cord creaking under tension. |
| 36 | Stops dead. |
| 42 | Whip crack. |
| 50 | On catch: fast ratchet pull. |
| 74 | Heavy jaw snap. |
| 96 | Two slow chews. |


**Animation events:** 32 `AimLock`, 42 `Whip_On`, 50 `Whip_Off`, 72 `Bite_On`, 78 `Bite_Off`

**Joint angles**

| Frame | Pose | Root height (studs) | Torso | Mask and jaw | Left arm | Right arm | Legs | Lure 1 to 5 |
|---|---|---|---|---|---|---|---|---|
| 18 | Leans away, lure winds back | 0 | 14° back | 8° up | 8° back, 16° out | 8° back, 16° out | L: 12° forward, 5° out. R: 10° back, 5° out | -34 / -34 / -30 / -30 / -20 |
| 36 | Cocked, jaw clenched | 0 | 22° back | 10° up | 16° back, 26° out, claws 20° closed | 16° back, 26° out, claws 20° closed | L: 16° forward, 5° out. R: 10° back, 5° out | -46 / -46 / -40 / -34 / -24 |
| 46 | Full cast, stalk straight | +0.6 | 46° forward | 4° down, jaw 6° open | 20° back, 26° out | 20° back, 26° out | L: 28° forward, 5° out. R: 30° back, 5° out, heel up 26° | 33 / -16 / -55 / -60 / 2 |
| 62 | On hit: reels the target in | 0 | 18° forward | 8° up, jaw 34° open | 34° forward, 26° out, claws 14° spread | 34° forward, 26° out, claws 14° spread | L: 20° forward, 8° out. R: 16° back, 8° out | 2 / 4 / 6 / -30 / -10 |
| 74 | Snap bite | +0.8 | 60° forward | 4° down, jaw 2° open | 52° forward, 12° out, 14° across, claws 40° closed | 52° forward, 12° out, 14° across, claws 40° closed | L: 26° forward, 8° out. R: 28° back, 8° out, heel up 26° | -24 / -22 / -18 / -30 / -16 |
| 96 | Shakes its head, chews | 0 | 36° forward, 6° lean left | 4° down, 14° turn left, 8° tilt left, jaw 10° open | 24° forward, 10° out | 24° forward, 10° out | L: 16° forward, 6° out. R: 14° back, 6° out | 0 / 0 / 0 / -24 / -12, sway 12° left |
| 126 | Idle | 0 | 7° forward | 4° down | 4° forward, 1° out | 4° forward, 1° out | L: neutral. R: neutral | 4 / 3 / 3 / -8 / -4 |


## Attack 4: Predator Pounce

The gap closer: a crouch, a red eye glint, then a long leap onto the target.

| Frame 20 | Frame 32 | Frame 52 | Frame 66 | Frame 80 | Frame 100 | Frame 158 |
|---|---|---|---|---|---|---|
| ![Drops to all fours](spec/poses/pounce_020.webp) | ![Eye glint, wound tight](spec/poses/pounce_032.webp) | ![Launch, body stretched](spec/poses/pounce_052.webp) | ![Top of the dive, claws forward](spec/poses/pounce_066.webp) | ![Lands, both claws crush](spec/poses/pounce_080.webp) | ![On hit: pins and leans in](spec/poses/pounce_100.webp) | ![Idle](spec/poses/pounce_158.webp) |
| Drops to all fours | Eye glint, wound tight | Launch, body stretched | Top of the dive, claws forward | Lands, both claws crush | On hit: pins and leans in | Idle |


**On hit**

| Phase | Frames | Length |
|---|---|---|
| Startup | 0 to 43 | 44 |
| Leap | 44 to 79 | 36 |
| Landing | 80 to 85 | 6 |
| Pin | 86 to 115 | 30 |
| Recovery | 116 to 157 | 42 |


**On miss**

| Phase | Frames | Length |
|---|---|---|
| Startup | 0 to 43 | 44 |
| Leap | 44 to 79 | 36 |
| Landing | 80 to 85 | 6 |
| Recovery | 86 to 133 | 48 |


- **When:** Target 16 to 38 studs away on open ground. Cooldown 10 s.
- **Timing:** On hit 158 frames (2.63 s): startup 44, leap 36, landing 6, pin 30, recovery 42. On miss 134 frames (2.23 s): startup 44, leap 36, landing 6, recovery 48. The aim locks on frame 36.
- **Movement:** The root slides forward (distance to target − 8.5) studs during frames 44 to 79, between 7.5 and 29.5 studs. The height is in the animation: 4.8 studs at the peak on frame 62.
- **Silhouette:** Flat on four limbs with the lure standing straight up, then a stretched dive with both claws ahead of the mask.
- **Easing:** Quad out to the crouch, sine to frame 32, hold until 44, expo out on the launch, sine at the top, cubic in to the landing.
- **Telegraph:** Frame 24: both eyes flash bright red for 12 frames. Frame 36: a red circle, radius 8, marks the locked landing spot until frame 80.
- **Camera:** Shake 0.8 studs for 18 frames on landing within 60 studs. While pinned, the caught player’s camera tilts up 12° toward the mask.
- **After:** On a miss, hold the landing pose until frame 96, then rise to Idle by frame 134. Safe punish window after a miss: frames 86 to 133.
- **Priority:** Action

**Hitboxes**

| Hitbox | Frames | Shape | Place | Effect |
|---|---|---|---|---|
| Diving body | 66 to 79 | Box, 9 deep × 14 wide × 10 tall, moves with the body | Centre 8.5 ahead, from foot height up | 10% damage, knocked aside 6 studs. Hits anyone in the path of the last part of the leap |
| Landing crush | 80 to 85 | Cylinder, radius 8, 6 tall | Centre 8 ahead, on the ground | 20% damage. The closest player within 5 studs of the centre is pinned, others are pushed 8 studs out |
| Pin | 86 to 115 | No box: acts on the pinned player | Between both claws | 5% damage on frames 92, 102 and 112. Six quick jump presses break free |


**Visual effects**

| Frame | Effect |
|---|---|
| 24 | Four-point red glint on each eye, 1.5 studs wide, plus a small red light. |
| 44 | Dirt blast behind both feet. |
| 66 | Three red-brown trails from each hand. |
| 80 | Dust ring to 16 studs wide, 12 rock chips. |
| 92 | Small dust pop under the claws on each crush. |


**Sound**

| Frame | Sound |
|---|---|
| 12 | Claws digging into dirt. |
| 24 | Sharp metallic ring with the glint. |
| 44 | Explosive leap grunt. |
| 80 | Double claw impact with a ground thump. |
| 92 | Dull crush, repeated on 102 and 112. |


**Animation events:** 24 `EyeGlint`, 36 `AimLock`, 44 `Launch`, 66 `Dive_On`, 80 `Land_On`, 86 `Land_Off`

**Joint angles**

| Frame | Pose | Root height (studs) | Torso | Mask and jaw | Left arm | Right arm | Legs | Lure 1 to 5 |
|---|---|---|---|---|---|---|---|---|
| 20 | Drops to all fours | -0.4 | 48° forward | 26° up | 48° forward, 16° out, claws 8° spread | 48° forward, 16° out, claws 8° spread | L: 24° forward, 30° out. R: 30° back, 30° out | -20 / -16 / -12 / -30 / -16 |
| 32 | Eye glint, wound tight | +0.2 | 56° forward | 30° up, jaw 6° open | 40° forward, 20° out, claws 12° spread | 40° forward, 20° out, claws 12° spread | L: 30° forward, 34° out. R: 36° back, 34° out, heel up 24° | -34 / -28 / -22 / -34 / -20 |
| 52 | Launch, body stretched | +4.1 | 44° forward | 20° up, jaw 20° open | 118° forward, 14° out, claws 14° spread | 118° forward, 14° out, claws 14° spread | L: 46° back, 6° out, heel up 60°. R: 54° back, 6° out, heel up 60° | -40 / -32 / -26 / -30 / -18 |
| 66 | Top of the dive, claws forward | +5.5 | 52° forward | 20° up, jaw 30° open | 112° forward, 16° out, wrist 14° forward, claws 14° spread | 112° forward, 16° out, wrist 14° forward, claws 14° spread | L: 24° forward, 14° out, heel up 20°. R: 10° forward, 14° out, heel up 20° | -30 / -26 / -22 / -20 / -10 |
| 80 | Lands, both claws crush | 0 | 54° forward | 10° up, jaw 26° open | 74° forward, 8° out, 10° across, wrist 8° back, claws 22° closed | 74° forward, 8° out, 10° across, wrist 8° back, claws 22° closed | L: 26° forward, 24° out. R: 22° back, 24° out | 24 / 20 / 16 / -6 / 0 |
| 100 | On hit: pins and leans in | +0.6 | 58° forward, 4° lean left | 2° down, 6° tilt left, jaw 18° open | 72° forward, 8° out, 10° across, wrist 8° back, claws 34° closed | 72° forward, 8° out, 10° across, wrist 8° back, claws 34° closed | L: 26° forward, 26° out. R: 22° back, 26° out | 10 / 10 / 8 / -20 / -10 |
| 158 | Idle | 0 | 7° forward | 4° down | 4° forward, 1° out | 4° forward, 1° out | L: neutral. R: neutral | 4 / 3 / 3 / -8 / -4 |


## Attack 5: Mimic Bait and Decoy Roar

It stops, tilts its head and offers the lure. Then the roar starts the Enraged Phase.

| Frame 36 | Frame 84 | Frame 144 | Frame 158 | Frame 252 |
|---|---|---|---|---|
| ![Stops dead, head tilts](spec/poses/roar_036.webp) | ![Lure swings and glows](spec/poses/roar_084.webp) | ![Inhales, everything pulls back](spec/poses/roar_144.webp) | ![Roar, shockwave leaves the jaws](spec/poses/roar_158.webp) | ![Enraged idle](spec/poses/roar_252.webp) |
| Stops dead, head tilts | Lure swings and glows | Inhales, everything pulls back | Roar, shockwave leaves the jaws | Enraged idle |


| Phase | Frames | Length |
|---|---|---|
| Startup | 0 to 47 | 48 |
| Bait | 48 to 131 | 84 |
| Inhale | 132 to 153 | 22 |
| Roar | 154 to 183 | 30 |
| Recovery | 184 to 251 | 68 |


- **When:** Once, when its health first drops to 50%.
- **Timing:** 252 frames (4.20 s): startup 48, bait 84, inhale 22, roar 30, recovery 68. It takes half damage from frame 0 to 183. The Enraged Phase starts on frame 184.
- **Silhouette:** Still and small with the mask tilted 14° and the glowing tag swinging in front, then the widest pose it has: arms thrown out, jaw at 42°, lure upright.
- **Easing:** Sine through the bait, quad out to the inhale, hold 144 to 150, expo in to the roar, sine back to the enraged stance.
- **Telegraph:** The bait light is warm and friendly on purpose. The honest warning is frame 132: the glow cuts out, both eyes turn red and the body rears back for 22 frames.
- **Camera:** During the bait, dim the scene by 15% within 50 studs. On frame 154 restore it in 4 frames, with shake of 0.9 studs falling to 0 by frame 184, and widen the view by 6° for 20 frames.
- **After:** Its last key is the enraged stance. Blend from it into Idle over 16 frames.
- **Priority:** Action4, cannot be interrupted

**Hitboxes**

| Hitbox | Frames | Shape | Place | Effect |
|---|---|---|---|---|
| Bait pull | 48 to 131 | Flat circle, radius 12 | Centre 9 ahead, under the lure | No damage. Pulls 5 studs per second toward the lure and slows walking by 25%. Walking away still escapes |
| Bait stagger | 128, single check | Cylinder, radius 4, 8 tall | Centre 9 ahead, under the lure | No damage, 45 frame stagger, so the roar will land |
| Roar shockwave | 154 to 183 | Moving ring, 3 wide, 12 tall. Outer radius = 8 + 0.76 × (frame − 154), ending at 30 | Centre on its own root | 18% damage, thrown 14 studs outward. Too tall to jump. Players past 30 studs are safe |


**Visual effects**

| Frame | Effect |
|---|---|
| 48 | Soft warm-yellow glow on the lure tag, light range 14, with 1 small mote per 4 frames drifting toward it. |
| 84 | A faint yellow ring on the ground breathes in and out, radius 12. |
| 132 | Glow cuts to black. Eyes glow red and stay red. |
| 154 | Pale distortion ring follows the hitbox, plus dust along the ground. |
| 158 | Three quick sound rings from the mouth, 6 frames apart. |
| 184 | Dark red mist from the shoulders, kept for the whole Enraged Phase. |


**Sound**

| Frame | Sound |
|---|---|
| 36 | All other boss sounds stop. |
| 48 | Soft three-note chime, repeated every 28 frames. |
| 132 | Chime cuts off, one huge breath in. |
| 154 | Full roar, 70 frames, with a low sub hit on the first frame. |
| 184 | Heavy panting, faster than before. |


**Animation events:** 48 `Bait_On`, 128 `Bait_Check`, 132 `Bait_Off`, 154 `Roar_On`, 184 `Enraged`

**Joint angles**

| Frame | Pose | Root height (studs) | Torso | Mask and jaw | Left arm | Right arm | Legs | Lure 1 to 5 |
|---|---|---|---|---|---|---|---|---|
| 36 | Stops dead, head tilts | 0 | 26° forward | 4° down, 12° tilt left | 8° forward, 2° out | 8° forward, 2° out | L: neutral. R: neutral | 20 / 18 / 14 / -30 / -20 |
| 84 | Lure swings and glows | 0 | 28° forward, 3° lean left | 4° down, 14° tilt left, jaw 4° open | 10° forward, 2° out | 10° forward, 2° out | L: neutral. R: neutral | 24 / 20 / 16 / -34 / -20, sway 16° left |
| 144 | Inhales, everything pulls back | 0 | 20° back | 12° up, jaw 4° open | 18° back, 44° out, claws 10° spread | 18° back, 44° out, claws 10° spread | L: 14° forward, 8° out. R: 10° back, 8° out | -30 / -28 / -24 / -10 / 0 |
| 158 | Roar, shockwave leaves the jaws | -0.1 | 38° forward | 22° up, jaw 42° open | 8° back, 62° out, wrist 14° back, claws 16° spread | 8° back, 62° out, wrist 14° back, claws 16° spread | L: 22° forward, 18° out. R: 22° back, 18° out | -40 / -34 / -28 / -34 / -20 |
| 252 | Enraged idle | 0 | 16° forward | 6° up, jaw 10° open | 12° forward, 14° out, claws 10° spread | 12° forward, 14° out, claws 10° spread | L: 8° forward, 8° out. R: 8° back, 8° out | -10 / -8 / -6 / -14 / -8 |


# Enraged Phase

Starts on frame 184 of the Decoy Roar and lasts until death. Play the four attacks below at 1.25× speed; their events speed up with them. Drive the shockwave ring, the reel and the leap distance from the event times, not from fixed seconds. Walk rises to 10 studs per second and Run to 24. Damage, hitboxes and telegraph shapes stay the same, and cooldowns drop by 20%.

| Attack | Normal frames | Enraged frames | Enraged phases, in frames |
|---|---|---|---|
| Heavy Claw Swipe | 86 | 68 | startup 19, active 6, link 11, active 6, recovery 26 |
| Ground Pound Slam | 132 | 105 | startup 43, active 24, recovery 38 |
| Lure Ambush Whip | 126 | 101 | startup 34, active 6, reel 18, bite 5, recovery 38 |
| Predator Pounce | 158 | 127 | startup 35, leap 29, landing 5, pin 24, recovery 34 |


# Rig and scale

The model is 13.4 wide, 11.8 deep and 17.3 tall to the top of the lure stalk; 15.6 to the top of the fur studs. It has the six R6 body parts plus wrists, claws, feet, jaw and lure. Arms and legs are single solid pieces, as in R6, so every pose above works without elbows or knees. All 19 bones share the same axes at rest: X pitches, Y turns, Z leans. Check the plus and minus direction once on the Torso after import.

| Bone | R6 part | Use and safe range |
|---|---|---|
| Root | HumanoidRootPart | Whole body height and the leap |
| Torso | Torso | Bends at the hip line. Up to 60° forward, 25° back |
| Head | Head | Mask, teeth, eyes and lure. Keep pitch between −30° and +4° so the mask stays inside the fur hood |
| Jaw | Extra | Opens up to 42° |
| LeftArm, RightArm | Left Arm, Right Arm | One solid arm, no elbow. Forward 0 to 180°, outward 0 to 85° |
| LeftHand, RightHand | Extra | Wrist, ±25° |
| LeftFingers, RightFingers | Extra | Three claws together, −16° spread to 60° closed |
| LeftLeg, RightLeg | Left Leg, Right Leg | One solid leg, no knee. ±75° |
| LeftFoot, RightFoot | Extra | Keeps the sole level, or lifts the heel |
| Lure1 to Lure5 | Extra | Three stalk bones, the cord, the tag |


**Where effects attach, in the rest pose (studs)**

| Point | Bone | Side | Ahead | Up |
|---|---|---|---|---|
| Claw tips | LeftFingers, RightFingers | 5.2 to the side | 1.0 | 2.0 |
| Mouth | Jaw | centre | 4.9 | 10.3 |
| Eyes | Head | 0.7 to the side | 4.7 | 12.2 |
| Lure tag | Lure5 | centre | 7.3 | 12.5 |
| Chest hole centre | Torso | centre | 1.4 | 6.6 |

