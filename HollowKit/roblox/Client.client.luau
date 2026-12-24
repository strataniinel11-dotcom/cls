--[[ Runs on every player's machine by itself. Watches each creature and draws the effects of the animation it plays. ]]
local RunService = game:GetService("RunService")
local Folder = script.Parent
local Engine = require(Folder:WaitForChild("Engine"))
local Data = require(Folder:WaitForChild("Moves"))
local Animations = Folder:WaitForChild("Animations")
Engine.start()

local function digits(id: string): string
	return string.match(id, "%d+") or id
end
local function moveOf(track: AnimationTrack): string?
	local id = track.Animation and track.Animation.AnimationId or ""
	if id ~= "" then
		for _, a in Animations:GetChildren() do
			if a:IsA("Animation") and a.AnimationId ~= "" and (a.AnimationId == id or (not id:find("active") and digits(a.AnimationId) == digits(id))) then
				return a.Name
			end
		end
	end
	return nil
end

-- a creature is any model that has the right bones, so nothing has to be named or tagged
local seen: { [Animator]: boolean } = {}
local function watch(animator: Animator)
	if seen[animator] then
		return
	end
	local model = animator:FindFirstAncestorWhichIsA("Model")
	if not model then
		return
	end
	seen[animator] = true
	local function start(track: AnimationTrack)
		local name = moveOf(track)
		if name then
			Engine.play(Data, model, name, track)
		end
	end
	animator.AnimationPlayed:Connect(start)
	for _, t in animator:GetPlayingAnimationTracks() do
		start(t)
	end
	animator.Destroying:Connect(function()
		seen[animator] = nil
	end)
end
workspace.DescendantAdded:Connect(function(d)
	if d:IsA("Animator") then
		task.defer(watch, d)
	end
end)
for _, d in workspace:GetDescendants() do
	if d:IsA("Animator") then
		watch(d)
	end
end

Folder:WaitForChild("Remote").OnClientEvent:Connect(function(model, name, prey)
	if typeof(model) == "Instance" and model.Parent then
		Engine.play(Data, model, name, nil, { prey = prey })
	end
end)

if RunService:IsStudio() and Folder:GetAttribute("TestButtons") ~= false then
	require(Folder:WaitForChild("TestButtons"))(Engine, Data)
end
