--!strict
-- Voidheart effects. Runs on the client.
--   VFX.Play(boss, "Cero")          plays the effects of a move and returns a function that stops them
--   VFX.Play(boss, "Cero", track)   the same, in step with a playing AnimationTrack
--   VFX.SetRage(boss, true)         phase 2: black smoke rises from the back
--   VFX.TravelAt("LeapSlam", time)  how many studs the boss has moved ahead by then
-- Move names: Entrance, Walk, Run, ClawSwipes, GroundSmash, LeapSlam, Charge, Grab, Cero, Roar, Death
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local Lighting = game:GetService("Lighting")
local ContentProvider = game:GetService("ContentProvider")

local root = script.Parent
local Settings = require(root:WaitForChild("Settings")) :: any
local Timeline = require(root:WaitForChild("Timeline")) :: any
local Emitters = root:WaitForChild("Emitters")
for _, name in { "Dust", "Smoke", "Spark", "Pull", "Rage" } do
	Emitters:WaitForChild(name)
end

local VFX = {}

type Context = {
	boss: Model,
	move: string,
	base: CFrame,
	k: number,
	track: AnimationTrack?,
	clock: number, -- seconds into the move. Follows the animation, so slow motion and pauses carry over to the effects
	seen: number, -- the time of the animation at the last frame
	next: number,
	last: number,
	loop: boolean,
	done: boolean, -- nothing new starts any more
	stopped: boolean, -- ended early: long effects go away too
	hidden: { [BasePart]: boolean },
	jobs: { Updater },
	rays: RaycastParams,
}
type Updater = (now: number) -> boolean -- false: finished

local V3, V2, CF, C3 = Vector3.new, Vector2.new, CFrame.new, Color3.new
local UP = Vector3.yAxis
local rng = Random.new(7)
local floor, max, min, clamp, abs, sin, cos, exp, pi = math.floor, math.max, math.min, math.clamp, math.abs, math.sin, math.cos, math.exp, math.pi

local COLORS = {
	P = C3(1, 1, 1), -- pale
	A = C3(0.82, 0.82, 0.86), -- ash
	R = C3(1, 0.2, 0.13), -- red
	C = C3(1, 0.72, 0.6), -- hot core
	B = C3(0.9, 0.88, 0.85), -- bone
	D = C3(0.05, 0.045, 0.06), -- void black
}
local STONE = C3(0.56, 0.555, 0.55)

local function easeOut(u: number): number
	return 1 - (1 - clamp(u, 0, 1)) ^ 3
end
local function smooth(a: number, b: number, x: number): number
	local t = clamp((x - a) / (b - a), 0, 1)
	return t * t * (3 - 2 * t)
end
local function vec(p: { number }): Vector3
	return V3(p[1], p[2], p[3])
end
local function rand(a: number, b: number): number
	return a + (b - a) * rng:NextNumber()
end

---------------------------------------------------------------- holders
local folder = Instance.new("Folder")
folder.Name = "VoidheartEffects_Live"
folder.Parent = workspace
local anchor = Instance.new("Part") -- everything without a body of its own hangs on this one
anchor.Name = "Anchor"
anchor.Anchored = true
anchor.CanCollide, anchor.CanQuery, anchor.CanTouch = false, false, false
anchor.Transparency = 1
anchor.Size = V3(1, 1, 1)
anchor.CFrame = CFrame.identity
anchor.Parent = folder

local current: Context? = nil -- the move whose effects are being started
local function run(f: Updater)
	if current then
		table.insert(current.jobs, f)
	end
end

---------------------------------------------------------------- pictures and meshes from Voidheart_VFX.fbx
local assets: Instance? = nil
local textures: { [string]: string } = {}
local assetBase, assetScale = CFrame.identity, 1
local warned = false

-- three points give the place, the direction and the size of an imported model, whatever the import did to its axes
local function frameFrom(o: Vector3, x: Vector3, z: Vector3): CFrame
	local zv = z.Unit
	local yv = zv:Cross(x).Unit
	local xv: Vector3 = yv:Cross(zv)
	return CFrame.fromMatrix(o, xv, yv, zv)
end

local function pictureOf(part: BasePart): string
	local id = ""
	pcall(function()
		id = (part :: any).TextureID
	end)
	if id == "" then
		local skin = part:FindFirstChildWhichIsA("SurfaceAppearance")
		if skin then
			pcall(function()
				id = (skin :: any).ColorMapContent.Uri or ""
			end)
		end
	end
	return id
end

local function texture(name: string): string
	local own = Settings.Textures[name]
	return if own and own ~= "" then own else (textures[name] or "")
end

local function loadAssets(): boolean
	if assets then
		return true
	end
	for _, place in { ReplicatedStorage, workspace } :: { Instance } do
		local mark = place:FindFirstChild("RefO", true)
		if mark and mark.Parent and mark.Parent:FindFirstChild("RefX") then
			assets = mark.Parent
			break
		end
	end
	local a = assets
	if not a then
		if not warned then
			warned = true
			warn("Voidheart effects: Voidheart_VFX is missing. Import Voidheart_VFX.fbx and put it in ReplicatedStorage.")
		end
		return false
	end
	local o = (a:FindFirstChild("RefO") :: BasePart).Position
	local x = (a:FindFirstChild("RefX") :: BasePart).Position
	local z = (a:FindFirstChild("RefZ") :: BasePart).Position
	assetBase, assetScale = frameFrom(o, x - o, z - o), (x - o).Magnitude / 8
	for _, d in a:GetChildren() do
		if d:IsA("BasePart") and string.sub(d.Name, 1, 4) == "Tex_" then
			textures[string.sub(d.Name, 5)] = pictureOf(d)
		end
	end
	local list: { string } = {}
	for _, id in textures do
		if id ~= "" then
			table.insert(list, id)
		end
	end
	local lost = {}
	for _, d in a:GetChildren() do
		local name = string.sub(d.Name, 5)
		if string.sub(d.Name, 1, 4) == "Tex_" and texture(name) == "" then
			table.insert(lost, name)
		end
	end
	if #lost > 0 then
		warn(`Voidheart effects: these pictures did not come with the import: {table.concat(lost, ", ")}. Upload them from the textures folder and paste the ids in Settings.`)
	end
	task.spawn(function() -- so nothing pops in the first time a move is used
		pcall(function()
			ContentProvider:PreloadAsync(list :: any)
		end)
	end)
	if a:IsDescendantOf(workspace) then
		a.Parent = ReplicatedStorage -- only for this player: keeps the picture cards out of the world
	end
	return true
end


---------------------------------------------------------------- the boss
-- the middle of the mask and of the body in the model give its spot on the floor, its direction and its size
local MASK, BODY = V3(0, 14.921, 4.338), V3(0, 11.139, 1.037)
function VFX.Frame(boss: Model): (CFrame, number)
	local mask, body = boss:FindFirstChild("Voidheart_Mask", true), boss:FindFirstChild("Voidheart_Torso", true)
	if mask and body and mask:IsA("BasePart") and body:IsA("BasePart") then
		local d = mask.Position - body.Position
		local flat = V3(d.X, 0, d.Z)
		if flat.Magnitude > 0.01 then
			local k = d.Magnitude / (MASK - BODY).Magnitude
			local z = flat.Unit
			local rot = CFrame.fromMatrix(Vector3.zero, UP:Cross(z), UP, z)
			return CF(body.Position - rot * (BODY * k)) * rot, k
		end
	end
	local p = boss:GetPivot()
	local look = V3(p.LookVector.X, 0, p.LookVector.Z)
	look = if look.Magnitude > 0.01 then look.Unit else -Vector3.zAxis
	return CFrame.fromMatrix(p.Position, UP:Cross(look), UP, look), 1
end

local function place(c: Context, p: Vector3): Vector3
	return c.base * (p * c.k)
end
local function turn(c: Context, d: Vector3): Vector3
	return (c.base:VectorToWorldSpace(d))
end

type Ground = { y: number, color: Color3, material: Enum.Material }
local PLAIN: { [Enum.Material]: boolean } = { [Enum.Material.Plastic] = true, [Enum.Material.SmoothPlastic] = true, [Enum.Material.Neon] = true, [Enum.Material.Glass] = true, [Enum.Material.ForceField] = true, [Enum.Material.Water] = true, [Enum.Material.Air] = true }
local function groundAt(c: Context, p: Vector3): Ground
	local hit = workspace:Raycast(V3(p.X, c.base.Y + 6 * c.k, p.Z), V3(0, -20 * c.k, 0), c.rays)
	if hit then
		local col = STONE
		if hit.Instance:IsA("Terrain") then
			pcall(function()
				col = (hit.Instance :: Terrain):GetMaterialColor(hit.Material)
			end)
		elseif hit.Instance:IsA("BasePart") then
			col = (hit.Instance :: BasePart).Color
		end
		local m = hit.Material
		if m == Enum.Material.Grass or m == Enum.Material.LeafyGrass then
			m, col = Enum.Material.Ground, C3(0.36, 0.29, 0.22):Lerp(col, 0.15) -- under grass there is earth
		elseif PLAIN[m] then
			m = Enum.Material.Slate -- broken plastic looks better as stone
		end
		return { y = hit.Position.Y, color = col, material = m }
	end
	return { y = c.base.Y, color = STONE, material = Enum.Material.Slate }
end
local function tint(g: Ground, own: Color3, amount: number): Color3
	return if Settings.GroundColor then own:Lerp(g.color, amount) else own
end

---------------------------------------------------------------- particles
type Slot = { at: Attachment, em: ParticleEmitter, free: number }
local pools: { [string]: { Slot } } = {}
local LIMIT = { Dust = 110, Smoke = 60, Spark = 90 }

local function newSlot(kind: string): Slot
	local at = Instance.new("Attachment")
	at.Parent = anchor
	local em = (Emitters:FindFirstChild(kind) :: ParticleEmitter):Clone()
	em.Enabled = false
	em.Texture = texture(em:GetAttribute("Picture") :: string)
	em.Parent = at
	return { at = at, em = em, free = 0 }
end
local function slot(kind: string, life: number): Slot
	local now = os.clock()
	local list = pools[kind]
	local oldest = list[1]
	for _, s in list do
		if s.free <= now then
			s.free = now + life + 0.1
			return s
		end
		if s.free < oldest.free then
			oldest = s
		end
	end
	if #list < LIMIT[kind] then
		local s = newSlot(kind)
		table.insert(list, s)
		oldest = s
	end
	oldest.free = now + life + 0.1
	return oldest
end
local function warm()
	for kind, n in { Dust = 48, Smoke = 24, Spark = 40 } :: { [string]: number } do
		if not pools[kind] then
			pools[kind] = {}
			for _ = 1, n do
				table.insert(pools[kind], newSlot(kind))
			end
		end
	end
end

-- the size of a cloud over its life, and how clear it is
local PUFF: { number }, FADE: { number } = {}, {}
for i = 0, 8 do
	local u = i / 8
	PUFF[i + 1] = 0.55 + 0.75 * easeOut(u * 1.5) + 0.25 * u
	FADE[i + 1] = smooth(0, 0.04, u) * (1 - smooth(0.35, 1, u))
end
FADE[1] = 0.6
local function curve(list: { number }, f: (number) -> number): NumberSequence
	local keys = {}
	for i, v in list do
		keys[i] = NumberSequenceKeypoint.new((i - 1) / (#list - 1), f(v))
	end
	return NumberSequence.new(keys)
end
-- very large particles may be held at 10 studs, so a cloud above that is made of more and smaller ones
local function fit(size: number, n: number): (number, number)
	local over = max(1, size / 10)
	return 1 / over, math.ceil(n * over ^ 1.5)
end
local function lookAlong(p: Vector3, d: Vector3): CFrame
	return CFrame.lookAlong(p, d, if abs(d.Unit.Y) > 0.98 then Vector3.xAxis else UP)
end

local function puff(c: Context, now: number, p: Vector3, v: Vector3, n: number, size: number, alpha: number, life: number, spread: number, lo: number, hi: number, color: Color3)
	local s = slot("Dust", life)
	local em = s.em
	local speed = max(v.Magnitude, 0.05)
	s.at.CFrame = lookAlong(p, if v.Magnitude > 0.05 then v else UP)
	em.Lifetime = NumberRange.new(life * 0.8, life)
	em.Speed = NumberRange.new(speed * lo, speed * hi)
	em.SpreadAngle = V2(spread, spread)
	em.Texture = texture("Dust")
	local small, many = fit(size * 2 * c.k * PUFF[#PUFF], n)
	em.Size = curve(PUFF, function(x)
		return x * size * 2 * c.k * small
	end)
	em.Transparency = curve(FADE, function(x)
		return 1 - clamp(x * alpha * 1.25, 0, 1)
	end)
	em.Color = ColorSequence.new(color)
	em:Emit(many)
end

local DUST = C3(0.90, 0.885, 0.86)
local play: { [string]: (c: Context, e: any, now: number) -> () } = {}

function play.dust(c, e, now)
	local mid = place(c, vec(e.p))
	local g = groundAt(c, mid)
	local color = tint(g, DUST, 0.45)
	local n = max(1, floor(e.n * Settings.Detail + 0.5))
	local rays = clamp(math.ceil(n / 2), 1, 9)
	local a0 = rand(0, 6.28)
	local extra = if e.d then turn(c, vec(e.d)) else Vector3.zero
	for i = 1, rays do
		local a = a0 + (i + rand(-0.3, 0.3)) / rays * 2 * pi
		local out = V3(cos(a), 0, sin(a))
		local v = (out * e.v * rand(0.7, 1.2) + V3(0, abs(e.v) * e.up, 0) + extra) * c.k
		local s = e.s * rand(0.8, 1.25)
		local p = mid + out * e.R * rand(0.7, 1.2) * c.k
		puff(c, now, V3(p.X, g.y + s * 0.42 * c.k, p.Z), v, max(1, floor(n / rays + 0.5)), s, e.a, e.l / 60, 16, 0.6, 1.35, color)
	end
end

function play.plume(c, e, now)
	local g = groundAt(c, place(c, vec(e.p)))
	for i = 1, 3 do
		local p = place(c, vec(e.p) + V3(e.b[1] * rand(-1, 1), 0.6, e.b[3] * rand(-1, 1)))
		puff(c, now, p, UP * e.v[2] * c.k, max(1, floor(e.n / 3 * Settings.Detail + 0.5)), e.s, e.a, e.l / 60, 26, e.v[1] / e.v[2], 1, if i == 1 then C3(0.34, 0.29, 0.30) else tint(g, DUST, 0.45))
	end
end

function play.smoke(c, e, now)
	local s = slot("Smoke", e.l / 60)
	local v = (V3(rand(-0.8, 0.8), e.up * rand(0.7, 1.3), rand(-0.8, 0.8)) + (if e.d then vec(e.d) else Vector3.zero)) * c.k
	s.at.CFrame = lookAlong(place(c, vec(e.p)), turn(c, v))
	local em = s.em
	em.Lifetime = NumberRange.new(e.l / 60)
	em.Speed = NumberRange.new(v.Magnitude)
	em.Texture = texture("Smoke")
	local small, many = fit(e.s * 2.7 * c.k, e.n)
	em.Size = NumberSequence.new(e.s * 1.3 * c.k * small, e.s * 2.7 * c.k * small)
	em:Emit(many)
end

local function shower(c: Context, now: number, p: Vector3, d: Vector3, spread: number, n: number, lo: number, hi: number, life: number, g: number, length: number, color: Color3, slow: number, thin: boolean)
	local s = slot("Spark", life)
	local em = s.em
	s.at.CFrame = lookAlong(p, d)
	em.Lifetime = NumberRange.new(life * 0.55, life)
	em.Speed = NumberRange.new(lo * c.k, hi * c.k)
	em.SpreadAngle = V2(spread, spread)
	em.Acceleration = V3(0, -g * c.k, 0)
	em.Drag = if slow > 0 then 0.693 / slow else 0
	em.Size = NumberSequence.new({ NumberSequenceKeypoint.new(0, length * c.k), NumberSequenceKeypoint.new(0.5, length * 0.8 * c.k), NumberSequenceKeypoint.new(1, length * 0.35 * c.k) })
	em.Texture = texture(if thin then "Streak" else "Spark")
	em.Color = ColorSequence.new(color, color:Lerp(COLORS.R, if color == COLORS.C then 0.8 else 0))
	em:Emit(max(1, floor(n * Settings.Detail + 0.5)))
end

function play.sparks(c, e, now)
	local d = if e.d then vec(e.d) else UP
	shower(c, now, place(c, vec(e.p)), turn(c, d + V3(0, e.up * 0.5, 0)), if e.d then 62 else 105, e.n, e.v * 0.25, e.v * 1.25, e.l / 60, e.g, max(e.v * 0.055, 0.7) * (e.w / 0.055), COLORS[e.c], 4.5, e.w < 0.12)
end

function play.streaks(c, e, now)
	local parts = clamp(floor(e.n / 2), 1, 3)
	for _ = 1, parts do
		local p = place(c, vec(e.p) + V3(e.b[1] * rand(-1, 1), e.b[2] * rand(-1, 1), e.b[3] * rand(-1, 1)))
		shower(c, now, p, turn(c, vec(e.d)), e.sp, max(1, floor(e.n / parts + 0.5)), e.v[1], e.v[2], e.l / 60, e.g, if e.w < 0.12 then max(e.v[2] * e.L * 1.1, 0.9) else max(e.v[2] * e.L * 1.7, e.w * 11), COLORS[e.c], e.k0, e.w < 0.12)
	end
end

---------------------------------------------------------------- stones
type Stone = { part: BasePart, busy: boolean, size: Vector3 }
local stones: { Stone } = {}
local slabs: { Stone } = {}
local STONES, SLABS = 220, 130
local parts: { BasePart }, frames: { CFrame } = {}, {}
local FAR = CF(0, 20000, 0) -- high up: parts far below the map get deleted
local fix: { [BasePart]: CFrame } = setmetatable({}, { __mode = "k" }) :: any

local plainOnes = false -- made before the import had arrived
local function newStone(list: { Stone }, name: string, i: number): Stone
	local source = assets and assets:FindFirstChild(name .. ((i - 1) % 3 + 1))
	local part: BasePart
	if source and source:IsA("BasePart") then
		part = source:Clone()
		pcall(function()
			(part :: any).TextureID = "" -- a picture would hide the colour and the material of the floor
		end)
		for _, skin in part:GetChildren() do
			skin:Destroy()
		end
		fix[part] = (assetBase:ToObjectSpace(source.CFrame)).Rotation
	else
		part = Instance.new("Part")
		plainOnes = true
		fix[part] = CFrame.identity
	end
	part.Name = name
	part.Anchored = true
	part.CanCollide, part.CanQuery, part.CanTouch = false, false, false
	part.CastShadow = name == "Slab"
	part.CFrame = FAR
	part.Parent = folder
	local s = { part = part, busy = false, size = part.Size / (if source then assetScale else part.Size.X) }
	table.insert(list, s)
	return s
end
local function takeStone(list: { Stone }, name: string, limit: number): Stone?
	if plainOnes and assets then
		plainOnes = false
		for _, l in { stones, slabs } do
			for i = #l, 1, -1 do
				if not l[i].busy then
					l[i].part:Destroy()
					table.remove(l, i)
				end
			end
		end
	end
	for _, s in list do
		if not s.busy then
			s.busy = true
			return s
		end
	end
	if #list < limit then
		local s = newStone(list, name, #list + 1)
		s.busy = true
		return s
	end
	return nil
end
local function sizeStone(s: Stone, want: Vector3)
	local w = fix[s.part]:VectorToObjectSpace(want)
	s.part.Size = V3(max(0.05, s.size.X * abs(w.X)), max(0.05, s.size.Y * abs(w.Y)), max(0.05, s.size.Z * abs(w.Z)))
end
local function move(s: Stone, cf: CFrame)
	table.insert(parts, s.part)
	table.insert(frames, cf * fix[s.part])
end

-- a thrown stone: flies, lands, hops once, slides out and shrinks away
local function throw(p: Vector3, v: Vector3, r: number, g: number, life: number, low: number, flat: boolean, color: Color3, material: Enum.Material, now: number)
	local s = takeStone(stones, "Rock", STONES)
	if not s then
		return
	end
	local shape = if flat then V3(1.25, 0.95, 0.26) else V3(1, rand(0.62, 0.9), rand(0.8, 1.1))
	sizeStone(s, shape * r)
	s.part.Color = color
	s.part.Material = material
	local axis, spin0 = rng:NextUnitVector(), rand(0, 6)
	local h = max(p.Y - low, 0)
	local land = if g <= 0 then 1e9 else (v.Y + math.sqrt(max(0, v.Y * v.Y + 2 * g * h))) / g
	local rest = r * 0.35
	run(function(at)
		local t = at - now
		local u = t / life
		if u >= 1 then
			s.busy = false
			move(s, FAR)
			return false
		end
		local x, y, z
		if t <= land then
			x, y, z = p.X + v.X * t, p.Y + v.Y * t - 0.5 * g * t * t, p.Z + v.Z * t
		else
			local b = t - land
			local vb = v.Y * 0.22 + 1.2
			local slide = land + 0.22 * (1 - exp(-b * 5))
			x, z = p.X + v.X * slide, p.Z + v.Z * slide
			y = low + rest + (if b < 2 * vb / g then vb * b - 0.5 * g * b * b else 0)
		end
		local spin = min(t, land) * 13 + (if t > land then 1.4 * (1 - exp(-(t - land) * 6)) else 0)
		move(s, CF(x, max(y, low + rest), z) * CFrame.fromAxisAngle(axis, spin0 + spin))
		if u > 0.8 then
			sizeStone(s, shape * r * max(0.05, (1 - u) / 0.2))
		end
		return true
	end)
end

function play.rocks(c, e, now)
	local mid = place(c, vec(e.p))
	local g = groundAt(c, mid)
	local low = if e.air then groundAt(c, mid).y else g.y
	local y = if e.air then mid.Y else g.y + 0.2 * c.k
	local extra = if e.d then turn(c, vec(e.d)) else Vector3.zero
	local own = e.c and COLORS[e.c]
	for _ = 1, max(1, floor(e.n * Settings.Detail + 0.5)) do
		local a, q = rand(0, 6.283), rand(0.35, 1.35)
		local out = V3(cos(a), 0, sin(a))
		local v = (out * e.v * q * 0.55 + V3(0, e.up * e.v * rand(0.4, 1.1), 0) + extra) * c.k
		local r = e.s * (0.25 + 1.1 * rng:NextNumber() ^ 2.2) * c.k
		local shade = rand(0.72, 1.08)
		local col = own or tint(g, STONE, 0.75)
		throw(V3(mid.X, y, mid.Z) + out * e.R * rand(0.4, 1.2) * c.k, v, r, (e.g or 62) * c.k, e.l / 60, low, e.flat == true or e.flat == 1, C3(clamp(col.R * shade, 0, 1), clamp(col.G * shade, 0, 1), clamp(col.B * shade, 0, 1)), if own then Enum.Material.SmoothPlastic else g.material, now)
	end
end

function play.bits(c, e, now)
	for _, q in e.q do
		local p = place(c, V3(q[1], q[2], q[3]))
		throw(p, turn(c, V3(q[4], q[5], q[6])) * c.k, q[7] * c.k, e.g * c.k, e.l / 60, c.base.Y, true, COLORS[e.c] or STONE, Enum.Material.SmoothPlastic, now)
	end
end

-- slabs of ground pushed up around a blow. They lean outwards, stand, and sink again
function play.slabs(c, e, now)
	local g = groundAt(c, place(c, vec(e.p)))
	local col = tint(g, STONE, 0.75)
	local a0 = rand(0, 1)
	for i = 1, e.n do
		local s = takeStone(slabs, "Slab", SLABS)
		if not s then
			return
		end
		local a = (i + a0 + rand(0, 0.55)) / e.n * 2 * pi
		local r = e.R * rand(0.86, 1.16)
		local p = place(c, vec(e.p) + V3(sin(a) * r, 0, cos(a) * r))
		local h, w = e.h * rand(0.55, 1.35) * c.k, e.w * rand(0.8, 1.5) * c.k
		local lean, roll, wait = rand(0.45, 0.8), rand(-0.25, 0.25), ((e.w8 or 0) + rand(0, 2.5)) / 60
		local yaw = c.base.Rotation
		local shade = rand(0.78, 1.02)
		s.part.Color = C3(col.R * shade, col.G * shade, col.B * shade)
		s.part.Material = g.material
		sizeStone(s, V3(w * 1.25, h * 1.25, w * 0.55))
		local tall = h * 1.4
		run(function(at)
			local f = (at - now - wait) * 60
			if f < 0 then
				return true
			end
			local u = f / e.l
			if u >= 1 then
				s.busy = false
				move(s, FAR)
				return false
			end
			local up = h * min(1.08, 1.08 * easeOut(f / 7)) - h * 0.08 * smooth(7, 14, f)
			local y = up * (1 - smooth(0.62, 1, u)) - h * 1.02
			local base = CF(p.X, g.y + y, p.Z) * yaw * CFrame.fromEulerAnglesYXZ(lean * (0.35 + 0.65 * easeOut(f / 9)), a, roll)
			move(s, base * CF(0, tall * 0.44, 0))
			return true
		end)
	end
end

---------------------------------------------------------------- flat pictures in the world
type Sheet = { part: Part, front: Decal, back: Decal, busy: boolean }
local sheets: { Sheet } = {}
-- up in the picture points to "ahead", and its face looks along "normal"
local function sheetFrame(p: Vector3, normal: Vector3, ahead: Vector3): CFrame
	local z = -normal.Unit
	local y = (ahead - normal.Unit * ahead:Dot(normal.Unit)).Unit
	return CFrame.fromMatrix(p, y:Cross(z), y, z)
end
local function newSheet(): Sheet
	local part = Instance.new("Part")
	part.Name = "Sheet"
	part.Anchored = true
	part.CanCollide, part.CanQuery, part.CanTouch, part.CastShadow = false, false, false, false
	part.Transparency = 1
	part.Size = V3(1, 1, 0.05)
	local function face(id: Enum.NormalId): Decal
		local d = Instance.new("Decal")
		d.Face = id
		d.Transparency = 1
		d.Parent = part
		return d
	end
	local s = { part = part, front = face(Enum.NormalId.Front), back = face(Enum.NormalId.Back), busy = false }
	table.insert(sheets, s)
	return s
end
local function sheet(name: string, color: Color3, order: number, both: boolean?): Sheet?
	local id = texture(name)
	if id == "" then
		return nil
	end
	local found: Sheet? = nil
	for _, s in sheets do
		if not s.busy then
			found = s
			break
		end
	end
	local s = found or newSheet()
	s.busy = true
	for _, d in { s.front, s.back } do
		d.Texture = if d == s.front or both then id else ""
		d.Color3 = color
		d.ZIndex = order
		d.Transparency = 1
	end
	s.part.Parent = folder
	return s
end
local function clear(s: Sheet)
	s.busy = false
	s.part.Parent = nil
end
local function alpha(s: Sheet, a: number)
	local t = 1 - clamp(a, 0, 1)
	s.front.Transparency = t
	s.back.Transparency = t
end

function play.ring(c, e, now)
	local s = sheet("Ring", if e.c == "R" then C3(1, 0.35, 0.25) else COLORS[e.c], 4)
	if not s then
		return
	end
	local mid = place(c, vec(e.p))
	local cf = sheetFrame(V3(mid.X, groundAt(c, mid).y + 0.10, mid.Z), UP, turn(c, V3(rand(-1, 1), 0, 1)))
	run(function(at)
		local u = (at - now) * 60 / e.l
		if u >= 1 or u < 0 then
			clear(s)
			return false
		end
		local r = (1 + (e.R - 1) * easeOut(u)) * c.k * 2
		s.part.Size = V3(r, r, 0.05)
		s.part.CFrame = cf
		alpha(s, (1 - u) ^ 0.9)
		return true
	end)
end

-- a ring of air that leaves the mouth
function play.air(c, e, now)
	local s = sheet("AirRing", if e.c == "R" then COLORS.R else COLORS.A, 5, true)
	if not s then
		return
	end
	local p, d = vec(e.p), vec(e.d)
	run(function(at)
		local u = (at - now) * 60 / e.l
		if u >= 1 or u < 0 then
			clear(s)
			return false
		end
		local r = (1 + (e.R - 1) * easeOut(u)) * c.k * 2
		s.part.Size = V3(r, r, 0.05)
		s.part.CFrame = sheetFrame(place(c, p + d * (1 + e.go * u)), turn(c, d), UP)
		alpha(s, 0.55 * (1 - u) ^ 1.1)
		return true
	end)
end

function play.crack(c, e, now)
	local s = sheet("Crack", C3(1, 1, 1), 1)
	if not s then
		return
	end
	local mid = place(c, vec(e.p))
	s.part.CFrame = sheetFrame(V3(mid.X, groundAt(c, mid).y + 0.05, mid.Z), UP, turn(c, V3(sin(e.r), 0, cos(e.r))))
	run(function(at)
		local f = (at - now) * 60
		if f >= 150 then
			clear(s)
			return false
		end
		local r = e.R * 2.7 * c.k * (0.62 + 0.38 * easeOut(f / 6))
		s.part.Size = V3(r, r, 0.05)
		alpha(s, min(1, (150 - f) / 50))
		return true
	end)
end

---------------------------------------------------------------- black star of a hard hit
function play.ink(c, e, now)
	local id = texture("Ink")
	if id == "" then
		return
	end
	local at0 = Instance.new("Attachment")
	at0.Parent = anchor
	at0.WorldPosition = place(c, vec(e.p))
	local gui = Instance.new("BillboardGui")
	gui.Adornee = at0
	gui.LightInfluence = 0
	gui.Brightness = 1.6
	gui.ClipsDescendants = false
	local img = Instance.new("ImageLabel")
	img.BackgroundTransparency = 1
	img.Size = UDim2.fromScale(1, 1)
	img.Image = id
	img.ImageRectSize = V2(256, 256)
	img.ImageColor3 = if e.c == "R" then C3(1, 0.24, 0.16) else COLORS[e.c]
	img.Rotation = rand(0, 360)
	img.Parent = gui
	gui.Parent = folder
	run(function(at)
		local u = (at - now) * 60 / e.l
		if u >= 1 then
			gui:Destroy()
			at0:Destroy()
			return false
		end
		local i = clamp(floor(u * 16), 0, 15)
		img.ImageRectOffset = V2(i % 4 * 256, floor(i / 4) * 256)
		local s = 2.12 * (if e.c == "R" then 0.7 else 1) * e.s * (0.55 + 0.55 * easeOut(u * 2.4)) * c.k
		gui.Size = UDim2.fromScale(s, s)
		return true
	end)
end

function play.light(c, e, now)
	local at0 = Instance.new("Attachment")
	at0.Parent = anchor
	at0.WorldPosition = place(c, vec(e.p) + V3(0, 1.6, 0.6))
	local l = Instance.new("PointLight")
	l.Color = COLORS.R
	l.Range = min(60, 34 * c.k)
	l.Parent = at0
	run(function(at)
		local u = (at - now) * 60 / e.l
		if u >= 1 then
			at0:Destroy()
			return false
		end
		l.Brightness = e.b / 9 * (1 - u) ^ 2
		return true
	end)
end

---------------------------------------------------------------- claw marks: one curved Beam for each claw
local function along(p: Vector3, d: Vector3): CFrame
	local x = if d.Magnitude > 1e-4 then d.Unit else Vector3.xAxis
	local h = if abs(x.Y) > 0.98 then Vector3.xAxis else UP
	local z = x:Cross(h).Unit
	return CFrame.fromMatrix(p, x, z:Cross(x), z)
end
local function newBeam(picture: string, color: Color3, order: number): (Beam, Attachment, Attachment)
	local a, b = Instance.new("Attachment"), Instance.new("Attachment")
	a.Parent, b.Parent = anchor, anchor
	local m = Instance.new("Beam")
	m.Attachment0, m.Attachment1 = a, b
	m.Texture = texture(picture)
	m.Enabled = m.Texture ~= "" -- without its picture a Beam is a flat slab
	m.Color = ColorSequence.new(color)
	m.FaceCamera = true
	m.LightInfluence, m.LightEmission = 0, 0
	m.TextureMode = Enum.TextureMode.Stretch
	m.TextureLength, m.TextureSpeed = 1, 0
	m.Transparency = NumberSequence.new(0)
	m.ZOffset = order
	m.Parent = anchor
	return m, a, b
end

function play.claw(c, e, now)
	local m, a0, a1 = newBeam("Claw", COLORS[e.c], 0.6)
	m.Segments = 28
	m.Brightness = 1.7
	local b = e.b
	local p0, p1, p2, p3 = V3(b[1], b[2], b[3]), V3(b[4], b[5], b[6]), V3(b[7], b[8], b[9]), V3(b[10], b[11], b[12])
	-- the piece of the curve from s to t is a curve of the same kind
	local function point(t: number): Vector3
		local q = 1 - t
		return p0 * (q * q * q) + p1 * (3 * q * q * t) + p2 * (3 * q * t * t) + p3 * (t * t * t)
	end
	local function speed(t: number): Vector3
		local q = 1 - t
		return (p1 - p0) * (3 * q * q) + (p2 - p1) * (6 * q * t) + (p3 - p2) * (3 * t * t)
	end
	local long = e.to - e.f
	run(function(at)
		local f = (at - now) * 60
		local age = clamp((f - long) / e.hold, 0, 1)
		if age >= 1 then
			m:Destroy()
			a0:Destroy()
			a1:Destroy()
			return false
		end
		local x = clamp(f / long, 0.02, 1) * 4
		local i = min(3, floor(x))
		local head = e.t[i + 1] + (e.t[i + 2] - e.t[i + 1]) * (x - i)
		local tail = max(0, head - 0.95) + (head - max(0, head - 0.95)) * 0.55 * age * age
		local d = (head - tail) / 3 * c.k
		local v0, v1 = turn(c, speed(tail)), turn(c, speed(head))
		a0.CFrame = along(place(c, point(tail)), v0)
		a1.CFrame = along(place(c, point(head)), v1)
		m.CurveSize0, m.CurveSize1 = v0.Magnitude * d, v1.Magnitude * d
		local w = e.w * 0.78 * c.k * (1 - 0.7 * age)
		m.Width0, m.Width1 = w, w
		m.Transparency = NumberSequence.new(age ^ 2 * 0.9)
		return true
	end)
end

---------------------------------------------------------------- red shapes on the floor
function play.warn(c, e, now)
	if not Settings.Warnings then
		return
	end
	local part = Instance.new("Part")
	part.Name = "Warning"
	part.Anchored = true
	part.CanCollide, part.CanQuery, part.CanTouch, part.CastShadow = false, false, false, false
	part.Transparency = 1
	part.Size = V3(e.s[1] * 2 * c.k, e.s[2] * 2 * c.k, 0.05)
	local mid = place(c, vec(e.p))
	part.CFrame = sheetFrame(V3(mid.X, groundAt(c, mid).y + 0.07, mid.Z), UP, turn(c, Vector3.zAxis))
	local gui = Instance.new("SurfaceGui")
	gui.Face = Enum.NormalId.Front
	gui.SizingMode = Enum.SurfaceGuiSizingMode.PixelsPerStud
	gui.PixelsPerStud = 18
	gui.LightInfluence = 0
	gui.Brightness = 1.4
	local red = C3(1, 0.17, 0.11)
	local function frame(parent: Instance, clear0: number): Frame
		local f = Instance.new("Frame")
		f.BorderSizePixel = 0
		f.BackgroundColor3 = red
		f.BackgroundTransparency = clear0
		f.Parent = parent
		return f
	end
	local function round(f: Frame)
		local r = Instance.new("UICorner")
		r.CornerRadius = UDim.new(0.5, 0)
		r.Parent = f
	end
	local root = Instance.new("CanvasGroup")
	root.BackgroundTransparency = 1
	root.Size = UDim2.fromScale(1, if e.kind == "half" then 0.5 else 1)
	root.GroupTransparency = 1
	root.Parent = gui
	local tall = if e.kind == "half" then 2 else 1 -- half a circle: the clipped upper half of a whole one
	local edge = frame(root, 0.93)
	edge.AnchorPoint = V2(0.5, 0.5)
	edge.Position = UDim2.fromScale(0.5, tall / 2)
	edge.Size = UDim2.new(1, -10, tall, -10)
	local line = Instance.new("UIStroke")
	line.Color = red
	line.Thickness = 4
	line.Parent = edge
	local fill = frame(root, 0.68)
	if e.kind == "box" then
		fill.AnchorPoint = V2(0.5, 1)
		fill.Position = UDim2.new(0.5, 0, 1, -5)
	else
		round(edge)
		round(fill)
		fill.AnchorPoint = V2(0.5, 0.5)
		fill.Position = edge.Position
	end
	gui.Parent = part
	part.Parent = folder
	run(function(at)
		local f = (at - now) * 60
		local long = e.to - e.f
		if f > long + 3 or c.stopped then
			part:Destroy()
			return false
		end
		local u = clamp(f / long, 0, 1)
		fill.Size = if e.kind == "box" then UDim2.new(1, -10, u, -10 * u) else UDim2.new(u, -10 * u, tall * u, -10 * u)
		root.GroupTransparency = 1 - clamp(f / 6, 0, 1) * clamp((long + 3 - f) / 3, 0, 1) * 0.95
		return true
	end)
end

---------------------------------------------------------------- camera
local shakes: { { at: Vector3, t0: number, a: number, l: number, far: number } } = {}
function play.shake(c, e, now)
	if Settings.CameraShake > 0 then
		table.insert(shakes, { at = c.base.Position, t0 = os.clock(), a = e.a * Settings.CameraShake, l = e.l / 60, far = Settings.ShakeDistance * max(1, c.k) })
	end
end
local before: CFrame?, written: CFrame? = nil, nil
local function shakeCamera()
	local cam = workspace.CurrentCamera
	if not cam then
		return
	end
	if before and written and cam.CFrame == written then
		cam.CFrame = before -- a camera that stands still is not moved back by anyone else
	end
	before, written = nil, nil
	if #shakes == 0 then
		return
	end
	local now = os.clock()
	local off = Vector3.zero
	for i = #shakes, 1, -1 do
		local s = shakes[i]
		local u = (now - s.t0) / s.l
		if u >= 1 then
			table.remove(shakes, i)
		elseif (cam.CFrame.Position - s.at).Magnitude < s.far then
			local w = s.a * (if s.l > 0.5 then 0.7 * (1 - smooth(0.7, 1, u)) else (1 - u) ^ 1.5)
			local t = now * 60
			off += V3(sin(t * 1.9) * w, sin(t * 2.7 + 1) * w, sin(t * 2.3 + 2) * w * 0.4)
		end
	end
	if off.Magnitude > 0 then
		before = cam.CFrame
		cam.CFrame *= CF(off)
		written = cam.CFrame
	end
end

---------------------------------------------------------------- the rift: rows of black blocks that bite open, white along the edge
local function plain(name: string, color: Color3, neon: boolean): Part
	local p = Instance.new("Part")
	p.Name = name
	p.Anchored = true
	p.CanCollide, p.CanQuery, p.CanTouch, p.CastShadow = false, false, false, false
	p.TopSurface, p.BottomSurface = Enum.SurfaceType.Smooth, Enum.SurfaceType.Smooth
	p.Material = if neon then Enum.Material.Neon else Enum.Material.SmoothPlastic
	p.Color = color
	p.Parent = folder
	return p
end
local function hash(n: number): number
	local x = sin(n * 91.7 + 13.1) * 43758.5453
	return x - floor(x)
end
local BOSS_PARTS: { [string]: number } = { -- the frame of the entrance in which each part has come through
	Voidheart_Mask = 17, Voidheart_Jaw = 17, Voidheart_Eyes = 17,
	Voidheart_LeftArm = 58, Voidheart_LeftCuff = 58, Voidheart_RightArm = 44, Voidheart_RightCuff = 44,
	Voidheart_Mane = 54, Voidheart_Torso = 68, Voidheart_RightLeg = 92, Voidheart_LeftLeg = 116,
}
local function hide(c: Context, name: string, amount: number)
	local p = c.boss:FindFirstChild(name, true)
	if p and p:IsA("BasePart") then
		p.LocalTransparencyModifier = amount
		c.hidden[p] = amount > 0 or nil :: any
	end
end

local ROW, TALL, PLANE = 1.3, 12.67, -3.6
function play.rift(c, e, now)
	type Row = { y: number, c: number, sd: { number }, void: Part, edge: { Part }, wall: { Part }, inner: { Part }, ledge: { Part }, r: number, left: number, right: number }
	local rows: { Row } = {}
	for r = -10, 9 do
		local y = (r + 0.5) * ROW
		local row: Row = { y = y + 11.2, c = (r + 0.5) * ROW / TALL, sd = { 0, 1 }, r = r, void = plain("Void", C3(0, 0, 0), false), edge = {}, wall = {}, inner = {}, ledge = {}, left = 0, right = 0 }
		row.void.Reflectance = 0
		for i = 1, 2 do
			row.edge[i] = plain("Edge", C3(0.94, 0.95, 1), true)
			row.wall[i] = plain("Jaw", C3(0.115, 0.118, 0.14), false)
			row.inner[i] = plain("Jaw", C3(0.055, 0.056, 0.07), false)
			row.ledge[i] = plain("Edge", C3(0.94, 0.95, 1), true)
		end
		table.insert(rows, row)
	end
	-- how far one tooth stands from the middle
	local function jaw(row: Row, side: number, open: number, z: number): number
		if abs(row.c) > 1 then
			return -1
		end
		local op = smooth(0, 1, clamp(open * 1.55 - abs(row.c) * 0.55, 0, 1))
		local lens = max(0, 1 - row.c * row.c) ^ 0.62
		local a = hash(row.r * 2 + side * 37 + z)
		local bite = if (row.r + side) % 2 > 0.5 then 1.9 + 1.3 * a else 0.15 + 0.5 * a
		return (9.4 * lens - bite * (1 - 0.45 * open)) * op - (1 - op) * 0.02
	end
	-- pale lines that run through the dark
	local lines: { { b: Beam, y: number, a: Attachment, z: Attachment } } = {}
	for i = 1, 7 do
		local b, a0, a1 = newBeam("RiftLines", C3(0.45, 0.48, 0.62), 0)
		b.FaceCamera = false
		b.LightEmission = 1
		b.TextureMode = Enum.TextureMode.Wrap
		b.TextureLength = 16
		b.TextureSpeed = if i % 2 == 0 then 0.35 else -0.35
		b.Transparency = NumberSequence.new(0.55)
		b.Enabled = false
		table.insert(lines, { b = b, y = -0.3 + i * 2.95, a = a0, z = a1 })
	end
	local function done()
		for _, row in rows do
			row.void:Destroy()
			for i = 1, 2 do
				row.edge[i]:Destroy()
				row.wall[i]:Destroy()
				row.inner[i]:Destroy()
				row.ledge[i]:Destroy()
			end
		end
		for _, l in lines do
			l.b:Destroy()
			l.a:Destroy()
			l.z:Destroy()
		end
		for name in BOSS_PARTS do
			hide(c, name, 0)
		end
	end
	local function put(p: Part, x0: number, x1: number, y: number, z0: number, z1: number, tall: number?)
		local w = x1 - x0
		if w <= 0.02 then
			p.Transparency = 1
			return
		end
		p.Transparency = 0
		p.Size = V3(w, tall or ROW + 0.01, z1 - z0) * c.k
		table.insert(parts, p)
		table.insert(frames, c.base * CF(V3((x0 + x1) / 2, y, (z0 + z1) / 2) * c.k))
	end
	run(function(at)
		local f = (at - now) * 60 + e.f
		if f >= 186 or c.stopped then
			done()
			return false
		end
		local open = if f < 40 then 0.36 * smooth(3, 17, f) elseif f < 62 then 0.36 + 0.08 * smooth(44, 50, f) + 0.06 * smooth(58, 62, f) else (0.5 + 0.5 * easeOut((f - 65) / 10)) * (1 - smooth(166, 186, f) ^ 1.6)
		local edge = 0.10
		for _, row in rows do
			local w: { number } = { jaw(row, 0, open, 0), jaw(row, 1, open, 0) }
			-- side 1 is its left (+x), side 0 its right (-x)
			local left, right = w[2], w[1]
			if left < 0.02 then
				left = 0
			end
			if right < 0.02 then
				right = 0
			end
			local seen = open > 0.001 and abs(row.c) < 1 and (left + right > 0.02 or abs(row.c) < open * 2.4)
			row.left, row.right = left, right
			put(row.void, -right, left, row.y, PLANE - 2.3, PLANE - 1.9)
			local thin = if seen then edge else 0
			put(row.edge[1], left, left + thin, row.y, PLANE - 0.35, PLANE)
			put(row.edge[2], -right - thin, -right, row.y, PLANE - 0.35, PLANE)
			-- two darker rows of teeth further in
			local w1, w2 = jaw(row, 1, open, 5), jaw(row, 1, open, 9)
			local v1, v2 = jaw(row, 0, open, 5), jaw(row, 0, open, 9)
			put(row.wall[1], min(left, w1 * 0.93), left, row.y, PLANE - 1.1, PLANE - 0.3)
			put(row.wall[2], -right, -min(right, v1 * 0.93), row.y, PLANE - 1.1, PLANE - 0.3)
			put(row.inner[1], min(left, w2 * 0.84), left, row.y, PLANE - 1.9, PLANE - 1.1)
			put(row.inner[2], -right, -min(right, v2 * 0.84), row.y, PLANE - 1.9, PLANE - 1.1)
		end
		-- the white line also runs along the top and bottom of every tooth, so the outline is closed
		for i, row in rows do
			local up = rows[i + 1]
			local l1, r1 = if up then up.left else 0, if up then up.right else 0
			for q, pair in { { row.left, l1 }, { row.right, r1 } } do
				local near: number, far: number = min(pair[1], pair[2]), max(pair[1], pair[2])
				local stop = if far - near > 0.02 then far + edge else near
				local from, to = if q == 1 then near else -stop, if q == 1 then stop else -near
				put(row.ledge[q], from, to, row.y + ROW / 2, PLANE - 0.35, PLANE, edge)
			end
		end
		for _, l in lines do
			local half = 9.4 * max(0, 1 - ((l.y - 11.2) / TALL) ^ 2) ^ 0.62 * open - 1.6
			l.b.Enabled = half > 1 and l.b.Texture ~= ""
			if half > 1 then
				-- the width of a Beam that does not face the camera follows the attachments, so it stands upright here
				l.a.CFrame = c.base * CFrame.fromMatrix(V3(-half, l.y, PLANE - 1.85) * c.k, Vector3.xAxis, Vector3.yAxis, Vector3.zAxis)
				l.z.CFrame = c.base * CFrame.fromMatrix(V3(half, l.y, PLANE - 1.85) * c.k, Vector3.xAxis, Vector3.yAxis, Vector3.zAxis)
				l.b.FaceCamera = true
				l.b.Width0, l.b.Width1 = 4.6 * c.k, 4.6 * c.k
			end
		end
		for name, q in BOSS_PARTS do
			hide(c, name, if f < q then 1 else 0)
		end
		return true
	end)
end

---------------------------------------------------------------- the Cero
local function orbAt(f: number, r: number): (Vector3, Vector3)
	local list = Timeline.Orb
	local x = clamp((f - 34) / 2, 0, #list / 6 - 1.001)
	local i = floor(x)
	local u = x - i
	local function get(n: number): Vector3
		local q, w = i * 6 + n, (i + 1) * 6 + n
		return V3(list[q + 1], list[q + 2], list[q + 3]):Lerp(V3(list[w + 1], list[w + 2], list[w + 3]), u)
	end
	local d = get(3).Unit
	return get(0) + d * r * 0.9, d
end
local function beamEnd(f: number): number
	return 13 + 49 * clamp((f - 86) / 40, 0, 1) ^ 1.3
end

function play.cero(c, e, now)
	-- the ball
	local spot = Instance.new("Attachment")
	spot.Parent = anchor
	local light = Instance.new("PointLight")
	light.Color = COLORS.R
	light.Range = min(60, 46 * c.k)
	light.Parent = spot
	local gui = Instance.new("BillboardGui")
	gui.Adornee = spot
	gui.LightInfluence = 0
	gui.Brightness = 2.6
	gui.ClipsDescendants = false
	local ball = Instance.new("ImageLabel")
	ball.BackgroundTransparency = 1
	ball.Size = UDim2.fromScale(1, 1)
	ball.Image = texture("Orb")
	ball.ImageRectSize = V2(256, 256)
	ball.Parent = gui
	gui.Parent = folder
	-- light drawn in from all sides
	local shell = plain("Pull", C3(1, 0, 0), false)
	shell.Shape = Enum.PartType.Ball
	shell.Transparency = 1
	shell.Size = V3(1, 1, 1) * 21 * c.k
	local pull = (Emitters:FindFirstChild("Pull") :: ParticleEmitter):Clone()
	pull.Texture = texture("Streak")
	pull.Enabled = false
	pull.Speed = NumberRange.new(24 * c.k, 33 * c.k)
	pull.Size = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.5 * c.k), NumberSequenceKeypoint.new(1, 3.4 * c.k) })
	pull.Parent = shell
	-- the beam: a wide red haze, the torn body, and two sets of bright streaks that run faster
	local haze, h0, h1 = newBeam("Glow", COLORS.R, -0.5)
	haze.LightEmission, haze.Brightness = 1, 0.8
	local body, b0, b1 = newBeam("Beam", C3(1, 1, 1), 0.5)
	body.Brightness = 1.15
	body.TextureMode, body.TextureLength, body.TextureSpeed = Enum.TextureMode.Wrap, 19 * c.k, 5.2
	local run1, s0, s1 = newBeam("BeamStreak", C3(1, 0.24, 0.15), 1)
	run1.Brightness = 1.4
	run1.TextureMode, run1.TextureLength, run1.TextureSpeed = Enum.TextureMode.Wrap, 26 * c.k, 6.5
	local beams = { { haze, h0, h1, 9.2 }, { body, b0, b1, 4.6 }, { run1, s0, s1, 4.0 } } :: { any }
	-- the trench, laid piece by piece as the beam runs on
	local trench: { { s: Sheet, hot: Sheet?, f: number } } = {}
	local PIECE, nextZ = 6.13, 13
	local function lay(f: number)
		while nextZ < 61 and beamEnd(f) >= nextZ + PIECE * 0.5 do
			local burn, hot = sheet("Burn", C3(1, 1, 1), 2), sheet("Molten", C3(1, 1, 1), 3)
			if not burn then
				nextZ = 99
				return
			end
			local p = place(c, V3(0, 0, nextZ + PIECE / 2))
			local cf = sheetFrame(V3(p.X, groundAt(c, p).y + 0.07, p.Z), UP, turn(c, Vector3.zAxis))
			for _, s in { burn, hot } :: { Sheet } do
				s.part.Size = V3(6.8, PIECE + 0.05, 0.05) * c.k
				s.part.CFrame = cf
			end
			table.insert(trench, { s = burn, hot = hot, f = f })
			nextZ += PIECE
		end
	end
	-- the night turns red
	local grade: ColorCorrectionEffect? = nil
	if Settings.RedNight then
		local g = Instance.new("ColorCorrectionEffect")
		g.Name = "VoidheartCero"
		g.Parent = Lighting
		grade = g
	end
	local function off()
		gui:Destroy()
		spot:Destroy()
		shell:Destroy()
		for _, b in beams do
			b[1]:Destroy()
			b[2]:Destroy()
			b[3]:Destroy()
		end
	end
	local over = false
	run(function(at)
		local f = (at - now) * 60 + e.f
		if (f >= 136 or c.stopped) and not over then
			over = true
			off()
		end
		if not over then
			if f >= 34 then
				local r = if f < 80 then 0.22 + 1.35 * smooth(34, 78, f) + 0.06 * sin(f * 1.3) elseif f < 84 then 1.57 - 0.55 * smooth(80, 84, f) else 1.75 * (1 - smooth(124, 134, f)) * (1 + 0.05 * sin(f * 1.7))
				local p, d = orbAt(f, min(r, 1.6))
				spot.CFrame = CF(place(c, p + d * 0.55))
				local s = max(0.02, r * 2.2) * c.k
				gui.Size = UDim2.fromScale(s, s)
				local i = floor(f * 0.55) % 16
				ball.ImageRectOffset = V2(i % 4 * 256, floor(i / 4) * 256)
				light.Brightness = (1 + 7 * smooth(34, 80, f)) * (1 - 0.9 * smooth(120, 134, f))
			else
				gui.Size = UDim2.fromScale(0, 0)
				light.Brightness = 0
			end
			local p = orbAt(clamp(f + 9, 34, 83), 1.2)
			shell.CFrame = CF(place(c, p))
			pull.Enabled = f > 26 and f < 79
			pull.Rate = 40 + 110 * smooth(26, 70, f)
			local w = easeOut((f - 84) / 4) * (1 - 0.75 * smooth(120, 132, f)) * (1 + 0.05 * sin(f * 1.9)) * (1 + 0.35 * exp(-max(0, f - 84) / 4))
			local on = f >= 84 and f < 133
			local a, z = orbAt(f, 1.6), beamEnd(f)
			-- it runs on into the ground, so the end is cut by the floor and not by a straight edge
			local from, to = place(c, a), place(c, V3(0, 0, z) + (V3(0, 0, z) - a).Unit * (2.6 / max(0.12, a.Y / (V3(0, 0, z) - a).Magnitude)))
			for _, b in beams do
				local m = b[1] :: Beam
				m.Enabled = on and m.Texture ~= ""
				if on then
					b[2].CFrame = along(from, to - from)
					b[3].CFrame = along(to, to - from)
					m.Width0, m.Width1 = b[4] * w * 0.62 * c.k, b[4] * w * c.k
					m.Transparency = NumberSequence.new((if m == haze then 0.35 else 0) + (if m == haze then 0.65 else 1) * smooth(122, 133, f))
				end
			end
			if on then
				lay(f)
			end
		end
		for i = #trench, 1, -1 do
			local q = trench[i]
			local age = clamp((f - q.f) / 95, 0, 1)
			alpha(q.s, 1 - smooth(190, 236, f))
			if q.hot then
				local h = 1 - age * age
				q.hot.front.Color3 = C3(1.7, 1.7, 1.7):Lerp(C3(1.1, 0.25, 0.15), age)
				alpha(q.hot, h)
			end
		end
		if grade then
			local dark = if c.stopped then 0 else smooth(30, 80, f) * (1 - smooth(83, 86, f)) * 0.42 + smooth(83, 86, f) * (1 - smooth(118, 140, f)) * 0.18
			local red = if c.stopped then 0 else (smooth(40, 84, f) * 0.35 + smooth(83, 86, f) * 0.45) * (1 - smooth(118, 140, f))
			grade.Brightness = -0.16 * dark
			grade.TintColor = C3(1, 1 - 0.42 * red, 1 - 0.36 * red)
		end
		if f >= 236 or (over and c.stopped) then
			for _, q in trench do
				clear(q.s)
				if q.hot then
					clear(q.hot)
				end
			end
			if grade then
				grade:Destroy()
			end
			return false
		end
		return true
	end)
end

---------------------------------------------------------------- the end: three cracks, the mask splits, the body goes from the feet up
local FALL = { -- part, first and last frame
	{ "Voidheart_LeftLeg", 152, 176 }, { "Voidheart_RightLeg", 152, 176 }, { "Voidheart_LeftCuff", 152, 174 }, { "Voidheart_RightCuff", 152, 174 },
	{ "Voidheart_LeftArm", 162, 196 }, { "Voidheart_RightArm", 162, 196 }, { "Voidheart_Torso", 172, 208 }, { "Voidheart_Mane", 194, 222 },
	{ "Voidheart_Jaw", 204, 232 },
} :: { any }
function play.death(c, e, now)
	local mask = c.boss:FindFirstChild("Voidheart_Mask", true) :: BasePart?
	local fall = table.clone(FALL)
	local head = c.boss:FindFirstChild("Head", true)
	local halves: { { part: BasePart, sd: number, cf: CFrame, skin: boolean } } = {}
	local k = c.k
	if assets and mask and head and head:IsA("Bone") then
		for name, sd in { MaskLeft = 1, MaskRight = -1 } :: { [string]: number } do
			local source = assets:FindFirstChild(name)
			if source and source:IsA("BasePart") then
				local p = source:Clone()
				p.Anchored = true
				p.CanCollide, p.CanQuery, p.CanTouch = false, false, false
				p.Size = source.Size * k / assetScale
				local rel = assetBase:ToObjectSpace(source.CFrame)
				for _, skin in p:GetChildren() do
					skin:Destroy()
				end
				pcall(function()
					(p :: any).TextureID = texture("MaskCrack1")
				end)
				p.Parent = folder
				table.insert(halves, { part = p, sd = sd, cf = CF(rel.Position / assetScale * k) * rel.Rotation, skin = true })
				local lining = assets:FindFirstChild(name .. "Inside")
				if lining and lining:IsA("BasePart") then
					local q = lining:Clone()
					q.Anchored = true
					q.CanCollide, q.CanQuery, q.CanTouch, q.CastShadow = false, false, false, false
					q.Size = lining.Size * k / assetScale
					q.Color = C3(0.02, 0.018, 0.022)
					q.Material = Enum.Material.SmoothPlastic
					local r = assetBase:ToObjectSpace(lining.CFrame)
					q.Parent = folder
					table.insert(halves, { part = q, sd = sd, cf = CF(r.Position / assetScale * k) * r.Rotation, skin = false })
				end
			end
		end
	end
	if #halves >= 2 then
		hide(c, "Voidheart_Mask", 1)
	else
		table.insert(fall, { "Voidheart_Mask", 204, 234 })
	end
	local stage = 1
	run(function(at)
		local f = (at - now) * 60
		if c.stopped or f > 262 then
			for _, h in halves do
				h.part:Destroy()
			end
			if c.stopped then
				for _, q in fall do
					hide(c, q[1], 0)
				end
				hide(c, "Voidheart_Mask", 0)
				hide(c, "Voidheart_Eyes", 0)
			end
			return false
		end
		local want = if f >= 86 then 3 elseif f >= 46 then 2 else 1
		if want ~= stage then
			stage = want
			for _, h in halves do
				if not h.skin then
					continue
				end
				pcall(function()
					(h.part :: any).TextureID = texture("MaskCrack" .. want)
				end)
			end
		end
		if #halves >= 2 and head then
			-- where the head bone has carried the mask to
			local here = VFX.Frame(c.boss)
			local moved = (head :: Bone).TransformedWorldCFrame * (head :: Bone).WorldCFrame:Inverse() * here
			local split = easeOut((f - 128) / 26) + 0.35 * smooth(150, 236, f)
			local gone = smooth(208, 236, f)
			for _, h in halves do
				local pivot = CF(V3(0, 13.1, 0) * k)
				local open = CF(V3(h.sd * split * 0.16, -split * 0.16, 0) * k) * pivot * CFrame.Angles(0, 0, -h.sd * split * 0.4) * pivot:Inverse()
				h.part.CFrame = moved * open * h.cf
				h.part.Transparency = gone
			end
		end
		hide(c, "Voidheart_Eyes", if f >= 128 then 1 else 0)
		for _, q in fall do
			if f >= q[2] then
				hide(c, q[1], smooth(q[2], q[3], f))
			end
		end
		return true
	end)
end

---------------------------------------------------------------- phase 2
local rage: { [Model]: { ParticleEmitter } } = {}
function VFX.SetRage(boss: Model, on: boolean)
	local list = rage[boss]
	if on and not list then
		loadAssets()
		local made: { ParticleEmitter } = {}
		local _, k = VFX.Frame(boss)
		for name, rate in { Chest = 9, LeftUpperArm = 4, RightUpperArm = 4 } :: { [string]: number } do
			local bone = boss:FindFirstChild(name, true)
			if bone and bone:IsA("Attachment") then
				local em = (Emitters:FindFirstChild("Rage") :: ParticleEmitter):Clone()
				em.Texture = texture("Smoke")
				em.Rate = rate
				em.Size = NumberSequence.new(2.4 * k, 5.6 * k)
				em.Enabled = true
				em.Parent = bone
				table.insert(made, em)
			end
		end
		if #made > 0 then
			rage[boss] = made
			boss.Destroying:Once(function()
				rage[boss] = nil
			end)
		end
	elseif not on and list then
		rage[boss] = nil
		for _, em in list do
			em.Enabled = false
			task.delay(2, function()
				em:Destroy()
			end)
		end
	end
end

---------------------------------------------------------------- the clock
local contexts: { Context } = {}
local latest: { [Model]: Context } = {} -- the attack of each boss
local steps: { [Model]: Context } = {} -- its walk or run

function VFX.TravelAt(move0: string, seconds: number): number
	local list = Timeline.Travel[move0]
	if not list then
		return 0
	end
	local x = clamp(seconds * 30, 0, #list - 1)
	local i = floor(x)
	return list[i + 1] + ((list[i + 2] or list[i + 1]) - list[i + 1]) * (x - i)
end

local function finish(c: Context)
	c.done, c.stopped = true, true
	for p in c.hidden do
		p.LocalTransparencyModifier = 0
	end
	table.clear(c.hidden)
end

function VFX.Stop(boss: Model)
	for _, list in { latest, steps } do
		local c = list[boss]
		if c then
			list[boss] = nil
			finish(c)
		end
	end
end

function VFX.Play(boss: Model, move0: string, track: AnimationTrack?): () -> ()
	assert(Timeline.Events[move0], `Voidheart effects: there is no move called "{move0}"`)
	loadAssets()
	warm()
	local loop = Timeline.Loop[move0] == true
	local list = if loop then steps else latest -- walking on does not break off an attack
	local old = list[boss]
	if old then
		finish(old)
	end
	local rays = RaycastParams.new()
	rays.FilterType = Enum.RaycastFilterType.Exclude
	rays.RespectCanCollide = true -- hitboxes and trigger zones are not the floor
	local ignore: { Instance } = { folder, boss }
	for _, c in contexts do
		table.insert(ignore, c.boss)
	end
	for _, p in Players:GetPlayers() do
		if p.Character then
			table.insert(ignore, p.Character)
		end
	end
	rays.FilterDescendantsInstances = ignore
	local base, k = VFX.Frame(boss)
	local c: Context = { boss = boss, move = move0, base = base, k = k, track = track, clock = 0, seen = 0, next = 1, last = 0, loop = loop, done = false, stopped = false, hidden = {}, jobs = {}, rays = rays }
	list[boss] = c
	table.insert(contexts, c)
	if move0 == "Entrance" then
		for name in BOSS_PARTS do
			hide(c, name, 1) -- already while the animation is still loading
		end
	end
	return function()
		if list[boss] == c then
			list[boss] = nil
			finish(c)
		end
	end
end

local LONG = { rift = true, cero = true, death = true }
local function advance(c: Context, dt: number)
	local boss, track = c.boss, c.track
	local long = Timeline.Length[c.move]
	if c.done then
		c.clock += dt
		return
	end
	if not boss:IsDescendantOf(game) then
		finish(c)
		return
	end
	local f: number
	if track and track.IsPlaying and (c.loop or c.clock * 60 < long - 2) then
		local at = track.TimePosition
		c.clock += if at >= c.seen then at - c.seen else at
		c.seen = at
		f = if c.loop then at * 60 % long else at * 60
	elseif track and not track.IsPlaying and c.loop then
		c.done = true
		return
	elseif track and not track.IsPlaying and c.clock * 60 < long - 15 then
		if latest[boss] == c then
			latest[boss] = nil
		end
		finish(c) -- cut short
		return
	else
		c.clock += dt
		f = if c.loop then c.clock * 60 % long else c.clock * 60
	end
	if c.loop and f < c.last - long * 0.5 then
		c.next = 1
	end
	c.last = f
	-- places are counted from the spot where the move started. If your game moves the boss further, less or not at all, the effects go with it
	local here, k = VFX.Frame(boss)
	c.base, c.k = here * CF(0, 0, -VFX.TravelAt(c.move, f / 60) * k), k
	local list = Timeline.Events[c.move]
	local attack = latest[boss]
	local quiet = c.loop and attack ~= nil and not attack.done
	current = c
	while list[c.next] and list[c.next].f <= f do
		local e = list[c.next]
		c.next += 1
		-- someone who joins in the middle of a move does not get everything that is already over at once
		if quiet or (f - e.f > 15 and not LONG[e.k] and not (e.k == "warn" and e.to > f)) then
			continue
		end
		-- each effect starts at the time it should have started, so nothing drifts at a low frame rate
		local ok, problem = pcall(play[e.k], c, e, c.clock - (f - e.f) / 60)
		if not ok then
			warn(`Voidheart effects, {c.move} frame {e.f}, {e.k}: {problem}`)
		end
	end
	current = nil
	if not c.loop and f >= long and not list[c.next] then
		c.done = true
	end
end

local before0 = os.clock()
local function step()
	local now = os.clock()
	local dt = now - before0
	before0 = now
	for i = #contexts, 1, -1 do
		local c = contexts[i]
		advance(c, dt)
		local jobs = c.jobs
		for j = #jobs, 1, -1 do
			if not jobs[j](c.clock) then
				jobs[j] = jobs[#jobs]
				jobs[#jobs] = nil
			end
		end
		if c.done and #jobs == 0 then
			table.remove(contexts, i)
		end
	end
	for boss, c in latest do
		if not boss:IsDescendantOf(game) then
			latest[boss] = nil
			finish(c)
		end
	end
	for boss, c in steps do
		if c.done then
			steps[boss] = nil
		end
	end
	if #parts > 0 then
		workspace:BulkMoveTo(parts, frames, Enum.BulkMoveMode.FireCFrameChanged)
		table.clear(parts)
		table.clear(frames)
	end
end

task.spawn(function()
	if not game:IsLoaded() then
		game.Loaded:Wait()
	end
	if loadAssets() then
		warm()
	end
end)
RunService.PreRender:Connect(step)
RunService:BindToRenderStep("VoidheartShake", Enum.RenderPriority.Camera.Value + 1, shakeCamera)

return VFX
