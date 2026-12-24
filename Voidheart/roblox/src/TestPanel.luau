--!strict
-- A row of buttons to try every move. Only opens inside Studio.
local Players = game:GetService("Players")
local RunService = game:GetService("RunService")
local TweenService = game:GetService("TweenService")

local ORDER = { "Entrance", "ClawSwipes", "GroundSmash", "LeapSlam", "Charge", "Grab", "Cero", "Roar", "Death" }
local LABEL = { ClawSwipes = "Claws", GroundSmash = "Smash", LeapSlam = "Leap" }
local TestPanel = {}

local function findBoss(): Model?
	local mask = workspace:FindFirstChild("Voidheart_Mask", true)
	return mask and mask:FindFirstAncestorOfClass("Model")
end

function TestPanel.Open(VFX: any, Settings: any)
	local gui = Instance.new("ScreenGui")
	gui.Name = "VoidheartTest"
	gui.ResetOnSpawn = false
	gui.DisplayOrder = 50
	local bar = Instance.new("Frame")
	bar.AnchorPoint = Vector2.new(0.5, 0)
	bar.Position = UDim2.new(0.5, 0, 0, 8)
	bar.AutomaticSize = Enum.AutomaticSize.XY
	bar.BackgroundColor3 = Color3.fromRGB(14, 13, 17)
	bar.BackgroundTransparency = 0.15
	bar.Parent = gui
	local corner = Instance.new("UICorner")
	corner.CornerRadius = UDim.new(0, 10)
	corner.Parent = bar
	local pad = Instance.new("UIPadding")
	pad.PaddingTop, pad.PaddingBottom = UDim.new(0, 6), UDim.new(0, 6)
	pad.PaddingLeft, pad.PaddingRight = UDim.new(0, 6), UDim.new(0, 6)
	pad.Parent = bar
	local list = Instance.new("UIListLayout")
	list.FillDirection = Enum.FillDirection.Horizontal
	list.Padding = UDim.new(0, 4)
	list.Parent = bar

	local moving: RBXScriptConnection? = nil
	local home: CFrame? = nil
	local track: AnimationTrack? = nil
	local rage = false

	local function button(text: string, order: number, pressed: () -> ())
		local b = Instance.new("TextButton")
		b.LayoutOrder = order
		b.Size = UDim2.fromOffset(74, 32)
		b.BackgroundColor3 = Color3.fromRGB(38, 35, 43)
		b.AutoButtonColor = true
		b.TextColor3 = Color3.fromRGB(236, 233, 228)
		b.Font = Enum.Font.GothamBold
		b.TextSize = 13
		b.Text = text
		b.Parent = bar
		local r = Instance.new("UICorner")
		r.CornerRadius = UDim.new(0, 7)
		r.Parent = b
		b.Activated:Connect(function()
			b.BackgroundColor3 = Color3.fromRGB(176, 34, 26)
			TweenService:Create(b, TweenInfo.new(0.6), { BackgroundColor3 = Color3.fromRGB(38, 35, 43) }):Play()
			pressed()
		end)
	end

	local function start(move: string)
		local boss = findBoss()
		if not boss then
			warn("Voidheart effects: there is no Voidheart in the Workspace.")
			return
		end
		if moving then
			moving:Disconnect()
			moving = nil
		end
		if track then
			track:Stop(0)
			track = nil
		end
		if home then
			boss:PivotTo(home)
		end
		home = boss:GetPivot()
		local base, k = VFX.Frame(boss)
		local id = Settings.Animations[move]
		local animator = boss:FindFirstChildWhichIsA("Animator", true)
		if id ~= "" and animator then
			local a = Instance.new("Animation")
			a.Name = move
			a.AnimationId = if string.match(id, "^%d+$") then "rbxassetid://" .. id else id
			local t = animator:LoadAnimation(a)
			t.Priority = Enum.AnimationPriority.Action
			t.Looped = false
			track = t
			t:Play(0)
			-- AutoPlay hears the track and starts the effects
		else
			VFX.Play(boss, move) -- no id in Settings yet: the effects alone, on the standing boss
		end
		local t0 = os.clock()
		moving = RunService.PreSimulation:Connect(function()
			local t = if track then track.TimePosition else os.clock() - t0
			local z = VFX.TravelAt(move, t)
			if z > 0 and home then
				boss:PivotTo(home + base.ZVector * z * k)
			end
			if os.clock() - t0 > 7 and moving then
				moving:Disconnect()
				moving = nil
				if home then
					boss:PivotTo(home)
				end
			end
		end)
	end
	for i, move in ORDER do
		button((LABEL :: any)[move] or move, i, function()
			start(move)
		end)
	end
	button("Rage", 20, function()
		local boss = findBoss()
		if boss then
			rage = not rage
			VFX.SetRage(boss, rage)
		end
	end)
	gui.Parent = Players.LocalPlayer:WaitForChild("PlayerGui")
end

return TestPanel
