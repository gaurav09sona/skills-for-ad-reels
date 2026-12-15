# Cameras & camera cuts — full reference

Deep dive for [../SKILL.md](../SKILL.md). Covers `UCineCameraComponent`, `ACineCameraActor`,
the Camera Cuts track, camera blending, and the `OnCameraCut` delegate. Grounded in
Vite 4.27.2
(`Engine/Source/Runtime/CinematicCamera/Public/CineCameraComponent.h`,
`CineCameraActor.h`, `Engine/Source/Runtime/LevelSequence/Public/LevelSequencePlayer.h`,
`Engine/Source/Runtime/MovieScene/Public/MovieSceneSequencePlayer.h`).

## UCineCameraComponent

`UCineCameraComponent` (`CineCameraComponent.h`:237) extends `UCameraComponent` with
film-style properties. `CurrentFocalLength` is `UPROPERTY(Interp, …)` with a
`BlueprintSetter`; most of the rest are plain `EditAnywhere`/`BlueprintReadWrite`
properties set directly or keyframed in Sequencer (not exposed through dedicated
setter functions).

### Key properties

| Property | Type | Notes |
|---|---|---|
| `CurrentFocalLength` | `float` | Focal length in mm; derives FoV from Filmback sensor |
| `CurrentAperture` | `float` | f-stop (e.g. 2.8 for f/2.8); drives depth of field |
| `CurrentFocusDistance` | `float` | Read-only display; control via `FocusSettings` |
| `Filmback` | `FCameraFilmbackSettings` | Sensor width/height in mm (defines aspect ratio) |
| `LensSettings` | `FCameraLensSettings` | Min/max focal length and aperture range |
| `FocusSettings` | `FCameraFocusSettings` | Focus method + target actor/distance |

Vite's `UCineCameraComponent` has no `CropSettings`/`FPlateCropSettings` matte-overlay
field and no `ExposureMethod`/`ECameraExposureMethod` property — both are later engine
additions. There is no built-in crop/matte overlay or camera-driven auto-exposure toggle
on the component in 4.27.

### Mutators

```cpp
// Only CurrentFocalLength has a dedicated BlueprintSetter UFUNCTION in Vite:
Component->SetCurrentFocalLength(50.f);       // 50 mm — wide-to-normal for typical sensor

// CurrentAperture and Filmback have no Set*() function — assign the properties
// directly (or keyframe them in Sequencer):
Component->CurrentAperture = 2.8f;            // f/2.8 — shallow DoF
Component->Filmback = FCameraFilmbackSettings{36.f, 24.f}; // 35 mm full-frame

// Alternatively, pick a named preset:
Component->SetFilmbackPresetByName(TEXT("35mm Full Frame"));
```

Depth of field is driven by post-process settings derived from `CurrentAperture` +
`CurrentFocusDistance`. The component overrides `GetCameraView` (`CineCameraComponent.h`:245)
to inject these into `FMinimalViewInfo` each frame.

### Focus settings

`FCameraFocusSettings.FocusMethod` is an `ECameraFocusMethod` (`CineCameraComponent.h`:137
— not `EFocusMethod`, a name that does not exist in Vite):
- `ECameraFocusMethod::DoNotOverride` — disable cinematic focus.
- `ECameraFocusMethod::Manual` — set `ManualFocusDistance` in world units.
- `ECameraFocusMethod::Tracking` — track an actor; the component raycasts to the target each tick.
- `ECameraFocusMethod::Disable` — disable depth of field entirely.

## ACineCameraActor

`ACineCameraActor` (`CineCameraActor.h`:61) is a `ACameraActor` subclass that creates a
`UCineCameraComponent` as its camera. Access it via `GetCineCameraComponent()`
(`CineCameraActor.h`:78).

Additional feature — **Lookat tracking** (`FCameraLookatTrackingSettings`):
- `bEnableLookAtTracking` — orient the camera toward a tracked actor each tick.
- `ActorToTrack` — `TSoftObjectPtr<AActor>` target.
- `LookAtTrackingInterpSpeed` — smoothing; 0 = instant snap.

Lookat tracking runs in `Tick` and is suitable for live cameras; for pre-authored animation
key the transform track instead.

## Camera Cuts track

The **Camera Cuts** master track (`UMovieSceneCameraCutTrack`) drives which camera the player
views during playback. Add one camera-cut section per shot, pointing to a bound
`ACineCameraActor` (or any actor with a `UCameraComponent`).

During playback the `ULevelSequencePlayer`:
1. Reads the active camera-cut section's bound camera.
2. Overrides the local player controller's view target.
3. On sequence stop (or when cuts are disabled), restores the original view target.

Control from C++:
```cpp
// Disable camera-cut override while still playing the sequence (e.g. for a dialogue overlay):
Player->SetDisableCameraCuts(true);   // MovieSceneSequencePlayer.h:435 (base class)

// Check which camera is currently active:
UCameraComponent* ActiveCam = Player->GetActiveCameraComponent();  // LevelSequencePlayer.h:156
```

## OnCameraCut delegate

`ULevelSequencePlayer` exposes:

```cpp
UPROPERTY(BlueprintAssignable)
FOnLevelSequencePlayerCameraCutEvent OnCameraCut;  // LevelSequencePlayer.h:152
// Signature: void Callback(UCameraComponent* NewCameraComponent)
```

The delegate fires every time the active camera changes (including on sequence start). Use it
to synchronise audio listener position, trigger VFX relative to the camera, or update UI
overlays.

```cpp
Player->OnCameraCut.AddDynamic(this, &AMyListener::OnCamCut);

UFUNCTION()
void AMyListener::OnCamCut(UCameraComponent* NewCam)
{
    // NewCam is the UCineCameraComponent (or UCameraComponent) now active.
}
```

## Camera blending

Camera cuts default to an instant hard cut. For blended transitions, configure the cut
section's **Easing** settings in the Sequencer UI (ease in/out curves on the section border).
Vite has no `FCameraBlendView` type and no `GetCameraBlendPlayRate()` method on the
player — there is no separate C++ blend-rate control to query or override; blend timing
is authored entirely through the cut section's easing curves in the Sequencer UI.

## FLevelSequenceCameraSettings

Declared in `LevelSequencePlayer.h`:96, passed to `ULevelSequencePlayer::Initialize` and
stored per-player. In Vite it controls only:

- `bOverrideAspectRatioAxisConstraint` — whether to override the aspect ratio axis
  constraint at all.
- `AspectRatioAxisConstraint` (`EAspectRatioAxisConstraint`) — the override value, when
  the above is true.

Vite's `FLevelSequenceCameraSettings` has no "restore original view target on stop" field —
that behavior is controlled separately by the playback settings' `bRestoreState` and the
Camera Cuts track's own completion handling, not by a dedicated camera-settings flag.

Passed through `ALevelSequenceActor::CameraSettings` (`LevelSequenceActor.h`:90).

## Practical patterns

### Spawnable cinematic camera

Place the camera as a spawnable inside the sequence so it doesn't clutter the level. The
Camera Cuts track references the spawnable binding by GUID, not by a level actor path, making
the sequence portable across levels.

### Multi-camera sequences

One Camera Cuts master track; multiple camera-cut sections pointing to different
`ACineCameraActor` bindings. Use Subsequences (Shot track) for per-shot camera setups.

### Depth of field in gameplay

For interactive moments where only the camera (not the full sequence) plays, drive DoF via
`UCineCameraComponent` properties directly from C++ — no need for a sequence:

```cpp
ACineCameraActor* Cam = ...;
UCineCameraComponent* CC = Cam->GetCineCameraComponent();
CC->SetCurrentFocalLength(85.f);
CC->CurrentAperture = 1.8f;     // no dedicated setter in Vite — assign directly
CC->FocusSettings.FocusMethod = ECameraFocusMethod::Tracking;
CC->FocusSettings.TrackingFocusSettings.ActorToTrack = PlayerPawn;
```

## Version notes

- `UCineCameraComponent::FilmbackSettings_DEPRECATED` exists in Vite as a plain `UPROPERTY()`
  member (`CineCameraComponent.h`:250) — replaced by `Filmback`; treat the deprecated field
  as legacy-data-only and always read/write `Filmback` instead.
- Vite has no `CropSettings`/matte-overlay support and no `ExposureMethod` property on
  `UCineCameraComponent` — both are later engine additions; do not look for them.
- `ACineCameraActor` is in module `CinematicCamera`; add it to `.Build.cs` if you reference
  the class directly. Otherwise forward-declare and use `Cast<>` only.
