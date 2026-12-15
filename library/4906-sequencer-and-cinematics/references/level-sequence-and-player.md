# Level Sequence & Player — full reference

Deep dive for [../SKILL.md](../SKILL.md). Covers the full `ULevelSequencePlayer` API,
playback settings, completion modes, the Director class, and event tracks. Grounded in
Vite 4.27.2
(`Engine/Source/Runtime/LevelSequence/Public/` and `Engine/Source/Runtime/MovieScene/Public/`).

## ULevelSequence

`ULevelSequence` (`LevelSequence/Public/LevelSequence.h`) is a `UMovieSceneSequence` asset.
Its essential data:

- `UMovieScene* MovieScene` (`LevelSequence.h`:33) — the timeline, holding all tracks and
  bindings.
- `FLevelSequenceBindingReferences BindingReferences` (`:116`) — maps `FGuid` binding IDs to
  soft object paths (possessables) or spawnable templates. Vite has no
  `FUpgradedLevelSequenceBindingReferences` variant — that's a later engine addition.
- `UClass* DirectorClass` (`:135`) — the per-sequence Blueprint class that event-track
  functions are dispatched to.
- `CreateDirectorInstance` (`:59`) — creates the per-evaluation Director instance.

The sequence is a pure data asset; it has no playback state of its own. Playback state lives
entirely in `ULevelSequencePlayer` / `UMovieSceneSequencePlayer`.

## ALevelSequenceActor

`ALevelSequenceActor` (`LevelSequence/Public/LevelSequenceActor.h`:63) is an `AActor` that acts
as the owner/context for a player. Key members:

```
UPROPERTY EditAnywhere  FSoftObjectPath          LevelSequence          // :87 — a soft path,
                                                                        // not a hard object pointer
UPROPERTY Instanced     ULevelSequencePlayer*    SequencePlayer         // :84 — plain, not deprecated
UPROPERTY EditAnywhere  FMovieSceneSequencePlaybackSettings PlaybackSettings   // :81
UPROPERTY EditAnywhere  FLevelSequenceCameraSettings CameraSettings     // :90
UPROPERTY Instanced     UMovieSceneBindingOverrides* BindingOverrides   // :97
uint8 bReplicatePlayback : 1   // :108
```

Note the asset reference is `FSoftObjectPath LevelSequence`, not a
`TObjectPtr<ULevelSequence> LevelSequenceAsset` field — Vite stores it unresolved as a
soft path and resolves it internally via `InitializePlayerWithSequence(ULevelSequence*)`
(`:282`).

Always retrieve the player via `GetSequencePlayer()` (`:153`). The actor implements
`IMovieSceneBindingOwnerInterface` (`:67`) so bindings can be overridden on the actor without
touching the asset.

### Binding override API (on ALevelSequenceActor)

All these modify `BindingOverrides`, not the sequence asset, and take effect on the next
evaluation:

| Method | Signature | Line |
|---|---|---|
| `SetBinding` | `(FMovieSceneObjectBindingID Binding, const TArray<AActor*>& Actors, bool bAllowBindingsFromAsset)` | 176 |
| `SetBindingByTag` | `(FName BindingTag, const TArray<AActor*>& Actors, bool bAllowBindingsFromAsset)` | 186 |
| `AddBinding` | `(FMovieSceneObjectBindingID Binding, AActor* Actor, bool bAllowBindingsFromAsset)` | 196 |
| `AddBindingByTag` | `(FName BindingTag, AActor* Actor, bool bAllowBindingsFromAsset)` | 206 |
| `RemoveBinding` | `(FMovieSceneObjectBindingID Binding, AActor* Actor)` | 212 |
| `ResetBindings` | `()` — restore all to asset defaults | 230 |
| `FindNamedBinding` | `(FName Tag) -> FMovieSceneObjectBindingID` | 236 |
| `FindNamedBindings` | `(FName Tag) -> const TArray<FMovieSceneObjectBindingID>&` | 245 |

Binding IDs are `FMovieSceneObjectBindingID` (a `FGuid` + sequence ID). Expose one as a
`UPROPERTY(EditAnywhere)` so designers can wire it in the editor, or look it up at runtime via
`FindNamedBinding` using a tag.

## ULevelSequencePlayer

`ULevelSequencePlayer` (`LevelSequence/Public/LevelSequencePlayer.h`) extends
`UMovieSceneSequencePlayer` (`MovieScene/Public/MovieSceneSequencePlayer.h`).

### Factory

```cpp
static ULevelSequencePlayer* CreateLevelSequencePlayer(
    UObject* WorldContextObject,
    ULevelSequence* LevelSequence,
    FMovieSceneSequencePlaybackSettings Settings,
    ALevelSequenceActor*& OutActor);   // LevelSequencePlayer.h:145
```

Creates a transient `ALevelSequenceActor`, binds the sequence, and returns the player. The
spawned actor is GC-rooted while the sequence plays; hold a raw pointer or `TWeakObjectPtr`
to the actor if you need to control its lifetime separately.

### Core playback methods (from UMovieSceneSequencePlayer)

```cpp
void Play();                              // forward from current position
void PlayReverse();                       // reverse from current position
void PlayLooping(int32 NumLoops = -1);    // -1 = infinite
void Pause();
void Stop();                              // move cursor to end (or start if reversed)
void StopAtCurrentTime();                 // stop without moving cursor
void GoToEndAndStop();                    // adheres to When-Finished section rules
void SetPlayRate(float PlayRate);         // negative = reverse
void SetPlaybackPosition(FMovieSceneSequencePlaybackParams Params);
void PlayTo(FMovieSceneSequencePlaybackParams PlaybackParams);
FQualifiedFrameTime GetCurrentTime() const;
FQualifiedFrameTime GetDuration() const;
bool IsPlaying() const;
bool IsPaused() const;
```

Vite's `PlayTo` takes a single `FMovieSceneSequencePlaybackParams` argument — there is no
second `FMovieSceneSequencePlayToParams` parameter (that split signature is a later engine
addition).

### Playback params

`FMovieSceneSequencePlaybackParams` (`MovieSceneSequencePlayer.h`:176) can address a position
by frame number (`EMovieScenePositionType::Frame`), seconds (`::Time`), or marked-frame name
(`::MarkedFrame`). Vite has no SMPTE-timecode position type — the enum has exactly these
three values:

```cpp
// Jump to frame 60 without triggering events between:
FMovieSceneSequencePlaybackParams Params;
Params.Frame = FFrameTime(60);
Params.PositionType = EMovieScenePositionType::Frame;
Params.UpdateMethod = EUpdatePositionMethod::Jump;
Player->SetPlaybackPosition(Params);
```

`EUpdatePositionMethod`: `Play` (trigger events), `Jump` (no events), `Scrub` (scrubbing status).

### Playback settings

`FMovieSceneSequencePlaybackSettings` is declared directly inside
`MovieSceneSequencePlayer.h`:98 — Vite has no standalone
`MovieSceneSequencePlaybackSettings.h` header:

| Field | Default | Effect |
|---|---|---|
| `bAutoPlay` | false | Start playing when the actor is created |
| `LoopCount.Value` | 0 | 0 = play once; -1 = infinite; N = N extra loops |
| `PlayRate` | 1.0f | Playback rate multiplier |
| `StartTime` | 0.0f | Seconds offset within the sequence to start |
| `bRandomStartTime` | false | Start playback at a random time instead of `StartTime` |
| `bRestoreState` | false | Restore animated properties to their pre-play state on stop |
| `bDisableMovementInput` | false | Disables player pawn movement during playback |
| `bDisableLookAtInput` | false | Disables player pawn look-at during playback |
| `bHidePlayer` | false | Hides the player pawn |
| `bHideHud` | false | Hides HUD elements |
| `bDisableCameraCuts` | false | Suppresses camera-cut override |
| `bPauseAtEnd` | false | Pause at the last frame instead of stopping |

### Completion mode

Vite has no player-level `SetCompletionModeOverride`/`EMovieSceneCompletionModeOverride`
API (that's a later engine addition) — completion behavior is controlled by two things
instead:

1. **`FMovieSceneSequencePlaybackSettings::bRestoreState`** (default `false`, i.e. animated
   state is **kept** by default) — set before creating the player / on the placed actor.
2. **Per-section "When Finished"** (`EMovieSceneCompletionMode`: `RestoreState` / `KeepState`
   / `ProjectDefault`), authored per track section in the Sequencer UI. `ProjectDefault`
   falls back to the sequence's own `DefaultCompletionMode`.

There is no single call to force-override completion mode after the player already exists;
set `bRestoreState` up front instead.

### Player delegates

All are `FOnMovieSceneSequencePlayerEvent` (`DECLARE_DYNAMIC_MULTICAST_DELEGATE`):

| Delegate | When fires |
|---|---|
| `OnPlay` | Playback starts |
| `OnStop` | Player stopped (explicit `Stop()` or end of loop count) |
| `OnPause` | Paused |
| `OnFinished` | Reached end naturally (not via explicit `Stop()`) |
| `OnPlayReverse` | Reverse playback starts |

Vite has no `FOnMovieSceneSequencePlayerNativeEvent`/`OnNativeFinished` native (non-dynamic)
counterpart — that pairing of a dynamic delegate with a native equivalent is a later engine
addition. Bind `OnFinished` (dynamic multicast) directly instead.

ULevelSequencePlayer-specific:
- `FOnLevelSequencePlayerCameraCutEvent OnCameraCut` — fires each time the camera cut changes
  (receives the new `UCameraComponent*`). `LevelSequencePlayer.h`:152.
- `UCameraComponent* GetActiveCameraComponent() const` — returns the current camera cut
  camera. `LevelSequencePlayer.h`:156.

## ULevelSequenceDirector

The Director (`LevelSequence/Public/LevelSequenceDirector.h`) is a `UObject`-derived class
generated from the sequence's Blueprint. It is instantiated once per sequence evaluation
context (not one per bound object).

Key members (Vite's Director is simpler than in later engine versions — there is no
`GetCurrentTime()`/`GetRootSequenceTime()` on the Director itself):

```cpp
UPROPERTY(BlueprintReadOnly) ULevelSequencePlayer* Player;                  // :77
TArray<UObject*> GetBoundObjects(FMovieSceneObjectBindingID ObjectBinding); // :33
UObject*         GetBoundObject(FMovieSceneObjectBindingID ObjectBinding);  // :43 (first valid binding)
TArray<AActor*>  GetBoundActors(FMovieSceneObjectBindingID ObjectBinding);  // :53
AActor*          GetBoundActor(FMovieSceneObjectBindingID ObjectBinding);   // :63 (first valid actor)
UMovieSceneSequence* GetSequence();                                         // :69
```

To query playback time from event-track code, go through `Player->GetCurrentTime()` instead
of a Director-local accessor.

Event-track functions are `BlueprintCallable UFUNCTION`s on the Director's Blueprint subclass.
The Director is created via `ULevelSequence::CreateDirectorInstance` (`LevelSequence.h`:59)
when the sequence starts evaluating.

## Event track workflow (C++/BP boundary)

1. Author a `BlueprintCallable` function on the sequence's Director Blueprint.
2. Place an Event Track on the sequence; add a keyframe; point it to that function.
3. At runtime the player invokes the function at the keyframe's frame — passing bound-object
   references as parameters if wired up.
4. The Director's `Player` pointer gives access to the player for playback control.

For C++-only event handling, prefer the `OnFinished` / `OnStop` delegates on the player plus
timed Blueprint or native calls, since the Director interface is primarily Blueprint-facing.

## Version notes

- `SequencePlayer` on `ALevelSequenceActor` is a plain, non-deprecated `UPROPERTY` in Vite
  (`LevelSequenceActor.h`:84) — the 5.4-era deprecation in favor of `GetSequencePlayer()`
  does not apply to 4.27, though `GetSequencePlayer()` remains the preferred accessor.
- Vite has no `FindBindingFromObject(UObject*, UObject*)` at all (on `ULevelSequencePlayer` or
  elsewhere) — that API and its later deprecation in favor of a `SharedPlaybackState` overload
  are both introduced after 4.27.
- `LoopCount.Value = -1` is the correct infinite-loop idiom; there is no `bLoop` bool.
- Vite's `ULevelSequenceDirector` has no `GetCurrentTime()`/`GetRootSequenceTime()` — query
  time through the `Player` field instead.
- Vite has no `EMovieSceneCompletionModeOverride`/`SetCompletionModeOverride`,
  `FMovieSceneSequencePlayToParams`, or `FOnMovieSceneSequencePlayerNativeEvent` — all are
  later engine additions (see the relevant sections above for the 4.27-native equivalents).
