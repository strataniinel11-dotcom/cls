--[[ Packs one creature's effects into a file for Studio.
	lune run build.luau <creature/roblox folder> <FolderName> <Creature> ]]
local fs = require("@lune/fs")
local process = require("@lune/process")
local r = require("@lune/roblox")
local I, E, N = r.Instance.new, r.Enum, r.NumberSequence
local K, C3, CS, NR, V2, V3 = r.NumberSequenceKeypoint.new, r.Color3.fromRGB, r.ColorSequence.new, r.NumberRange.new, r.Vector2.new, r.Vector3.new
local dir, name, creature = process.args[1], process.args[2], process.args[3]
local KIT = "./"

local function new(class, props, parent)
	local x = I(class)
	for k, v in props do
		x[k] = v
	end
	if parent then
		x.Parent = parent
	end
	return x
end
local function seq(...)
	local list = {}
	for i, q in { ... } do
		list[i] = K(q[1], q[2], q[3] or 0)
	end
	return N.new(list)
end
local root = new("Folder", { Name = name })
root:SetAttribute("Quality", 1)
root:SetAttribute("CameraShake", true)
root:SetAttribute("ScreenEffects", true)
root:SetAttribute("Warnings", true)
root:SetAttribute("TestButtons", true)
root:SetAttribute("Creature", creature)
root:SetAttribute("MeshNames", "StonePlate,StoneShard,GroundSlab,TearSlab,TongueCoil")

new("ModuleScript", { Name = "Moves", Source = fs.readFile(dir .. "/src/Moves.luau") }, root)
new("ModuleScript", { Name = "Tracks", Source = fs.readFile(dir .. "/src/Tracks.luau") }, root)
for _, m in { "Engine", "Play", "Animate", "TestButtons" } do
	new("ModuleScript", { Name = m, Source = fs.readFile(KIT .. m .. ".luau") }, root)
end
new("Script", { Name = "Server", Source = fs.readFile(KIT .. "Server.server.luau"), RunContext = E.RunContext.Server }, root)
new("Script", { Name = "Client", Source = fs.readFile(KIT .. "Client.client.luau"), RunContext = E.RunContext.Client }, root)
new("RemoteEvent", { Name = "Remote" }, root)
new("ModuleScript", { Name = "ReadMe", Source = (fs.readFile(KIT .. "ReadMe.luau"):gsub("NAME", name)) }, root)

new("Folder", { Name = "Clips" }, root)
local anims = new("Folder", { Name = "Animations" }, root)
for _, f in fs.readDir(dir .. "/../animations") do
	local n = f:match("^" .. creature .. "_(.+)%.fbx$")
	if n then
		new("Animation", { Name = n }, anims)
	end
end
local assets = new("Folder", { Name = "Assets" }, root)
new("Folder", { Name = "Meshes" }, assets)
local pics = new("Folder", { Name = "Pictures" }, assets)
for _, f in fs.readDir(dir .. "/pictures") do
	new("StringValue", { Name = (f:gsub("%.png$", "")) }, pics)
end

-- the particles. Everything about how they look can be changed here in Studio. Sizes are for 1, the moves multiply them
local P = new("Folder", { Name = "Particles" }, assets)
local SMOKE, SPARK = "rbxasset://textures/particles/smoke_main.dds", "rbxasset://textures/particles/sparkles_main.dds"
local function emitter(n, picture, grid, props, still)
	local e = new("ParticleEmitter", { Name = n, Enabled = false }, P)
	for k, v in props do
		e[k] = v
	end
	e:SetAttribute("Picture", picture)
	if grid then
		e:SetAttribute("Grid", grid)
	end
	if still then
		e:SetAttribute("Still", true)
	end
end
emitter("Dust", "DustBurst_8x8", 8, {
	Texture = SMOKE, Color = CS(C3(196, 188, 172)), LightInfluence = 1, LightEmission = 0,
	Size = seq({ 0, 1.0, 0.2 }, { 0.25, 2.1, 0.35 }, { 1, 2.9, 0.5 }),
	Transparency = seq({ 0, 0.55 }, { 0.05, 0.16 }, { 0.45, 0.34 }, { 1, 1 }),
	Lifetime = NR(0.8, 1.1), Speed = NR(4, 9), Drag = 3.6, Acceleration = V3(0, 0.8, 0),
	Rotation = NR(-28, 28), RotSpeed = NR(-14, 14), SpreadAngle = V2(12, 12), ZOffset = 0.2,
})
emitter("Mist", "MistWisp_8x8", 8, {
	Texture = SMOKE, Color = CS(C3(12, 11, 16)), LightInfluence = 0.2, LightEmission = 0,
	Size = seq({ 0, 0.8, 0.1 }, { 1, 1.5, 0.2 }),
	Transparency = seq({ 0, 1 }, { 0.12, 0.08 }, { 0.5, 0.25 }, { 1, 1 }),
	Lifetime = NR(0.8, 1.1), Speed = NR(3, 6), Drag = 0.8,
	Rotation = NR(-35, 35), RotSpeed = NR(-20, 20), SpreadAngle = V2(12, 12),
})
emitter("Aura", "MistWisp_8x8", 8, {
	Texture = SMOKE, Color = CS(C3(12, 11, 16)), LightInfluence = 0.2, LightEmission = 0,
	Size = seq({ 0, 3.2, 0.6 }, { 1, 6.5, 0.8 }),
	Transparency = seq({ 0, 1 }, { 0.16, 0.12 }, { 0.45, 0.3 }, { 1, 1 }),
	Lifetime = NR(1.0, 1.4), Speed = NR(3, 6), Drag = 0.3, Acceleration = V3(0, 1.5, 0),
	Rotation = NR(-35, 35), RotSpeed = NR(-16, 16), SpreadAngle = V2(16, 16),
})
emitter("AuraSparks", "Spark", nil, {
	Texture = SPARK, Color = CS(C3(255, 70, 58)), LightInfluence = 0, LightEmission = 0.8, Orientation = E.ParticleOrientation.VelocityParallel,
	Size = seq({ 0, 0.5 }, { 1, 0.1 }), Squash = seq({ 0, 1.6 }, { 1, 1.6 }), Transparency = seq({ 0, 1 }, { 0.2, 0.1 }, { 1, 0.6 }),
	Lifetime = NR(0.7, 1.2), Speed = NR(6, 11), SpreadAngle = V2(55, 55), Acceleration = V3(0, 5, 0), Drag = 1,
})
emitter("Sparks", "Spark", nil, {
	Texture = SPARK, Color = CS(C3(255, 214, 180)), LightInfluence = 0, LightEmission = 0.9, Orientation = E.ParticleOrientation.VelocityParallel,
	Size = seq({ 0, 0.9, 0.3 }, { 1, 0.15 }), Squash = seq({ 0, 1.9 }, { 1, 0.6 }), Transparency = seq({ 0, 0 }, { 0.7, 0.1 }, { 1, 1 }),
	Lifetime = NR(0.2, 0.45), Speed = NR(12, 34), Drag = 4.5, Acceleration = V3(0, -34, 0), SpreadAngle = V2(70, 70),
})
emitter("Impact", "Impact_2x2", 2, {
	Texture = SPARK, LightInfluence = 0, LightEmission = 0.75,
	Size = seq({ 0, 0.55 }, { 0.35, 1.05 }, { 1, 1.2 }), Transparency = seq({ 0, 0 }, { 0.45, 0 }, { 1, 1 }),
	Lifetime = NR(0.13, 0.15), Speed = NR(0, 0), Rotation = NR(-180, 180), ZOffset = 1.5,
	FlipbookStartRandom = true, FlipbookFramerate = NR(0, 0),
}, true)
emitter("CeroFire", "CeroOrb_2x2", 2, {
	Texture = SPARK, LightInfluence = 0, LightEmission = 0.55, LockedToPart = true,
	Size = seq({ 0, 1 }, { 1, 1 }), Transparency = seq({ 0, 0.5 }, { 0.3, 0.05 }, { 0.7, 0.05 }, { 1, 1 }),
	Lifetime = NR(0.1, 0.14), Speed = NR(0, 0), Rotation = NR(-180, 180), RotSpeed = NR(-160, 160), ZOffset = 1.2,
	FlipbookStartRandom = true, FlipbookFramerate = NR(18, 24),
}, true)
emitter("Motes", "Spark", nil, {
	Texture = SPARK, Color = CS(C3(255, 226, 160)), LightInfluence = 0, LightEmission = 0.6, Orientation = E.ParticleOrientation.VelocityParallel,
	Size = seq({ 0, 0.35 }, { 1, 0.2 }), Squash = seq({ 0, 1.4 }, { 1, 1.4 }), Transparency = seq({ 0, 1 }, { 0.2, 0.15 }, { 0.8, 0.3 }, { 1, 1 }),
	Lifetime = NR(1.1, 1.6), Speed = NR(15, 24), SpreadAngle = V2(2, 2),
})
emitter("Ash", "MistWisp_8x8", 8, {
	Texture = SMOKE, Color = CS(C3(12, 11, 16)), LightInfluence = 0.3, LightEmission = 0,
	Size = seq({ 0, 1.7, 0.6 }, { 0.5, 1.3, 0.5 }, { 1, 0.2 }),
	Transparency = seq({ 0, 1 }, { 0.12, 0.02 }, { 0.6, 0.2 }, { 1, 1 }),
	Lifetime = NR(1.0, 1.7), Speed = NR(3, 7), Drag = 0.4, Acceleration = V3(2.5, 4.5, 0),
	Rotation = NR(-90, 90), RotSpeed = NR(-60, 60), SpreadAngle = V2(28, 28),
})

fs.writeFile(dir .. "/" .. name .. ".rbxm", r.serializeModel({ root }))
fs.writeFile(process.args[4] or "/tmp/check.rbxmx", r.serializeModel({ root }, true))
local back = r.deserializeModel(fs.readFile(dir .. "/" .. name .. ".rbxm"))[1]
print(back.Name, #back:GetDescendants(), "objects,", #pics:GetChildren(), "pictures,", #anims:GetChildren(), "animations", back.Client.RunContext, back.Server.RunContext)
