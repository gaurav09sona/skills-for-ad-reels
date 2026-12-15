# Tracks & bindings — full reference

Deep dive for [../SKILL.md](../SKILL.md). Covers the `UMovieScene` data model — tracks,
sections, channels — and the binding system (possessables, spawnables, runtime overrides).
Grounded in Vite 4.27.2 (`Engine/Source/Runtime/MovieScene/Public/MovieScene.h`,
`MovieSceneTrack.h`, `MovieSceneBinding.h`, `MovieScenePossessable.h`, `MovieSceneSpawnable.h`).

## MovieScene data model

`UMovieScene` is the inner data object of a `ULevelSequence`. It owns:

- **Master tracks** — tracks that don't belong to a specific bound object (Camera Cuts,
  Subsequences, Director, global property overrides).
- **Bindings** (`TArray<FMovieSceneBinding>`) — each binding represents one object slot.
  A binding holds a `FGuid` (the binding ID) and an array of `UMovieSceneTrack*` that animate
  that slot's properties.
- **Possessables** (`TArray<FMovieScenePossessable>`) — metadata for actor-reference bindings.
- **Spawnables** (`TArray<FMovieSceneSpawnable>`) — metadata + template for spawned actors.

At runtime the player resolves each `FGuid` to a concrete `UObject*` through the binding
reference system (`FLevelSequenceBindingReferences`) and then evaluates each track.

## Track types

| Track | Description |
|---|---|
| `UMovieScene3DTransformTrack` | Animates Actor transform (location/rotation/scale) |
| `UMovieSceneSkeletalAnimationTrack` | Plays animation sequences/montages on Skeletal Mesh |
| `UMovieSceneAudioTrack` | Plays audio assets at specified times |
| `UMovieSceneEventTrack` | Fires events on the Director blueprint at keyframes |
| `UMovieSceneCameraCutTrack` | Switches the viewport camera (master track) |
| `UMovieSceneSubTrack` | Nests child sequences (shots, takes) |
| `UMovieSceneVisibilityTrack` | Controls actor visibility |
| `UMovieSceneFadeTrack` | Screen-space fades (master track) |
| Property tracks | Generic tracks for any `UPROPERTY(Interp, …)` field |

Each track holds one or more **sections** (`UMovieSceneSection`). Sections define a time range
and own the actual keyframe data (stored in **channels** — `FMovieSceneFloatChannel`,
`FMovieSceneBoolChannel`, etc.).

## Possessables

A possessable binding stores a soft object path to an existing level actor. The path is
serialised as `FLevelSequenceBindingReferences` and resolved at runtime via
`ULevelSequence::BindPossessableObject` / `LocateBoundObjects`.

Implications:
- Moving the actor to a different sublevel or renaming it silently breaks the binding.
- Works well for stable hero actors placed in the persistent level.
- The sequence can animate any `UPROPERTY(Interp)` on the possessed actor or its components.

## Spawnables

A spawnable stores a template `UObject` (usually an `AActor` class + default properties)
inside the sequence asset. The player instantiates it when the spawnable's spawn range begins.

Relevant flags (`MovieSceneSpawnable.h`):
- `bContinuouslyRespawn` — re-spawn if something external destroys it during the sequence.
- `bEvaluateTracksWhenNotSpawned` — pre-evaluate tracks even before the actor exists.
- `Ownership` (type `ESpawnOwnership`, `MovieSceneSpawnable.h`:16) — `InnerSequence` (default;
  the spawning sequence itself owns lifetime), `MasterSequence` (the outermost/root sequence
  owns lifetime), or `External` (never auto-destroyed at sequence end). Note the field is
  named `Ownership`, not `SpawnOwnership`, and Vite uses `MasterSequence` rather than
  `RootSequence` naming.

## Runtime binding overrides

`ALevelSequenceActor` maintains a `UMovieSceneBindingOverrides` object that layers on top of
the asset's bindings without modifying it. This is how you retarget a sequence to
dynamically spawned actors.

Typical C++ pattern:

```cpp
// 1. Obtain the binding ID for the tagged slot (tag set in Sequencer UI: RMB > Tags…)
FMovieSceneObjectBindingID HeroBindingId =
    PlacedSeqActor->FindNamedBinding(FName("HeroCharacter"));

// 2. Override with the runtime actor
PlacedSeqActor->SetBinding(HeroBindingId, {RuntimeHeroActor}, /*bAllowAsset=*/false);

// 3. Play
PlacedSeqActor->GetSequencePlayer()->Play();
```

`bAllowBindingsFromAsset = false` replaces the asset binding entirely.
`bAllowBindingsFromAsset = true` adds the override *in addition to* the asset binding
(useful when multiple actors should be animated together).

`ResetBindings()` restores everything to asset defaults.

### Accessing bound objects at runtime

From the player:

```cpp
TArray<UObject*> Actors = Player->GetBoundObjects(BindingId);
TArray<FMovieSceneObjectBindingID> Bindings = Player->GetObjectBindings(SomeActor);
```

From the Director Blueprint (event track context):
```cpp
// Available in ULevelSequenceDirector
TArray<UObject*> Objects = GetBoundObjects(ObjectBinding);
AActor* Actor = GetBoundActor(ObjectBinding);
```

Vite has no "Dynamic Binding" mechanism (a Blueprint-resolver alternative to the Binding
Overrides pattern) — that system ships starting in UE 5.4, and `ULevelSequence` has no
`IterateDynamicBindings` method to hook. The runtime `UMovieSceneBindingOverrides`
override table (described above) is the only binding-retargeting mechanism available in
4.27; use it for all dynamic/spawned-actor rebinding.

## Sections and channels

A section (`UMovieSceneSection`) has:
- A time range (`TRange<FFrameNumber>`) marking when it is active.
- Channels (retrieved via `UMovieSceneSection::GetChannelProxy()`) that hold keyframe arrays.

Channels use `FFrameNumber` (tick-resolution integer) internally and interpolate using cubic,
linear, constant, or weighted tangent modes. You can author keyframes at runtime by obtaining
a channel, calling `AddCubicKey`, `AddLinearKey`, or using `MovieSceneKeyInterpolation::Auto`.
This is primarily an editor-side workflow; avoid doing it at game-runtime for performance.

## Version notes

- Vite has no spawnable "custom binding system" (`AllowsCustomBindings`) — that ships
  starting in UE 5.5. Spawnables in Vite are always the classic `FMovieSceneSpawnable`
  template-based model described above.
- Vite has no `FGuid FindBindingFromObject(UObject*, UObject*)` at all — resolve bindings
  via `FindNamedBinding`/tags instead (see "Runtime binding overrides" above).
- Track references: most track headers are under
  `Engine/Source/Runtime/MovieSceneTracks/Public/Tracks/`, but not all — e.g.
  `MovieSceneSubTrack.h` lives under `Engine/Source/Runtime/MovieScene/Public/Tracks/`
  (the core `MovieScene` module, not `MovieSceneTracks`). Verify each track header
  individually rather than assuming one directory.
