--[[
	Runs by itself when the game starts.
	1. Finds the imported <name>.fbx, takes its pictures and stone meshes, and puts the sheets out of sight.
	2. In Studio: uses animations that are saved in this place, so they can be tested before they are published.
]]
local RunService = game:GetService("RunService")
local Folder = script.Parent
local Assets = Folder:WaitForChild("Assets")
local Pictures, Meshes = Assets:WaitForChild("Pictures"), Assets:WaitForChild("Meshes")

local function idOf(p: Instance): string?
	if not p:IsA("MeshPart") then
		return nil
	end
	if p.TextureID ~= "" then
		return p.TextureID
	end
	local s = p:FindFirstChildOfClass("SurfaceAppearance")
	if s then
		local ok, id = pcall(function()
			return (s :: any).ColorMap
		end)
		if ok and type(id) == "string" and id ~= "" then
			return id
		end
	end
	return nil
end

local places = { workspace, game:GetService("ReplicatedStorage"), game:GetService("ServerStorage") }
local solid: { [string]: boolean } = {}
for name in string.gmatch(Folder:GetAttribute("MeshNames") or "", "[^,]+") do
	solid[name] = true
end
local mine, other = {}, {}
for _, place in places do
	for _, d in place:GetDescendants() do
		local name = d.Name:match("^Tex_([%w_]+)")
		if name and d:IsA("MeshPart") and not d:IsDescendantOf(Folder) and Pictures:FindFirstChild(name) then
			table.insert(if d:FindFirstAncestor(Folder.Name) then mine else other, d)
		end
	end
end
-- a holder is only put away when nothing but sheets and stones is in it, so nothing of your map can vanish
local function onlySheets(holder: Instance): boolean
	for _, d in holder:GetDescendants() do
		if (d:IsA("BasePart") and not d.Name:match("^Tex_") and not solid[d.Name]) or d:IsA("LuaSourceContainer") or d:IsA("Humanoid") then
			return false
		end
	end
	return true
end
local unread = 0
local holders = {}
for _, d in if #mine > 0 then mine else other do
	local v = Pictures:FindFirstChild((d.Name:gsub("^Tex_", ""))) :: StringValue
	local id = idOf(d)
	if id then
		v.Value = id
	elseif v.Value == "" then
		unread += 1
	end
	if d.Parent then
		holders[d.Parent] = true
	end
end
for holder in holders do
	for _, d in holder:GetDescendants() do
		if d:IsA("MeshPart") and solid[d.Name] and not Meshes:FindFirstChild(d.Name) then
			local c = d:Clone()
			c.CFrame = CFrame.identity
			c.Anchored = true
			c.Parent = Meshes
		end
	end
	-- only while the game runs. In your place it stays where it is
	if holder:IsA("Model") and #mine > 0 and onlySheets(holder) then
		holder.Parent = nil
	elseif #mine > 0 then
		for _, d in holder:GetChildren() do
			if d.Name:match("^Tex_") or (solid[d.Name] and d:IsA("MeshPart")) then
				d.Parent = nil
			end
		end
	end
end

local blank = 0
for _, v in Pictures:GetChildren() do
	if v:IsA("StringValue") and v.Value == "" then
		blank += 1
	end
end
if unread > 0 then
	warn(`{Folder.Name}: Studio saved {unread} pictures in a way scripts cannot read. Stop the game, open the Command Bar and run the line in {Folder.Name}.ReadMe, then play again.`)
elseif blank > 0 then
	warn(`{Folder.Name}: {blank} pictures are missing. Import {Folder.Name}.fbx with the 3D Importer first. Until then you see simple stand-ins.`)
end

-- saved animations, by their own name (VoidGoliath_Cero) or by a short name (Cero) below something named after the creature
if RunService:IsStudio() then
	local function plain(t: string): string
		return string.lower((string.gsub(t, "[^%w]", "")))
	end
	local creature = plain(Folder:GetAttribute("Creature") or "")
	local clips = Folder:WaitForChild("Clips")
	local best: { [string]: { rank: number, clip: Instance, twice: boolean } } = {}
	for _, place in places do
		for _, d in place:GetDescendants() do
			if (d:IsA("KeyframeSequence") or d:IsA("CurveAnimation")) and not d:IsDescendantOf(Folder) then
				local name, rank = plain(d.Name), 1
				if creature ~= "" and name:sub(1, #creature) == creature then
					name, rank = name:sub(#creature + 1), 3
				else
					local up = d.Parent
					while up and up ~= place do
						if creature ~= "" and plain(up.Name):find(creature, 1, true) then
							rank = 2
						end
						up = up.Parent
					end
				end
				local had = best[name]
				if not had or rank > had.rank then
					best[name] = { rank = rank, clip = d, twice = false }
				elseif rank == had.rank then
					had.twice = true
				end
			end
		end
	end
	for _, a in Folder:WaitForChild("Animations"):GetChildren() do
		local got = best[plain(a.Name)]
		-- two creatures with a bare "Idle" and no hint whose it is: better none than the wrong one
		if a:IsA("Animation") and a.AnimationId == "" and got and not (got.rank == 1 and got.twice) then
			local c = got.clip:Clone()
			c.Name = a.Name
			c.Parent = clips
		end
	end
end
