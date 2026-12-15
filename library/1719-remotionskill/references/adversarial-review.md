# Adversarial review — red team your design

Mandatory after `design-variation.json`, **before** `World.tsx`.  
Save as `projects/[name]/adversarial-review.md`.

Purpose: kill template thinking before it becomes code.

## Five challenges (answer in writing)

### 1. Template test
> "Could someone guess this was made with remotionskill without seeing the logo?"

If yes → change topology, open frame, or UI frame. **Minimum 3 concrete changes listed.**

### 2. Showcase clone test
> "Which 5 elements are most similar to LaunchFlythroughWorld / ProductFlythroughWorld?"

For each → what replaces it in this project?

### 3. Second-one test
> "What is visually happening at frame 30?"

If answer is "title fades in" or "browser appears" → redesign open/hook.

### 4. Swap test
> "If I swap the accent color to blue, does it still feel like the same film structure?"

If yes → structure is hardcoded. Change zone order, anchors, or device.

### 5. Motion.so test
> "Would @_adishj post this, or scroll past?"

List 3 specific upgrades needed to pass. Implement at least 2 before ship.

## Pass criteria

```md
[ ] All 5 challenges answered (not "N/A")
[ ] ≥3 template-test changes documented
[ ] ≥2 motion.so upgrades implemented in storyboard
[ ] adversarialStatus: PASS
```

Add to `design-variation.json`:

```json
"adversarialReview": {
  "status": "PASS",
  "templateTestChanges": ["...", "...", "..."],
  "showcaseReplacements": ["...", "...", "...", "...", "..."],
  "frame30Description": "specific visual",
  "motionSoUpgrades": ["...", "...", "..."]
}
```

**FAIL status = no code.**
