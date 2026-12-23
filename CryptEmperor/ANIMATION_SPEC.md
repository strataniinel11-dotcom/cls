# Ashcrown on the Crypt Emperor model

The brief, adjusted to the finished model. The mesh, the 62 bones and the textures are unchanged and nothing was added to them. All timings, sizes, damage numbers and fight rules of the brief are kept.

## What stands in for the parts this model does not have

| In the brief | On this model |
|---|---|
| Six wings | Coat, robe and sleeves. They flare, beat and fold in the same order and at the same frames. |
| Six-piece ring | The double axe. In phase 1 it is on his shoulder. From frame 120 of the change it floats upright behind his head. |
| Mask that splits | The skull. It cracks in three jumps (frames 51, 57, 62), the jaw drops at 64, and one gold eye opens at 68. |
| Cloak Cut | **King's Cut**: one lazy flat sweep of the axe, right to left. |
| Wing Slam | **Headsman**: both hands take the axe out of the air and chop it down in front. |
| Last Light, through the ring | The axe turns like a wheel in front of him and the beam comes through it. |
| The ring is the last thing left | The crown is the last thing left. |

The crack, the eye light and the crumbling are effects in the preview, not part of the model. In Roblox they have to be built as effects too (see the end).

## Event frames

60 frames a second. Seconds = frame ÷ 60. Damage is a share of the player's health at recommended power, as a fixed number.

| Attack | File | Total | Floor warning | Hit on | Hit off | Damage | Camera shake |
|---|---|---|---|---|---|---|---|
| Royal Flick | P1_RoyalFlick | 66 | 10 to 26 | 26 | 40 | 3% | 26: 0.2 studs, 6 frames |
| King's Cut | P1_KingsCut | 66 | 10 to 30 | 28 | 36 | 3%, push 3 | 30: 0.2, 6 frames |
| Sky Spears | P1_SkySpears | 102 | 10 to each landing | 36, 44, 52, 60, 68 | 6 frames later | 4% | every landing: 0.2, 6 frames |
| Headsman | P2_Headsman | 84 | 10 to 43 | 43 | 48 | 4%, push 3 | 43: 0.5, 14 frames |
| Spear Storm | P2_SpearStorm | 104 | 10 to each landing | 48, 56, 64 | 6 frames later | 4% | 48: 0.5, 14 frames; 56 and 64: 0.3, 8 frames |
| Last Light | P2_LastLight | 160 | 10 to 60 | 60, 80, 100 | 120 | 2% each | 60: 0.5, 14 frames; then light until 120 |

Only shake the camera of players within 60 studs. One hit per player per attack, except Last Light with its three.

Two small shifts against the brief: Royal Flick hits from 26, not 24, because the finger opens from 24 to 27. Headsman hits from 43, not 40, because that is the frame the blade touches the floor.

## Hit shapes, in studs from the ground point under him

| Attack | Shape |
|---|---|
| Royal Flick | Box 12 wide, 6 tall, 3 deep. Flies from 6 to 40 ahead in 14 frames. |
| King's Cut | Half circle in front, radius 18, 8 tall. |
| Sky Spears | Five circles, radius 4. In the preview (side, ahead): 0, 11 · −5.6, 8.2 · 5.2, 13.6 · −3.6, 15.8 · 6.2, 7.4. In the game, put them on and around the player. |
| Headsman | Box from him to 24 ahead, 16 wide, 10 tall. |
| Spear Storm | Circles, radius 4: 12 at 30 studs, then 8 at 20, then 4 at 10. |
| Last Light | Box from him to 60 ahead, 14 wide. |
| His own hit area | Box 7 wide, 6 deep, from the floor to his head. On in every move, also in the entrance and the change. |

## Every file

| File | Frames | Loop | Notes |
|---|---|---|---|
| Entrance | 120 | no | Sits on a beam 22 studs high and 12 studs behind the fight spot. Stops at 80, one stud above the floor. |
| P1_Idle | 240 | yes | One finger taps twice from frame 150. |
| P1_Glide | 96 | yes | Move the boss 8 studs a second. |
| Change | 150 | no | Once, at 50% health. No attack. He can be hit the whole time. Burst at 88: 0.5 studs shake, 14 frames. |
| P2_Idle | 160 | yes | Head twitch at 96. |
| P2_Fly | 72 | yes | Move the boss 12 studs a second. |
| P1_Hit, P2_Hit | 16 | no | Only neck, head and jaw have keys. At most once every 30 frames. |
| Death | 150 | no | Give the win at frame 0. If he dies in phase 1 or during the change, start at frame 80. |

Every attack starts and ends exactly on the idle of its phase. Crossfade 8 frames (0.13 s). The boss stays where he is in every file: only the root bone floats, and only the script moves him.

## Fight order

- Entrance, then phase 1: Royal Flick, King's Cut, Sky Spears, with 90 frames of idle before each.
- At 50% health: the change.
- Phase 2: Headsman, Spear Storm, Last Light, with 75 frames of idle before each.
- At 0% health: death at once, whatever he is doing.

## Balance, tested by simulation

A player who stands still and only attacks. `node build/balance.mjs` runs it again, and the fight button in the preview uses the same numbers.

| Power | Result | Time | Health left |
|---|---|---|---|
| Half | loses | 47.5 s | 0% (boss at 41%) |
| Three quarters | wins | 53.3 s | 12% |
| Recommended | wins | 40.0 s | 56% |
| Double | wins | 20.0 s | 91% |

The strongest attack takes 6% at recommended power, so it takes at least 17 of them to lose.

## To build in Roblox as effects

- **Crack and eye:** a second skull texture with the crack, swapped at frame 51 of the change, and a small light and particle on the left eye from 68. At frame 90 of the death the eye goes out. The crack stays.
- **Death from frame 120:** hide the parts from the feet up, and everything but the crown by 137. The `Head` bone carries the crown to the floor, so only the `CryptEmperor_Crown` part must stay visible.
- **Phase 2 colour:** at frame 88 of the change, move the sky and light to dark red over 6 frames. Back to grey from 78 to 104 of the death.

## Bones

Root, Hips, Spine, Chest, Neck, Head, Jaw. Per side: upper and lower arm, hand, thumb and four fingers with two bones each, upper and lower leg, foot, toes, sleeve. Axe (under the right hand). Two bones each for coat left, back and right, robe left, back and right, sash, side sash and chain.
