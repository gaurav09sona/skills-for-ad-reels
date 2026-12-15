# Game controllers — physical pads, touch controls, brand-correct glyphs

Every Apple platform except watchOS supports physical game controllers (MFi +
PlayStation / Xbox / Nintendo wireless, model-dependent). The **Game Controller
framework** (`GCController`, `GCExtendedGamepad`) abstracts the differences.

**The cardinal rule: a controller is additive, never a replacement.** Always
support the platform's default input too — touch on iOS/iPadOS, keyboard +
mouse/trackpad on macOS, Siri Remote on tvOS, eyes + hands on visionOS. Only
**tvOS and visionOS** may *require* a controller; iOS/iPadOS/macOS never.

| Platform | Controller support | May require one |
|---|---|---|
| iOS / iPadOS | ✓ | never |
| macOS | ✓ | never |
| tvOS | ✓ | yes (App Store shows "Game Controller Required" badge) |
| visionOS | ✓ (incl. spatial controllers, e.g. PS VR2 Sense) | yes |
| watchOS | — | n/a |

---

## Button → UI-behavior mapping (outside gameplay)

In menus, settings, splash screens — **not** during gameplay — map buttons to
expected UI behavior. This is a contract players rely on across every game:

| Button | Expected UI behavior |
|---|---|
| A | Activate the focused control |
| B | Cancel / return to the previous screen |
| X, Y | Game-specific |
| Left shoulder | Navigate left to a different screen/section |
| Right shoulder | Navigate right to a different screen/section |
| Left/right thumbstick, D-pad | Move selection |
| Menu button | Open game settings / pause gameplay |
| Home / logo button | **Reserved for the system — never intercept** |

Follow it in every non-gameplay context — players switch games constantly and
expect B to mean back.

---

## Connection, glyphs & pause (SwiftUI)

```swift
import SwiftUI
import GameController

@Observable final class ControllerModel {
    var controller: GCController?
    init() {
        let nc = NotificationCenter.default
        nc.addObserver(forName: .GCControllerDidConnect, object: nil, queue: .main) { [weak self] note in
            self?.controller = note.object as? GCController
        }
        nc.addObserver(forName: .GCControllerDidDisconnect, object: nil, queue: .main) { [weak self] _ in
            self?.controller = nil
        }
        GCController.startWirelessControllerDiscovery(completionHandler: nil)
    }
}

// tvOS/visionOS: prompt gracefully when a required controller is absent.
struct RootView: View {
    @State private var controllers = ControllerModel()
    var body: some View {
        if controllers.controller != nil {
            GameView()
        } else {
            ContentUnavailableView {
                Label("Connect a Controller", systemImage: "gamecontroller")
            } description: {
                Text("This game requires a compatible game controller. Connect one to start.")
            } actions: {
                Button("Help with Pairing") { openSettings() }.buttonStyle(.borderedProminent)
            }
        }
    }
}

// Map pause to the Menu button.
controller.extendedGamepad?.buttonMenu.pressedChangedHandler = { _, _, pressed in
    guard pressed else { return }
    Task { @MainActor in showPauseMenu() }
}
```

### Brand-correct glyphs (load-bearing)

When you reference a button ("Press A to jump"), **show the connected
controller's symbol — never text, never the wrong brand.** The framework supplies
SF Symbols per element, including brand variations:

```swift
func primaryButtonSymbol(_ ctrl: GCController) -> String {
    if let pad = ctrl.extendedGamepad {
        return pad.buttonA.sfSymbolsName ?? "button.programmable.square"
    }
    return "button.programmable"
}
```

If a **PlayStation** controller is connected, show the PlayStation **cross** —
not the Xbox "A". In multiplayer, show **each player's** controller glyphs.

### Auto-detect, require gracefully

- **Auto-detect paired controllers** — no manual setup screen.
- If your game *requires* one (tvOS/visionOS), **check on launch**; if none,
  **prompt gracefully** (the `ContentUnavailableView` above) — never crash, never
  a broken screen.
- **Support multiple connected controllers** with the right labels per player.

### Haptics via the controller

Fire controller haptics through the Game Controller framework (it abstracts the
per-brand differences); **match intensity to the event** (heavy hit → stronger),
and don't fire on every input — that burns out the motor and desensitizes the
player. (This is the same utility/harmony discipline as device Taptic haptics —
see [haptics.md](haptics.md).)

---

## Touch controls (iOS / iPadOS games)

When you support touch, these conventions are what players expect:

**When to add virtual controls.** Many actions or movement control needed →
virtual controls. Few actions on directly-manipulable objects → prefer in-game
gestures (tap to select, swipe to dodge) — less overlap with game content.
Combine functionality into one control where possible (sprint = touch-and-hold
the move stick beats a second button).

**Placement.**
- **Movement on the LEFT, camera on the RIGHT** — universal convention.
- **Primary action buttons near the thumb** (bottom corners); secondary controls
  (menus, inventory) at the top.
- Respect the safe area, Home indicator, and Dynamic Island.

**The virtual thumbstick follows the touch.** Show the joystick **wherever the
player first touches the left side, NOT at a fixed position** — a fixed stick
forces the thumb to the controls instead of the controls to the thumb. Camera
panning uses **direct touch**, not a virtual joystick.

**Sizing.** Frequently-used controls ≥ 44×44pt; secondary (menu icons) ≥
28×28pt; err larger to accommodate fingers.

**Press states.** Always include a **visible and tactile** press state — a
virtual button with no feedback feels dead. Make it **readable under the thumb**:
use a **glow or external ring**, because the thumb covers the center of the
button. Combine with sound and haptics for strong feedback.

**Labels.** Use **symbols that communicate the action** (a weapon icon for
attack), **not** abstract "A"/"X"/"R1" — controller-naming on touch controls
teaches the player nothing.

**Adapt to gameplay.** Show/hide controls contextually — hide movement controls
before the player first touches, reveal on interaction; reduces clutter.

---

## Keyboard for games (macOS / iPad)

On top of the general keyboard rules:
- **Prioritize single-key commands** (Space as the main action; first-letter
  shortcuts — I = Inventory, M = Map) — faster while a hand is on the mouse.
- **Proximity matters** — if WASD is navigation, put related actions on nearby
  keys (Q/E/R/F); group inventory categories on the number row.
- **Test on an Apple keyboard** (PC Control often maps to ⌘ next to Space).
- **Let players rebind keys** — defaults matter, personal comfort matters more.

---

## visionOS spatial controllers

Vision Pro supports spatial controllers (e.g. PS VR2 Sense). **Match spatial
behavior to hand input** so the same flows work either way:
- **Indirect:** look at an object + press a trigger to activate (mirrors indirect
  pinch).
- **Direct:** reach out, point, press (mirrors direct touch).

---

## Common mistakes

- Controller **required** on iOS/iPadOS — you lose every player without one.
- No fallback to the platform's default input.
- Text button references ("Press A") that don't match the connected controller.
- Abstract virtual-button icons (A/X/R1) on touch controls.
- Movement/camera regions too small to reach the edges.
- **Virtual thumbstick at a fixed position** (moves the thumb, not the stick).
- No pause-on-B in a menu where B is the expected cancel.
- **Home/logo button intercepted** (system-reserved).
- **Hardcoded Xbox glyphs** when a PlayStation controller is connected.
- Haptics firing on every input (motor burnout, desensitization).
- A "Controller Required" app that doesn't check for one at launch, or fails
  silently.

---

## See also

- [haptics.md](haptics.md) — the same utility/harmony rules apply to controller
  haptics.
- [game-center-gamekit.md](game-center-gamekit.md) — multiplayer & leaderboards.
- For Siri Remote + tvOS focus, and visionOS eyes+hands input, defer to the
  apple-hig input references.
