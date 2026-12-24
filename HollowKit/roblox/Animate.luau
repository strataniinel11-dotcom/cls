--[[ Starts the animation of a move on a creature. Also lets you test animations that are saved in this place but not published. ]]
local RunService = game:GetService("RunService")
local Folder = script.Parent
local Animations = Folder:WaitForChild("Animations")
local Animate = {}

-- the server put copies of saved animations into Clips. A test id only works on the machine that made it, so each player makes its own
if RunService:IsStudio() and RunService:IsClient() then
	local function use(clip: Instance)
		local a = Animations:FindFirstChild(clip.Name)
		if a and a:IsA("Animation") and a.AnimationId == "" then
			local ok, id = pcall(function()
				return (game:GetService("AnimationClipProvider") :: any):RegisterAnimationClip(clip)
			end)
			if ok then
				a.AnimationId = id
			else
				warn(`{Folder.Name}: the saved animation {clip.Name} could not be loaded: {id}`)
			end
		end
	end
	local clips = Folder:WaitForChild("Clips")
	clips.ChildAdded:Connect(use)
	for _, c in clips:GetChildren() do
		use(c)
	end
end

local tracks: { [Animator]: { [string]: AnimationTrack } } = setmetatable({}, { __mode = "k" }) :: any
function Animate.animate(model: Instance, name: string): AnimationTrack?
	local a = Animations:FindFirstChild(name)
	local host = model:FindFirstChildWhichIsA("AnimationController", true) or model:FindFirstChildWhichIsA("Humanoid", true)
	if not a or not a:IsA("Animation") or a.AnimationId == "" or not host then
		return nil
	end
	local animator = host:FindFirstChildOfClass("Animator")
	if not animator then
		animator = Instance.new("Animator")
		animator.Parent = host
	end
	local list = tracks[animator :: Animator] or {}
	tracks[animator :: Animator] = list
	local loop = name:find("Idle") ~= nil or name == "Walk" or name == "Run"
	local track = list[name]
	if not track then
		local ok, new = pcall(function()
			return (animator :: Animator):LoadAnimation(a)
		end)
		if not ok then
			return nil
		end
		track = new
		track.Looped = loop
		track.Priority = if name:find("Idle") then Enum.AnimationPriority.Idle elseif loop then Enum.AnimationPriority.Movement else Enum.AnimationPriority.Action
		list[name] = track
	end
	-- one walk or idle at a time, one attack at a time
	for other, t in list do
		if other ~= name and t.IsPlaying and t.Looped == loop then
			t:Stop(0.2)
		end
	end
	track:Play(if loop then 0.25 else 0.08)
	return track
end

return Animate
