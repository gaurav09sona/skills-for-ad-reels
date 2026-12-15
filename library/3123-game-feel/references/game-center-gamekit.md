# Game Center & GameKit — social play, achievements, leaderboards, multiplayer

Game Center is Apple's social gaming layer (GameKit framework). It ships a
**full UI players already know** (the access point → Game Overlay / dashboard),
**surfaces your game** across the Apple Games app + App Store + recommendations,
and handles **achievements, leaderboards, challenges, and multiplayer** for you.
Shipping it is cheap and almost always worth it for a game.

Applies to iOS · iPadOS · macOS · tvOS · visionOS. The repo gives API *shape*;
re-verify exact GameKit signatures against current docs before publishing.

---

## Auth first — and the failure is SILENT

Nothing in GameKit works until `GKLocalPlayer` is authenticated. Set the
`authenticateHandler` **at launch, before any matchmaking or leaderboard UI**.
The closure hands back a `viewController` (present the Game Center login) OR you
check `isAuthenticated` OR it's declined/unavailable.

```swift
import GameKit

func authenticateLocalPlayer() {
    GKLocalPlayer.local.authenticateHandler = { [weak self] viewController, error in
        if let vc = viewController {
            self?.present(vc, animated: true)          // system login (you usually don't present it)
        } else if GKLocalPlayer.local.isAuthenticated {
            self?.enableMultiplayerUI()
        } else {
            // declined or unavailable — let them play, remind later. Don't block the game.
        }
    }
}
```

**The trap that costs hours:** calling `findMatch` (or any GameKit API) *before*
auth completes does NOT error — it just silently does nothing. And `don't block
the game on auth`: offer silent background auth; if it fails, the player still
plays.

> This `authenticateHandler` closure is the **current canonical** Game Center
> auth API — NOT a legacy completion handler. It has no async/await replacement.
> Do not "modernize" it away.

---

## The access point

A small floating element that leads to the Game Overlay (iOS/iPadOS/macOS) or
in-game dashboard (visionOS/tvOS).

```swift
GKAccessPoint.shared.location = .topTrailing        // any of the four corners
GKAccessPoint.shared.showHighlights = true
GKAccessPoint.shared.isActive = true
```

Rules:
- **Menu screens only** — main menu, settings. **Never during active gameplay**
  (it overlaps the HUD).
- **Pause the game while the Overlay/dashboard is open** — otherwise the player
  feels the game continuing without them.
- **Check collision with the *expanded* version** — the access point has a
  collapsed and an expanded state; verify your layout works with the big one.
- visionOS access-point position varies by game type (immersive vs volume);
  follow the GameKit options, don't fight them.

---

## Achievements

Apple presents these as collectible cards. Report progress 0…100%:

```swift
func reportAchievement(id: String, percentComplete: Double) async throws {
    let a = GKAchievement(identifier: id)
    a.percentComplete = percentComplete
    a.showsCompletionBanner = true
    try await GKAchievement.report([a])
}
```

Rules + specs:
- **Four states:** locked, in-progress, hidden, completed (the system groups
  completed vs locked automatically).
- **Progressive achievements** — partial progress is visible; the system fires
  encouraging messages automatically ("You're more than halfway…").
- **Title ≤ 2 lines, Description ≤ 2 lines** (truncated beyond). Title-case the
  title, sentence-case the description.
- **Images are circular-masked** — keep the focal point inside a circle; supply a
  unique high-quality image per achievement (a placeholder shows if you skip).
- **Display order = upload order** — decide the order before uploading.

---

## Leaderboards

```swift
func submitScore(_ score: Int, to leaderboardID: String) async throws {
    try await GKLeaderboard.submitScore(score, context: 0,
                                        player: GKLocalPlayer.local,
                                        leaderboardIDs: [leaderboardID])
}
```

- **Classic** (best all-time, always active) vs **Recurring** (resets daily/
  weekly — drives engagement). Match the type to the game: recurring + daily
  puzzle; classic + speedrun record.
- **Group related boards in leaderboard sets** (difficulty modes, activity
  types) so players find them.
- **Per-board artwork**; on tvOS use animated focusable image sets. **Images may
  be cropped when part of a set — keep primary content centered.**

---

## Challenges

Turn a single-player activity into a multiplayer competition with friends.

- **1–5 minute gameplay** — short, skill-based, completable individually.
- **Track recent score per attempt, NOT all-time best** — this keeps the field
  level and stops regulars from dominating (the single most-broken challenge
  design).
- **Deep-link to the exact level/mode** where the challenge starts.
- **Artwork: 1920×1080pt, with the cropped area 1465×767pt** — leave space where
  the system overlays the title and description.

---

## Multiplayer

### Party codes

Alphanumeric, typically 8 chars ("2MP4-9CMF"). Players can **enter codes
manually**, **join late / leave early / return later**, and **view the current
code inside the game**. Use them for real-time sessions whether you use GameKit
networking or your own transport.

### Matchmaking — custom UI vs Apple's UI

```swift
let request = GKMatchRequest()
request.minPlayers = 2
request.maxPlayers = 4

// Apple's built-in Game Center UI — quick integration:
let vc = GKMatchmakerViewController(matchRequest: request)
vc?.matchmakerDelegate = self
present(vc!, animated: true)

// OR programmatic (custom UI — full control, invite-only flows):
GKMatchmaker.shared().findMatch(for: request) { match, error in
    guard let match, error == nil else { return }
    DispatchQueue.main.async { self.startGame(with: match) }
}
```

### Reliable vs unreliable transport + a Codable envelope

Multiplex every message type over the one channel with a `Codable` envelope:

```swift
struct GameMessage: Codable {
    enum Kind: String, Codable { case move, shoot, stateSync }
    let kind: Kind
    let payload: Data
}

func send(_ message: GameMessage, reliable: Bool = true) throws {
    let data = try JSONEncoder().encode(message)
    try match.sendData(toAllPlayers: data, with: reliable ? .reliable : .unreliable)
}
// .reliable   → guaranteed + ordered  → game-state changes
// .unreliable → fast, may drop        → position streaming

func match(_ match: GKMatch, didReceive data: Data, fromRemotePlayer player: GKPlayer) {
    guard let m = try? JSONDecoder().decode(GameMessage.self, from: data) else { return }
    DispatchQueue.main.async { self.apply(m, from: player) }   // ALWAYS hop to main
}
```

### The `expectedPlayerCount == 0` start gate (non-obvious)

Don't start when the first player connects — wait until everyone has. The count
starts at `minPlayers - 1` and decrements as players join; start at 0:

```swift
func match(_ match: GKMatch, player: GKPlayer, didChange state: GKPlayerConnectionState) {
    switch state {
    case .connected:
        if match.expectedPlayerCount == 0 { startGame() }      // all expected players in
    case .disconnected:
        pauseGame()
        // optional backfill: GKMatchmaker.shared().addPlayers(to: match, ...)
    @unknown default: break
    }
}
```

### Turn-based (`GKTurnBasedMatch`)

Apple persists state server-side; turns may be **hours apart**. The one rule that
loses data if broken: **`saveCurrentTurn(…)` before ending a turn, or the state
is lost.**

### Sandbox vs production are completely separate

Leaderboards, matches, and friends **do not cross** between sandbox and
production. Create sandbox Apple IDs in App Store Connect → Users and Access →
Sandbox; enable on device via Settings → Developer → Enable Sandbox Game Center;
**always test with two sandbox accounts** to catch auth edge cases.

### Multiplayer trap table

| Trap | Symptom | Fix |
|---|---|---|
| Matchmaking before auth | Silent — nothing happens | Set `authenticateHandler` at launch; wait for `isAuthenticated` |
| Missing `didFailWithError` | Network errors invisible | Implement it — they surface ONLY there |
| Deallocated `GKMatch` | Match dies mid-game | Keep a strong `var match: GKMatch?` |
| UI updates off main thread | Glitches/crashes | `DispatchQueue.main.async` every delegate apply |
| Starting too early | Game begins with missing players | Wait for `expectedPlayerCount == 0` |
| Turn-based state lost | Progress vanishes between turns | `saveCurrentTurn(…)` before ending the turn |

---

## Presenting the dashboard

```swift
struct GameCenterPresenter: UIViewControllerRepresentable {
    let state: GKGameCenterViewController.GameCenterViewControllerState  // .achievements / .leaderboards / .dashboard …
    func makeUIViewController(context: Context) -> GKGameCenterViewController {
        let vc = GKGameCenterViewController(state: state)
        vc.gameCenterDelegate = context.coordinator
        return vc
    }
    func updateUIViewController(_ vc: GKGameCenterViewController, context: Context) {}
    func makeCoordinator() -> Coordinator { Coordinator() }
    final class Coordinator: NSObject, GKGameCenterControllerDelegate {
        func gameCenterViewControllerDidFinish(_ vc: GKGameCenterViewController) { vc.dismiss(animated: true) }
    }
}
```

---

## Terminology — Apple enforces these names

Custom UI that links into Game Center MUST use Apple's official artwork
(unmodified dimensions/effects) and the correct words:

| Correct | Don't use |
|---|---|
| Game Center | GameKit, GameCenter, game center |
| Game Center Profile | Profile, Account, Player Info |
| Achievements | Awards, Trophies, Medals |
| Leaderboards | Rankings, Scores, Leaders |
| Challenges | Competitions |
| Add Friends | Add, Include Friends |

Localize "Game Center" and "Game Center Profile" — the system provides the
translations.

---

## Privacy

Per App Review: **don't mine Game Center data**, and **don't display Game Center
Player IDs** in your UI. Identity is for matchmaking and social, not for export.

---

## See also

- [game-controllers.md](game-controllers.md) — controller support for games.
- [celebrations.md](celebrations.md) — local achievement celebration overlay
  (pairs with Game Center achievements: celebrate locally AND report to GameKit).
