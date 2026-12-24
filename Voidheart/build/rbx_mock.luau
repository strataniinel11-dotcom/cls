-- A small stand-in for the engine, to run the effect scripts without Studio. Checks every property name and value type against Roblox's own class list.
local r = require("@lune/roblox")
local fs = require("@lune/fs")
local luau = require("@lune/luau")
local db = r.getReflectionDatabase()
local M = { now = 100, emits = {}, warnings = {}, tracks = {}, rays = 0, count = 0, moved = 0 }
local V3, CF = r.Vector3, r.CFrame

local Signal = {}
Signal.__index = Signal
function Signal.new() return setmetatable({ list = {} }, Signal) end
function Signal:Connect(f) local c = { f = f }; c.Disconnect = function() local i = table.find(self.list, c); if i then table.remove(self.list, i) end end; table.insert(self.list, c); return c end
function Signal:Once(f) local c; c = self:Connect(function(...) c.Disconnect(); f(...) end); return c end
function Signal:Fire(...) for _, c in table.clone(self.list) do c.f(...) end end
M.Signal = Signal

local cache = {}
local function info(class, key)
	local id = class .. "." .. key
	if cache[id] == nil then
		local k, found = class, false
		while k do local c = db:GetClass(k); if not c then break end; if c.Properties[key] then found = c.Properties[key]; break end; k = c.Superclass end
		cache[id] = found
	end
	return cache[id]
end
local function default(class, key) local k = class; while k do local c = db:GetClass(k); if not c then return nil end; local d = c.DefaultProperties[key]; if d ~= nil then return d end; k = c.Superclass end; return nil end
local function isA(class, want) local k = class; while k do if k == want then return true end; local c = db:GetClass(k); k = c and c.Superclass end; return false end
local EVENTS = { AnimationPlayed = 1, Destroying = 1, DescendantAdded = 1, Activated = 1, PreRender = 1, PreSimulation = 1 }
local Methods, Inst = {}, {}
local FORCE = { Size = true, Position = true, CFrame = true, WorldPosition = true, WorldCFrame = true, Text = true }
Inst.__index = function(self, key)
	local raw = rawget(self, "_p")
	if raw[key] ~= nil then return raw[key] end
	if Methods[key] then return Methods[key] end
	if EVENTS[key] then raw[key] = Signal.new(); return raw[key] end
	local class = raw.ClassName
	if key == "Parent" then return nil end
	if isA(class, "BasePart") then if key == "Position" then return (raw.CFrame or CF.new()).Position elseif key == "CFrame" then return CF.new() end end
	if class == "Attachment" and key == "CFrame" then return CF.new() end
	local p = info(class, key)
	if not p then for _, c in rawget(self, "_c") do if c.Name == key then return c end end; error(`{key} is not a valid member of {class}`, 2) end
	return default(class, key)
end
Inst.__newindex = function(self, key, v)
	local raw = rawget(self, "_p")
	if raw.dead and (key == "Parent" or key == "CFrame") then error(`{raw.Name}: set {key} after Destroy`, 2) end
	if key == "Parent" then
		local old = raw.Parent
		if old then local c = rawget(old, "_c"); table.remove(c, table.find(c, self)) end
		raw.Parent = v
		if v then table.insert(rawget(v, "_c"), self); if M.workspace then local a = v; while a do if a == M.workspace or a == M.rs then a.DescendantAdded:Fire(self); break end; a = rawget(a, "_p").Parent end end end
		return
	end
	local class = raw.ClassName
	local p = info(class, key)
	if not p then error(`{key} is not a valid member of {class}`, 2) end
	local t = tostring(p.Datatype)
	local got = typeof(v)
	local want = ({ Bool = "boolean", Float32 = "number", Float64 = "number", Int32 = "number", Int64 = "number", String = "string", ContentId = "string" })[t] or t
	if string.sub(t, 1, 5) == "Enum." then want = "EnumItem"; if tostring(v.EnumType) ~= t and `Enum.{tostring(v.EnumType)}` ~= t then error(`{class}.{key} wants {t}, got {tostring(v)}`, 2) end end
	if want == "Color3" and got == "Color3" and key == "Color" then if v.R > 1 or v.R ~= v.R then error("bad colour", 2) end end
	if want == "Ref" then want = got end
	if got ~= want then error(`{class}.{key} wants {want}, got {got} {tostring(v)}`, 2) end
	if got == "number" and (v ~= v or math.abs(v) == math.huge) then error(`{class}.{key} is {v}`, 2) end
	if got == "Vector3" and (v.X ~= v.X or v.Y ~= v.Y or v.Z ~= v.Z) then error(`{class}.{key} is not a number`, 2) end
	if got == "CFrame" and v.Position.X ~= v.Position.X then error(`{class}.{key} is not a number`, 2) end
	if class == "Attachment" and key == "WorldPosition" then raw.CFrame = CF.new(v) end
	if isA(class, "BasePart") and key == "Position" then raw.CFrame = CF.new(v) end
	raw[key] = v
end
Inst.__tostring = function(s) return s.Name end
local function new(class) if not db:GetClass(class) then error("no class " .. class) end; M.count += 1; return setmetatable({ _p = { ClassName = class, Name = class }, _c = {}, _a = {} }, Inst) end
M.new = new
local function each(self, f) for _, c in rawget(self, "_c") do local x = f(c); if x then return x end; x = each(c, f); if x then return x end end; return nil end
function Methods:IsA(c) return isA(self.ClassName, c) end
function Methods:GetChildren() return table.clone(rawget(self, "_c")) end
function Methods:GetDescendants() local o = {}; each(self, function(c) table.insert(o, c) return nil end); return o end
function Methods:QueryDescendants(q) local o = {}; each(self, function(c) if c:IsA(q) then table.insert(o, c) end return nil end); return o end
function Methods:FindFirstChild(n, deep) if deep then return each(self, function(c) return c.Name == n and c or nil end) end; for _, c in rawget(self, "_c") do if c.Name == n then return c end end; return nil end
function Methods:WaitForChild(n) return self:FindFirstChild(n) or error("no child " .. n) end
function Methods:FindFirstChildWhichIsA(n, deep) for _, c in rawget(self, "_c") do if c:IsA(n) then return c end; if deep then local x = c:FindFirstChildWhichIsA(n, true); if x then return x end end end; return nil end
function Methods:FindFirstAncestorOfClass(n) local a = self.Parent; while a do if a.ClassName == n then return a end; a = a.Parent end; return nil end
function Methods:IsDescendantOf(x) local a = self.Parent; while a do if a == x then return true end; a = a.Parent end; return false end
function Methods:GetAttribute(k) return rawget(self, "_a")[k] end
function Methods:Destroy() if rawget(self, "_p").dead then return end; for _, c in self:GetChildren() do c:Destroy() end; if self.Parent then self.Parent = nil end; rawget(self, "_p").dead = true; M.count -= 1 end
function Methods:Clone() local n = new(self.ClassName); for k, v in rawget(self, "_p") do if k ~= "Parent" and k ~= "ClassName" and getmetatable(v) ~= Signal then rawget(n, "_p")[k] = v end end; for k, v in rawget(self, "_a") do rawget(n, "_a")[k] = v end; for _, c in rawget(self, "_c") do c:Clone().Parent = n end; return n end
function Methods:GetPivot() return rawget(self, "_p").pivot or CF.new() end
function Methods:PivotTo(c) local d = c * self:GetPivot():Inverse(); rawget(self, "_p").pivot = c; for _, x in self:GetDescendants() do if x:IsA("BasePart") then x.CFrame = d * x.CFrame elseif x:IsA("Bone") then local q = rawget(x, "_p"); q.WorldCFrame, q.TransformedWorldCFrame = d * q.WorldCFrame, d * q.TransformedWorldCFrame end end end
function Methods:Emit(n) assert(self:IsA("ParticleEmitter") and n >= 1 and n % 1 == 0, "Emit wants a whole number"); local at = self.Parent; table.insert(M.emits, { t = M.now, n = n, cf = at.CFrame, e = self:Clone() }); M.count -= 1 end
function Methods:Raycast(from, d) M.rays += 1; if M.floorY == nil or from.Y < M.floorY or from.Y + d.Y > M.floorY then return nil end; return { Position = V3.new(from.X, M.floorY, from.Z), Instance = M.floor, Material = r.Enum.Material.Slate } end
function Methods:BulkMoveTo(p, f, mode) assert(#p == #f); M.moved = math.max(M.moved, #p); for i, x in p do if rawget(x, "_p").dead then error("moved a destroyed part") end; x.CFrame = f[i] end end
function Methods:BindToRenderStep(_, _, f) M.camStep = f end
function Methods:IsLoaded() return true end
function Methods:PreloadAsync(l) for _, x in l do assert(type(x) == "string") end end
function Methods:IsStudio() return true end
function Methods:GetPlayers() return {} end
function Methods:GetPlayingAnimationTracks() return {} end
function Methods:LoadAnimation(a) local t = { Name = a.Name, Animation = a, TimePosition = 0, IsPlaying = false, Speed = 1, Length = M.trackLong or 99, Looped = false }; t.Play = function() t.IsPlaying = true; self.AnimationPlayed:Fire(t) end; t.Stop = function() t.IsPlaying = false end; table.insert(M.tracks, t); return t end
function Methods:Create() return { Play = function() end } end

local game = new("DataModel")
local services = {}
for _, n in { "Workspace", "Players", "ReplicatedStorage", "RunService", "Lighting", "TweenService", "ContentProvider" } do local s = new(n); s.Name = n; s.Parent = game; services[n] = s end
function Methods:GetService(n) return services[n] or error("no service " .. n) end
M.game, M.workspace, M.rs = game, services.Workspace, services.ReplicatedStorage
local cam = new("Camera"); cam.CFrame = CF.new(0, 10, 40); cam.Parent = M.workspace; rawget(M.workspace, "_p").CurrentCamera = cam
local me = new("Player"); me.Name = "Me"; me.Parent = services.Players; rawget(services.Players, "_p").LocalPlayer = me; local pg = new("PlayerGui"); pg.Name = "PlayerGui"; pg.Parent = me; M.gui = pg
M.floor = new("Part"); M.floor.Name = "Floor"; M.floor.Color = r.Color3.new(0.72, 0.73, 0.75); M.floor.Parent = M.workspace; M.floorY = 0

local seed = 12345
local Rng = {}
Rng.__index = Rng
function Rng:NextNumber() seed = (seed * 16807) % 2147483647; return seed / 2147483647 end
function Rng:NextUnitVector() local z, a = self:NextNumber() * 2 - 1, self:NextNumber() * 6.283; local q = math.sqrt(1 - z * z); return V3.new(q * math.cos(a), z, q * math.sin(a)) end
function M.seed(n) seed = n end
local later = {}
local env = { game = game, workspace = M.workspace, Instance = { new = new }, Random = { new = function() return setmetatable({}, Rng) end }, warn = function(...) table.insert(M.warnings, table.concat({ ... }, " ")) end, task = { spawn = function(f) f() end, delay = function(t, f) table.insert(later, { M.now + t, f }) end } }
for _, n in { "Vector3", "Vector2", "CFrame", "Color3", "UDim", "UDim2", "NumberRange", "NumberSequence", "NumberSequenceKeypoint", "ColorSequence", "Enum" } do env[n] = r[n] end
env.RaycastParams = { new = function() return {} end }
env.TweenInfo = { new = function() return {} end }
env.os = { clock = function() return M.now end }
-- the package, as it comes out of the .rbxm
local loaded = {}
local function copy(x, parent) local n = new(x.ClassName); n.Name = x.Name; for k, v in x:GetAttributes() do rawget(n, "_a")[k] = v end
	for _, k in { "Texture", "Enabled", "Drag", "Acceleration", "Lifetime", "Speed", "SpreadAngle", "Size", "Transparency", "Color", "Brightness", "LightInfluence", "LightEmission", "Orientation", "FlipbookLayout", "FlipbookMode", "Rotation", "RotSpeed", "EmissionDirection", "Rate", "Source" } do local ok, v = pcall(function() return x[k] end); if ok and v ~= nil and info(x.ClassName, k) then rawget(n, "_p")[k] = v end end
	n.Parent = parent; for _, c in x:GetChildren() do copy(c, n) end; return n end
function M.install() local m = r.deserializeModel(fs.readFile("roblox/Voidheart_VFX_Scripts.rbxm"))[1]; M.pack = copy(m, M.rs); return M.pack end
function M.run(s) local e = table.clone(env); e.script = s; e.require = function(q) if loaded[q] == nil then loaded[q] = M.run(q) end; return loaded[q] end; local f = luau.load(s.Source, { debugName = s.Name, environment = e, injectGlobals = true }); return f() end
M.require = function(s) if loaded[s] == nil then loaded[s] = M.run(s) end; return loaded[s] end
function M.step(dt) M.now += dt; for _, t in M.tracks do if t.IsPlaying then t.TimePosition += dt * t.Speed; if t.TimePosition >= t.Length then if t.Looped then t.TimePosition %= t.Length else t.IsPlaying = false end end end end; services.RunService.PreSimulation:Fire(dt); services.RunService.PreRender:Fire(dt); if M.camStep then M.camStep() end; for i = #later, 1, -1 do if later[i][1] <= M.now then later[i][2](); table.remove(later, i) end end end

-- the two imports. The effect pack is turned and scaled on purpose: the scripts have to find out by themselves
local PARTS = { Voidheart_Eyes = { 0, 14.653, 4.808 }, Voidheart_Jaw = { 0, 13.164, 4.35 }, Voidheart_LeftArm = { 4.874, 8.49, 0.632 }, Voidheart_LeftCuff = { 6.054, 7.473, 0.611 }, Voidheart_LeftLeg = { 2.201, 3.89, -0.01 }, Voidheart_Mane = { 0.025, 13.603, 0.26 }, Voidheart_Mask = { 0, 14.921, 4.338 }, Voidheart_RightArm = { -4.874, 8.49, 0.632 }, Voidheart_RightCuff = { -6.054, 7.473, 0.611 }, Voidheart_RightLeg = { -2.201, 3.89, -0.01 }, Voidheart_Torso = { 0, 11.139, 1.037 } }
function M.boss(base, k)
	local m = new("Model"); m.Name = "Voidheart"; rawget(m, "_p").pivot = base
	for n, p in PARTS do local x = new("MeshPart"); x.Name = n; x.CFrame = base * CF.new(V3.new(p[1], p[2], p[3]) * k) * CF.Angles(0, math.pi, 0); x.Size = V3.new(2, 2, 2) * k; x.Parent = m end
	for _, n in { "Head", "Chest", "LeftUpperArm", "RightUpperArm" } do local b = new("Bone"); b.Name = n; rawget(b, "_p").WorldCFrame = base * CF.new(0, 13 * k, 0); rawget(b, "_p").TransformedWorldCFrame = base * CF.new(0, 13 * k, 0); b.Parent = m:FindFirstChild("Voidheart_Torso") end
	local h = new("AnimationController"); h.Parent = m; local a = new("Animator"); a.Parent = h; m.Parent = M.workspace; return m
end
function M.pack3d(base, k, skin)
	local m = new("Model"); m.Name = "Voidheart_VFX"
	local function mesh(n, p, size) local x = new("MeshPart"); x.Name = n; x.CFrame = base * CF.new(V3.new(p[1], p[2], p[3]) * k); x.Size = V3.new(size[1], size[2], size[3]) * k; if skin == false then x.TextureID = "" else x.TextureID = "id:" .. (n:gsub("Tex_", "")) end; x.Parent = m; return x end
	mesh("RefO", { 0, 0, 0 }, { .2, .2, .2 }); mesh("RefX", { 8, 0, 0 }, { .2, .2, .2 }); mesh("RefZ", { 0, 0, 8 }, { .2, .2, .2 })
	mesh("MaskLeft", { .774, 14.921, 4.338 }, { 1.75, 3.43, 2.28 }); mesh("MaskRight", { -.726, 14.921, 4.338 }, { 1.85, 3.43, 2.28 })
	mesh("MaskLeftInside", { .774, 14.921, 4.338 }, { 1.75, 3.43, 2.28 }); mesh("MaskRightInside", { -.726, 14.921, 4.338 }, { 1.85, 3.43, 2.28 })
	for i = 1, 3 do mesh("Rock" .. i, { -9 + i * 3, 1, -14 }, { 2, 1.72, 1.44 }); mesh("Slab" .. i, { i * 3, .7, -14 }, { 1.15, 1.2, 1.15 }) end
	for _, f in fs.readDir("roblox/textures") do local n = f:gsub("%.png", ""); if n ~= "Stone" then mesh("Tex_" .. n, { 0, 2, -18 }, { 2, 2, .05 }) end end
	m.Parent = M.rs; return m
end
return M
