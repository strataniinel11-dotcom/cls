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
local sheets, found, unread = {}, 0, 0
for _, place in places do
	for _, d in place:GetDescendants() do
		local name = d.Name:match("^Tex_([%w_]+)")
		if name and d:IsA("MeshPart") and not d:IsDescendantOf(Folder) then
			local v = Pictures:FindFirstChild(name)
			if v and v:IsA("StringValue") then
				local id = idOf(d)
				if id then
					v.Value = id
					found += 1
				elseif v.Value == "" then
					unread += 1
				end
				local top = d.Parent
				while top and top.Parent and top.Parent ~= place and top.Parent:IsA("Model") do
					top = top.Parent
				end
				if top and top ~= place then
					sheets[top] = true
				else
					sheets[d] = true
				end
			end
		end
	end
end
for top in sheets do
	for _, d in top:GetDescendants() do
		if d:IsA("MeshPart") and solid[d.Name] and not Meshes:FindFirstChild(d.Name) then
			local c = d:Clone()
			c.CFrame = CFrame.identity
			c.Anchored = true
			c.Parent = Meshes
		end
	end
	top.Parent = nil -- only while the game runs. In your place it stays where it is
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

if RunService:IsStudio() then
	local Animations = Folder:WaitForChild("Animations")
	local Provider = game:GetService("KeyframeSequenceProvider")
	local saved: { [string]: Instance } = {}
	for _, place in places do
		for _, d in place:GetDescendants() do
			if d:IsA("KeyframeSequence") or d:IsA("CurveAnimation") then
				saved[string.lower((string.gsub(d.Name, "[^%w]", "")))] = d
			end
		end
	end
	for _, a in Animations:GetChildren() do
		if a:IsA("Animation") and a.AnimationId == "" then
			local want = string.lower((string.gsub(a.Name, "[^%w]", "")))
			local clip
			for name, d in saved do
				if name == want or name == string.lower(Folder:GetAttribute("Creature") or "") .. want then
					clip = d
				end
			end
			if clip then
				local ok, id = pcall(function()
					return if clip:IsA("KeyframeSequence") then Provider:RegisterKeyframeSequence(clip) else (game:GetService("AnimationClipProvider") :: any):RegisterAnimationClip(clip)
				end)
				if ok then
					a.AnimationId = id
				end
			end
		end
	end
end
