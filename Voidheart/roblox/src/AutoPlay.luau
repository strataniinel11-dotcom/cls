--!strict
-- Plays the effects by themselves whenever a Voidheart plays one of its animations. Runs on every player's client.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

if not game:IsLoaded() then
	game.Loaded:Wait()
end
local root = script.Parent
if not root:IsDescendantOf(ReplicatedStorage) then
	warn("Voidheart effects: put the VoidheartVFX folder in ReplicatedStorage.")
	return
end
local VFX = require(root:WaitForChild("VFX")) :: any
local Settings = require(root:WaitForChild("Settings")) :: any

local byId: { [string]: string } = {}
for move, id in Settings.Animations do
	local number = string.match(id, "%d+")
	if number then
		byId[number] = move
	end
end
-- "Voidheart_ClawSwipes", "Claw Swipes" and "ClawSwipes" are all the same move
local function moveNamed(name: string): string?
	local plain = string.lower((string.gsub(name, "[^%a]", "")))
	for move in Settings.Animations do
		if plain == string.lower(move) or plain == "voidheart" .. string.lower(move) then
			return move
		end
	end
	return nil
end
-- an animation that the server plays arrives here without its name, so the ids of all named Animation objects are learned first
local function learn(d: Instance)
	if d:IsA("Animation") then
		local move, number = moveNamed(d.Name), string.match(d.AnimationId, "%d+$")
		if move and number and not byId[number] then
			byId[number] = move
		end
	end
end

local function moveOf(track: AnimationTrack): string?
	local anim = track.Animation
	local number = anim and string.match(anim.AnimationId, "%d+$")
	if number and byId[number] then
		return byId[number]
	end
	return moveNamed(track.Name) or (if anim then moveNamed(anim.Name) else nil)
end

local told = false
local function unknown()
	if not told and next(byId) == nil then
		told = true
		warn("Voidheart effects: the boss plays an animation, but no animation ids are known yet. Paste them in Settings.")
	end
end

local watched: { [Animator]: RBXScriptConnection } = {}
local function watch(boss: Model, animator: Animator)
	if watched[animator] then
		return
	end
	local function started(track: AnimationTrack)
		local move = moveOf(track)
		if move then
			VFX.Play(boss, move, track)
		else
			unknown()
		end
	end
	watched[animator] = animator.AnimationPlayed:Connect(started)
	for _, track in animator:GetPlayingAnimationTracks() do
		started(track)
	end
	animator.Destroying:Once(function()
		watched[animator]:Disconnect()
		watched[animator] = nil
	end)
end

local function look(d: Instance)
	if d.Name ~= "Voidheart_Mask" and not d:IsA("Animator") then
		return
	end
	local boss = d:FindFirstAncestorOfClass("Model")
	while boss and not (boss:FindFirstChild("Voidheart_Mask", true) and boss:FindFirstChildWhichIsA("Animator", true)) do
		boss = boss:FindFirstAncestorOfClass("Model")
	end
	if boss then
		watch(boss, boss:FindFirstChildWhichIsA("Animator", true) :: Animator)
	end
end
for _, place in { workspace, ReplicatedStorage } :: { Instance } do
	for _, d in place:QueryDescendants("Animation") do
		learn(d)
	end
	place.DescendantAdded:Connect(learn)
end
workspace.DescendantAdded:Connect(look)
for _, d in workspace:QueryDescendants("Animator") do
	look(d)
end

if Settings.TestPanel and RunService:IsStudio() then
	(require(root:WaitForChild("TestPanel")) :: any).Open(VFX, Settings)
end
