--!strict
-- Everything you may want to change.
return {
	-- Paste the ids of your uploaded animations here. The effects then start by themselves whenever the boss plays one.
	-- Not needed for Animation objects in the Workspace or ReplicatedStorage that carry these same names.
	Animations = {
		Entrance = "",
		Walk = "",
		Run = "",
		ClawSwipes = "",
		GroundSmash = "",
		LeapSlam = "",
		Charge = "",
		Grab = "",
		Cero = "",
		Roar = "",
		Death = "",
	},

	Warnings = true, -- red shapes on the floor before a hit
	CameraShake = 1, -- 0 turns it off
	ShakeDistance = 60, -- studs
	RedNight = true, -- the light turns red during the Cero
	GroundColor = true, -- stones and dust take the colour of your floor
	Detail = 1, -- 0.5 for half the stones and dust
	TestPanel = true, -- the buttons in play mode. They only ever show inside Studio

	-- Only if a picture does not load: upload it from the textures folder and paste its id, for example Dust = "rbxassetid://123"
	Textures = {} :: { [string]: string },
}
