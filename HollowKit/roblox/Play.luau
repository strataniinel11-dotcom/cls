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

local Animate = require(Folder:WaitForChild("Animate"))

return function(model: Instance, name: string, o: { prey: Instance?, silent: boolean? }?): AnimationTrack?
	local track = nil
	if not (o and o.silent) then
		track = Animate.animate(model, name)
	end
	local prey = o and o.prey or nil
	if RunService:IsServer() then
		Remote:FireAllClients(model, name, prey, track == nil and not (o and o.silent))
	else
		local Engine = require(Folder:WaitForChild("Engine")) :: any
		Engine.start()
		Engine.play(require(Folder:WaitForChild("Moves")) :: any, model, name, track, { prey = prey })
	end
	return track
end
