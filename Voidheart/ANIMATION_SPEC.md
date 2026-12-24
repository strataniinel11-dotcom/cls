# Voidheart: moves, hits and effects

The model, its 41 bones and its textures are unchanged. The files in `animations` hold bones only, at 60 frames a second. Seconds = frame ÷ 60.

## Attacks

Damage is a share of the player's health at recommended power, as a fixed number.

| Attack | File | Length | Floor warning | Hits | Damage | Camera shake (studs, frames) |
|---|---|---|---|---|---|---|
| Claw Swipes | ClawSwipes | 122 | 8 to 27 | 26 to 32, 49 to 55, 79 to 85 | 1.4%, 1.4%, 2.2% | 28 and 51: 0.18, 6. 81: 0.4, 10 |
| Ground Smash | GroundSmash | 116 | 8 to 46 | 46 to 52 | 4.2% | 46: 0.75, 20 |
| Leap Slam | LeapSlam | 134 | 8 to 68 | 68 to 74 | 4.7% | 68: 1.0, 26 |
| Charge | Charge | 150 | 8 to 46 | 48 to 94 | 4.2% | 56: 0.2, 6. 74: 0.25, 6. 87: 0.7, 16 |
| Grab | Grab | 156 | 8 to 32 | 30 to 37 | 1.2% when caught, 3.7% when the player lands at 133 | 33: 0.25, 8. 105: 0.5, 12 |
| Cero | Cero | 210 | 20 to 86 | 84 to 130 | 4.7% | 84: 0.5, 56. 100: 0.6, 50 |
| Roar | Roar | 138 | 8 to 41 | 40 to 46 | 1.0%, pushes the player to 28 studs | 40: 0.6, 54 |

Each attack hits a player once. Claw Swipes can hit three times, once per swipe. Only shake the camera of players within 60 studs.

## Hit shapes, in studs from the ground point where the move starts

| Attack | Shape |
|---|---|
| Claw Swipes | Half circle in front, radius 15, 9 tall |
| Ground Smash | Box from 0 to 22 ahead, 15 wide, 9 tall |
| Leap Slam | Circle, radius 14, 9 tall, centre 26 ahead |
| Charge | Box from 0 to 13 ahead of the boss, 11 wide, 12 tall. It runs along with the boss. |
| Grab | Box from 2 to 14 ahead, 8 wide, 8 tall |
| Cero | Box 10 wide, 12 tall, from 10 ahead to the end of the beam. The end moves from 13 studs (frame 86) to 62 (frame 126): `13 + 49 * ((frame - 86) / 40) ^ 1.3` |
| Roar | Circle around the boss, radius 20, 12 tall |

The boss's own hit area is a box from the floor to the head. It is on in every move except the death.

## Moves that cover ground

Every file plays on the spot. The script moves the boss.

| Move | How far | When |
|---|---|---|
| Walk | 8 studs a second | the whole loop |
| Run | 28 studs a second | the whole loop |
| Leap Slam | 18 studs | even speed from frame 28 to 66 |
| Charge | 24 studs | speeds up from 44 to 52, full speed to 90, brakes until 104 |

The height of the leap is already in the file. If the feet slide, the speed does not match these numbers.

## Every other file

| File | Frames | Loop | Notes |
|---|---|---|---|
| Entrance | 250 | no | Starts 11 studs behind the fight spot, inside the rift. The rift is 3.6 studs behind the spot. It is torn wide at 74, both feet are out by 132, and the roar comes at 186. |
| Idle | 200 | yes | |
| Walk | 84 | yes | |
| Run | 44 | yes | |
| Hit | 16 | no | Only neck, head and jaw have keys, so it can play on top of any move. At most once every 30 frames. |
| Death | 260 | no | Give the win at frame 0. The mask cracks at 0, 46 and 86, the knees land at 92, the mask splits at 128, and the body is gone by 238. |

Every attack starts and ends exactly on the idle. Crossfade 8 frames (0.13 s).

## The grab

The player hangs on the right hand from frame 33 to 105. In Roblox, weld the player to `RightHand` at 33, let go at 105, and let the player land 28 studs ahead at 133.

## Fight order

- Entrance, then phase 1: Claw Swipes, Ground Smash, Grab, Charge, with 50 frames of idle between them.
- At 50% health phase 2 starts with Roar, Cero, Leap Slam. Then the four from phase 1, and around again. 26 frames of idle between them. The eyes burn brighter and black smoke rises from the back.
- At 0% health: death. A leap, charge or grab that has started is finished first.

## Balance, tested by simulation

A player who does not dodge and attacks whenever the boss is in reach. `node build/balance.mjs` runs it again, and the fight button in the preview uses the same numbers.

| Power | Result | Time | Health left |
|---|---|---|---|
| Half | loses | 41.6 s | 0% |
| Three quarters | wins | 54.3 s | 5% |
| Recommended | wins | 40.0 s | 48% |
| Double | wins | 20.6 s | 88% |

## Effects in Roblox

Two files in `roblox`. `INSTALL.md` there has the steps.

- **Voidheart_VFX.fbx:** the pictures, the stones and slabs, and the two halves of the broken mask. Import it once.
- **Voidheart_VFX_Scripts.rbxm:** the scripts and the particle emitters. They play the effects of each move at the frames of the animation files.

| Move | What plays |
|---|---|
| Entrance | A rift with white edges opens behind the boss. Each part of the body shows once it is through |
| Claw Swipes | Four marks that follow the finger bones, then dust and stones from the last blow |
| Ground Smash, Leap Slam, Charge | Floor warning, slabs, stones, dust, cracks, a ring, a black star on the hit |
| Grab | Claw marks, and stones and dust at the throw |
| Cero | A red ball from frame 34, the beam from 84 to 133, flames along it, a molten trench that goes dark by 236 |
| Roar | Rings of air from the mouth, a ring on the floor, dust |
| Death | The mask cracks at 0, 46 and 86 and splits at 128. The body goes from the feet up, from 152 to 236 |
| Walk, Run | Dust at each step |

The effects are for looks only. Damage and the movement of the boss belong in your own server script. `VFX.TravelAt("LeapSlam", seconds)` and `VFX.TravelAt("Charge", seconds)` give the distance the boss should have moved.

## Bones

Root, Hips, Spine, Chest, Neck, Head, Jaw. On each side: upper arm, lower arm, hand, thumb and four fingers with two bones each, upper leg, lower leg, foot, toes.
