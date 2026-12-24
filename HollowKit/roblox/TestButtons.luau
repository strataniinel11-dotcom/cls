--[[ Buttons to try every move. They only exist in Studio. Turn them off with the TestButtons attribute on the folder. ]]
local Players = game:GetService("Players")
local Folder = script.Parent

return function(Engine: any, Data: any)
	local player = Players.LocalPlayer
	local gui = Instance.new("ScreenGui")
	gui.Name, gui.ResetOnSpawn, gui.DisplayOrder = Folder.Name .. "_Test", false, 50
	local list = Instance.new("Frame")
	list.AnchorPoint, list.Position = Vector2.new(0, 0.5), UDim2.new(0, 12, 0.5, 0)
	local others = 0
	for _, g in player:WaitForChild("PlayerGui"):GetChildren() do
		others += if g.Name:match("_Test$") then 1 else 0
	end
	list.Position += UDim2.fromOffset(others * 156, 0)
	list.Size, list.AutomaticSize = UDim2.fromOffset(148, 0), Enum.AutomaticSize.Y
	list.BackgroundColor3, list.BorderSizePixel = Color3.fromRGB(22, 21, 26), 0
	list.Parent = gui
	local round = Instance.new("UICorner")
	round.CornerRadius = UDim.new(0, 8)
	round.Parent = list
	local pad = Instance.new("UIPadding")
	pad.PaddingTop, pad.PaddingBottom, pad.PaddingLeft, pad.PaddingRight = UDim.new(0, 6), UDim.new(0, 6), UDim.new(0, 6), UDim.new(0, 6)
	pad.Parent = list
	local rows = Instance.new("UIListLayout")
	rows.Padding, rows.SortOrder = UDim.new(0, 3), Enum.SortOrder.LayoutOrder
	rows.Parent = list

	local stand: Part? = nil
	-- the nearest creature. Without one, a place on the floor in front of the player
	local function target(): Instance
		local cam = workspace.CurrentCamera
		local from = cam.CFrame.Position
		local best, far = nil, 400
		for _, d in workspace:GetDescendants() do
			if d:IsA("Bone") and d.Name == Data.Rig.left then
				local m = d:FindFirstAncestorWhichIsA("Model")
				local k = m and (m:GetPivot().Position - from).Magnitude or far
				if m and k < far then
					best, far = m, k
				end
			end
		end
		if best then
			return best
		end
		if not stand or not stand.Parent then
			local body = player.Character and player.Character:FindFirstChild("HumanoidRootPart")
			local look = cam.CFrame.LookVector * Vector3.new(1, 0, 1)
			look = if look.Magnitude > 0.01 then look.Unit else -Vector3.zAxis
			local at = (if body then (body :: BasePart).Position else from) + look * 45
			local hit = workspace:Raycast(at + Vector3.yAxis * 30, Vector3.yAxis * -200)
			local p = Instance.new("Part")
			p.Name, p.Anchored, p.CanCollide, p.CanQuery, p.Transparency, p.Size = Folder.Name .. "_Stand", true, false, false, 1, Vector3.one
			local foot = if hit then hit.Position else at - Vector3.yAxis * 3
			p.CFrame = CFrame.lookAt(foot, foot - look)
			p.Parent = workspace
			stand = p
		end
		return stand :: Part
	end

	for i, name in Data.order do
		local b = Instance.new("TextButton")
		b.Name, b.LayoutOrder = name, i
		b.Size, b.BorderSizePixel = UDim2.new(1, 0, 0, 24), 0
		b.BackgroundColor3, b.AutoButtonColor = Color3.fromRGB(44, 41, 50), true
		b.Font, b.TextSize, b.TextColor3 = Enum.Font.GothamMedium, 13, Color3.fromRGB(236, 230, 222)
		b.Text = (name:gsub("_", " "):gsub("(%l)(%u)", "%1 %2"))
		local c = Instance.new("UICorner")
		c.CornerRadius = UDim.new(0, 5)
		c.Parent = b
		b.Activated:Connect(function()
			local to = target()
			if to:IsA("Model") then
				(require(Folder:WaitForChild("Play")) :: any)(to, name)
			else
				Engine.play(Data, to, name)
			end
		end)
		b.Parent = list
	end
	gui.Parent = player:WaitForChild("PlayerGui")
end
