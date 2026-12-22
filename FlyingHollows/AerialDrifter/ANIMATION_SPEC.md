# Aerial Drifter animation and combat moveset

A silent ray that swims through the air. It dives through sand like water, folds itself around players and drinks their spirit energy.

## How to read the numbers

- 60 frames per second. Seconds = frame ÷ 60.
- Studs are measured from the ground point under the root: ahead, to its left, up. In code, A ahead and U up is `CFrame.new(0, U, -A)`.
- Left and right are the creature’s own.
- Damage and cooldowns are starting values for play testing. Reach and timing were measured on the posed model.
- Travel is on the `Root` bone. Move the character by the same distance when the clip ends, or strip the Root track and move it by script.

## All states

| State | File | Frames | Seconds | Loops | Travel |
|---|---|---|---|---|---|
| Idle | `AerialDrifter_Idle.fbx` | 240 | 4.00 | yes | none |
| Swim | `AerialDrifter_Swim.fbx` | 160 | 2.67 | yes | 9.0 studs/s |
| Hunt | `AerialDrifter_Hunt.fbx` | 80 | 1.33 | yes | 22.0 studs/s |
| Flinch | `AerialDrifter_Flinch.fbx` | 40 | 0.67 | no | none |
| Stagger | `AerialDrifter_Stagger.fbx` | 144 | 2.40 | no | -5.0 studs |
| Death | `AerialDrifter_Death.fbx` | 190 | 3.17 | no | +4.0 studs |
| Abyssal Hymn | `AerialDrifter_AbyssalHymn.fbx` | 140 | 2.33 | no | none |
| Reaper Tail | `AerialDrifter_ReaperTail.fbx` | 140 | 2.33 | no | +8.5 studs |
| Hollow Core | `AerialDrifter_HollowCore.fbx` | 160 | 2.67 | no | -3.0 studs |
| Sand Breach | `AerialDrifter_SandBreach.fbx` | 170 | 2.83 | no | +19.5 studs |
| Devouring Shroud | `AerialDrifter_DevouringShroud.fbx` | 174 | 2.90 | no | +10.0 studs |
| Devouring Shroud, missed | `AerialDrifter_DevouringShroud_Miss.fbx` | 132 | 2.20 | no | +10.0 studs |
| Cascade Cero | `AerialDrifter_CascadeCero.fbx` | 170 | 2.83 | no | -2.6 studs |
| Enraged Idle | `AerialDrifter_EnragedIdle.fbx` | 120 | 2.00 | yes | none |

When enraged, play every attack at 1.2× speed.

## Idle

Floats in place. A slow wave runs through the fins, the tail follows. Leans over to look and turns its hollow hole toward you.

| Phase | Kind | Frames | Length |
|---|---|---|---|
| Loop | hold | 0 to 240 | 240 |

**Key poses**

| Frame | Pose |
|---|---|
| 0 | Drifts in place, fins rolling like water |
| 60 | Leans over to look |
| 120 | Turns its hollow hole toward you |
| 180 | Leans to the other side |

**Hitboxes**

None.

**Sound**

| Frame | Sound |
|---|---|
| loop | Low, watery drone |
| 0, 80, 160 | Soft fin stroke |

## Swim

Swims through the air and rolls from side to side.

| Phase | Kind | Frames | Length |
|---|---|---|---|
| Loop | hold | 0 to 160 | 160 |

**Key poses**

| Frame | Pose |
|---|---|
| 0 | Rolls through the air |
| 80 | Rolls back |

**Hitboxes**

None.

**Sound**

| Frame | Sound |
|---|---|
| 0, 80 | Soft fin stroke |

## Hunt

Long hard strokes, low over the sand.

| Phase | Kind | Frames | Length |
|---|---|---|---|
| Loop | hold | 0 to 80 | 80 |

**Key poses**

| Frame | Pose |
|---|---|
| 0 | Long hard strokes, low over the sand |

**Hitboxes**

None.

**Sound**

| Frame | Sound |
|---|---|
| 0, 40 | Heavy fin stroke |

## Flinch

The mask is knocked aside and the fins lose their wave.

| Phase | Kind | Frames | Length |
|---|---|---|---|
| Knocked back | startup | 0 to 7 | 7 |
| Recover | recovery | 7 to 40 | 33 |

**Key poses**

| Frame | Pose |
|---|---|
| 5 | Mask snaps aside |
| 26 | Steadies itself |

**Hitboxes**

None.

**Effects**

| Frame | Effect |
|---|---|
| 0 | White flash on the mask, 8 bone chips |

**Sound**

| Frame | Sound |
|---|---|
| 0 | Bone crack, short whale-like cry |

**Camera:** Freeze 3 frames at frame 0.

## Stagger

Knocked out of the air, lands flat on its belly, struggles and lifts off again. The main damage window.

| Phase | Kind | Frames | Length |
|---|---|---|---|
| Knocked out of the air | startup | 0 to 30 | 30 |
| Grounded, open to hits | hold | 30 to 100 | 70 |
| Takes off | recovery | 100 to 144 | 44 |

**Key poses**

| Frame | Pose |
|---|---|
| 5 | Thrown back |
| 17 | Tumbles |
| 27 | Hits the sand |
| 64 | Fights for breath |
| 102 | Shakes its head |
| 110 | Crouches |
| 118 | One hard beat lifts it |
| 144 | Back in the air |

**Hitboxes**

None.

**Effects**

| Frame | Effect |
|---|---|
| 0 | White flash, 14 bone chips |
| 27 | Dust under the whole body |
| 118 | Dust ring on take-off |

**Sound**

| Frame | Sound |
|---|---|
| 0 | Heavy bone crack |
| 27 | Wide, soft body slap on sand |
| 118 | Huge fin stroke |

**Camera:** Freeze 5 frames at frame 0. shake 0.16 studs for 10 frames from frame 0. shake 0.34 studs for 18 frames from frame 27.

## Death

The mask splits, it rises once more, sings, goes limp and sinks. Mask first, then body, turn to black ash and pale spirit particles.

| Phase | Kind | Frames | Length |
|---|---|---|---|
| Last blow | startup | 0 to 20 | 20 |
| Falls | active | 20 to 74 | 54 |
| Turns to ash | recovery | 74 to 190 | 116 |

**Key poses**

| Frame | Pose |
|---|---|
| 6 | Mask splits |
| 24 | Beats its wings in vain |
| 44 | Screams at the sky |
| 56 | Goes limp |
| 74 | Drops out of the sky |
| 88 | Skids to a stop |
| 104 | Lies still |
| 190 | Gone |

**Hitboxes**

None.

**Effects**

| Frame | Effect |
|---|---|
| 0 | Mask flash and 20 bone chips |
| 75 | Dust wall, cracked ground |
| 92 to 134 | Mask dissolves |
| 100 to 186 | Body dissolves, ash and spirit particles rise |

**Sound**

| Frame | Sound |
|---|---|
| 20 | Long, falling whale song |
| 75 | Body slap |
| 96 | Dry ash wind |

**Camera:** Freeze 7 frames at frame 0. shake 0.2 studs for 12 frames from frame 0. shake 0.4 studs for 24 frames from frame 75.

## Abyssal Hymn

The enrage. Closes like a shell, then opens and sings. Stones lose their weight.

| Phase | Kind | Frames | Length |
|---|---|---|---|
| Curls up like a shell | startup | 0 to 48 | 48 |
| Hymn | active | 48 to 106 | 58 |
| Settles, enraged | recovery | 106 to 140 | 34 |

**Key poses**

| Frame | Pose |
|---|---|
| 24 | Fins close around it |
| 42 | Curls up like a shell |
| 52 | Opens and sings |
| 140 | Enraged |

**Hitboxes**

None.

**Starting values:** no damage. Pushes players within 15 studs back 3.5 studs. Use once at 50% health

**Effects**

| Frame | Effect |
|---|---|
| 20 to 48 | Streaks pulled in |
| 53 | 5 wide rings of bent air, ground ring |
| 52 to 110 | Stones and black mist rise from the ground, then drop |
| 54 | Violet pressure starts to pour off the body |

**Sound**

| Frame | Sound |
|---|---|
| 24 | Fins close, leather creak |
| 53 | Deep hollow whale song, 58 frames |
| 110 | Stones fall |

**Camera:** shake 0.3 studs for 50 frames from frame 53.

## Reaper Tail

A forward somersault whips the tail over the top onto the ground, then a flat spin sweeps it around in a full circle.

| Phase | Kind | Frames | Length |
|---|---|---|---|
| Dips its head | startup | 0 to 30 | 30 |
| Tail comes over the top | active | 30 to 48 | 18 |
| Coils | startup | 48 to 68 | 20 |
| Tail sweeps full circle | active | 68 to 88 | 20 |
| Recover | recovery | 88 to 140 | 52 |

**Key poses**

| Frame | Pose |
|---|---|
| 20 | Dips its head |
| 42 | Tail comes over the top |
| 47 | Slams it down |
| 62 | Rolls through and coils |
| 84 | Tail sweeps full circle |
| 112 | Drifts out of the turn |
| 140 | Drifts again |

**Hitboxes**

| Active frames | Shape in studs |
|---|---|
| 44 to 50 | Box: 7 to 16 ahead, -2 to 2 across, 0 to 8 high |
| 72 to 86 | Cylinder: centre 9 ahead, 0 to its left, radius 9.5, height 5 |

**Starting values:** 22 in the lane, then 20 inside 9.5 studs. 7 second cooldown

**Effects**

| Frame | Effect |
|---|---|
| 10 to 47 | Red lane, 4 studs wide, 7 to 17 studs ahead |
| 36 to 48 | Violet blade trail |
| 47 | Line of dust and stones, two cracks, ground ring |
| 50 to 80 | Red circle, 9.5 studs, 9 studs ahead |
| 70 to 88 | Violet trail all around, dust along the tail tip |

**Sound**

| Frame | Sound |
|---|---|
| 36 | Whip whistle |
| 47 | Heavy whip crack on sand |
| 70 | Wide whoosh |

**Camera:** Freeze 6 frames at frame 47. freeze 3 frames at frame 78. shake 0.5 studs for 24 frames from frame 47. shake 0.2 studs for 12 frames from frame 78.

## Hollow Core

Opens itself. Its hollow hole turns black and drags everything in, then its fins clap shut and it implodes.

| Phase | Kind | Frames | Length |
|---|---|---|---|
| Opens itself | startup | 0 to 44 | 44 |
| Pulls everything in | active | 44 to 92 | 48 |
| Implosion | active | 92 to 100 | 8 |
| Empty, open to hits | hold | 100 to 130 | 30 |
| Recover | recovery | 130 to 160 | 30 |

**Key poses**

| Frame | Pose |
|---|---|
| 26 | Rises and opens itself |
| 44 | Its hollow hole turns black |
| 88 | Pulls everything in |
| 92 | Fins clap shut |
| 97 | Implosion throws it open |
| 116 | Hangs empty |
| 160 | Drifts again |

**Hitboxes**

| Active frames | Shape in studs |
|---|---|
| 48 to 92 | Box: 3 to 20 ahead, -6.5 to 6.5 across, 0 to 9 high |
| 94 to 99 | Cylinder: centre 1 ahead, 0 to its left, radius 11, height 14 |

**Starting values:** pulls players 9.6 studs closer over 44 frames, then 34 inside 11 studs. 14 second cooldown. Empty, open to hits from 100 to 130

**Effects**

| Frame | Effect |
|---|---|
| 10 to 48 | Red cone, 20 studs |
| 26 to 96 | Black hole with a violet spiral. The scene darkens |
| 46 to 96 | Stones, dust and streaks are dragged in |
| 52 to 96 | Red circle, 11 studs |
| 96 | One inverted frame, flash, two shells of bent air, cracks, 30 stones |

**Sound**

| Frame | Sound |
|---|---|
| 26 to 48 | Sound of the scene fades away |
| 46 to 92 | Deep reversed roar |
| 92 | Fins clap |
| 96 | Implosion, then silence for 6 frames |

**Camera:** Freeze 6 frames at frame 96. shake 0.1 studs for 42 frames from frame 52. shake 0.55 studs for 26 frames from frame 96.

## Sand Breach

Dives into the sand like water. Only its fins show. Bursts out under the player, hangs above and falls flat on its belly.

| Phase | Kind | Frames | Length |
|---|---|---|---|
| Dives into the sand | startup | 0 to 34 | 34 |
| Fins cut the sand | startup | 34 to 64 | 30 |
| Breach | active | 64 to 80 | 16 |
| Hangs above | startup | 80 to 96 | 16 |
| Belly slam | active | 96 to 106 | 10 |
| Flat on the sand, open to hits | hold | 106 to 134 | 28 |
| Recover | recovery | 134 to 170 | 36 |

**Key poses**

| Frame | Pose |
|---|---|
| 16 | Rears up |
| 28 | Dives into the sand |
| 34 | Under the sand |
| 42 | Only its fins show |
| 63 | Sinks |
| 68 | Breaches |
| 78 | Rises out of the sand |
| 90 | Hangs above |
| 100 | Falls flat |
| 104 | Belly slam |
| 124 | Lies flat |
| 136 | Peels off the sand |
| 170 | Drifts again |

**Hitboxes**

| Active frames | Shape in studs |
|---|---|
| 38 to 62 | Box: 6.5 growing to 12.8 to 14 growing to 20.3 ahead, -5.5 to 5.5 across, 0 to 3.5 high |
| 66 to 78 | Cylinder: centre 17.4 ahead, 0 to its left, radius 5, height 14 |
| 102 to 107 | Cylinder: centre 20 ahead, 0 to its left, radius 7.5, height 5 |

**Starting values:** 8 from the fins, 20 on the breach, 28 inside 7.5 studs on the slam. 11 second cooldown. Flat on the sand, open to hits from 106 to 134

**Effects**

| Frame | Effect |
|---|---|
| 18 to 60 | Red lane, 10 studs wide, 7 to 17 studs ahead |
| 28 | Dust and stones where it dives in |
| 36 to 62 | Two furrows of sand behind the fin tips |
| 38 to 68 | Red circle, 5 studs, 17 studs ahead |
| 68 | Sand column, 60 stones, cracks 7.5 studs wide |
| 74 to 104 | Red circle, 7.5 studs, 20 studs ahead |
| 104 | Dust wall, cracks 11 studs wide, ground ring |

**Sound**

| Frame | Sound |
|---|---|
| 28 | Sand splash |
| 34 to 64 | Rumbling sand |
| 68 | Sand explosion |
| 90 | Silence |
| 104 | Huge flat slam |

**Camera:** Freeze 4 frames at frame 70. freeze 7 frames at frame 104. shake 0.2 studs for 12 frames from frame 30. shake 0.1 studs for 26 frames from frame 38. shake 0.45 studs for 22 frames from frame 70. shake 0.7 studs for 30 frames from frame 104.

## Devouring Shroud

Hangs over the player like a net, falls, folds its fins around them and feeds three times, then throws them away. If it misses it hangs tangled in its own fins.

| Phase | Kind | Frames | Length |
|---|---|---|---|
| Hangs like a net | startup | 0 to 36 | 36 |
| Falls and closes | active | 36 to 50 | 14 |
| Feeds three times | active | 50 to 106 | 56 |
| Throws the husk away | active | 106 to 118 | 12 |
| Recover | recovery | 118 to 174 | 56 |

**Key poses**

| Frame | Pose |
|---|---|
| 22 | Rises over its prey |
| 34 | Hangs like a net |
| 43 | Falls over its prey |
| 49 | Closes |
| 104 | Feeds three times |
| 110 | Swells |
| 116 | Throws the husk away |
| 134 | Savours it |
| 174 | Drifts again |

**Hitboxes**

| Active frames | Shape in studs |
|---|---|
| 40 to 50 | Cylinder: centre 11.2 ahead, 0 to its left, radius 4.6, height 8 |

**Starting values:** 6 when it closes, 9 for each of three pulses, 10 when thrown. It heals 5% of its health for each pulse. 13 second cooldown. On a miss it is open to hits from 50 to 94

**Effects**

| Frame | Effect |
|---|---|
| 8 to 46 | Red circle, 4.6 studs, 11 studs ahead |
| 36 to 46 | Pale air behind the fins |
| 46 | Dust ring |
| 52 to 112 | Pale spirit streaks run from the player into the hollow hole |
| 64, 82, 100 | Violet flash, ring of bent air closes in, black mist |
| 116 | Flash, spirit streaks thrown out |

**Sound**

| Frame | Sound |
|---|---|
| 37 | Falling cloth whoosh |
| 46 | Wet, heavy wrap |
| 64, 82, 100 | Deep gulp with a heartbeat |
| 116 | Spits out |

**Camera:** Freeze 4 frames at frame 46. freeze 4 frames at frame 116. shake 0.28 studs for 14 frames from frame 46. shake 0.1 studs for 8 frames from frame 64. shake 0.1 studs for 8 frames from frame 82. shake 0.12 studs for 8 frames from frame 100. shake 0.25 studs for 14 frames from frame 116.

## Cascade Cero

Lights the tips of three tentacles and its tail. Four thin beams close in on the player from all sides, then a full Cero from its mouth hits the middle.

| Phase | Kind | Frames | Length |
|---|---|---|---|
| Lights its tentacles | startup | 0 to 62 | 62 |
| Four beams close in | active | 62 to 96 | 34 |
| Mouth Cero | active | 96 to 118 | 22 |
| Smoke, open to hits | hold | 118 to 142 | 24 |
| Recover | recovery | 142 to 170 | 28 |

**Key poses**

| Frame | Pose |
|---|---|
| 26 | Rises, tentacles forward |
| 56 | Lights its tentacles |
| 92 | Four beams close in |
| 98 | Fires from its mouth |
| 130 | Smoke rises from its teeth |
| 170 | Drifts again |

**Hitboxes**

| Active frames | Shape in studs |
|---|---|
| 64 to 95 | Sphere that follows the projectile |
| 64 to 95 | Sphere that follows the projectile |
| 64 to 95 | Sphere that follows the projectile |
| 64 to 95 | Sphere that follows the projectile |
| 97 to 118 | Cylinder: centre 17 ahead, 0 to its left, radius 5, height 7 |

**Starting values:** 5 every 6 frames on a beam, then 32 inside 5 studs. 16 second cooldown. Open to hits from 118 to 142

**Effects**

| Frame | Effect |
|---|---|
| 14 to 66 | Red circle, 9 studs, 17 studs ahead |
| 18 to 60 | Four violet orbs light up one after another |
| 64 to 95 | Four beams spiral inward and leave burnt lines |
| 66 to 98 | Red circle, 5 studs |
| 97 | One inverted frame, flash, violet Cero, cracks 7.5 studs wide |
| 119 | Smoke |

**Sound**

| Frame | Sound |
|---|---|
| 18, 23, 28, 33 | Four rising notes |
| 64 to 95 | Four thin beams hum |
| 72 to 96 | Rising hum |
| 97 | Cero blast |

**Camera:** Freeze 5 frames at frame 97. shake 0.16 studs for 30 frames from frame 64. shake 0.5 studs for 28 frames from frame 97.
