--[[
	What the Void Goliath's effects do in every move. 60 frames are one second.
	Places are studs from the ground under the Goliath when the move starts: to its left, up, ahead.

	events: { frame, function }            happens once, on that frame
	        { { first, last, every }, … }  happens again and again
	draw:   runs on every frame while the move plays
	Change a number, press Play, look at it with the test buttons.
]]
local Folder = script.Parent
local Engine = require(Folder:WaitForChild("Engine"))
local Tracks = require(Folder:WaitForChild("Tracks"))

local cl, ss, eo, mix, rnd, curve = Engine.cl, Engine.ss, Engine.eo, Engine.mix, Engine.rnd, Engine.curve
local V3, RGB = Vector3.new, Color3.fromRGB
local UP = Vector3.yAxis
local TAU = math.pi * 2

local RED = RGB(255, 46, 34)
local INK = RGB(12, 11, 16)
local PALE = RGB(222, 214, 232)
local GOLD = RGB(255, 214, 122)
local BONE = RGB(224, 214, 190)
local FLESH = RGB(112, 30, 40)
local AIR = RGB(232, 228, 220)

local Moves = {}

---------------------------------------------------------------- used by several moves
-- footfall: dust, stones and a front that runs outward
local function step(p, foot, n, speed, size, chips)
	local s = p.travelled or Vector3.zero
	p:dust(foot.X, foot.Z + s.Z, n, 1.3, speed, size, { life = 52, alpha = 0.75 })
	if chips > 0 then
		p:rocks(foot.X, foot.Z, chips, 9 + speed * 0.4, 0.24, { R = 1.6 })
	end
	p:sweep(foot.X, foot.Z, 3, 9, 26)
end
-- black breath of the Garganta
local function gasp(p, q, x, y, z, R, lying)
	for i = 1, 2 do
		local a = rnd(q + i * 7) * TAU
		local r = R * (0.5 + 0.6 * rnd(q * 3 + i))
		if lying then
			p:puff("Mist", p:at(x + math.cos(a) * r, y - 1, z + math.sin(a) * r), -UP, 1, { size = 4.6, speed = 9, life = 0.75, color = INK, spread = 20 })
		else
			p:puff("Mist", p:at(x + math.cos(a) * r * 0.55, math.max(1, y + math.sin(a) * r), z + 0.6), p:dir(math.cos(a) * 0.4, 0.1, 1), 1, { size = 4.6, speed = 6, life = 0.75, color = INK, spread = 15 })
		end
	end
end
--[[ A tear with four times: a crack at a, opens at b, closes from c, gone at d.
	lying = the one in the sky, tilted toward the player ]]
local TILT = 0.28
local function tear(p, key, x, y, z, w, h, f, a, b, c, d, n, seed, color, lying, quick)
	if f < a or f > d then
		return
	end
	local open = (0.02 * ss(a, a + 5, f) + 0.98 * eo((f - b) / (quick or 20))) * (1 - ss(c, d, f)) + 0.015 * ss(c, d, f)
	local long = if lying then p:dir(1, 0, 0) else UP
	local side = if lying then p:dir(0, math.sin(TILT), math.cos(TILT)) else p:dir(1, 0, 0)
	local mid = p:at(x, y, z)
	w *= 0.55 + 0.45 * ss(a, b, f)
	p:tear(key, mid, long, side, w, h, open, n, seed, color)
	-- black sparks along the slit while it opens and while it shuts
	if f < b + 8 or f > c + 8 then
		local k = if f < b + 8 then 1 - ss(b, b + 8, f) else 1 - ss(c + 8, d, f)
		local t = math.floor(f / 3)
		for j = 1, 3 do
			local u = (rnd(t + j * 5) - 0.5) * 1.7 * w
			local e, q = 4 * (rnd(t * 7 + j) - 0.5), (rnd(t * 3 + j) - 0.5) * 1.5
			local out = (if q > 0 then 1 else -1) * (1.6 + 2.4 * rnd(j + t))
			local front = long:Cross(side) * 0.3 * p.s
			p:bolt(key .. "ink" .. j, mid + (long * u + side * q) * p.s + front, mid + (long * (u + e) + side * (q + out)) * p.s + front, 0.9, INK, 0.95 * k, j + t * 9)
		end
	end
end
local function hurt(p, q, n)
	local m = p:spot("mouth", q) + p:dir(0, 0.25, 0.3) * p.s
	p:chips(m, n, 13, 0.34, BONE, p:dir(0, 0.35, 0.9) * 6)
	p:flash(m, 7, RGB(255, 246, 232), 2.5)
	p:sparks(m, p:dir(0, 0.3, 1), n, 26, RGB(255, 236, 214))
end
-- lines of pushed air behind something heavy that comes down
local function rush(p, key, f, last, x, z, w, from)
	if f < last - 9 or f > last + 4 then
		return
	end
	local u = (f - last + 9) / 9
	for i = 1, 5 do
		local a = i / 5 * TAU + 0.4
		local lx, lz = x + math.cos(a) * w * (0.7 + 0.5 * rnd(i)), z + math.sin(a) * w * (0.7 + 0.5 * rnd(i + 3))
		local low = math.max(0.4, from * (1 - u))
		p:beam(key .. i, CFrame.new(p:at(lx, low + from * (0.5 + 0.5 * rnd(i + 5)), lz)) * CFrame.Angles(0, 0, -math.pi / 2), CFrame.new(p:at(lx, low, lz)) * CFrame.Angles(0, 0, -math.pi / 2), {
			w0 = 0.34, w1 = 0.34, color = AIR, alpha = 0.34 * math.sin(math.pi * cl((f - last + 9) / 13)), texture = "Spark", influence = 1,
		})
	end
end

---------------------------------------------------------------- the eyes, and the black pressure of the enraged Goliath
local EYES = {
	GargantaArrival = { { 52, 0 }, { 72, 0.8 }, { 150, 0.5 }, { 212, 0.4 }, { 224, 0.95 }, { 262, 0.15 } },
	Cero = { { 10, 0.15 }, { 60, 0.7 }, { 106, 1.1 }, { 190, 0.8 }, { 210, 0.15 } },
	HollowHowl = { { 30, 0.1 }, { 90, 0.3 }, { 99, 1.3 }, { 150, 1 }, { 210, 0.9 } },
	Devour = { { 20, 0.15 }, { 54, 0.8 }, { 160, 0.7 }, { 210, 0.15 } },
	Devour_Miss = { { 20, 0.15 }, { 54, 0.8 }, { 110, 0.7 }, { 150, 0.15 } },
	TitanStomp = { { 20, 0.15 }, { 100, 0.7 }, { 130, 0.8 }, { 180, 0.15 } },
	Negacion = { { 30, 0.1 }, { 90, 0.5 }, { 200, 0.5 }, { 240, 0.1 } },
	Stagger = { { 0, 0.8 }, { 16, 0 }, { 140, 0 }, { 170, 0.4 }, { 205, 0.12 } },
	Death = { { 0, 1 }, { 40, 0.9 }, { 90, 0.35 }, { 130, 0.12 }, { 146, 0 } },
}
local DROP_A = { { 8, 0.15 }, { 34, 0.5 }, { 66, 0.95 }, { 88, 0.9 }, { 97, 0 } }
local DROP_B = { { 138.5, 0 }, { 141, 0.9 }, { 200, 0.3 }, { 280, 0.15 } }

local function always(p, f)
	local name = p.name
	local rage = name == "EnragedIdle" or (p.model ~= nil and p.model:GetAttribute("Enraged") == true)
	local e
	if name == "GargantaDrop" then
		e = curve(if f < 98 then DROP_A else DROP_B, f)
	elseif EYES[name] then
		e = curve(EYES[name], f)
	else
		e = 0.13 + 0.05 * math.sin(f * 0.052)
	end
	local out = name == "Death" or name == "Stagger" or name == "GargantaArrival" or name == "GargantaDrop"
	if rage and not out then
		e = math.max(e, 0.72 + 0.12 * math.sin(f * 0.131))
	end
	if e > 0.05 then
		local mid = Vector3.zero
		for _, n in { "eyeL", "eyeR" } do
			local at = p:spot(n)
			mid += at / 2
			p:solid(n, "Ball", CFrame.new(at), Vector3.one * (0.20 + 0.34 * math.min(e, 1)) * p.s, RED, Enum.Material.Neon, 1 - cl(e * 1.3))
		end
		p:light("eyes", mid + p:dir(0, 0, 1.2) * p.s, RED, 1.6 * e, 10)
	end
	if rage and not (name == "GargantaDrop" and f > 52 and f < 144) and not (name == "GargantaArrival" and f < 190) and name ~= "Death" then
		local walk = p:travel()
		for i, h in Tracks.hem do
			p:stream("aura" .. i, "Aura", CFrame.new(p:at(h.X, h.Y + 1.2, h.Z) + walk), 5)
		end
		p:stream("auraSpark", "AuraSparks", CFrame.new(p:at(0, 3, 0) + walk), 7)
	end
end

---------------------------------------------------------------- moving about
Moves.Idle = {}
Moves.EnragedIdle = {}
local walk, run = Tracks.feet.Walk, Tracks.feet.Run
Moves.Walk = {
	events = {
		{ 0, function(p) step(p, walk[1], 11, 7, 2.6, 5) p:shake(0.14, 10) end },
		{ 54, function(p) step(p, walk[2], 11, 7, 2.6, 5) p:shake(0.14, 10) end },
		{ { 6, 102, 12 }, function(p, q)
			local h = Tracks.hem[4 + (q // 12) % 3] or Tracks.hem[4]
			p:puff("Dust", p:at(h.X, 0.5, h.Z), p:dir(0, 0.2, -1), 2, { size = 1.8, speed = 2.5, life = 0.8, alpha = 0.4, color = RGB(196, 188, 172), spread = 40 })
		end },
	},
}
Moves.Run = {
	events = {
		{ 0, function(p) step(p, run[1], 14, 11, 3.2, 8) p:shake(0.28, 11) end },
		{ 35, function(p) step(p, run[2], 14, 11, 3.2, 8) p:shake(0.28, 11) end },
		{ { 3, 66, 7 }, function(p, q)
			local h = Tracks.hem[4 + (q // 7) % 3] or Tracks.hem[4]
			p:puff("Dust", p:at(h.X, 0.6, h.Z), p:dir(0, 0.25, -1), 2, { size = 2.2, speed = 4, life = 0.8, alpha = 0.45, color = RGB(196, 188, 172), spread = 40 })
		end },
	},
}

---------------------------------------------------------------- taking hits
Moves.Flinch = { events = { { 1, function(p, q) hurt(p, q, 8) end } } }
Moves.Stagger = {
	events = {
		{ 0, function(p, q) hurt(p, q, 14) p:shake(0.2, 10) end },
		{ 24, function(p)
			local t = Tracks.feet.Stagger[1]
			p:dust(t.X, t.Z, 12, 1.2, 9, 2.6)
			p:shake(0.3, 14)
		end },
		{ 58, function(p)
			p:dust(0, -5, 14, 4.4, 9, 3.8)
			p:rocks(-3.2, -3.6, 12, 14, 0.4, { R = 2 })
			p:shake(0.55, 20)
		end },
	},
}
Moves.Death = {
	hides = true,
	stayHidden = true, -- the body is ash at the end. Remove the model after the clip
	events = {
		{ 0, function(p, q) hurt(p, q, 20) p:shake(0.25, 12) end },
		{ 80, function(p)
			for _, x in { 2.9, -3.2 } do
				p:dust(x, 2, 14, 1.6, 11, 3)
				p:rocks(x, 2, 12, 16, 0.42, { R = 2 })
			end
			p:crack(0, 2, 6)
			p:sweep(0, 2, 4, 14, 22)
			p:shake(0.6, 22)
		end },
		{ 152, function(p)
			p:dust(0, 9, 26, 6.5, 14, 5.2, { life = 84 })
			p:rocks(0, 11, 26, 20, 0.5, { R = 6 })
			p:crack(0, 9, 10)
			p:sweep(0, 9, 7, 27, 24)
			p:ring(p:at(0, 1.4, 9), UP, function(t) return 6 + 16 * eo(t / 24) end, 24, 2.4, 0.5)
			p:shake(1.1, 34)
		end },
		{ { 170, 254, 6 }, function(p, q)
			-- it goes from the train up to the head
			local n = #Tracks.body
			for i = 1, 3 do
				local b = Tracks.body[1 + math.floor(rnd(q + i * 3) * n)]
				p:puff("Ash", p:at(b.X + (rnd(q + i) - 0.5) * 3, b.Y + 0.6, b.Z + (rnd(q * 2 + i) - 0.5) * 3), UP, 7, { color = INK })
			end
		end },
	},
	draw = function(p, f)
		p:show(1 - ss(206, 262, f))
	end,
}

---------------------------------------------------------------- Garganta Arrival: walks out of a tear
local GZ = -8.5
Moves.GargantaArrival = {
	hides = true, -- fades the body, so it also runs far away
	events = {
		{ 28, function(p)
			p:dust(0, GZ + 2, 22, 7, 12, 3, { life = 78, alpha = 0.8 })
			p:ring(p:at(0, 9, GZ + 0.6), p:dir(0, 0, 1), function(t) return 6 + 16 * eo(t / 22) end, 22, 2, 0.35)
			p:shake(0.25, 24)
		end },
		{ { 26, 174, 4 }, function(p, q) gasp(p, q, 0, 8, GZ, 11) end },
		{ 218, function(p) p:shake(0.4, 30) end },
	},
	draw = function(p, f)
		p:show(ss(78, 96, f))
		p:dim(0.34 * ss(8, 44, f) * (1 - ss(196, 224, f)))
		tear(p, "tear", 0, 8, GZ, 21, 18.5, f, 4, 26, 196, 220, 28, 0, PALE)
		p:light("rim", p:at(0, 12, GZ + 4), RGB(214, 208, 240), 1.3 * ss(24, 40, f) * (1 - ss(196, 216, f)), 40)
	end,
}
for i, q in { 84, 121, 158 } do
	table.insert(Moves.GargantaArrival.events, { q, function(p)
		local t = Tracks.feet.GargantaArrival[i]
		p:dust(t.X, t.Z, 13, 1.4, 11, 2.8)
		p:rocks(t.X, t.Z, 9, 14, 0.34, { R = 1.8 })
		p:crack(t.X, t.Z, 4.6)
		p:sweep(t.X, t.Z, 3, 12, 24)
		p:shake(0.32, 14)
	end })
end

---------------------------------------------------------------- Hollow Howl
Moves.HollowHowl = {
	events = {
		{ { 24, 88, 4 }, function(p, q) -- the air is drawn in along the ground
			for i = 1, 3 do
				local a, r = rnd(q + i * 9) * TAU, 15 + 7 * rnd(q * 3 + i)
				p:puff("Dust", p:at(math.cos(a) * r, 0.6, math.sin(a) * r), p:dir(-math.cos(a), 0.03, -math.sin(a)), 1, { size = 2, speed = 24, life = 0.55, alpha = 0.5, color = RGB(196, 188, 172), spread = 4 })
			end
		end },
		{ { 60, 88, 7 }, function(p, q)
			for i = 1, 2 do
				local h = Tracks.hem[1 + (q + i) % 6]
				p:puff("Mist", p:at(h.X, h.Y + 1, h.Z), UP, 1, { size = 7, speed = 7, life = 1, color = INK })
			end
		end },
		{ 98, function(p)
			p:dust(0, 0, 27, 8, 22, 4.2, { life = 90 })
			p:rocks(0, 0, 40, 24, 0.5, { R = 9 })
			p:crack(0, 0, 15, { glow = RED, cool = 16 })
			p:sweep(0, 0, 8, 38, 34)
			p:sweep(0, 0, 8, 25, 34)
			p:ring(p:at(0, 1.4, 0), UP, function(t) return 8 + 30 * eo(t / 34) end, 34, 3.4, 0.6)
			p:shake(1, 56)
			p:blink()
		end },
		{ { 99, 135, 9 }, function(p, q) -- rings of bent air out of the mouth
			local i = (q - 99) / 9
			local yaw = ({ 0, 0.12, -0.05, -0.18, 0.08 })[i + 1] or 0
			local d = p:dir(math.sin(yaw), 0.34, math.cos(yaw)).Unit
			p:ring(p:spot("mouth", q) + d * 3.4 * p.s, d, function(t) return 2.1 + 11.3 * eo(t / 24) end, 24, 1.7, 0.55, nil, d * 25)
		end },
		{ { 99, 144, 5 }, function(p, q)
			for i = 1, 3 do
				local h = Tracks.hem[1 + (q + i) % 6]
				p:puff("Mist", p:at(h.X, h.Y, h.Z), p:dir(h.X * 0.06, 1, h.Z * 0.06), 1, { size = 9, speed = 11, life = 1, color = INK, spread = 20 })
			end
		end },
	},
	draw = function(p, f)
		p:dim(0.55 * ss(36, 84, f) * (1 - ss(146, 178, f)))
	end,
}

---------------------------------------------------------------- Titan Stomp: left foot, then the right one
local S1, S2, T1, T2 = V3(3.8, 0, 7.6), V3(-3.9, 0, 13.6), 51, 119
local function stompRing(t) -- the wave that has to be jumped. t = frames since the second stomp
	return 4 + 21 * (1 - (1 - cl(t / 30)) ^ 1.7)
end
local function crumbs(bone)
	return function(p)
		local at = p:bone(bone)
		if at then
			p:chips(at, 2, 1, 0.34, RGB(104, 98, 90), Vector3.zero, { R = 2.4, g = 55, material = Enum.Material.Slate })
		end
	end
end
Moves.TitanStomp = {
	events = {
		{ { 28, 49, 7 }, crumbs("LeftFoot") },
		{ { 73, 108, 7 }, crumbs("RightFoot") },
		{ T1, function(p)
			local x, z, k = S1.X, S1.Z, 0.62
			p:dust(x, z, 22, 5.2, 24, 3.2, { life = 74, up = 0.3 })
			p:dust(x, z, 16, 2.1, 14, 2.7, { life = 82, up = 0.35 })
			p:rocks(x, z, 32, 19, 0.38, { R = 2.5 })
			p:flash(p:at(x, 1, z), 8, RGB(255, 240, 214), 2)
			p:crack(x, z, 8)
			p:plates(x, z, 7, 3.4, 1.7, 3, 61)
			p:ring(p:at(x, 1, z), UP, function(t) return 3 + 8 * eo(t / 20) end, 20, 1.8, 0.45)
			p:sweep(x, z, 5, 14, 20)
			p:shake(0.45, 20)
		end },
		{ T2, function(p)
			local x, z = S2.X, S2.Z
			p:dust(x, z, 27, 3.4, 22, 4.4, { life = 82, up = 0.35 })
			p:rocks(x, z, 52, 30, 0.62, { R = 4 })
			p:flash(p:at(x, 1, z), 13, RGB(255, 240, 214), 3.5)
			p:crack(x, z, 17, { life = 260 })
			p:crack(x, z, 9, { life = 260 })
			p:plates(x, z, 12, 5.4, 3.6, 8, 89)
			p:ring(p:at(x, 1.4, z), UP, stompRing, 30, 2.8, 0.8)
			p:sweep(x, z, 5.5, 26.5, 30)
			p:shake(1.2, 40)
		end },
		{ { T2 + 2, T2 + 22, 5 }, function(p, q)
			p:dust(S2.X, S2.Z, 13, stompRing(q - T2), 11, 2.8, { life = 50, alpha = 0.5 })
		end },
	},
	draw = function(p, f)
		p:warnDisc("one", S1.X, S1.Z, 5.5, (f - 14) / 36, ss(10, 20, f) * (1 - ss(T1, T1 + 4, f)))
		p:warnDisc("two", S2.X, S2.Z, 9, (f - 66) / 52, ss(62, 74, f) * (1 - ss(T2, T2 + 4, f)))
		rush(p, "rushA", f, T1, S1.X, S1.Z, 1.9, 7)
		rush(p, "rushB", f, T2, S2.X, S2.Z, 2.4, 11)
	end,
}

---------------------------------------------------------------- Devour: the tongue shoots out, wraps the prey, pulls it in
local PZ, HIT = 23, 63
local function preyRoot(p)
	local c = p.prey
	local r = c and (c:FindFirstChild("HumanoidRootPart") or c.PrimaryPart)
	return if r then r else nil
end
local function tongue(p, f)
	if f < 56 or f > (if p.miss then 118 else 120) then
		return
	end
	local s = p.s
	local J, M = p:spot("maw", f), p:spot("mouth", f)
	local dir = (M - J).Unit
	local prey = if p.miss then nil else preyRoot(p)
	local goal = p:at(0, if p.miss then 0.1 else 2.9, PZ)
	local E, slack
	if f < HIT then
		E, slack = M:Lerp(if prey then prey.Position else goal, ((f - 56) / (HIT - 56)) ^ 0.8), 0.2
	elseif not p.miss then
		local u = ss(82, 117, f)
		if prey then
			E = prey.Position
		else
			E = goal:Lerp(M + p:dir(0, -1.3, 1.7) * s, u) + UP * (3.2 * math.sin(math.pi * u) + 0.5 * ss(64, 80, f) * (1 - u)) * s
		end
		slack = 0.5 * math.exp(-(f - HIT) / 5) + 0.10 * (1 - u)
	else
		local u = eo((f - 108) / 9)
		E = goal:Lerp(M, u) + UP * 7 * math.sin(math.pi * u) * s
		slack = if f < 86 then 0.5 else 0.5 * (1 - ss(86, 96, f)) + 1.1 * u * (1 - u)
	end
	local d = (E - J).Magnitude
	if d < 0.5 * s then
		return
	end
	local side = p:dir(1, 0, 0)
	local w = slack * math.min(1, d / (12 * s)) * s
	local P1 = J + dir * math.min(5 * s, d * 0.36) + (side * math.sin(2 - f * 0.85) * 3.4 + UP * math.cos(2 - f * 0.75) * 2.6) * w
	local P2 = E:Lerp(J, 0.34) + UP * (d * 0.10 * (if slack > 0.3 then 1 else 0.35) + (if f < HIT then 2.2 * s else 0)) + (side * math.sin(5 - f * 0.85) * 3.4 + UP * math.cos(5 - f * 0.75) * 2.6) * w
	local a, b = P1 - J, E - P2
	local function frame(at, x)
		local z = if math.abs(x.Unit.Y) > 0.98 then side else x.Unit:Cross(UP).Unit
		return CFrame.fromMatrix(at, x.Unit, z:Cross(x.Unit).Unit, z)
	end
	p:beam("tongue", frame(J, a), frame(E, b), {
		w0 = 1.7, w1 = if f < HIT or p.miss then 0.35 else 0.95, c0 = a.Magnitude, c1 = b.Magnitude,
		color = Color3.new(1, 1, 1), texture = "Tongue_tile", length = 5, speed = 0, segments = 28, influence = 1, plain = true,
	})
	if not p.miss and f > HIT then
		local g = 0.35 + 0.65 * ss(HIT, HIT + 9, f)
		local turn = if prey then prey.CFrame.Rotation else p.frame.Rotation * CFrame.Angles(0, 0, 1.5 * ss(96, 116, f))
		p:solid("coil", "TongueCoil", CFrame.new(E) * turn, V3(4.2 * g, 2.5 * g, 3.3 * g) * s, FLESH, Enum.Material.SmoothPlastic)
	end
end
local function bite(p, q)
	local m = p:spot("mouth", q)
	p:flash(m, 5, RGB(255, 92, 66), 2)
	p:chips(m, 9, 7, 0.2, RGB(70, 14, 20), p:dir(0, 0.15, 1) * 7, { g = 48, life = 46 })
	p:sparks(m, p:dir(0, 0.2, 1), 8, 20, RGB(255, 236, 214))
	p:shake(0.25, 9)
end
local function devourDraw(p, f)
	p:warnLane("lane", 0, PZ - 5.5, 2, 7.5, (f - 16) / 40, ss(14, 26, f) * (1 - ss(56, 60, f)))
	tongue(p, f)
end
Moves.Devour = {
	events = {
		{ HIT, function(p)
			local prey = preyRoot(p)
			p:dust(0, PZ, 12, 1.4, 9, 1.9, { life = 50 })
			p:flash(if prey then prey.Position else p:at(0, 2.8, PZ - 0.8), 5.5, RGB(255, 96, 70), 2)
			p:shake(0.3, 12)
		end },
		{ 121, bite },
		{ 138, bite },
		{ 155, bite },
		{ 183, function(p, q) -- spits out what is left
			local m = p:spot("mouth", q)
			p:chips(m, 20, 7, 0.22, RGB(70, 14, 20), p:dir(0, 0, 1) * 20, { g = 48, life = 60 })
			p:puff("Mist", m, p:dir(0, 0, 1), 5, { size = 4, speed = 9, life = 0.7, color = INK, spread = 25 })
			p:shake(0.3, 12)
		end },
		{ 205, function(p) p:dust(0, 25, 14, 1.6, 10, 2.2) end },
	},
	draw = devourDraw,
}
Moves.Devour_Miss = {
	miss = true,
	events = {
		{ HIT, function(p)
			p:dust(0, PZ, 12, 1.4, 9, 1.9, { life = 50 })
			p:rocks(0, PZ, 9, 14, 0.24, { R = 1.4 })
			p:crack(0, PZ, 3.6)
			p:shake(0.3, 12)
		end },
		{ 108, function(p) p:dust(0, PZ, 10, 1, 9, 1.8) p:shake(0.3, 12) end },
	},
	draw = devourDraw,
}

---------------------------------------------------------------- Cero: burns a line from near to far
local C0, C1 = 111, 190
local AIM = { { 111, 15.5 }, { 116, 17 }, { 130, 22 }, { 158, 39 }, { 188, 68 } }
local function aim(p, f) -- where the beam meets the floor
	return (p:ground(0, curve(AIM, f)))
end
Moves.Cero = {
	events = {
		{ 28, function(p)
			for _, t in Tracks.feet.Cero do
				p:dust(t.X, t.Z, 9, 1.4, 7, 2.2, { life = 48 })
				p:crack(t.X, t.Z, 5, { life = 220 })
			end
		end },
		{ { 50, 100, 5 }, function(p, q) -- stones lift off the floor
			for i = 1, 2 do
				local a, r = rnd(q + i * 5) * TAU, 4 + 9 * rnd(q * 3 + i)
				local x, z = math.cos(a) * r, 5 + math.sin(a) * r
				local g, _, _, c = p:ground(x, z)
				p:stone(g, UP * (5 + 4 * rnd(q + i)) * p.s, (0.3 + 0.7 * rnd(q * 7 + i)) * p.s, { material = Enum.Material.Slate, color = c:Lerp(RGB(90, 84, 78), 0.6), floor = g.Y - 0.3, life = 58, g = 3.5 })
			end
		end },
		{ C0, function(p, q)
			local m = p:spot("cero", q)
			p:flash(m, 19, RGB(255, 226, 216), 6)
			p:dust(0, 4, 26, 6, 20, 4, { life = 80 })
			p:ring(p:at(0, 1.4, 6), UP, function(t) return 5 + 20 * eo(t / 24) end, 24, 2.6, 0.7)
			p:sweep(0, 4, 8, 30, 24)
			local d = (aim(p, C0 + 6) - m).Unit
			for i = 0, 2 do -- rings that the beam pushes off
				p:ring(m + d * (2 + i * 2) * p.s, d, function(t) return 2.6 + 6 * eo(t / 20) end, 18 + i * 4, 1.1, 0.7, RGB(255, 170, 156), d * 9)
			end
			p:shake(0.75, 88)
			p:blink()
		end },
		{ { C0 + 3, C1 - 2, 6 }, function(p, q)
			local z = curve(AIM, q)
			local h = aim(p, q)
			p:dust(0, z, 8, 3, 13, 4.4, { life = 54, up = 0.6, alpha = 0.85 })
			p:rocks(0, z, 6, 20, 0.5, { R = 2 })
			p:sparks(h + UP * 0.4 * p.s, UP, 8, 30, RGB(255, 120, 92), 75)
		end },
		{ { C0 + 2, C1 - 3, 7 }, function(p, q)
			p:burn(0, curve(AIM, q), 5.6, RGB(255, 74, 40), 150, 30)
		end },
		{ { C1 + 6, C1 + 22, 2 }, function(p, q) -- the burnt line gives way, from near to far
			local i = (q - C1 - 6) / 2
			local x, z = (rnd(i) - 0.5) * 2, 15 + i * 6
			p:dust(x, z, 9, 1.4, 12, 3.2, { life = 66, up = 1.5 })
			p:rocks(x, z, 8, 26, 0.42, { up = 1.3, R = 2 })
			local g = p:ground(x, z)
			p:flash(g + UP * 1.2 * p.s, 9, RGB(255, 110, 76), if i % 3 == 0 then 3 else nil)
			p:sparks(g + UP * 0.5 * p.s, UP, 9, 34, RED, 55)
		end },
		{ { C1 + 2, C1 + 46, 5 }, function(p, q) -- smoke from the jaw
			p:puff("Mist", p:spot("mouth", q) + p:dir(0, 0, 1.5) * p.s, UP, 1, { size = 3.6, speed = 5, life = 1.1, color = RGB(58, 52, 56) })
		end },
	},
	draw = function(p, f)
		p:dim(0.62 * ss(20, 74, f) * (1 - ss(192, 226, f)))
		p:warnLane("lane", 0, 41, 3.4, 27, (f - 34) / 72, ss(30, 48, f) * (1 - ss(C0 - 2, C0 + 4, f)))
		local s = p.s
		if f > 16 and f < C0 then
			-- it gathers: an orb, threads of light that are pulled in, black sparks that crawl over it
			local g = cl((f - 16) / (C0 - 21))
			local r = (0.2 + 2.7 * eo(g)) * (1 + 0.05 * math.sin(f * 1.7)) * (if f > C0 - 5 then 1 - 0.5 * (f - C0 + 5) / 5 else 1)
			local k = p:spot("cero", f) + p:dir(0, 0, 0.3 + r * 0.55) * s
			p:orb("orb", k, r, 1)
			p:light("glow", k, RGB(255, 60, 44), 4 * g, 42)
			for i = 1, 14 do
				local t = (f * 0.055 + i / 14) % 1
				local c = math.floor(f * 0.055 + i / 14)
				local a, e = rnd(i * 5 + c) * TAU, (rnd(i * 3 + c * 2) - 0.5) * 2
				local out = p:dir(math.cos(a), math.sin(a), 0.25 + e * 0.6).Unit
				local reach = (8 + 5 * rnd(i * 11 + c)) * (1 - t) ^ 1.4
				local from, to = k + out * (reach + r) * s, k + out * math.max(r * 0.8, reach + r - 3.6 * (1 - t) - 0.8) * s
				p:beam("pull" .. i, CFrame.new(from), CFrame.new(to), { w0 = 0.42, w1 = 0.42, color = RGB(255, 126, 104), alpha = math.sin(math.pi * t) * math.min(1, g * 4), texture = "Spark", emission = 1 })
			end
			if f > 40 then
				local h = ss(40, 100, f)
				for i = 1, 4 do
					local t = math.floor(f / 3) + i * 13
					local a = rnd(t) * TAU
					local b = a + 1.6 + rnd(t + 3)
					local q = 1.05 * r + 0.3
					local x, y = p:dir(1, 0, 0), UP
					p:bolt("ink" .. i, k + (x * math.cos(a) + y * math.sin(a)) * q * s + p:dir(0, 0, 0.5) * s, k + (x * math.cos(b) + y * math.sin(b)) * q * 1.35 * s + p:dir(0, 0, 0.5) * s, 1.1 * h, INK, 1, t)
				end
			end
		elseif f >= C0 and f < C1 + 7 then
			local w, D = f - C0, C1 - C0
			local fade = 1 - ss(D - 1, D + 7, w)
			local m = p:spot("cero", f) + p:dir(0, 0, 0.3) * s
			local h = aim(p, f)
			local R = 2.5 * (if w < 4 then 0.5 + 0.7 * w / 4 else 1.15 - 0.15 * cl((w - 4) / 6)) * (1 - 0.92 * ss(D - 5, D + 7, w)) * (1 + 0.04 * math.sin(f * 2.1))
			local d = (h - m).Unit
			local tip = m:Lerp(h, cl(w / 4))
			p:cero("beam", m, tip, R, fade)
			p:orb("root", m, R * 1.15, fade)
			if w > 4 then
				p:orb("hit", h + UP * 0.5 * s, R * 1.5, fade * 0.95)
				p:light("hitLight", h + UP * 2 * s, RGB(255, 60, 44), 6 * fade, 40)
			end
			p:light("glow", m + p:dir(0, 1, 2) * s, RGB(255, 60, 44), 5 * fade, 40)
			local long = (tip - m).Magnitude / s
			local x = d:Cross(UP).Unit
			local y = x:Cross(d)
			for i = 1, 5 do -- black lightning winds round the beam
				local z = (f * 1.9 + i * 5) % math.max(2, long - 6)
				local a = f * 0.3 + i * 2
				p:bolt("wind" .. i, m + (d * z + (x * math.cos(a) + y * math.sin(a)) * R * 1.15) * s, m + (d * (z + 6) + (x * math.cos(a + 1.5) + y * math.sin(a + 1.5)) * R * 1.5) * s, 1.0, INK, fade, i * 3 + math.floor(f / 3) * 7)
			end
		end
	end,
}

---------------------------------------------------------------- Negacion: a shaft of cold gold, the floor under the prey goes up in it and drops
local NZ, NR, NT, NU, NO, ND, NH = 23, 5.4, 100, 113, 203, 226, 19
local function lift(f) -- height of the slab. Move the caught player by the same amount
	if f < NU then
		return 0
	elseif f < NO then
		return NH * (ss(NU, NO - 4, f) * 0.8 + 0.2 * cl((f - NU) / (NO - NU))) + 0.14 * math.sin(f * 0.11) * cl((f - NU) / 20)
	elseif f < ND then
		return NH * (1 - ((f - NO) / (ND - NO)) ^ 2)
	end
	return 0
end
Moves.Negacion = {
	lift = lift,
	events = {
		{ NT, function(p)
			p:dust(0, NZ, 18, NR, 13, 2.8, { life = 70 })
			p:crack(0, NZ, 9, { glow = GOLD, cool = 40 })
			p:ring(p:at(0, 1, NZ), UP, function(t) return NR + 8 * eo(t / 22) end, 22, 1.9, 0.6, RGB(255, 232, 178))
			p:sweep(0, NZ, NR, NR + 10, 22, RGB(255, 226, 160))
			p:shake(0.5, 22)
		end },
		{ NU, function(p)
			p:dust(0, NZ, 20, NR * 0.95, 9, 2.8, { life = 76, up = 0.6 })
			p:rocks(0, NZ, 30, 18, 0.42, { R = NR })
			p:floorPicture("Burnt", 0, NZ, NR * 1.3, { grow = 5, life = 187, color = RGB(150, 132, 112), alpha = function(t) return cl((187 - t) / 28) end })
			p:shake(0.22, 80)
		end },
		{ { NT + 2, NO - 8, 4 }, function(p, q) -- dust that drifts up in the light
			local a, r = rnd(q) * TAU, NR * 0.86 * math.sqrt(rnd(q * 3))
			p:puff("Motes", p:at(math.cos(a) * r, 0.6 + 8 * rnd(q * 5), NZ + math.sin(a) * r), UP, 1)
		end },
		{ { NU + 4, NO - 2, 7 }, function(p, q) -- crumbs fall from the slab
			local a = rnd(q) * TAU
			p:chips(p:at(math.cos(a) * 3.6, math.max(0.5, lift(q) - 2.6), NZ + math.sin(a) * 3.6), 2, 1, 0.4, RGB(110, 102, 92), Vector3.zero, { g = 46, material = Enum.Material.Slate })
		end },
		{ ND, function(p)
			p:dust(0, NZ, 26, 4.4, 20, 4, { life = 84 })
			p:rocks(0, NZ, 40, 28, 0.55, { R = 4 })
			p:crack(0, NZ, 13)
			local g, _, m, c = p:ground(0, NZ)
			for i = 0, 8 do -- the big pieces of the slab
				local a = i * 0.698 + rnd(i) * 0.5
				local v = 9 + 9 * rnd(i * 3 + 1)
				p:stone(g + (p:dir(math.cos(a), 0, math.sin(a)) * 2 + UP) * p.s, (p:dir(math.cos(a), 0, math.sin(a)) * v + UP * (15 + 12 * rnd(i * 7 + 2))) * p.s, (1.7 + 1.5 * rnd(i)) * p.s, { material = m, color = c:Lerp(Color3.new(), 0.2), floor = g.Y, life = 74 + 10 * rnd(i), g = 58 })
			end
			p:ring(p:at(0, 1.2, NZ), UP, function(t) return 4 + 12 * eo(t / 24) end, 24, 2.3, 0.7)
			p:sweep(0, NZ, 6, 20, 24)
			p:shake(0.8, 30)
		end },
		{ { ND + 2, ND + 14, 4 }, function(p, q) p:dust(0, NZ, 13, 7 + 0.8 * (q - ND), 11, 2.6, { life = 50, alpha = 0.5 }) end },
	},
	draw = function(p, f)
		p:dim(0.5 * ss(30, 88, f) * (1 - ss(204, 236, f)))
		tear(p, "sky", 0, 46, NZ, 14, 13, f, 34, 60, 206, 230, 17, 3, GOLD, true)
		p:warnDisc("disc", 0, NZ, NR, (f - 46) / 54, ss(44, 58, f) * (1 - ss(NT, NT + 4, f)))
		local head = eo((f - NT + 8) / 8)
		local o = ss(NT - 8, NT - 4, f) * (1 - ss(NO - 2, NO + 7, f))
		if o > 0.01 then
			local thin = 1 - 0.75 * ss(NO - 3, NO + 7, f)
			p:shaft("shaft", p:at(0, 0, NZ), NR * thin, 46, head, o, GOLD)
			p:light("low", p:at(0, 9, NZ), GOLD, 4 * o * head, 46)
		end
		if f >= NU and f < ND then
			local g, _, m, c = p:ground(0, NZ)
			local tilt = ss(NU, NU + 20, f)
			local s = p.s
			p:solid("slab", "GroundSlab", CFrame.new(g + UP * (lift(f) + 0.06 - 2.25) * s) * CFrame.Angles(0.035 * math.sin(f * 0.05) * tilt, 0, 0.03 * math.sin(f * 0.043 + 1) * tilt), V3(10.6, 4.5, 10.2) * s, c, m)
		end
	end,
}

---------------------------------------------------------------- Garganta Drop: steps back into the dark, falls out of the sky
local SKY, DZ, LAND = 35, 27.5, 143
local function dropRing(t) -- the wave that has to be jumped
	return 6 + 24 * (1 - (1 - cl(t / 32)) ^ 1.7)
end
Moves.GargantaDrop = {
	hides = true,
	events = {
		{ 24, function(p) p:dust(0, GZ + 2, 18, 7, 9, 2.6, { life = 66, alpha = 0.75 }) end },
		{ { 28, 96, 4 }, function(p, q) gasp(p, q, 0, 8, GZ, 11) end },
		{ { 110, 130, 4 }, function(p, q) gasp(p, q, 0, SKY, DZ, 11, true) end },
		{ LAND, function(p)
			p:dust(0, DZ, 27, 8, 30, 5.2, { life = 104, up = 0.3 })
			p:dust(0, DZ, 18, 4, 16, 5, { life = 96, up = 1.6 })
			p:rocks(0, DZ, 70, 38, 0.8, { R = 8 })
			p:flash(p:at(0, 2, DZ), 22, RGB(255, 238, 226), 6)
			p:crack(0, DZ, 24, { life = 300 })
			p:crack(0, DZ, 13, { life = 300 })
			p:plates(0, DZ, 16, 9.5, 4.6, 21, 119)
			p:ring(p:at(0, 1.6, DZ), UP, dropRing, 32, 3.4, 0.9)
			p:sweep(0, DZ, 8, 32, 32)
			p:sweep(0, DZ, 5, 19, 32)
			for i = 1, 9 do
				local a = i * 0.7
				p:puff("Mist", p:at(math.cos(a) * 9, 0.6, DZ + math.sin(a) * 9), UP, 1, { size = 9, speed = 9, life = 1.1, color = INK })
			end
			p:shake(1.7, 48)
			p:blink()
		end },
		{ { LAND + 3, LAND + 27, 6 }, function(p, q) p:dust(0, DZ, 18, dropRing(q - LAND), 11, 3.6, { life = 50, alpha = 0.5 }) end },
	},
	draw = function(p, f)
		p:show(if f < 108 then 1 - ss(72, 96, f) else ss(120, 130, f))
		p:dim(0.34 * ss(10, 34, f) * (1 - ss(146, 176, f)))
		tear(p, "back", 0, 8, GZ, 21, 18.5, f, 4, 18, 98, 114, 28, 0, PALE)
		tear(p, "sky", 0, SKY, DZ, 17, 17, f, 98, 106, 146, 172, 20, 5, PALE, true, 12)
		p:warnDisc("disc", 0, DZ, 10, (f - 100) / 42, ss(98, 108, f) * (1 - ss(LAND, LAND + 4, f)))
		if f > 124 then
			rush(p, "fall", f, LAND, 0, DZ, 7, 16)
		end
	end,
}
for i, q in { 49, 65, 82 } do
	table.insert(Moves.GargantaDrop.events, { q, function(p)
		local t = Tracks.feet.GargantaDrop[i]
		p:dust(t.X, t.Z, 10, 1.4, 8, 2.4, { life = 52 })
	end })
end

-- the bones that say where the Goliath stands and how big it is, and points on its head
local Rig = {
	left = "LeftThigh", right = "RightThigh", root = "Root", head = "Head", apart = 4.47, high = 12.118, ahead = 0, tall = 25.8,
	points = { eyeL = V3(0.5, 23.85, 2.35), eyeR = V3(-0.5, 23.85, 2.35), mouth = V3(0, 22.0, 2.3), maw = V3(0, 22.1, 1.5), cero = V3(0, 20.9, 7.4) },
}

return { Moves = Moves, Tracks = Tracks, Rig = Rig, Always = always, name = "Void Goliath",
	order = { "Idle", "EnragedIdle", "Walk", "Run", "Flinch", "Stagger", "Death", "GargantaArrival", "HollowHowl", "TitanStomp", "Devour", "Devour_Miss", "Cero", "Negacion", "GargantaDrop" } }
