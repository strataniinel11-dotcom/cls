--[[ Runs the packed file outside Studio: every script, every move, on a stand-in world. Writes what is on screen per frame for the picture check.
	lune run test.luau <file.rbxm> <bones.json> <out folder> [scale] [turn] [moves,…]  [noanim|nopics|part] ]]
local fs, process, serde, luau, r = require("@lune/fs"), require("@lune/process"), require("@lune/serde"), require("@lune/luau"), require("@lune/roblox")
local A = process.args
local SCALE, TURN, FLAG = tonumber(A[4] or "1"), tonumber(A[5] or "0"), A[7] or ""
local V3, CF, Inst = r.Vector3, r.CFrame, r.Instance
local fails = 0
local function check(ok, what)
	if not ok then
		fails += 1
		print("FAIL " .. what)
	end
end
---- stand-in engine
local game = Inst.new("DataModel")
local workspace = game:GetService("Workspace")
local function signal()
	local s = { list = {} }
	function s:Connect(f)
		table.insert(s.list, f)
		return { Disconnect = function() end }
	end
	function s:Fire(...)
		for _, f in s.list do
			f(...)
		end
	end
	return s
end
local sig = {}
local function signalOf(inst, name)
	sig[inst] = sig[inst] or {}
	sig[inst][name] = sig[inst][name] or signal()
	return sig[inst][name]
end
local function event(class, name)
	r.implementProperty(class, name, function(i)
		return signalOf(i, name)
	end)
end
for _, q in { { "Instance", "DescendantAdded" }, { "Instance", "Destroying" }, { "RemoteEvent", "OnClientEvent" }, { "Animator", "AnimationPlayed" }, { "GuiButton", "Activated" } } do
	event(q[1], q[2])
end
r.implementMethod("Instance", "WaitForChild", function(i, n)
	return i:FindFirstChild(n) or error("nothing named " .. n .. " in " .. i:GetFullName())
end)
r.implementMethod("Instance", "FindFirstChildWhichIsA", function(i, c, deep)
	for _, d in if deep then i:GetDescendants() else i:GetChildren() do
		if d:IsA(c) then
			return d
		end
	end
	return nil
end)
r.implementMethod("Instance", "FindFirstAncestorWhichIsA", function(i, c)
	local p = i.Parent
	while p and not p:IsA(c) do
		p = p.Parent
	end
	return p
end)
local isClient = false
r.implementMethod("RunService", "IsStudio", function() return true end)
r.implementMethod("RunService", "IsServer", function() return not isClient end)
r.implementMethod("RunService", "IsClient", function() return isClient end)
r.implementMethod("ContentProvider", "PreloadAsync", function(_, l) check(#l > 0, "nothing to preload") end)
r.implementMethod("AnimationTrack", "Play", function() end)
local steps = {}
r.implementMethod("RunService", "BindToRenderStep", function(_, _, _, f) table.insert(steps, f) end)
r.implementMethod("RemoteEvent", "FireAllClients", function(i, ...) signalOf(i, "OnClientEvent"):Fire(...) end)
r.implementMethod("Players", "GetPlayers", function() return {} end)
local player, gui, cam = Inst.new("Player"), Inst.new("Folder"), Inst.new("Camera")
gui.Name, gui.Parent, player.Parent = "PlayerGui", player, game:GetService("Players")
game:GetService("Players").LocalPlayer = player
cam.CFrame = CF.new(0, 12, 60)
cam.Parent, workspace.CurrentCamera = workspace, cam
local rays, floorPart = 0, Inst.new("Part")
floorPart.Color = r.Color3.fromRGB(163, 156, 143)
local FLOOR = 3 -- the floor is not at 0, to catch effects that forget it
r.implementMethod("Workspace", "Raycast", function(_, from, dir)
	rays += 1
	if from.Y >= FLOOR and from.Y + dir.Y <= FLOOR then
		return { Position = V3.new(from.X, FLOOR, from.Z), Normal = V3.yAxis, Material = r.Enum.Material.Slate, Instance = floorPart }
	end
	return nil
end)
r.implementMethod("Workspace", "BulkMoveTo", function(_, p, c)
	check(#p == #c, "BulkMoveTo lists")
	for i, q in p do
		q.CFrame = c[i]
	end
end)
r.implementMethod("Model", "GetPivot", function() return CF.new() end)
r.implementMethod("BasePart", "GetPivot", function(p) return p.CFrame end)
local hidden = setmetatable({}, { __mode = "k" })
r.implementProperty("BasePart", "TestHidden", function(p) return hidden[p] or 0 end, function(p, v) hidden[p] = v end)
r.implementMethod("CollectionService", "GetTagged", function() return {} end)
local emits, frameNow, ids = {}, 0, {}
local describe
r.implementMethod("ParticleEmitter", "Emit", function(e, n)
	check(e.Parent and e.Parent.ClassName == "Attachment", "emitter without a place")
	table.insert(emits, describe({ e = e, n = n, f = frameNow }))
end)
local registered = 0
r.implementProperty("Folder", "ChildAdded", function(i) return signalOf(i, "ChildAdded") end)
r.implementMethod("AnimationClipProvider", "RegisterAnimationClip", function() registered += 1 return "rbxassetid://9" .. registered end)
local warned = {}
local env
local loaded = {}
-- two properties that only the real engine can fill get another name here
local function load(s)
	local e = table.clone(env)
	e.script = s
	return luau.load(luau.compile((s.Source:gsub("LocalTransparencyModifier", "TestHidden"):gsub("TransformedWorldCFrame", "TestPose"))), { debugName = s.Name, environment = e })()
end
env = {
	game = game, workspace = workspace, Instance = Inst, Enum = r.Enum, Vector3 = V3, Vector2 = r.Vector2, CFrame = CF, Color3 = r.Color3, UDim = r.UDim, UDim2 = r.UDim2,
	ColorSequence = r.ColorSequence, NumberSequence = r.NumberSequence, NumberSequenceKeypoint = r.NumberSequenceKeypoint, NumberRange = r.NumberRange,
	RaycastParams = { new = function() return {} end }, typeof = typeof, task = require("@lune/task"),
	warn = function(...) table.insert(warned, table.concat({ ... }, " ")) end,
	require = function(m)
		if loaded[m] == nil then
			loaded[m] = load(m) or true
		end
		return loaded[m]
	end,
}
---- the place: folder in ReplicatedStorage, the imported sheets, a Goliath made of bones
local folder = r.deserializeModel(fs.readFile(A[1]))[1]
folder.Parent = game:GetService("ReplicatedStorage")
local pics = folder.Assets.Pictures
local house, bystander = Inst.new("Model"), Inst.new("Part")
house.Name, bystander.Parent, house.Parent = "House", house, workspace
if FLAG ~= "nopics" then
	local fbx = Inst.new("Model")
	fbx.Name = folder.Name
	for _, v in pics:GetChildren() do
		local p = Inst.new("MeshPart")
		p.Name, p.TextureID = "Tex_" .. v.Name, "rbxassetid://pic/" .. v.Name
		p.Parent = fbx
	end
	for n in folder:GetAttribute("MeshNames"):gmatch("[^,]+") do
		local p = Inst.new("MeshPart")
		p.Name, p.Size = n, V3.new(2, 2, 2)
		p.Parent = fbx
	end
	fbx.Parent = house -- imported while a house was selected
	local o = Inst.new("Model")
	o.Name = "Other_VFX"
	local t = Inst.new("MeshPart")
	t.Name, t.TextureID, t.Parent = "Tex_ShockRing", "rbxassetid://pic/wrong", o
	o.Parent = workspace
end
local B = serde.decode("json", fs.readFile(A[2]))
local model, bone, pose = Inst.new("Model"), {}, {}
model.Name = "Boss"
local rootPart = Inst.new("Part")
local PLACE = CF.new(TURN * 0.4, FLOOR, TURN * -0.7) * CF.Angles(0, math.rad(TURN), 0)
rootPart.CFrame = PLACE
rootPart.Name = "Body"
rootPart.Parent = model
for i, n in B.bones do
	local b = Inst.new("Bone")
	b.Name = n
	local p = B.rest[i]
	b.CFrame = CF.new(V3.new(p[1], p[2], p[3]) * SCALE) * CF.Angles(i, 0.3 * i, 0) -- bones may be rolled any way
	b.Parent = rootPart
	bone[n] = i
end
local controller, animator = Inst.new("AnimationController"), Inst.new("Animator")
animator.Parent = controller
controller.Parent = model
model.Parent = workspace
r.implementProperty("Bone", "TestPose", function(b)
	local i = bone[b.Name]
	local q = pose[i]
	if not q then
		return PLACE * b.CFrame
	end
	return PLACE * CF.new(q[1] * SCALE, q[2] * SCALE, q[3] * SCALE, q[4], q[5], q[6], q[7], q[8], q[9], q[10], q[11], q[12]) * CF.Angles(i, 0.3 * i, 0)
end)
local now = {}
r.implementMethod("Animator", "GetPlayingAnimationTracks", function() return now end)
local saves = Inst.new("KeyframeSequence")
saves.Name = "VoidGoliath_Cero"
saves.Parent = game:GetService("ServerStorage")
local wrong = Inst.new("KeyframeSequence")
wrong.Name = "Hexcrawler_Idle"
wrong.Parent = game:GetService("ServerStorage")
load(folder.Server)
if FLAG ~= "nopics" then
	check(folder.Clips:FindFirstChild("Cero") and #folder.Clips:GetChildren() == 1, "saved animation: only this creature's")
	check(house.Parent ~= nil and bystander.Parent == house and #house:GetChildren() == 1, "the map was touched")
	for _, v in pics:GetChildren() do
		check(v.Value == "rbxassetid://pic/" .. v.Name, "picture not linked " .. v.Name)
	end
	check(#folder.Assets.Meshes:GetChildren() == 5, "meshes")
	check(house:FindFirstChild(folder.Name) == nil and workspace:FindFirstChild("Other_VFX") ~= nil, "sheets still in the world")
end
isClient = true
load(folder.Client)
local Engine, Data = env.require(folder.Engine), env.require(folder.Moves)
check(#gui:GetDescendants() > 30, "test buttons")
check(#steps == 2, "render step")
if FLAG ~= "nopics" then
	check(folder.Animations.Cero.AnimationId ~= "", "saved animation was not found")
end
local stood = cam.CFrame
local both = { function(dt)
	steps[2]()
	check(cam.CFrame == stood, "shake left in the camera")
	steps[1](dt)
end }
for i, n in Data.order do
	folder.Animations[n].AnimationId = "rbxassetid://77" .. i
end
---- write what can be seen
local function nums(c)
	return { c:GetComponents() }
end
local function col(c)
	return { c.R, c.G, c.B }
end
local function seqOf(s)
	local o = {}
	for i, k in s.Keypoints do
		o[i] = { k.Time, k.Value, k.Envelope }
	end
	return o
end
local function tex(s)
	return (tostring(s):gsub("rbxassetid://pic/", ""))
end
local function world(a)
	return a.Parent.CFrame * a.CFrame
end
local function seen()
	local o = { parts = {}, decals = {}, beams = {}, lights = {}, rates = {} }
	local w = workspace:FindFirstChild(folder.Name .. "_Live")
	if not w then
		return o, 0
	end
	local n = 0
	for _, d in w:GetDescendants() do
		if d:IsA("BasePart") and d.CFrame.Position.Y < 10000 and d.Transparency < 0.995 then
			local s = d.Size
			check(s.X > 0 and s.Y > 0 and s.Z > 0 and s.X == s.X and math.max(s.X, s.Y, s.Z) < 2048, "size " .. d.Name .. tostring(s))
			local p = d.CFrame.Position
			check(p.X == p.X and p.Magnitude < 1000, "place " .. d.Name .. tostring(p))
			table.insert(o.parts, { d.Name, nums(d.CFrame), { s.X, s.Y, s.Z }, col(d.Color), d.Material.Name, d.Transparency })
			n += 1
		elseif d:IsA("Decal") and d.Transparency < 0.995 then
			table.insert(o.decals, { nums(d.Parent.CFrame), { d.Parent.Size.X, d.Parent.Size.Z }, tex(d.Texture), col(d.Color3), d.Transparency, d.ZIndex })
			n += 1
		elseif d:IsA("Beam") then
			local a, b = world(d.Attachment0), world(d.Attachment1)
			local t = d.Transparency.Keypoints[1].Value
			check(a.X == a.X and b.X == b.X, "beam place")
			if t < 0.995 then
				table.insert(o.beams, { nums(a), nums(b), d.CurveSize0, d.CurveSize1, d.Width0, d.Width1, d.Segments, tex(d.Texture), if d.TextureMode.Name == "Wrap" then d.TextureLength else 0, d.TextureSpeed, col(d.Color.Keypoints[1].Value), t, d.LightEmission, d.LightInfluence, d.ZOffset })
				n += 1
			end
		elseif d:IsA("PointLight") then
			check(d.Range <= 60, "light range")
			local p = world(d.Parent).Position
			table.insert(o.lights, { p.X, p.Y, p.Z, col(d.Color), d.Brightness, d.Range })
		elseif d:IsA("ParticleEmitter") and d.Enabled then
			table.insert(emits, describe({ e = d, n = d.Rate / 60, f = frameNow }))
			n += 1
		end
	end
	return o, n
end
function describe(q)
	local e = q.e
	ids[e] = ids[e] or tostring(e:GetFullName()) .. #emits
	return { id = if e.LockedToPart then ids[e] else nil, f = q.f, n = q.n, cf = nums(world(e.Parent)), tex = tex(e.Texture), grid = e:GetAttribute("Grid") or 0, still = e:GetAttribute("Still") or false, size = seqOf(e.Size), tr = seqOf(e.Transparency), squash = seqOf(e.Squash), color = col(e.Color.Keypoints[1].Value), life = { e.Lifetime.Min, e.Lifetime.Max }, speed = { e.Speed.Min, e.Speed.Max }, spread = e.SpreadAngle.X, drag = e.Drag, acc = { e.Acceleration.X, e.Acceleration.Y, e.Acceleration.Z }, rot = { e.Rotation.Min, e.Rotation.Max }, spin = { e.RotSpeed.Min, e.RotSpeed.Max }, along = e.Orientation.Name == "VelocityParallel", glow = e.LightEmission, lit = e.LightInfluence, z = e.ZOffset }
end
local want = if A[6] and A[6] ~= "" then A[6]:split(",") else Data.order
local quick = A[3] == "-"
for _, name in want do
	local clip = B.clips[name]
	local long = Data.Tracks.clips[name].frames
	local loop = Data.Tracks.clips[name].loop
	table.clear(emits)
	local track = { TimePosition = 0, IsPlaying = true, WeightCurrent = 1, Looped = loop, Stopped = { Once = function() end }, Animation = folder.Animations[name] }
	if FLAG == "noanim" or FLAG == "part" then
		local to = model
		if FLAG == "part" then
			to = rootPart
		end
		signalOf(folder.Remote, "OnClientEvent"):Fire(to, name)
	else
		signalOf(animator, "AnimationPlayed"):Fire(track)
	end
	check(Engine.counts() == 1, name .. " did not start")
	local out, top, parts, slow = {}, 0, 0, 0
	local t0 = os.clock()
	local last = long + 90
	for f = 0, last do
		frameNow = f
		track.TimePosition = (if loop then f % long else math.min(f, long)) / 60
		if f > long and not loop then
			track.IsPlaying = false
		end
		if loop and f > long + 60 then
			track.IsPlaying = false
		end
		if FLAG ~= "noanim" and FLAG ~= "part" then
			pose = clip[math.min(#clip, 1 + (if loop then f % long else f))]
		else
			pose = {}
		end
		local t = os.clock()
		both[1](1 / 60)
		slow = math.max(slow, os.clock() - t)
		if not quick or f % 10 == 0 then
			local o, n = seen()
			o.shown = 1 - (hidden[rootPart] or 0)
			top = math.max(top, n)
			if not quick then
				out[f + 1] = o
			end
		end
	end
	-- after the move nothing may be left behind
	for _ = 1, 700 do
		both[1](1 / 60)
	end
	local _, left = seen()
	local a, b = Engine.counts()
	check(left == 0 and a == 0 and b == 0, `{name} left {left} things, {a} moves, {b} running`)
	local atts = 0
	for _, d in workspace:FindFirstChild(folder.Name .. "_Live"):GetDescendants() do
		if d:IsA("Attachment") or d.Name == "Floor" then
			atts += 1
		end
	end
	check(atts == 0, name .. " left attachments " .. atts)
	check((hidden[rootPart] or 0) == (if name == "Death" and FLAG ~= "part" then 1 else 0), name .. " left the body at " .. tostring(hidden[rootPart]))
	hidden[rootPart] = 0
	local total = 0
	for _, q in emits do
		total += q.n
	end
	print(string.format("%-16s %4d frames  most things at once %3d  particles %5d  bursts %4d  slowest frame %.1f ms", name, long, top, total, #emits, slow * 1000))
	if not quick then
		fs.writeFile(A[3] .. "/" .. name .. ".json", serde.encode("json", { frames = out, bursts = emits, scale = SCALE }))
	end
end
-- behaviour between moves
if not FLAG or FLAG == "" then
	pose = {}
	local function track(name, prio)
		local ends = {}
		return { TimePosition = 0, IsPlaying = true, WeightCurrent = 1, Looped = Data.Tracks.clips[name].loop, Priority = r.Enum.AnimationPriority[prio], Animation = folder.Animations[name], Stopped = { Once = function(_, f) table.insert(ends, f) end }, ends = ends }
	end
	local idle, walk = track("EnragedIdle", "Idle"), track("Walk", "Movement")
	local function run(n)
		for _ = 1, n do
			both[1](1 / 60)
		end
		return select(2, seen())
	end
	local fire = signalOf(animator, "AnimationPlayed")
	now = { idle }
	fire:Fire(idle)
	check(run(20) > 5, "idle shows nothing")
	now = { idle, walk }
	fire:Fire(walk)
	run(20)
	walk.IsPlaying, now = false, { idle }
	for _, f in walk.ends do
		f()
	end
	check(run(30) > 5, "idle did not come back after the walk")
	cam.CFrame = CF.new(3000, 12, 60)
	stood = cam.CFrame
	run(200)
	check(select(2, seen()) == 0, "drawn although far away")
	cam.CFrame = CF.new(0, 12, 60)
	stood = cam.CFrame
	check(run(20) > 5, "not drawn again when near")
	local death = track("Death", "Action")
	fire:Fire(death)
	for i = 1, 269 do
		death.TimePosition = i / 60
		run(1)
	end
	death.IsPlaying = false
	run(700)
	check(select(2, seen()) == 0, "something floats over the vanished body")
	check(hidden[rootPart] == 1, "body came back after Death")
	fire:Fire(track("Flinch", "Action"))
	run(2)
	check((hidden[rootPart] or 0) == 0, "body stays hidden in the next move")
	-- from a server script, with an animation that is only saved: the client has to play it, and only one track is made
	local made, played = 0, 0
	r.implementMethod("Animator", "LoadAnimation", function(_, an) made += 1 return { IsPlaying = false, TimePosition = 0, WeightCurrent = 1, Animation = an, Play = function() played += 1 end, Stop = function() end } end)
	local id = folder.Animations.Cero.AnimationId
	local Play = env.require(folder.Play)
	local got
	signalOf(folder.Remote, "OnClientEvent"):Connect(function(_, _, _, alone) got = alone end)
	isClient, folder.Animations.Cero.AnimationId = false, ""
	Play(model, "Cero", { silent = true })
	check(got == false, "silent still asks for an animation")
	Play(model, "Cero")
	check(got == true, "the client was not asked to play it")
	folder.Animations.Cero.AnimationId = id
	Play(model, "Cero")
	Play(model, "Cero")
	check(got == false and made == 1 and played == 2, `tracks made {made}, played {played}`)
	print("between moves checked")
end
for _, w in warned do
	print("WARN " .. w)
	if not w:find("pictures") then
		fails += 1
	end
end
print(fails == 0 and "ALL GOOD" or fails .. " FAILS", "rays", rays)
process.exit(if fails == 0 then 0 else 1)
