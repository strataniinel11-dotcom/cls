-- Puts the scripts and the particle emitters together:   lune run build/rbx_build.luau   ->  roblox/Voidheart_VFX_Scripts.rbxm
local fs = require("@lune/fs")
local r = require("@lune/roblox")
local Instance, Enum, NumberSequence, NumberSequenceKeypoint, ColorSequence, NumberRange, Vector2, Vector3 = r.Instance, r.Enum, r.NumberSequence, r.NumberSequenceKeypoint, r.ColorSequence, r.NumberRange, r.Vector2, r.Vector3
local root = Instance.new("Folder")
root.Name = "VoidheartVFX"
local function code(class, name)
	local s = Instance.new(class)
	s.Name = name
	s.Source = fs.readFile("roblox/src/" .. name .. ".luau")
	s.Parent = root
	return s
end
code("ModuleScript", "VFX")
code("ModuleScript", "Timeline")
code("ModuleScript", "Settings")
code("ModuleScript", "TestPanel")
code("Script", "AutoPlay").RunContext = Enum.RunContext.Client

local folder = Instance.new("Folder")
folder.Name = "Emitters"
folder.Parent = root
local function emitter(name, picture, props)
	local e = Instance.new("ParticleEmitter")
	e.Name = name
	e:SetAttribute("Picture", picture)
	e.Enabled = false
	e.LightEmission = 0
	e.EmissionDirection = Enum.NormalId.Front
	for k, v in props do
		e[k] = v
	end
	e.Parent = folder
end
local half = math.log(2)
local function keys(list)
	local out = {}
	for i, q in list do
		out[i] = NumberSequenceKeypoint.new(q[1], q[2])
	end
	return NumberSequence.new(out)
end
emitter("Dust", "Dust", {
	FlipbookLayout = Enum.ParticleFlipbookLayout.Grid8x8,
	FlipbookMode = Enum.ParticleFlipbookMode.OneShot,
	FlipbookBlendFrames = true,
	LightInfluence = 1,
	Drag = half / 3.6,
	Rotation = NumberRange.new(-180, 180),
	RotSpeed = NumberRange.new(-26, 26),
	Acceleration = Vector3.new(0, 0.9, 0),
	ZOffset = 0.5,
})
emitter("Smoke", "Smoke", {
	FlipbookLayout = Enum.ParticleFlipbookLayout.Grid8x8,
	FlipbookMode = Enum.ParticleFlipbookMode.OneShot,
	FlipbookBlendFrames = true,
	LightInfluence = 0.4,
	Drag = half / 0.6,
	Rotation = NumberRange.new(-180, 180),
	RotSpeed = NumberRange.new(-18, 18),
	Color = ColorSequence.new(r.Color3.new(0.16, 0.14, 0.17)),
	Transparency = keys({ { 0, 1 }, { 0.14, 0.18 }, { 0.4, 0.28 }, { 1, 1 } }),
})
emitter("Rage", "Smoke", {
	FlipbookLayout = Enum.ParticleFlipbookLayout.Grid8x8,
	FlipbookMode = Enum.ParticleFlipbookMode.OneShot,
	FlipbookBlendFrames = true,
	EmissionDirection = Enum.NormalId.Top,
	SpreadAngle = Vector2.new(35, 35),
	LightInfluence = 0.4,
	Lifetime = NumberRange.new(1.1, 1.7),
	Speed = NumberRange.new(1.5, 3),
	Acceleration = Vector3.new(0, 4, 0),
	Drag = 1.5,
	Rotation = NumberRange.new(-180, 180),
	RotSpeed = NumberRange.new(-20, 20),
	Color = ColorSequence.new(r.Color3.new(0.14, 0.12, 0.15)),
	Transparency = keys({ { 0, 1 }, { 0.18, 0.3 }, { 0.5, 0.45 }, { 1, 1 } }),
})
emitter("Spark", "Spark", {
	Orientation = Enum.ParticleOrientation.VelocityParallel,
	LightInfluence = 0,
	Brightness = 2.2,
	Drag = half / 4.5,
	Transparency = keys({ { 0, 0 }, { 0.6, 0.15 }, { 1, 1 } }),
})
emitter("Pull", "Spark", {
	Orientation = Enum.ParticleOrientation.VelocityParallel,
	Shape = Enum.ParticleEmitterShape.Sphere,
	ShapeStyle = Enum.ParticleEmitterShapeStyle.Surface,
	ShapeInOut = Enum.ParticleEmitterShapeInOut.Inward,
	LightInfluence = 0,
	Brightness = 3,
	Lifetime = NumberRange.new(0.26, 0.34),
	SpreadAngle = Vector2.new(0, 0),
	Color = ColorSequence.new(r.Color3.new(1, 0.22, 0.14), r.Color3.new(1, 0.75, 0.62)),
	Transparency = keys({ { 0, 1 }, { 0.35, 0.3 }, { 0.9, 0 }, { 1, 1 } }),
})
fs.writeFile("roblox/Voidheart_VFX_Scripts.rbxm", r.serializeModel({ root }))
local back = r.deserializeModel(fs.readFile("roblox/Voidheart_VFX_Scripts.rbxm"))[1]
for _, d in back:GetDescendants() do
	print(d.ClassName, d.Name)
end
