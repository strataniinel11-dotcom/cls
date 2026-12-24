# Voidheart effects: how to put them in your game

1. **Import the pictures and meshes.** In Studio, Avatar tab, 3D Importer, choose `Voidheart_VFX.fbx`, Import. Drag the new `Voidheart_VFX` model from the Workspace into **ReplicatedStorage**.
2. **Insert the scripts.** Right-click **ReplicatedStorage**, Insert from File, choose `Voidheart_VFX_Scripts.rbxm`. You get a folder called `VoidheartVFX`.
3. **Connect the animations.** Open `VoidheartVFX`, `Settings`, and paste the id of each uploaded animation next to its name. You can skip this if your Animation objects are called `ClawSwipes`, `Cero` and so on, and sit in the Workspace or ReplicatedStorage.
4. **Press Play.** With Voidheart in the Workspace, buttons at the top play each move. They only show inside Studio.

From then on the effects start by themselves whenever the boss plays one of its animations.

## If something looks wrong

- **A picture is missing:** upload it from the `textures` folder and paste its id under `Textures` in `Settings`, for example `Dust = "rbxassetid://123"`.
- **A message says Voidheart_VFX is missing:** the model from step 1 is not in ReplicatedStorage.
- **Nothing plays:** check the animation ids in `Settings`, and keep the names of the boss parts, such as `Voidheart_Mask` and `Voidheart_Torso`. The scripts find the boss by them.

## Settings

Floor warnings, camera shake, red night, floor colours, amount of stones and dust, and the test buttons can each be changed or turned off in `Settings`. Particle colours and textures are in the `Emitters` folder.

## Starting an effect from your own LocalScript

```lua
local VFX = require(game.ReplicatedStorage.VoidheartVFX.VFX)
local stop = VFX.Play(boss, "Cero")   -- stop() ends it early
VFX.SetRage(boss, true)               -- black smoke for phase 2
```
