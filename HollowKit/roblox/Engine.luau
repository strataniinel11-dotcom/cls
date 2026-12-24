--[[
	Draws the effects of one creature on this player's screen.
	Moves.luau says what happens on which frame. This file knows how to draw it: dust, stones, cracks, tears, beams.
	You do not need to change anything in here. Looks live in Assets, timing lives in Moves.
]]
local CollectionService = game:GetService("CollectionService")
local Lighting = game:GetService("Lighting")
local Players = game:GetService("Players")
local RunService = game:GetService("RunService")

local Folder = script.Parent
local Assets = Folder:WaitForChild("Assets")
local Particles = Assets:WaitForChild("Particles")
local Pictures = Assets:WaitForChild("Pictures")
local Meshes = Assets:WaitForChild("Meshes")

local Engine = {}
local TAU = math.pi * 2
local AWAY = CFrame.new(0, 20000, 0) -- up, because the engine deletes parts that are far below the map

---------------------------------------------------------------- small maths
local function cl(x: number, a: number?, b: number?): number
	return math.clamp(x, a or 0, b or 1)
end
local function ss(a: number, b: number, x: number): number
	local u = math.clamp((x - a) / (b - a), 0, 1)
	return u * u * (3 - 2 * u)
end
local function eo(u: number): number
	return 1 - (1 - math.clamp(u, 0, 1)) ^ 3
end
local function mix(a: number, b: number, u: number): number
	return a + (b - a) * u
end
-- a random-looking number from 0 to 1 that is the same for every player
local function rnd(n: number): number
	local v = math.sin(n * 127.1 + 311.7) * 43758.5453
	return v - math.floor(v)
end
-- smooth curve through {frame, value} pairs
local function curve(list: { { number } }, x: number): number
	if x <= list[1][1] then
		return list[1][2]
	end
	for i = 2, #list do
		if x < list[i][1] then
			return mix(list[i - 1][2], list[i][2], ss(list[i - 1][1], list[i][1], x))
		end
	end
	return list[#list][2]
end
Engine.cl, Engine.ss, Engine.eo, Engine.mix, Engine.rnd, Engine.curve = cl, ss, eo, mix, rnd, curve

---------------------------------------------------------------- settings, pictures, meshes
local function setting(name: string, default: any): any
	local v = Folder:GetAttribute(name)
	if v == nil then
		return default
	end
	return v
end
Engine.setting = setting

local function picture(name: string): string?
	local v = Pictures:FindFirstChild(name)
	if v and v.Value ~= "" then
		return v.Value
	end
	return nil
end
Engine.picture = picture

local GRID = {
	[2] = Enum.ParticleFlipbookLayout.Grid2x2,
	[4] = Enum.ParticleFlipbookLayout.Grid4x4,
	[8] = Enum.ParticleFlipbookLayout.Grid8x8,
}

---------------------------------------------------------------- the world the effects live in
local world: Folder? = nil
local holder: Part? = nil
local function stage(): (Folder, Part)
	if world and holder and world.Parent and holder.Parent then
		return world, holder
	end
	local w = Instance.new("Folder")
	w.Name = Folder.Name .. "_Live"
	local h = Instance.new("Part")
	h.Name = "Points"
	h.Anchored, h.CanCollide, h.CanQuery, h.CanTouch, h.CastShadow = true, false, false, false, false
	h.Transparency = 1
	h.Size = Vector3.new(1, 1, 1)
	h.CFrame = CFrame.identity
	h.Parent = w
	w.Parent = workspace
	world, holder = w, h
	return w, h
end

-- everything that keeps moving after it was started: step(age in frames) returns false when it is done
type Live = { age: number, step: (number) -> boolean?, stop: (() -> ())? }
local live: { Live } = {}
local function run(step: (number) -> boolean?, stop: (() -> ())?): Live
	local item = { age = 0, step = step, stop = stop }
	table.insert(live, item)
	return item
end
-- all parts are moved together at the end of the frame
local moves: { [BasePart]: CFrame } = {}
local function place(p: BasePart, cf: CFrame)
	moves[p] = cf
end

-- parts are used again instead of being made new
local pool: { [string]: { BasePart } } = {}
local function take(kind: string): BasePart
	local list = pool[kind]
	local p = list and table.remove(list)
	if p and p.Parent then
		return p
	end
	local w = stage()
	local mesh = Meshes:FindFirstChild(kind)
	local new: BasePart
	if mesh then
		new = mesh:Clone()
		for _, d in new:GetDescendants() do
			if d:IsA("SurfaceAppearance") then
				d:Destroy()
			end
		end
		if new:IsA("MeshPart") then
			new.TextureID = ""
		end
	else
		local q = Instance.new(if kind == "StonePlate" then "WedgePart" else "Part")
		if q:IsA("Part") then
			q.Shape = if kind == "Ball" then Enum.PartType.Ball elseif kind == "Tube" then Enum.PartType.Cylinder else Enum.PartType.Block
		end
		q.TopSurface, q.BottomSurface = Enum.SurfaceType.Smooth, Enum.SurfaceType.Smooth
		new = q
	end
	new.Name = kind
	new.Anchored, new.CanCollide, new.CanQuery, new.CanTouch, new.Massless = true, false, false, false, true
	new.CFrame = AWAY
	new.Parent = w
	return new
end
local function give(p: BasePart)
	if not p.Parent then
		return
	end
	moves[p] = AWAY
	p.Transparency = 0
	pool[p.Name] = pool[p.Name] or {}
	table.insert(pool[p.Name], p)
end

local function point(cf: CFrame): Attachment
	local _, h = stage()
	local a = Instance.new("Attachment")
	a.CFrame = cf -- the holder sits at the world origin, so this is a world position
	a.Parent = h
	return a
end

-- a frame at p whose Y axis points along dir
local function along(p: Vector3, dir: Vector3): CFrame
	local y = if dir.Magnitude > 1e-4 then dir.Unit else Vector3.yAxis
	local r = if math.abs(y.Y) > 0.99 then Vector3.xAxis else y:Cross(Vector3.yAxis).Unit
	return CFrame.fromMatrix(p, r, y)
end
-- a frame at p whose X axis points along dir
local function ahead(p: Vector3, dir: Vector3): CFrame
	local x = if dir.Magnitude > 1e-4 then dir.Unit else Vector3.xAxis
	local z = if math.abs(x.Y) > 0.99 then Vector3.zAxis else x:Cross(Vector3.yAxis).Unit
	return CFrame.fromMatrix(p, x, z:Cross(x).Unit, z)
end

---------------------------------------------------------------- one creature that is playing one move
local Play = {}
Play.__index = Play
Engine.Play = Play

-- Where the creature stands. Read from the rest position of its bones, so the way it was imported does not matter.
local function restFrame(b: Instance): CFrame?
	local cf = (b :: Bone).CFrame
	local p = b.Parent
	while p and p:IsA("Bone") do
		cf = p.CFrame * cf
		p = p.Parent
	end
	if p and p:IsA("BasePart") then
		return p.CFrame * cf
	end
	return nil
end
Engine.restFrame = restFrame
local bones: { [Instance]: { [string]: Bone } } = setmetatable({}, { __mode = "k" }) :: any
local function boneOf(model: Instance, name: string): Bone?
	local list = bones[model]
	if not list or (list[name] and not list[name]:IsDescendantOf(model)) or not next(list) then
		list = {}
		for _, d in model:GetDescendants() do
			if d:IsA("Bone") then
				list[d.Name] = d
			end
		end
		bones[model] = list
	end
	return list[name]
end
function Engine.base(model: Instance, rig: any): (CFrame, number)
	if model:IsA("Model") then
		local L, R = boneOf(model, rig.left), boneOf(model, rig.right)
		local a, b = L and restFrame(L), R and restFrame(R)
		if a and b and (a.Position - b.Position).Magnitude > 1e-3 then
			local left = a.Position - b.Position
			local s = left.Magnitude / rig.apart
			left = (left * Vector3.new(1, 0, 1)).Unit
			local front = left:Cross(Vector3.yAxis).Unit
			local mid = (a.Position + b.Position) / 2
			local foot = mid - Vector3.yAxis * rig.high * s - front * (rig.ahead or 0) * s
			return CFrame.fromMatrix(foot, -left, Vector3.yAxis), s
		end
		local cf, size = model:GetBoundingBox()
		local pivot = model:GetPivot()
		return CFrame.new(cf.Position - Vector3.yAxis * size.Y / 2) * pivot.Rotation, size.Y / rig.tall
	end
	return (model :: BasePart).CFrame, 1
end

-- studs to its left, up, ahead -> a place in the world
function Play:at(x: number, y: number, z: number): Vector3
	return self.frame:PointToWorldSpace(Vector3.new(-x, y, -z) * self.s)
end
function Play:dir(x: number, y: number, z: number): Vector3
	return self.frame:VectorToWorldSpace(Vector3.new(-x, y, -z))
end
-- where a point of the face is on this frame (from Tracks.luau, the same data the clip was made from)
function Play:face(name: string, f: number?): Vector3
	local t = self.track
	local list = t and t[name]
	if not list then
		return Vector3.new(0, 22, 3)
	end
	local u = math.clamp((f or self.f) / t.step, 0, #list / 3 - 1)
	local i = math.min(math.floor(u), #list / 3 - 2)
	local k, a, b = u - i, i * 3, i * 3 + 3
	return Vector3.new(mix(list[a + 1], list[b + 1], k), mix(list[a + 2], list[b + 2], k), mix(list[a + 3], list[b + 3], k))
end
--[[ The same point on the real model: it follows the head bone, so it also fits when animations blend.
	Without a rigged model it comes from Tracks.luau ]]
function Play:spot(name: string, f: number?): Vector3
	local rest = self.data.Rig.points[name]
	local head = self.model and boneOf(self.model, self.data.Rig.head)
	local cf = head and restFrame(head)
	if rest and cf then
		return (head :: any).TransformedWorldCFrame:PointToWorldSpace(cf:PointToObjectSpace(self:at(rest.X, rest.Y, rest.Z)))
	end
	local p = self:face(name, f)
	return self:at(p.X, p.Y, p.Z)
end
-- how far the body has walked inside the clip
function Play:travel(): Vector3
	local root = self.model and boneOf(self.model, self.data.Rig.root)
	local cf = root and restFrame(root)
	if cf then
		return ((root :: any).TransformedWorldCFrame.Position - cf.Position) * Vector3.new(1, 0, 1)
	end
	return Vector3.zero
end
function Play:v(p: Vector3): Vector3
	return self:at(p.X, p.Y, p.Z)
end
function Play:bone(name: string): Vector3?
	local b = self.model and boneOf(self.model, name)
	return b and (b :: any).TransformedWorldCFrame.Position or nil
end

-- the floor under a point: place, slope, material and colour, so stones and dust match your map
local SOFT = { [Enum.Material.Grass] = true, [Enum.Material.LeafyGrass] = true, [Enum.Material.Ground] = true, [Enum.Material.Mud] = true, [Enum.Material.Sand] = true, [Enum.Material.Snow] = true }
function Play:ground(x: number, z: number): (Vector3, Vector3, Enum.Material, Color3)
	local top = self:at(x, 6, z)
	local hit = workspace:Raycast(top, Vector3.new(0, -26 * self.s, 0), self.ray)
	if hit then
		local c = Color3.fromRGB(150, 146, 138)
		if hit.Instance:IsA("Terrain") then
			pcall(function()
				c = hit.Instance:GetMaterialColor(hit.Material)
			end)
		elseif hit.Instance:IsA("BasePart") then
			c = hit.Instance.Color
		end
		return hit.Position, hit.Normal, hit.Material, c
	end
	return self:at(x, 0, z), Vector3.yAxis, Enum.Material.Slate, Color3.fromRGB(150, 146, 138)
end

---------------------------------------------------------------- particles
local function times(seq: NumberSequence, k: number): NumberSequence
	local out = {}
	for i, p in seq.Keypoints do
		out[i] = NumberSequenceKeypoint.new(p.Time, p.Value * k, p.Envelope * k)
	end
	return NumberSequence.new(out)
end
local function fade(seq: NumberSequence, a: number): NumberSequence
	local out = {}
	for i, p in seq.Keypoints do
		out[i] = NumberSequenceKeypoint.new(p.Time, cl(1 - (1 - p.Value) * a), p.Envelope)
	end
	return NumberSequence.new(out)
end
local function dress(e: ParticleEmitter)
	local pic = picture(e:GetAttribute("Picture") or "")
	if pic then
		e.Texture = pic
		local g = GRID[e:GetAttribute("Grid") or 0]
		if g then
			e.FlipbookLayout = g
			e.FlipbookMode = if e:GetAttribute("Still") then Enum.ParticleFlipbookMode.Loop else Enum.ParticleFlipbookMode.OneShot
		end
	end
end
-- o: size, speed, life (seconds), color, alpha, spread
function Play:emitter(name: string, cf: CFrame, o: any?): (ParticleEmitter, Attachment)
	local a = point(cf)
	local e = (Particles:FindFirstChild(name) :: ParticleEmitter):Clone()
	local s = self.s
	o = o or {}
	e.Enabled = false
	dress(e)
	e.Size = times(e.Size, (o.size or 1) * s)
	if o.speed then
		e.Speed = NumberRange.new(o.speed * 0.55 * s, o.speed * 1.35 * s)
	else
		e.Speed = NumberRange.new(e.Speed.Min * s, e.Speed.Max * s)
	end
	e.Acceleration *= s
	if o.life then
		e.Lifetime = NumberRange.new(o.life * 0.75, o.life * 1.1)
	end
	if o.color then
		e.Color = ColorSequence.new(o.color)
	end
	if o.alpha then
		e.Transparency = fade(e.Transparency, o.alpha)
	end
	if o.spread then
		e.SpreadAngle = Vector2.new(o.spread, o.spread)
	end
	e.Parent = a
	return e, a
end
function Play:puff(name: string, p: Vector3, dir: Vector3, n: number, o: any?)
	local e, a = self:emitter(name, along(p, dir), o)
	e:Emit(math.max(1, math.floor(n * self.quality + 0.5)))
	local wait = e.Lifetime.Max * 60 + 6
	run(function(t)
		return t < wait
	end, function()
		a:Destroy()
	end)
end
-- dust that is thrown outward in a ring. The colour comes from the floor
local PALE = Color3.fromRGB(214, 208, 196)
function Play:dust(x: number, z: number, n: number, R: number, speed: number, size: number, o: any?)
	o = o or {}
	local p, _, _, c = self:ground(x, z)
	local k = math.clamp(math.ceil(n / 3), 4, 9)
	local up = o.up or 0.12
	for i = 1, k do
		local a = (i + 0.7 * rnd(i + self.f)) / k * TAU
		local d = Vector3.new(math.cos(a), up, math.sin(a))
		self:puff("Dust", p + Vector3.new(d.X, 0, d.Z) * R * self.s * (0.7 + 0.5 * rnd(i * 3)) + Vector3.yAxis * size * 0.3 * self.s, d, n / k, {
			size = size, speed = speed * d.Magnitude, life = (o.life or 62) / 60, color = c:Lerp(PALE, 0.55), alpha = o.alpha, spread = 110 / k,
		})
	end
end
function Play:sparks(p: Vector3, dir: Vector3, n: number, speed: number, color: Color3?, spread: number?)
	self:puff("Sparks", p, dir, n, { speed = speed, color = color, spread = spread or 70 })
end
function Play:flash(p: Vector3, size: number, color: Color3, light: number?)
	self:puff("Impact", p, Vector3.yAxis, 1, { size = size, color = color })
	if light then
		local a = point(CFrame.new(p))
		local l = Instance.new("PointLight")
		l.Color, l.Range, l.Shadows = color, math.min(60, size * 7 * self.s), false
		l.Parent = a
		run(function(t)
			l.Brightness = light * (1 - t / 12)
			return t < 12
		end, function()
			a:Destroy()
		end)
	end
end

---------------------------------------------------------------- stones
function Play:stone(p0: Vector3, v: Vector3, size: number, o: any)
	local part = take("StoneShard")
	part.Material, part.Color = o.material, o.color
	part.Size = Vector3.new(size * (0.8 + 0.5 * rnd(size * 91)), size * 0.85, size * (0.8 + 0.5 * rnd(size * 57)))
	part.CastShadow = size > 0.7
	local g, floor, life = (o.g or 62) * self.s, o.floor + size * 0.3, o.life or 90
	local spin = Vector3.new(rnd(size * 13) - 0.5, rnd(size * 29) - 0.5, rnd(size * 41) - 0.5) * 16
	local p, turn, down = p0, CFrame.Angles(size * 9, size * 5, 0), false
	local last = 0
	run(function(t)
		local dt = (t - last) / 60
		last = t
		if not down then
			v -= Vector3.yAxis * g * dt
			p += v * dt
			turn *= CFrame.Angles(spin.X * dt, spin.Y * dt, spin.Z * dt)
			if p.Y < floor and v.Y < 0 then
				p = Vector3.new(p.X, floor, p.Z)
				if v.Y < -9 * self.s then
					v = Vector3.new(v.X * 0.45, -v.Y * 0.24, v.Z * 0.45)
					spin *= 0.4
				else
					down = true
				end
			end
		end
		local sink = ss(life - 24, life, t) * size * 1.2
		place(part, CFrame.new(p - Vector3.yAxis * sink) * turn)
		return t < life
	end, function()
		give(part)
	end)
end
-- pieces that fly from a point in the air: broken mask, crumbs under a rising foot
function Play:chips(p: Vector3, n: number, speed: number, size: number, color: Color3, dir: Vector3, o: any?)
	o = o or {}
	local floor = p - Vector3.yAxis * 30 * self.s
	local hit = workspace:Raycast(p, Vector3.new(0, -60 * self.s, 0), self.ray)
	floor = if hit then hit.Position else self:at(0, 0, 0)
	for i = 1, math.max(1, math.floor(n * self.quality)) do
		local j = i * 7 + self.f
		local v = Vector3.new(rnd(j) - 0.5, rnd(j + 1) - 0.2, rnd(j + 2) - 0.5) * speed * (0.5 + 0.9 * rnd(j + 3)) + dir
		self:stone(p + Vector3.new(rnd(j + 4) - 0.5, rnd(j + 5) - 0.5, rnd(j + 6) - 0.5) * (o.R or 1) * self.s, v * self.s, math.max(0.12, size * (0.4 + 1.2 * rnd(j + 8) ^ 2) * self.s), {
			material = o.material or Enum.Material.SmoothPlastic, color = color, floor = floor.Y, life = o.life or 80, g = o.g,
		})
	end
end
function Play:rocks(x: number, z: number, n: number, speed: number, size: number, o: any?)
	o = o or {}
	local p, _, m, c = self:ground(x, z)
	if SOFT[m] then
		m = Enum.Material.Slate
		c = c:Lerp(Color3.fromRGB(110, 104, 96), 0.7)
	end
	local s = self.s
	for i = 1, math.max(1, math.floor(n * self.quality)) do
		local a, q = rnd(i * 9 + self.f) * TAU, 0.35 + rnd(i * 3 + self.f)
		local out = Vector3.new(math.cos(a), 0, math.sin(a))
		local v = out * speed * q * 0.55 + Vector3.yAxis * (o.up or 1) * speed * (0.4 + 0.7 * rnd(i * 11 + self.f))
		local big = size * 1.6 * (0.3 + 1.1 * rnd(i * 13 + self.f) ^ 2.2) * s
		self:stone(p + out * (o.R or 1) * s * (0.4 + 0.8 * rnd(i + 77)) + Vector3.yAxis * 0.3, v * s, math.max(0.15, big), {
			material = m, color = c:Lerp(Color3.new(), 0.12 + 0.25 * rnd(i * 5)), floor = p.Y, life = 74 + 30 * rnd(i), g = o.g,
		})
	end
end
-- slabs of ground that stand up around a hit and sink back
function Play:plates(x: number, z: number, n: number, R: number, h: number, seed: number, last: number)
	local p, _, m, c = self:ground(x, z)
	if SOFT[m] then
		m = Enum.Material.Slate
		c = c:Lerp(Color3.fromRGB(120, 114, 104), 0.6)
	end
	local s, list = self.s, {}
	local mesh = Meshes:FindFirstChild("StonePlate") ~= nil
	for i = 0, n - 1 do
		local a, k = (i + 0.6 * rnd(seed + i)) / n * TAU, 0.65 + 0.7 * rnd(seed + i * 5)
		for j = 0, 1 do
			local small = if j == 1 then 0.55 else 1
			local b = a + j * (0.5 + 0.2 * rnd(i)) * TAU / n
			local r = R * (0.8 + 0.3 * rnd(seed + i * 3)) + j * 1.1
			local H, W = h * k * small, (0.62 + 0.35 * rnd(i * 3 + j)) * h * 0.92 * small
			local q = take("StonePlate")
			q.Material, q.Color = m, c:Lerp(Color3.new(), 0.08 + 0.3 * rnd(i + seed + j))
			q.Size = Vector3.new(W * 1.08, H, W * (if mesh then 0.42 else 0.6)) * s
			local out = Vector3.new(math.cos(b), 0, math.sin(b))
			-- Z looks away from the middle and the slab leans outward
			local face = CFrame.fromMatrix(p + out * r * s, Vector3.yAxis:Cross(out), Vector3.yAxis) * CFrame.Angles(0.55 + 0.4 * rnd(i + j * 7), 0, (rnd(i * 5 + j) - 0.5) * 0.5)
			table.insert(list, { q, face, H, j, last - 34 + 8 * rnd(i) })
		end
	end
	run(function(t)
		for _, q in list do
			local up = eo((t - q[4]) / 5) * (1 - ss(q[5], last, t))
			place(q[1], CFrame.new(0, (-0.35 - q[3] * 1.1 * (1 - up)) * s, 0) * q[2] * CFrame.new(0, q[3] / 2 * s, 0))
		end
		return t < last
	end, function()
		for _, q in list do
			give(q[1])
		end
	end)
end

---------------------------------------------------------------- flat pictures on the floor
local layer = 0
local function flat(p: Vector3, normal: Vector3, turn: number): (Part, Decal)
	local w = stage()
	layer = (layer + 1) % 12
	local q = Instance.new("Part")
	q.Name = "Floor"
	q.Anchored, q.CanCollide, q.CanQuery, q.CanTouch, q.CastShadow = true, false, false, false, false
	q.Transparency, q.Size = 1, Vector3.new(1, 0.05, 1)
	q.CFrame = along(p + normal * (0.03 + layer * 0.006), normal) * CFrame.Angles(0, turn, 0)
	local d = Instance.new("Decal")
	d.Face, d.Transparency = Enum.NormalId.Top, 1
	d.Parent = q
	q.Parent = w
	return q, d
end
function Play:floorPicture(name: string, x: number, z: number, R: number, o: any)
	local pic = picture(name)
	if not pic then
		return
	end
	local p, normal = self:ground(x, z)
	local q, d = flat(p, normal, o.turn or 0)
	d.Texture, d.Color3 = pic, o.color or Color3.new(1, 1, 1)
	d.ZIndex = o.z or 1
	local life, s = o.life or 230, self.s
	run(function(t)
		local r = (if o.grow then R * (0.25 + 0.75 * eo(t / o.grow)) else o.radius(t)) * 2 * s
		q.Size = Vector3.new(r, 0.05, r)
		d.Transparency = 1 - cl(o.alpha and o.alpha(t) or cl((life - t) / 70))
		return t < life
	end, function()
		q:Destroy()
	end)
end
-- glow: colour that shines out of the crack and cools down
function Play:crack(x: number, z: number, R: number, o: any?)
	o = o or {}
	self:floorPicture("GroundCrack", x, z, R, { grow = 6, life = o.life, turn = rnd(x + z + R) * TAU })
	if o.glow then
		local cool = o.cool or 22
		self:floorPicture("CrackGlow", x, z, R, { grow = 6, life = cool * 4, turn = rnd(x + z + R) * TAU, color = o.glow, z = 2, alpha = function(t)
			return math.exp(-t / cool)
		end })
	end
end
-- burnt ground with an edge that cools down
function Play:burn(x: number, z: number, R: number, glow: Color3, last: number, cool: number)
	local turn = rnd(x * 3 + z) * TAU
	self:floorPicture("Burnt", x, z, R, { grow = 7, life = last, turn = turn, alpha = function(t)
		return 0.95 * cl((last - t) / 50)
	end })
	self:floorPicture("BurntGlow", x, z, R, { grow = 7, life = cool * 4, turn = turn, color = glow, z = 3, alpha = function(t)
		return math.exp(-t / cool)
	end })
end
-- a thin front of dust that runs outward over the floor
function Play:sweep(x: number, z: number, r0: number, r1: number, frames: number, color: Color3?)
	local _, _, _, c = self:ground(x, z)
	self:floorPicture("ShockRing", x, z, r1, { life = frames, color = color or c:Lerp(PALE, 0.7), radius = function(t)
		return r0 + (r1 - r0) * eo(t / frames)
	end, alpha = function(t)
		return 0.75 * (1 - t / frames) ^ 1.3
	end })
end
-- a wall of pushed air. radius(t) in studs, or r0 and r1. up = its axis, for rings that fly through the air
function Play:ring(p: Vector3, up: Vector3, radius: (number) -> number, frames: number, width: number, alpha: number, color: Color3?, fly: Vector3?)
	if not picture("WaveStreak") then
		return
	end
	local base, s, a, b = along(p, up), self.s, {}, {}
	for i = 1, 4 do
		a[i] = point(base)
	end
	for i = 1, 4 do
		local q = Instance.new("Beam")
		q.Attachment0, q.Attachment1 = a[i], a[i % 4 + 1]
		q.FaceCamera, q.Segments, q.LightInfluence, q.LightEmission = true, 14, 1, 0.1
		q.TextureMode, q.TextureLength = Enum.TextureMode.Stretch, 1
		q.Texture = picture("WaveStreak") or ""
		q.Color = ColorSequence.new(color or Color3.fromRGB(226, 222, 214))
		q.Parent = a[i]
		b[i] = q
	end
	run(function(t)
		local u = t / frames
		local r = radius(t) * s
		local cf = if fly then base + fly * eo(u) * s else base
		for i = 1, 4 do
			local an = i * math.pi / 2
			local out = Vector3.new(math.cos(an), 0, math.sin(an))
			a[i].CFrame = cf * CFrame.fromMatrix(out * r, Vector3.new(-math.sin(an), 0, math.cos(an)), Vector3.yAxis)
			b[i].CurveSize0, b[i].CurveSize1 = r * 0.5523, r * 0.5523
			b[i].Width0, b[i].Width1 = width * s, width * s
			b[i].Transparency = NumberSequence.new(1 - cl(alpha * (1 - u) ^ 1.2 * ss(0, 0.08, u + 0.03)))
		end
		return u < 1
	end, function()
		for i = 1, 4 do
			a[i]:Destroy()
		end
	end)
end

---------------------------------------------------------------- things that a move draws on every frame. They are kept by name and removed when the name was not used
function Play:keep(key: string, make: () -> any, drop: ((any) -> ())?): any
	local k = self.kept[key]
	if not k then
		k = { it = make(), drop = drop }
		self.kept[key] = k
	end
	k.used = self.tick
	return k.it
end
local function dropPart(list: any)
	for _, p in list do
		if typeof(p) == "Instance" then
			if p:IsA("BasePart") and p.Name ~= "Floor" then
				give(p)
			else
				p:Destroy()
			end
		end
	end
end
-- red shape on the floor that says where the hit will land. p: 0 to 1, how full
local RED = Color3.fromRGB(255, 58, 44)
function Play:warnDisc(key: string, x: number, z: number, R: number, fill: number, alpha: number)
	if alpha <= 0.01 or not setting("Warnings", true) then
		return
	end
	local it = self:keep(key, function()
		local p, n = self:ground(x, z)
		local a, da = flat(p, n, 0)
		local b, db = flat(p, n, 0)
		da.Texture, db.Texture = picture("WarnRing") or "", picture("WarnFill") or ""
		da.Color3, db.Color3 = RED, RED
		a.Size = Vector3.new(2 * R * self.s, 0.05, 2 * R * self.s)
		return { a, b, da, db }
	end, dropPart)
	local r = 2 * R * self.s * cl(fill)
	it[2].Size = Vector3.new(r, 0.05, r)
	it[3].Transparency, it[4].Transparency = 1 - 0.9 * alpha, 1 - 0.42 * alpha
end
function Play:warnLane(key: string, x: number, z: number, half: number, long: number, fill: number, alpha: number)
	if alpha <= 0.01 or not setting("Warnings", true) then
		return
	end
	local it = self:keep(key, function()
		local a, b = {}, {}
		local p, n = self:ground(x, z)
		for i = 1, 2 do
			local q, d = flat(p, n, 0)
			d.Texture, d.Color3 = picture(if i == 1 then "WarnLane" else "WarnLaneFill") or "", RED
			a[i], b[i] = q, d
		end
		return { a[1], a[2], b[1], b[2] }
	end, dropPart)
	local s = self.s
	local mid = self:ground(x, z)
	local rot = self.frame.Rotation
	it[1].CFrame = rot + mid + Vector3.yAxis * 0.05
	it[1].Size = Vector3.new(half * 2, 0.05, long * 2) * s
	local l = long * 2 * cl(fill)
	it[2].CFrame = rot + mid + Vector3.yAxis * 0.07 + self:dir(0, 0, -long + l / 2) * s
	it[2].Size = Vector3.new(half * 2 * s, 0.05, math.max(0.05, l * s))
	it[3].Transparency, it[4].Transparency = 1 - 0.9 * alpha, 1 - 0.38 * alpha
end
function Play:light(key: string, p: Vector3, color: Color3, bright: number, range: number)
	if bright <= 0.02 then
		return
	end
	local it = self:keep(key, function()
		local a = point(CFrame.new(p))
		local l = Instance.new("PointLight")
		l.Color, l.Shadows = color, false
		l.Parent = a
		return { a, l }
	end, dropPart)
	it[1].CFrame = CFrame.new(p)
	it[2].Brightness, it[2].Range = bright, math.min(60, range * self.s)
end
-- one ribbon between two points. o: w0, w1, color, alpha, texture, length, speed, emission, influence, segments, c0, c1, z
function Play:beam(key: string, a: CFrame, b: CFrame, o: any)
	if o.texture and not o.plain and not picture(o.texture) then
		return nil -- without its picture this would be a flat stripe
	end
	local it = self:keep(key, function()
		local p, q = point(a), point(b)
		local m = Instance.new("Beam")
		m.Attachment0, m.Attachment1, m.FaceCamera = p, q, true
		m.Texture = o.texture and picture(o.texture) or ""
		m.TextureMode = if o.length then Enum.TextureMode.Wrap else Enum.TextureMode.Stretch
		m.TextureLength = (o.length or 1) * (if o.length then self.s else 1)
		m.TextureSpeed, m.ZOffset = o.speed or 0, o.z or 0
		m.LightEmission, m.LightInfluence = o.emission or 0, o.influence or 0
		m.Segments = o.segments or 1
		m.Color = if typeof(o.color) == "ColorSequence" then o.color else ColorSequence.new(o.color)
		m.Parent = p
		return { p, q, m }
	end, dropPart)
	it[1].CFrame, it[2].CFrame = a, b
	local m = it[3]
	m.Width0, m.Width1 = o.w0 * self.s, (o.w1 or o.w0) * self.s
	m.CurveSize0, m.CurveSize1 = o.c0 or 0, o.c1 or 0
	m.Transparency = NumberSequence.new(1 - cl(o.alpha or 1))
	return m
end
-- crooked black or coloured lightning from a to b that jumps to a new shape every third frame
function Play:bolt(key: string, a: Vector3, b: Vector3, width: number, color: Color3, alpha: number, seed: number)
	local d = b - a
	local bend = (rnd(seed) - 0.5) * d.Magnitude * 0.9
	local side = Vector3.new(rnd(seed + 1) - 0.5, rnd(seed + 2) - 0.5, rnd(seed + 3) - 0.5)
	self:beam(key, ahead(a, d + side * d.Magnitude), ahead(b, d - side * d.Magnitude), {
		w0 = width * 3.4, color = color, alpha = alpha, texture = "InkBolt", segments = 6, c0 = bend, c1 = bend,
	})
end
-- a solid glowing or matt part that is moved every frame
function Play:solid(key: string, kind: string, cf: CFrame, size: Vector3, color: Color3, material: Enum.Material, transparency: number?)
	local it = self:keep(key, function()
		local p = take(kind)
		p.Material, p.Color, p.CastShadow = material, color, material ~= Enum.Material.Neon
		return { p }
	end, dropPart)
	local p = it[1]
	if (p.Size - size).Magnitude > 0.01 then
		p.Size = size
	end
	p.Transparency = transparency or 0
	place(p, cf)
	return p
end
-- particles that keep coming while the move asks for them
function Play:stream(key: string, name: string, cf: CFrame, rate: number, o: any?)
	local it = self:keep(key, function()
		local e, a = self:emitter(name, cf, o)
		e.Rate = rate * self.quality
		e.Enabled = true
		return { a, e }
	end, function(l)
		l[2].Enabled = false
		if l[2].LockedToPart then
			l[1]:Destroy() -- fire that sits on a ball goes when the ball goes
			return
		end
		local a, wait = l[1], l[2].Lifetime.Max * 60
		run(function(t)
			return t < wait
		end, function()
			a:Destroy()
		end)
	end)
	it[1].CFrame = cf
	return it[2]
end

---------------------------------------------------------------- set pieces
--[[ A tear in the air. Uneven slabs of black slide apart one after another; a second, darker row stands inside them.
	p = middle, long = direction of the slit, side = direction it opens in, h and w = half length and half width, open = 0 to 1 ]]
function Play:tear(key: string, p: Vector3, long: Vector3, side: Vector3, h: number, w: number, open: number, n: number, seed: number, color: Color3)
	if open <= 0.001 then
		return
	end
	local s = self.s
	local it = self:keep(key, function()
		local parts, info, z = {}, {}, -1
		local total, wide = 0, {}
		for i = 1, n do
			wide[i] = 0.55 + 0.9 * rnd(i * 1.7 + seed)
			total += wide[i]
		end
		for i = 1, n do
			local d = wide[i] / total * 2
			info[i] = { z + d / 2, d }
			z += d
			for k = 1, 3 do
				local q = take("TearSlab")
				q.CastShadow = false
				q.Material = Enum.Material.Neon
				q.Color = if k == 1 then color elseif k == 2 then Color3.fromRGB(24, 23, 32) else Color3.new()
				if k == 2 then
					q.Material = Enum.Material.Slate
				end
				table.insert(parts, q)
			end
		end
		parts.info = info
		return parts
	end, function(l)
		l.info = nil
		dropPart(l)
	end)
	local frame = CFrame.fromMatrix(p, side, long)
	-- how far slab i reaches to one side
	local function reach(i: number, x: number, sd: number, k: number): number
		local a, b = rnd(i * 3.1 + sd + seed), rnd(i * 7.7 + sd * 2 + seed)
		local env = math.max(0, 1 - x * x * 0.98) ^ 0.74
		return env * cl(open * 1.28 - 0.28 * b) * (0.52 + 0.62 * a) * k * w
	end
	for i = 1, n do
		local x, d = it.info[i][1], it.info[i][2]
		local bow = 0.05 * math.sin(x * 3 + seed * 6) * (1 - x * x) * w + 0.35 * (rnd(i * 5 + seed) - 0.5) * (1 - open)
		local L, R = reach(i, x, 0, 1), reach(i, x, 5, 1)
		local l2, r2 = math.min(L * 0.97, reach(i, x, 11, 0.76)), math.min(R * 0.97, reach(i, x, 17, 0.76))
		local tall = d * h
		local tilt = CFrame.Angles(0, 0, (rnd(i * 9 + seed) - 0.5) * 0.14 * cl(open * 3))
		local rim = 0.10 + 0.10 * rnd(i * 13 + seed)
		local e = i * 3 - 2
		local sizes = {
			{ -L - rim, R + rim, tall + rim * 1.2, 0.05 },
			{ -L, R, tall * 1.07, 0.16 },
			{ -l2, r2, tall * 1.16, 0.28 },
		}
		for k, q in sizes do
			local part = it[e + k - 1]
			local width = math.max(0.03, q[2] - q[1])
			local size = Vector3.new(width, q[3], q[4] + 0.012 * (i % 3)) * s
			if (part.Size - size).Magnitude > 0.012 then
				part.Size = size
			end
			part.Transparency = if k > 1 and width < 0.12 then 1 else 0
			place(part, frame * CFrame.new(((q[1] + q[2]) / 2 + bow) * s, x * h * s, 0) * tilt * (if (i + k) % 2 == 0 then CFrame.Angles(0, 0, math.pi) else CFrame.identity))
		end
	end
end
-- a Cero beam: white-hot core, solid red body, a torn skin that runs along it
function Play:cero(key: string, a: Vector3, b: Vector3, R: number, alpha: number)
	local s, d = self.s, b - a
	local mid = ahead((a + b) / 2, d)
	local long = math.max(0.05, d.Magnitude)
	local gone = 1 - alpha
	self:solid(key .. "core", "Tube", mid, Vector3.new(long, R * 1.05 * s, R * 1.05 * s), Color3.fromRGB(255, 236, 230), Enum.Material.Neon, gone)
	self:solid(key .. "body", "Tube", mid, Vector3.new(long, R * 1.75 * s, R * 1.75 * s), Color3.fromRGB(255, 44, 34), Enum.Material.Neon, 1 - 0.55 * alpha)
	self:beam(key .. "inner", ahead(a, d), ahead(b, d), { w0 = R * 2.1, color = Color3.fromRGB(255, 120, 100), alpha = 0.9 * alpha, texture = "CeroBeam_Core_tile", length = R * 9, speed = 4.5, emission = 1, z = 0.6 })
	self:beam(key .. "skin", ahead(a, d), ahead(b, d), { w0 = R * 3.4, color = Color3.fromRGB(255, 40, 30), alpha = alpha, texture = "CeroBeam_Skin_tile", length = R * 7, speed = 3, emission = 0.6, z = 1 })
end
function Play:orb(key: string, p: Vector3, r: number, alpha: number)
	local s = self.s
	local cf = CFrame.new(p) * CFrame.Angles(self.f * 0.13, self.f * 0.09, 0)
	self:solid(key .. "in", "Ball", cf, Vector3.one * r * 1.15 * s, Color3.fromRGB(255, 232, 224), Enum.Material.Neon, 1 - alpha)
	self:solid(key .. "out", "Ball", cf, Vector3.one * r * 1.8 * s, Color3.fromRGB(255, 40, 30), Enum.Material.Neon, 1 - 0.5 * alpha)
	local e = self:stream(key .. "fire", "CeroFire", CFrame.new(p), 26)
	e.Size = NumberSequence.new(r * 3.1 * s)
end
-- a shaft of light: ribbons around a circle, so it has depth from every side
function Play:shaft(key: string, foot: Vector3, R: number, tall: number, head: number, alpha: number, color: Color3)
	local s = self.s
	local n = 14
	local up = Vector3.yAxis
	local low = tall * (1 - head)
	for i = 1, n do
		local a = i / n * TAU
		local o = Vector3.new(math.cos(a), 0, math.sin(a)) * R * 0.77 * s
		self:beam(key .. i, ahead(foot + o + up * low * s, up), ahead(foot + o + up * tall * s, up), {
			w0 = R * 0.46, color = color, alpha = alpha * (0.42 + 0.25 * rnd(i)), texture = "NegacionShaft_tile", length = 34 + 9 * rnd(i * 3), speed = 0.12 + 0.1 * rnd(i), emission = 0.75,
		})
	end
	-- its two outlines, always left and right as seen by the player, so the light ends in a clean edge
	local cam = workspace.CurrentCamera
	local to = if cam then (cam.CFrame.Position - foot) * Vector3.new(1, 0, 1) else Vector3.zero
	if to.Magnitude > R * s * 1.1 then
		local side = to.Unit:Cross(up) * R * s
		for i = -1, 1, 2 do
			self:beam(key .. "edge" .. i, ahead(foot + side * i + up * low * s, up), ahead(foot + side * i + up * tall * s, up), {
				w0 = 0.34, color = color:Lerp(Color3.new(1, 1, 1), 0.45), alpha = alpha * 0.85, texture = "CeroBeam_Core_tile", length = 30, speed = 0.1, emission = 0.6,
			})
		end
	end
end

---------------------------------------------------------------- camera and screen, only for players who stand near
local calm: CFrame?, shaken: CFrame? = nil, nil
local shakes: { { at: Vector3, amount: number, frames: number, age: number, far: number } } = {}
function Play:shake(amount: number, frames: number)
	table.insert(shakes, { at = self.frame.Position, amount = amount * self.s, frames = frames, age = 0, far = 130 * self.s })
end
local tone: ColorCorrectionEffect? = nil
local toneWant, toneFlash = 0, 0
local function near(at: Vector3, far: number): number
	local cam = workspace.CurrentCamera
	if not cam then
		return 0
	end
	return 1 - ss(far * 0.45, far, (cam.CFrame.Position - at).Magnitude)
end
function Play:dim(k: number)
	toneWant = math.max(toneWant, k * near(self.frame.Position, 200 * self.s))
end
function Play:blink()
	toneFlash = math.max(toneFlash, near(self.frame.Position, 200 * self.s))
end
local function screen(df: number)
	if setting("ScreenEffects", true) then
		if toneWant > 0.004 or toneFlash > 0 or tone then
			if not tone then
				local c = Instance.new("ColorCorrectionEffect")
				c.Name = Folder.Name .. "_Tone"
				c.Parent = Lighting
				tone = c
			end
			local c = tone :: ColorCorrectionEffect
			local k = toneFlash
			c.Brightness = -0.20 * toneWant + 0.18 * k
			c.Contrast = 0.16 * toneWant + 0.9 * k
			c.Saturation = -0.38 * toneWant - 1 * k
			if toneWant <= 0.004 and toneFlash <= 0 then
				c:Destroy()
				tone = nil
			end
			toneFlash = if toneFlash > 0 then math.max(0, toneFlash - df * 0.45) else 0
		end
	end
	toneWant = 0
	local move, turn = Vector3.zero, Vector3.zero
	for i = #shakes, 1, -1 do
		local q = shakes[i]
		q.age += df
		if q.age >= q.frames then
			table.remove(shakes, i)
		else
			local k = q.amount * (1 - q.age / q.frames) ^ 2 * near(q.at, q.far)
			local t = q.age
			move += Vector3.new(math.sin(t * 1.9), math.sin(t * 2.3 + 1), 0) * k * 0.55
			turn += Vector3.new(math.sin(t * 2.1 + 2), math.sin(t * 1.7), math.sin(t * 1.4 + 4)) * k * 0.011
		end
	end
	local cam = workspace.CurrentCamera
	if cam and (move ~= Vector3.zero) and setting("CameraShake", true) then
		calm = cam.CFrame
		cam.CFrame = calm * CFrame.new(move) * CFrame.Angles(turn.X, turn.Y, turn.Z)
		shaken = cam.CFrame
	end
end
-- runs just before the camera moves: takes the shake out again, so it never adds up or turns the player's aim
local function unshake()
	local cam = workspace.CurrentCamera
	if cam and shaken and calm and cam.CFrame == shaken then
		cam.CFrame = calm
	end
	shaken, calm = nil, nil
end

-- hide or show the whole creature on this screen
function Play:show(k: number)
	if not self.model then
		return
	end
	k = cl(k)
	if self.shown ~= k then
		self.shown = k
		for _, p in self.model:GetDescendants() do -- looked up each time: parts can stream in late
			if p:IsA("BasePart") then
				p.LocalTransparencyModifier = 1 - k
			end
		end
	end
end

---------------------------------------------------------------- playing
local playing: { any } = {}
local gone: { [Instance]: boolean } = setmetatable({}, { __mode = "k" }) :: any -- bodies that a move left hidden
local FAR = 450 -- studs from the camera, for a creature of normal size
--[[ target: the Goliath model, or a part to try effects without a model.
	anim: the AnimationTrack that plays the clip, if there is one; the effects then follow its time ]]
function Engine.play(data: any, target: Instance, name: string, anim: any?, o: any?): any?
	local move = data.Moves[name]
	if not move then
		return nil
	end
	for _, q in playing do
		if q.target == target and not q.over then
			if q.name == name and (q.now < 18 or (q.anim ~= nil and q.anim == anim)) then
				if anim and not q.anim then
					q.anim = anim -- the animation arrived a moment after the message
				end
				q.prey = q.prey or (o and o.prey)
				return q
			end
			-- walking goes on below an attack. Only a new attack ends the last one
			if q.name == name or q.loop == (data.Tracks.clips[move.track or name].loop == true) then
				q:stop()
			end
		end
	end
	o = o or {}
	local self: any = setmetatable({}, Play)
	self.target, self.name, self.move, self.data, self.anim = target, name, move, data, anim
	self.model = if target:IsA("Model") then target else nil
	self.prey = o.prey
	self.miss = move.miss == true
	self.track = data.Tracks.clips[move.track or name]
	self.frames, self.loop = self.track.frames, self.track.loop
	self.speed = o.speed or 1
	self.quality = cl(setting("Quality", 1), 0.2, 1)
	self.f, self.last, self.now, self.tick, self.kept, self.over = 0, -1, 0, 0, {}, false
	self.frame, self.s = Engine.base(target, data.Rig)
	local w = stage()
	local out: { Instance } = { w, target }
	for _, p in Players:GetPlayers() do
		if p.Character then
			table.insert(out, p.Character)
		end
	end
	local ray = RaycastParams.new()
	ray.FilterType = Enum.RaycastFilterType.Exclude
	ray.FilterDescendantsInstances = out
	self.ray = ray
	ray.RespectCanCollide, ray.IgnoreWater = true, true -- not on invisible zones
	if not self.loop then
		gone[target] = nil
		self:show(1)
	end
	table.insert(playing, self)
	return self
end
function Play:stop()
	if self.over then
		return
	end
	self.over = true
	for _, k in self.kept do
		if k.drop then
			k.drop(k.it)
		end
	end
	self.kept = {}
	if self.move.stayHidden and self.f >= self.frames * 0.9 then
		gone[self.target] = true
	else
		self:show(1)
	end
end
-- take away what the move did not ask for on this frame
function Play:sweepKept()
	for key, k in self.kept do
		if k.used ~= self.tick then
			self.kept[key] = nil
			if k.drop then
				k.drop(k.it)
			end
		end
	end
end
function Play:step(df: number)
	self.now += df
	local anim, f = self.anim, 0
	if anim then
		if anim.IsPlaying then
			f = anim.TimePosition * 60
			if f < self.f - 0.5 and self.loop then
				self.last = -1 -- the loop starts again
			end
		elseif self.now > 6 then
			self:stop()
			return
		else
			f = self.f
		end
	else
		f = self.f + df * self.speed
		if self.loop and f >= self.frames then
			f -= self.frames
			self.last = -1
		end
	end
	self.f = f
	self.tick += 1
	local quiet = false
	if self.loop then
		quiet = gone[self.target] == true or (anim ~= nil and anim.WeightCurrent < 0.5)
		for _, q in playing do
			quiet = quiet or (q ~= self and q.target == self.target and not q.over and not q.loop)
		end
	end
	self.frame, self.s = Engine.base(self.target, self.data.Rig)
	local cam = workspace.CurrentCamera
	if cam and (cam.CFrame.Position - self.frame.Position).Magnitude > FAR * math.max(self.s, 0.5) and not self.move.hides then
		quiet = true -- too far away to be seen
	end
	if quiet or (self.tick == 1 and f > 12) then
		self.last = f -- nothing of what was missed is played late
	end
	if quiet then
		self:sweepKept()
		self:finish(f)
		return
	end
	for _, e in self.move.events or {} do
		local from, to, every = e[1], e[1], 1
		if type(from) == "table" then
			from, to, every = e[1][1], e[1][2], e[1][3]
		end
		local q = from
		if to > from and self.last >= from then
			q = from + math.floor((self.last - from) / every + 1) * every
		end
		while q <= math.min(to, f) do
			if q > self.last then
				local keepF = self.f
				self.f = q
				e[2](self, q)
				self.f = keepF
			end
			q += every
		end
	end
	if self.move.draw then
		self.move.draw(self, f)
	end
	if self.data.Always then
		self.data.Always(self, f)
	end
	self:sweepKept()
	self.last = f
	self:finish(f)
end
-- without an animation nobody says when a walk ends, so it stops after two rounds
function Play:finish(f: number)
	if not self.anim and (if self.loop then self.now >= self.frames * 2 else f >= self.frames) then
		self:stop()
	end
end

local connected = false
function Engine.step(dt: number)
	local df = math.min(dt, 0.1) * 60
	for i = #playing, 1, -1 do
		local q = playing[i]
		if not q.over and not q.target.Parent then
			q:stop()
		end
		if not q.over then
			local ok, why = pcall(q.step, q, df)
			if not ok then
				warn(Folder.Name .. ": " .. q.name .. " stopped: " .. tostring(why))
				q:stop()
			end
		end
		if q.over then
			table.remove(playing, i)
		end
	end
	for i = #live, 1, -1 do
		local q = live[i]
		local ok, go = pcall(q.step, q.age)
		q.age += df
		if not ok or not go then
			table.remove(live, i)
			if q.stop then
				q.stop()
			end
		end
	end
	if next(moves) then
		local parts, frames = {}, {}
		for p, cf in moves do
			table.insert(parts, p)
			table.insert(frames, cf)
		end
		table.clear(moves)
		workspace:BulkMoveTo(parts, frames, Enum.BulkMoveMode.FireCFrameChanged)
	end
	screen(df)
end
function Engine.start()
	if not connected then
		connected = true
		RunService:BindToRenderStep(Folder.Name, Enum.RenderPriority.Camera.Value + 1, Engine.step)
		RunService:BindToRenderStep(Folder.Name .. "_Calm", Enum.RenderPriority.Camera.Value - 1, unshake)
	end
end
function Engine.counts(): (number, number)
	return #playing, #live
end
function Engine.tagged(tag: string): { Instance }
	return CollectionService:GetTagged(tag)
end

return Engine
