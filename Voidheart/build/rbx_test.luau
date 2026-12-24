-- lune run build/rbx_test.luau            every move, on two bosses, at three frame rates
-- lune run build/rbx_test.luau dump out.json Cero:100 ...     the state at the given moments, for the picture check
local M = require("./rbx_mock")
local r = require("@lune/roblox")
local fs = require("@lune/fs")
local process = require("@lune/process")
local serde = require("@lune/serde")
local CF, V3 = r.CFrame, r.Vector3
local pack = M.install()
local bare = process.args[1] == "bare" -- as if Voidheart_VFX.fbx was never imported
if not bare then M.pack3d(CF.new(30, 3, -12) * CF.Angles(0, 1.1, 0) * CF.Angles(-math.pi / 2, 0, 0), 0.37) end
local VFX, T = M.require(pack.VFX), M.require(pack.Timeline)
local live = M.workspace:FindFirstChild("VoidheartEffects_Live")
local function n3(v) return { v.X, v.Y, v.Z } end
local function cf(c) return { c:GetComponents() } end
local function seq(s) local o = {}; for _, k in s.Keypoints do table.insert(o, { k.Time, k.Value }) end; return o end
local function col(c) return { c.R, c.G, c.B } end
local function vis(d) return not (d:IsA("BasePart") and d.CFrame.Position.Y > 10000) end
local function snapshot(boss)
	local o = { parts = {}, decals = {}, beams = {}, bills = {}, warns = {}, emits = {}, lights = {}, hidden = {}, pulls = {} }
	for _, d in live:GetDescendants() do
		if d:IsA("BasePart") and d.Transparency < 1 and vis(d) then table.insert(o.parts, { d.Name, d.ClassName, cf(d.CFrame), n3(d.Size), col(d.Color), d.Transparency, tostring(d.Material), d.ClassName == "MeshPart" and d.TextureID or "" })
		elseif d:IsA("Decal") and d.Transparency < 1 and d.Texture ~= "" then table.insert(o.decals, { d.Texture, cf(d.Parent.CFrame), n3(d.Parent.Size), col(d.Color3), d.Transparency, tostring(d.Face), d.ZIndex })
		elseif d:IsA("ParticleEmitter") and d.Enabled and d.Name == "Pull" then table.insert(o.pulls, { at = n3(d.Parent.CFrame.Position), R = d.Parent.Size.X / 2, rate = d.Rate, speed = d.Speed.Min })
		elseif d:IsA("Beam") and d.Enabled ~= false then local a, b = d.Attachment0.CFrame, d.Attachment1.CFrame; local p0, p3 = a.Position, b.Position; table.insert(o.beams, { d.Texture, { n3(p0), n3(p0 + a.RightVector * (d.CurveSize0 or 0)), n3(p3 - b.RightVector * (d.CurveSize1 or 0)), n3(p3) }, d.Width0, d.Width1, col(d.Color.Keypoints[1].Value), d.Transparency.Keypoints[1].Value, d.Brightness, d.LightEmission, tostring(d.TextureMode), d.TextureLength, d.TextureSpeed, d.ZOffset })
		elseif d:IsA("BillboardGui") and d.Size then local i = d:FindFirstChildWhichIsA("ImageLabel"); table.insert(o.bills, { i.Image, n3(d.Adornee.CFrame.Position), d.Size.X.Scale, i.ImageRectOffset and { i.ImageRectOffset.X, i.ImageRectOffset.Y } or { 0, 0 }, col(i.ImageColor3 or r.Color3.new(1, 1, 1)), d.Brightness, i.Rotation or 0 })
		elseif d:IsA("SurfaceGui") then local g = d:FindFirstChildWhichIsA("CanvasGroup"); local fr = {}; for _, q in g:GetChildren() do local w, h, p, a = q.Size, q.Size, q.Position, q.AnchorPoint; table.insert(fr, { w.X.Scale, w.X.Offset, h.Y.Scale, h.Y.Offset, p.X.Scale, p.X.Offset, p.Y.Scale, p.Y.Offset, a.X, a.Y, q.BackgroundTransparency, q:FindFirstChildWhichIsA("UICorner") and 1 or 0, q:FindFirstChildWhichIsA("UIStroke") and 4 or 0 }) end; table.insert(o.warns, { cf(d.Parent.CFrame), n3(d.Parent.Size), g.Size.Y.Scale, g.GroupTransparency, fr }) end
	end
	for _, q in M.emits do local e = q.e; if M.now - q.t < e.Lifetime.Max then table.insert(o.emits, { t = M.now - q.t, n = q.n, cf = cf(q.cf), tex = e.Texture, life = { e.Lifetime.Min, e.Lifetime.Max }, speed = { e.Speed.Min, e.Speed.Max }, spread = e.SpreadAngle and e.SpreadAngle.X or 0, size = seq(e.Size), alpha = seq(e.Transparency), color = col(e.Color.Keypoints[1].Value), color2 = col(e.Color.Keypoints[#e.Color.Keypoints].Value), drag = e.Drag, acc = e.Acceleration and n3(e.Acceleration) or { 0, 0, 0 }, para = tostring(e.Orientation):find("Parallel") ~= nil, li = e.LightInfluence, b = e.Brightness or 1 }) end end
	for _, p in boss:GetChildren() do if p:IsA("BasePart") and (p.LocalTransparencyModifier or 0) > 0 then o.hidden[p.Name] = p.LocalTransparencyModifier end end
	return o
end

if process.args[1] == "dump" then
	local boss = M.boss(CF.new(), 1)
	local out = {}
	for i = 3, #process.args do
		local move, at = process.args[i]:match("(%a+):([%d%.]+)")
		VFX.Stop(boss); for _ = 1, 400 do M.step(1 / 20) end
		table.clear(M.emits); M.seed(12345); boss:PivotTo(CF.new())
		VFX.Play(boss, move)
		local t0 = M.now
		while (M.now - t0) * 60 < tonumber(at) - 0.01 do M.step(1 / 60); boss:PivotTo(CF.new(0, 0, VFX.TravelAt(move, M.now - t0))) end
		local s = snapshot(boss); s.move, s.f = move, tonumber(at); table.insert(out, s)
	end
	fs.writeFile(process.args[2], serde.encode("json", out))
	for _, w in M.warnings do print("WARNING", w) end
	return
end

-- 1. every move runs, and leaves nothing behind
local bad = 0
local function say(ok, text) if not ok then bad += 1 end; print((if ok then "ok    " else "FAIL  ") .. text) end
local function leftovers() local parts, other = 0, 0; for _, d in live:GetDescendants() do if d:IsA("BasePart") and d.Name ~= "Anchor" and vis(d) then parts += 1 elseif d:IsA("Beam") or d:IsA("BillboardGui") or d:IsA("Light") or d:IsA("SurfaceGui") then other += 1 end end; return parts + other end
local MOVES = { "Entrance", "ClawSwipes", "GroundSmash", "LeapSlam", "Charge", "Grab", "Cero", "Roar", "Death", "Walk", "Run" }
local function play(boss, base, move, fps, watch)
	table.clear(M.emits); M.seed(777); boss:PivotTo(base); M.moved = 0
	local _, k = VFX.Frame(boss)
	VFX.Play(boss, move); local t0 = M.now; local long = T.Loop[move] and 2.5 or T.Length[move] / 60
	while M.now - t0 < long do M.step(1 / fps); boss:PivotTo(base * CF.new(0, 0, VFX.TravelAt(move, M.now - t0) * k)); if watch then watch((M.now - t0) * 60) end end
	local n = 0; for _, e in M.emits do n += e.n end
	return n
end
local one, two = M.boss(CF.new(), 1), nil
local turned = CF.new(140, 0, -60) * CF.Angles(0, 2.1, 0)
two = M.boss(turned, 0.7)
for _, move in MOVES do
	local w0 = if bare then 1 else #M.warnings
	local a = play(one, CF.new(), move, 60)
	local most = M.moved
	if move ~= "Death" then VFX.Stop(one) end
	for _ = 1, 260 do M.step(1 / 30) end
	local left = leftovers()
	play(two, turned, move, 30); VFX.Stop(two); for _ = 1, 260 do M.step(1 / 30) end
	local small = leftovers()
	local b = play(one, CF.new(), move, 30); VFX.Stop(one); for _ = 1, 260 do M.step(1 / 30) end
	local c = play(one, CF.new(), move, 144); VFX.Stop(one); for _ = 1, 260 do M.step(1 / 30) end
	local shown = true; for _, p in one:GetChildren() do if p:IsA("BasePart") and (p.LocalTransparencyModifier or 0) ~= 0 then shown = false end end
	say(#M.warnings == w0 and left == 0 and small == 0 and leftovers() == 0 and shown and a == b and a == c, `{move}: {a} particles at 60, {b} at 30, {c} at 144 frames a second, {most} stones moving at most, {left} things left behind`)
end
-- 2. the same effects on a turned, smaller boss land in the same places
do
	local function grab(boss, base, k, move, at) local out = {}; play(boss, base, move, 60, function(f) if #out == 0 and f >= at then for _, d in live:GetDescendants() do if d:IsA("BasePart") and d.Name ~= "Anchor" and vis(d) and (d.Transparency < 1 or d.Name == "Sheet" or d.Name == "Pull") then table.insert(out, { d.Name, (base:Inverse() * d.CFrame).Position / k, d.CFrame }) end end end end); VFX.Stop(boss); for _ = 1, 260 do M.step(1 / 30) end; return out end
	for _, q in { { "Entrance", 90 }, { "Death", 150 }, { "Cero", 125 }, { "GroundSmash", 60 } } do
		local a, b = grab(one, CF.new(), 1, q[1], q[2]), grab(two, turned, 0.7, q[1], q[2])
		local far, seen = 0, 0; for i, x in a do local y = b[i]; if x[1] ~= "Rock" and x[1] ~= "Slab" and x[1] ~= "Sheet" then seen += 1; far = math.max(far, y and (x[2] - y[2]).Magnitude or 99) end end
		say(#a == #b and far < 0.02, `{q[1]} on the turned boss: {#a} and {#b} parts, {seen} fixed ones, furthest off {string.format("%.4f", far)} studs`)
	end
end
-- 3. started by an animation, stopped half way
do
	local s = M.require(pack.Settings); s.Animations.Cero = "rbxassetid://555"
	M.run(pack.AutoPlay)
	local animator = one:FindFirstChildWhichIsA("Animator", true)
	local an = M.new("Animation"); an.AnimationId = "http://www.roblox.com/asset/?id=555"; local t = animator:LoadAnimation(an); t:Play(); local t0 = M.now
	while M.now - t0 < 100 / 60 do M.step(1 / 60) end
	local on = 0; for _, d in live:GetDescendants() do if d:IsA("Beam") then on += 1 end end
	t:Stop(); for _ = 1, 3 do M.step(1 / 60) end
	local off = 0; for _, d in live:GetDescendants() do if d:IsA("Beam") then off += 1 end end
	say(on == 3 and off == 0, `the animation starts the Cero by its id: {on} beams, {off} after it is cut short`)
	for _, name in { "Voidheart_GroundSmash", "Ground Smash", "Walk" } do table.clear(M.emits); local a2 = M.new("Animation"); a2.Name = name; a2.AnimationId = "rbxassetid://1"; local q = animator:LoadAnimation(a2); q:Play(); for _ = 1, 70 do M.step(1 / 60) end; say(#M.emits > 0, `an animation called "{name}" is recognised`); q:Stop(); for _ = 1, 200 do M.step(1 / 30) end end
	-- a looping walk ends when its track ends, also after many rounds
	local function fire(name, long, looped) M.trackLong = long; local a = M.new("Animation"); a.Name = name; a.AnimationId = "rbxassetid://1"; local q = animator:LoadAnimation(a); q.Looped = looped; q:Play(); return q end
	local w = fire("Walk", T.Length.Walk / 60, true); for _ = 1, 300 do M.step(1 / 60) end; local n1 = #M.emits; w:Stop(); M.step(1 / 60); local n2 = #M.emits; for _ = 1, 300 do M.step(1 / 60) end
	say(n1 > 4 and #M.emits == n2, `footsteps stop with the walk: {n1} bursts, {#M.emits - n2} after it`)
	local function beams() local n = 0; for _, d in live:GetDescendants() do if d:IsA("Beam") and d.Enabled ~= false then n += 1 end end; return n end
	local c1 = fire("Cero", T.Length.Cero / 60, false); for _ = 1, 100 do M.step(1 / 60) end; local w2 = fire("Walk", T.Length.Walk / 60, true); for _ = 1, 10 do M.step(1 / 60) end; say(bare or beams() == 3, `a walk under the Cero does not end it: {beams()} beams`); c1:Stop(); w2:Stop(); for _ = 1, 300 do M.step(1 / 60) end
	local c2 = fire("Cero", T.Length.Cero / 60, false); c2.Speed = 2; for _ = 1, 52 do M.step(1 / 60) end; local fast = beams(); c2.Speed = 0; for _ = 1, 200 do M.step(1 / 60) end; local held = beams(); c2.Speed = 1; for _ = 1, 40 do M.step(1 / 60) end; local after = beams(); for _ = 1, 300 do M.step(1 / 60) end
	say(bare or fast == 3 and held == 3 and after == 0 and leftovers() == 0, `double speed, a pause, then normal: {fast}, {held}, {after} beams`)
	local d1 = fire("Death", T.Length.Death / 60, false); d1.Speed = 2; for _ = 1, 400 do M.step(1 / 60) end; local gone = 0; for _, p in one:GetChildren() do if p:IsA("BasePart") and (p.LocalTransparencyModifier or 0) >= 0.99 then gone += 1 end end; say(gone == 11, `after a fast death {gone} of 11 parts stay hidden`)
	table.clear(M.emits); M.trackLong = T.Length.GroundSmash / 60; local late = animator:LoadAnimation((function() local a = M.new("Animation"); a.Name = "GroundSmash"; a.AnimationId = "rbxassetid://1"; return a end)()); late.TimePosition = 1.75; late:Play(); M.step(1 / 60); say(#M.emits <= 2, `joining late: {#M.emits} old bursts at once`); late:Stop(); for _ = 1, 200 do M.step(1 / 60) end
	local e1 = fire("Entrance", T.Length.Entrance / 60, false); local seen = 0; for _, p in one:GetChildren() do if p:IsA("BasePart") and (p.LocalTransparencyModifier or 0) == 0 then seen += 1 end end; say(seen == 0, `before the rift opens {seen} parts of the boss can be seen`); e1:Stop(); for _ = 1, 300 do M.step(1 / 60) end
	M.trackLong = nil
	local gui = M.gui:FindFirstChild("VoidheartTest"); local nb = 0
	for _, b in gui:GetDescendants() do if b:IsA("TextButton") then nb += 1; b.Activated:Fire(); for _ = 1, 40 do M.step(1 / 30) end end end
	for _ = 1, 400 do M.step(1 / 30) end
	say(nb == 10, `{nb} test buttons pressed one after the other`)
end
-- 4. without the pictures
do
	local w = #M.warnings; one:Destroy(); for _ = 1, 5 do M.step(1 / 30) end; say(#M.warnings == w, "the boss can be removed at any time")
end
if bare then say(#M.warnings == 1, "without the import: one warning, no errors") end
for i, w in M.warnings do if i < 12 then print("WARNING", w) end end
print(if bad == 0 then "all good" else bad .. " failed")
