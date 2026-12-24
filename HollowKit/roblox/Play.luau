--[[
	Plays a move with its effects. Works from a server script and from a local script.

		local VFX = require(game.ReplicatedStorage.VoidGoliath_VFX.Play)
		VFX(model, "Cero")
		VFX(model, "Devour", { prey = character })   -- the tongue follows the caught player

	From the server every player sees it. It also starts the animation, if its id is filled in under Animations.
	Effects only, without starting an animation: VFX(model, "Cero", { silent = true })
	You do not need this for animations you start yourself: those are noticed by their id.
]]
local RunService = game:GetService("RunService")
local Folder = script.Parent
local Remote = Folder:WaitForChild("Remote")

local function animate(model: Instance, name: string): AnimationTrack?
	local list = Folder:FindFirstChild("Animations")
	local a = list and list:FindFirstChild(name)
	local host = model:FindFirstChildWhichIsA("AnimationController", true) or model:FindFirstChildWhichIsA("Humanoid", true)
	if not a or not a:IsA("Animation") or a.AnimationId == "" or not host then
		return nil
	end
	local animator = host:FindFirstChildOfClass("Animator")
	if not animator then
		animator = Instance.new("Animator")
		animator.Parent = host
	end
	local ok, track = pcall(function()
		return (animator :: Animator):LoadAnimation(a)
	end)
	if not ok then
		return nil
	end
	local loop = name:find("Idle") ~= nil or name == "Walk" or name == "Run"
	track.Looped = loop
	track.Priority = if name:find("Idle") then Enum.AnimationPriority.Idle elseif loop then Enum.AnimationPriority.Movement else Enum.AnimationPriority.Action
	track:Play(if loop then 0.25 else 0.08)
	return track
end

return function(model: Instance, name: string, o: { prey: Instance?, silent: boolean? }?): AnimationTrack?
	local track = nil
	if not (o and o.silent) then
		track = animate(model, name)
	end
	local prey = o and o.prey or nil
	if RunService:IsServer() then
		Remote:FireAllClients(model, name, prey)
	else
		local Engine = require(Folder:WaitForChild("Engine")) :: any
		Engine.start()
		Engine.play(require(Folder:WaitForChild("Moves")) :: any, model, name, track, { prey = prey })
	end
	return track
end
