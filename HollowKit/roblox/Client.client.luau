--[[ Runs on every player's machine by itself. Watches each creature and draws the effects of the animation it plays. ]]
local RunService = game:GetService("RunService")
local Folder = script.Parent
local Engine = require(Folder:WaitForChild("Engine"))
local Data = require(Folder:WaitForChild("Moves"))
local Animations = Folder:WaitForChild("Animations")
local Player = require(Folder:WaitForChild("Animate"))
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

-- pictures and stones are fetched now, or the first flash would be over before its picture is there
task.delay(0.5, function()
	local list: { any } = Folder.Assets.Meshes:GetChildren()
	for _, v in Folder.Assets.Pictures:GetChildren() do
		if v:IsA("StringValue") and v.Value ~= "" then
			table.insert(list, v.Value)
		end
	end
	pcall(function()
		game:GetService("ContentProvider"):PreloadAsync(list)
	end)
end)

-- a creature is any model that has the right bones, so nothing has to be named or tagged
local seen: { [Animator]: boolean } = {}
local function watch(animator: Animator)
	local model = animator:FindFirstAncestorWhichIsA("Model")
	if not model then
		return
	end
	local start
	-- a walk stopped: go on with the calm loop that was playing below it
	local function below()
		local best, top = nil, -1
		for _, t in animator:GetPlayingAnimationTracks() do
			if t.Looped and t.Priority.Value % 1000 > top and moveOf(t) then
				best, top = t, t.Priority.Value % 1000
			end
		end
		if best then
			start(best)
		end
	end
	function start(track: AnimationTrack)
		local name = moveOf(track)
		if name then
			Engine.play(Data, model, name, track)
			if track.Looped then
				track.Stopped:Once(below)
			end
		end
	end
	if not seen[animator] then
		seen[animator] = true
		animator.AnimationPlayed:Connect(function(track)
			start(track)
		end)
	end
	-- also when it streams in again: then the animations are already running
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

Folder:WaitForChild("Remote").OnClientEvent:Connect(function(model, name, prey, alone)
	if typeof(model) == "Instance" and model.Parent then
		-- alone: the server could not play the animation (not published yet), so it is played here
		local track = if alone then Player.animate(model, name) else nil
		Engine.play(Data, model, name, track, { prey = prey })
	end
end)

if RunService:IsStudio() and Folder:GetAttribute("TestButtons") ~= false then
	require(Folder:WaitForChild("TestButtons"))(Engine, Data)
end
