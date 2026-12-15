---
name: playback-and-streaming-validation
description: Streaming-specific test patterns for playback start, seeking, subtitles, audio tracks, ad insertion, buffering, and entitlement validation. Use when writing or reviewing tests that involve video playback or streaming behavior.
---

# Playback and Streaming Validation

This skill covers streaming-specific test patterns that apply across all platforms. It focuses on the domain knowledge needed to test video playback, adaptive streaming, subtitles, ads, and entitlement enforcement.

---

## Playback State Machine

Understanding the playback lifecycle is essential for writing correct assertions. A video player progresses through these states:

```
                    ┌──────────┐
                    │   Idle   │
                    └────┬─────┘
                         │ user presses play
                    ┌────▼─────┐
                    │ Loading  │
                    └────┬─────┘
                         │ manifest loaded
                    ┌────▼─────┐
              ┌─────┤Buffering │◄──── network stall
              │     └────┬─────┘
              │          │ enough data buffered
              │     ┌────▼─────┐
              │     │ Playing  │◄──── resume
              │     └────┬─────┘
              │          │ user pauses
              │     ┌────▼─────┐
              │     │  Paused  │
              │     └────┬─────┘
              │          │ user resumes OR video ends
              │     ┌────▼─────┐
              │     │  Ended   │
              │     └──────────┘
              │
              │     ┌──────────┐
              └────►│  Error   │ (can occur from any state)
                    └──────────┘
```

### Testable Transitions

| Transition           | How to Trigger                  | What to Assert                          |
|----------------------|---------------------------------|-----------------------------------------|
| Idle → Loading       | Press play                      | Loading indicator appears               |
| Loading → Playing    | Wait                            | Video frame visible, progress advances  |
| Playing → Paused     | Press pause                     | Video freezes, controls show paused     |
| Paused → Playing     | Press play                      | Video resumes from paused position      |
| Playing → Buffering  | Network degradation (if testable)| Buffering indicator appears            |
| Buffering → Playing  | Network recovers                | Playback resumes                        |
| Playing → Ended      | Wait for video to finish        | End card or next-up UI appears          |
| Any → Error          | Invalid content, network loss   | Error message displayed                 |

---

## Playback Start Validation

The most critical playback test: **does the video start playing?**

### What to Assert

1. **Video player is visible** — the player container/element exists on screen.
2. **Playback state is "playing"** — the player reports active playback (not loading, not paused).
3. **Progress advances** — the playhead position changes over time (proves video is actually playing, not a frozen frame).

### Platform-Specific Approaches

**Web (Playwright):**
```typescript
await playbackPage.clickPlay();
await expect(playbackPage.playbackState).toHaveText('playing', { timeout: 10_000 });

// Verify progress advances
const position1 = await playbackPage.getCurrentPosition();
await page.waitForTimeout(2000); // Exception: intentional delay to check progress
const position2 = await playbackPage.getCurrentPosition();
expect(position2).toBeGreaterThan(position1);
```

**Android (Espresso):**
```kotlin
PlaybackRobot()
    .tapPlay()
    .assertPlaybackState("playing")  // Uses IdlingResource for player state
```

**iOS (XCUITest):**
```swift
playbackScreen.tapPlay()
playbackScreen.waitForPlaybackStart(timeout: 10)
```

**Roku (Robot):**
```robot
Press Play Pause
Verify Playback Started    timeout=15s
```

**Apple TV (XCUITest):**
```swift
Remote.pressPlayPause()
playbackScreen.waitForPlaybackStart(timeout: 15)
```

### Timeouts

| Platform   | Recommended Playback Start Timeout |
|------------|-----------------------------------|
| Web        | 10 seconds                        |
| Android    | 10 seconds                        |
| iOS        | 10 seconds                        |
| Roku       | 15-20 seconds                     |
| Apple TV   | 15-20 seconds                     |

TV devices need longer timeouts due to lower processing power and potentially slower network stacks.

---

## Seeking and Scrubbing

### Scenarios to Test

| Scenario                  | Steps                                        | Expected Outcome                              |
|---------------------------|----------------------------------------------|-----------------------------------------------|
| Seek forward              | During playback, seek ahead by 30 seconds    | Playhead jumps forward, playback continues    |
| Seek backward             | During playback, seek back by 30 seconds     | Playhead jumps backward, playback continues   |
| Seek to beginning         | Seek to 0:00                                 | Video restarts from the beginning             |
| Seek to near end          | Seek to last 10 seconds                      | Video plays final segment                     |
| Seek during pause         | Pause, seek, then resume                     | Playback resumes from new position            |
| Seek to live edge (live)  | During live stream, seek to current time     | Playback shows live content                   |

### Assertion Pattern

After any seek operation, verify:
1. The playhead position is approximately correct (within a tolerance, e.g., ±5 seconds).
2. Playback resumes (state returns to "playing").
3. The video frame changes (not stuck on a loading screen).

---

## Subtitles and Closed Captions

### Scenarios

| Scenario                      | Steps                                            | Expected Outcome                            |
|-------------------------------|--------------------------------------------------|---------------------------------------------|
| Enable subtitles              | Open subtitle menu, select a language            | Subtitle text appears on screen             |
| Disable subtitles             | Open subtitle menu, select "Off"                 | Subtitle text disappears                    |
| Switch subtitle language      | Change from English to Spanish                   | Subtitle text changes to selected language  |
| Subtitles persist after seek  | Enable subtitles, seek forward                   | Subtitles continue displaying at new position|
| Content with no subtitles     | Open subtitle menu on content with no tracks     | Menu shows "None available" or is disabled  |

### Platform-Specific Notes

- **Web:** Subtitles may be rendered as HTML overlays (TextTrack API) or burned into the video stream. For overlay subtitles, assert on the `<track>` element or subtitle container text.
- **Mobile:** Subtitles are typically rendered by the native player (ExoPlayer on Android, AVPlayer on iOS). Assert on the subtitle view or accessibility label.
- **TV:** Subtitle toggling may require navigating through a settings overlay. The navigation path differs by platform.

---

## Audio Track Selection

### Scenarios

| Scenario                      | Steps                                            | Expected Outcome                            |
|-------------------------------|--------------------------------------------------|---------------------------------------------|
| Switch audio language         | Open audio menu, select a different language     | Audio changes to selected language          |
| Enable audio description      | Select "Audio Description" track                | Descriptive audio narration plays           |
| Audio persists after seek     | Switch audio, seek forward                       | Audio track remains selected at new position|

### Testing Challenges

Audio track changes are difficult to assert programmatically — you can't "hear" the audio in a test. Instead:
- Assert that the **selected audio track label** matches the expected language.
- Assert that the **audio track menu** reflects the correct selection state.
- If the app exposes audio metadata, assert on the current track's language code.

---

## Ad Insertion

### Ad Types

| Type       | Description                                    | Test Approach                                    |
|------------|------------------------------------------------|--------------------------------------------------|
| **Pre-roll** | Ad plays before content                      | Assert ad appears before playback starts         |
| **Mid-roll** | Ad plays during content                      | Seek past the ad cue point, assert ad triggers   |
| **Post-roll** | Ad plays after content ends                  | Watch to completion, assert ad appears           |
| **CSAI**     | Client-Side Ad Insertion (separate ad player) | Ad overlay/container becomes visible             |
| **SSAI**     | Server-Side Ad Insertion (stitched into stream)| Ad indicator appears in UI, seek behavior changes|

### Scenarios

| Scenario                  | Steps                                         | Expected Outcome                              |
|---------------------------|-----------------------------------------------|-----------------------------------------------|
| Pre-roll ad plays         | Start playback on ad-supported content        | Ad plays before main content                  |
| Pre-roll ad completes     | Wait for pre-roll to finish                   | Main content starts automatically             |
| Skip button appears       | Wait for skip timer on skippable ad           | "Skip" button appears after countdown         |
| Skip ad                   | Click/tap skip button                         | Ad ends, main content begins                  |
| Mid-roll ad triggers      | Play past a mid-roll cue point                | Ad plays at the expected position             |
| Seek past ad              | Seek past a mid-roll cue point                | Ad still plays (for required ads) or skips    |
| Ad-free content           | Play premium/ad-free content                  | No ads appear during playback                 |

### Test Data Requirements

- Content **with ads**: a known title that has pre-roll and/or mid-roll ads configured.
- Content **without ads**: a premium title or ad-free content for comparison.
- Ad cue points should be at **known positions** in test content so seek-based tests can target them reliably.

---

## Buffering and Error Handling

### Buffering

Buffering tests are challenging because they require network condition simulation, which may not be available on all platforms.

**Where testable:**
- **Web:** Playwright can throttle network via `page.route()` or Chrome DevTools Protocol.
- **Android:** Can use network throttling tools or proxy.
- **Other platforms:** Buffering may only be testable in controlled network environments.

**What to assert:**
- Buffering indicator (spinner, progress bar) appears during a stall.
- Playback resumes when bandwidth recovers.
- Player does not crash or show an error during brief buffering.

### Error Handling

| Scenario                      | How to Trigger                              | Expected Outcome                              |
|-------------------------------|---------------------------------------------|-----------------------------------------------|
| Content not found             | Play a non-existent content ID              | Error message: "Content unavailable"          |
| Network loss during playback  | Disconnect network during playback          | Error message with retry option               |
| DRM error                     | Play DRM content without valid license      | Error message explaining the issue            |
| Geo-restricted content        | Access content not available in test region | Geo-restriction message displayed             |

---

## Entitlement and Paywall

### Scenarios

| Scenario                      | Steps                                            | Expected Outcome                            |
|-------------------------------|--------------------------------------------------|---------------------------------------------|
| Free user plays free content  | Log in as free user, play free content           | Content plays normally                      |
| Free user hits paywall        | Log in as free user, try to play premium content | Paywall/upsell screen appears               |
| Premium user plays premium    | Log in as premium user, play premium content     | Content plays normally                      |
| Expired subscription          | Use account with expired subscription            | Paywall appears or limited access enforced  |

### Test Data Requirements

Entitlement tests require specific test accounts:
- **Free tier account:** Access to free content only.
- **Premium account:** Access to all content.
- **Expired account:** Previously premium, now expired.

These accounts should be defined in `tests/shared/test-data/test-users.json` with their subscription tier clearly labeled.

---

## Platform-Specific Player APIs

For reference when building page objects and assertions:

| Platform   | Player Technology    | Key Observable Properties                      |
|------------|---------------------|-------------------------------------------------|
| Web        | HTML5 Video / MSE   | `video.currentTime`, `video.paused`, `video.readyState`, TextTrack API |
| Android    | ExoPlayer           | `player.playbackState`, `player.currentPosition`, `player.currentTracks` |
| iOS        | AVPlayer            | `player.timeControlStatus`, `player.currentTime`, `currentItem.tracks` |
| Roku       | Video node          | `state`, `position`, `duration` fields on Video node |
| Apple TV   | AVPlayer (tvOS)     | Same as iOS AVPlayer                            |

**Important:** E2E tests should NOT directly access player APIs. Instead, the app should expose player state through UI elements (text labels, accessibility properties, or test-only attributes) that tests can read. Direct player API access breaks the E2E testing principle of interacting as a user.

---

## Related Skills

- **`web-e2e-playwright`** / **`mobile-native-e2e`** / **`tv-device-e2e`** — Platform-specific implementation for playback tests.
- **`test-data-and-environment-setup`** — Setting up test content, accounts, and environments for streaming tests.
- **`test-case-design`** — Designing playback test scenarios.
