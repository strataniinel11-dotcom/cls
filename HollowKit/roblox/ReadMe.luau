--[[
	NAME: the effects of every move, ready to use.

	SET UP
	1. Import NAME.fbx with the 3D Importer. It holds the pictures and stone meshes. Leave it anywhere in Workspace.
	2. Keep this folder in ReplicatedStorage.
	3. Press Play. The buttons on the left try every move, also without the creature in the place.

	WITH ANIMATIONS
	Publish each animation and paste its id into the Animation with the same name in the Animations folder.
	After that the effects start by themselves whenever that animation plays, and follow its speed.
	Or start both from a server script:
		local VFX = require(game.ReplicatedStorage.NAME.Play)
		VFX(model, "Cero")
		VFX(model, "Devour", { prey = character })

	Not published yet? Animations saved in this place (named NAME_Cero or Cero) are found by themselves while you test in Studio.
	With StreamingEnabled, set ModelStreamingMode of the creature to Atomic.

	CHANGE THE LOOK
	Assets > Particles: the particles.   Moves: what happens on which frame.
	Attributes on the folder: Quality (0.2 to 1), CameraShake, ScreenEffects, Warnings, TestButtons.
	Set the attribute Enraged = true on the creature's model for the black pressure and burning eyes.

	ONLY IF THE OUTPUT SAYS THAT SCRIPTS CANNOT READ THE PICTURES
	Stop the game, paste this line into the Command Bar (View > Command Bar) and press Enter. It is needed once:

for _,p in workspace:GetDescendants() do local n=p.Name:match("^Tex_([%w_]+)") local v=n and game.ReplicatedStorage.NAME.Assets.Pictures:FindFirstChild(n) if v and p:IsA("MeshPart") then local s=p:FindFirstChildOfClass("SurfaceAppearance") v.Value=p.TextureID~="" and p.TextureID or s and s.ColorMap or "" print(n,v.Value) end end
]]
return nil
