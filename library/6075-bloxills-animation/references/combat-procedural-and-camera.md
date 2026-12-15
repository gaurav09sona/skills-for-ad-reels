# Combat Feel, Procedural Springs & Camera Choreography Patterns

---

## 1. Damped Spring Module (`--!strict`)
Use critically or slightly under-damped springs for viewmodels, camera kicks, torso lean, and bouncy props — far superior to stiff `TweenService` when inputs interrupt mid-motion:

```lua
--!strict
export type Spring = {
	Position: Vector3,
	Velocity: Vector3,
	Target: Vector3,
	Frequency: number, -- Hz (higher = snappier, e.g. 12-18 for weapon, 6-10 for camera)
	Damping: number,   -- 1.0 = critical (no bounce), 0.5-0.75 = punchy overshoot
	Impulse: (self: Spring, force: Vector3) -> (),
	Update: (self: Spring, dt: number) -> Vector3,
}

local Spring = {}
Spring.__index = Spring

function Spring.new(initial: Vector3?, frequency: number?, damping: number?): Spring
	local self = setmetatable({
		Position = initial or Vector3.zero,
		Velocity = Vector3.zero,
		Target = initial or Vector3.zero,
		Frequency = frequency or 12,
		Damping = damping or 0.7,
	}, Spring)
	return self :: any
end

function Spring:Impulse(force: Vector3)
	self.Velocity += force
end

function Spring:Update(dt: number): Vector3
	local clampedDt = math.min(dt, 1 / 20)
	local omega = 2 * math.pi * self.Frequency
	local f = 1 + 2 * clampedDt * self.Damping * omega
	local oo = omega * omega
	local hoo = clampedDt * oo
	local hhoo = clampedDt * hoo
	local detInv = 1 / (f + hhoo)
	local detX = f * self.Position + clampedDt * self.Velocity + hhoo * self.Target
	local detV = self.Velocity + hoo * (self.Target - self.Position)
	self.Position = detX * detInv
	self.Velocity = detV * detInv
	return self.Position
end

return Spring
```

---

## 2. Trauma-Based Camera Shake & FOV Kick (`--!strict`)
Bind at `Enum.RenderPriority.Camera.Value + 1` so it layers cleanly on top of Roblox's default camera controller without breaking mouse orbit:

```lua
--!strict
local RunService = game:GetService("RunService")

local trauma = 0
local fovOffset = 0
local baseFov = 70
local seed = 0

local CameraJuice = {}

function CameraJuice.AddTrauma(amount: number)
	trauma = math.clamp(trauma + amount, 0, 1)
end

function CameraJuice.KickFov(deltaDeg: number)
	fovOffset = math.clamp(fovOffset + deltaDeg, -18, 22)
end

function CameraJuice.Start()
	RunService:BindToRenderStep("BloxillsCameraJuice", Enum.RenderPriority.Camera.Value + 1, function(dt: number)
		local cam = workspace.CurrentCamera
		if not cam then return end

		if trauma > 0 then
			seed += dt * 28
			local shake = trauma * trauma
			local rx = math.noise(seed, 1.3) * math.rad(4.5) * shake
			local ry = math.noise(seed, 7.9) * math.rad(4.5) * shake
			local rz = math.noise(seed, 13.7) * math.rad(6.0) * shake
			cam.CFrame *= CFrame.Angles(rx, ry, rz)
			trauma = math.max(0, trauma - dt * 1.8)
		end

		if math.abs(fovOffset) > 0.05 then
			fovOffset *= math.exp(-10 * dt)
			cam.FieldOfView = baseFov + fovOffset
		elseif math.abs(cam.FieldOfView - baseFov) > 0.05 and fovOffset ~= 0 then
			fovOffset = 0
			cam.FieldOfView = baseFov
		end
	end)
end

return CameraJuice
```

---

## 3. Hitstop (Impact Freeze) Recipe
Run on the client (and optionally notify nearby clients via lightweight event) for melee/heavy strikes:

```lua
--!strict
local function applyHitstop(tracks: { AnimationTrack }, duration: number, slowSpeed: number?)
	local speed = slowSpeed or 0.04
	local saved: { [AnimationTrack]: number } = {}
	for _, track in tracks do
		if track.IsPlaying then
			saved[track] = track.Speed
			track:AdjustSpeed(speed)
		end
	end
	task.delay(duration, function()
		for track, original in saved do
			if track.IsPlaying then
				track:AdjustSpeed(original)
			end
		end
	end)
end
```
- **Light M1 hit**: `0.035s` hitstop + `0.18` camera trauma
- **Heavy / Combo Finisher**: `0.075s` hitstop + `0.48` camera trauma + `+6°` FOV kick
- **Parry / Perfect Guard**: `0.09s` hitstop + brief flash + metallic chime + `-4° → +5°` FOV snap

---

## 4. Projectile Chase-Cam Pattern (Archery / Launchers / Simulators)
1. Save `prevType = cam.CameraType`, `prevSubject = cam.CameraSubject`, `prevFov = cam.FieldOfView`.
2. Switch to `Enum.CameraType.Scriptable` and bind `PreRender`:
   - Smoothly lerp camera to `projectileCFrame * CFrame.new(0, 3.5, 9.5)` looking slightly ahead of projectile velocity (`projectilePos + velocity.Unit * 22`).
   - Scale FOV gently with speed (`70 + math.clamp(speed / 25, 0, 14)`).
3. **Mandatory Safety Restore**: Restore camera inside `finally`/cleanup on **impact, timeout (max 10s), character death, OR player pressing Cancel/Jump**.
