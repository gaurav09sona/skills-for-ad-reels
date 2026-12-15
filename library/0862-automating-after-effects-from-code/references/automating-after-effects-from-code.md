# Automation: generate, invoke, verify

This reference describes a macOS invocation workflow. Motion planning and project
structure are agent-neutral. Other operating systems need their own verified
invocation adapter; loading a skill does not install After Effects or give a cloud
agent access to a desktop application.

## Preflight and source of truth

Identify the installed After Effects version, active project, unsaved work, source
assets, intended composition, output path, and available render templates. Preserve
open work before switching projects. Prefer an explicit new version for substantial
changes. Never close an unrelated project with discard changes to simplify a run.

For repeatable builds, generate ES3-compatible JSX from scene data and keep timing,
copy, and layout in a clear source of truth. A small direct JSX patch is reasonable
for a targeted revision; reconcile it with the generator if rebuilding would erase
it. Use a real string serializer/escaper for inserted text and paths, including
quotes, backslashes, newlines, and non-ASCII text. Avoid shell interpolation of
user text. A modern JavaScript syntax check alone does not prove ES3 compatibility.

Use a distinct directory and run identifier for status, errors, and read-back
artifacts. Do not reuse a stale completion marker. Inspect a generated script before
invoking it, especially source paths, project switching, and save destinations.

## macOS invocation

Discover the actual application name rather than hardcoding a release year.
Launch it and prove script readiness with a tiny JSX probe that writes the current
run identifier to a fresh file. Bound polling and investigate dialogs or app state
when the probe fails. An AppleScript return or shell exit code alone is insufficient.

A generated AppleScript invocation has this shape (replace both placeholders with
properly escaped AppleScript string literals):

```applescript
with timeout of 120 seconds
    tell application "<installed After Effects application name>"
        DoScriptFile "/absolute/path/to/run/build.jsx"
    end tell
end timeout
```

Use a timeout appropriate to the operation; launch long renders asynchronously if
the host supports it and inspect progress without busy polling. A timeout is not
proof that After Effects stopped. Before a retry, inspect fresh status and current
app activity to avoid applying the same mutation twice.

After Effects may require its scripting setting that permits file access. Inspect
it when a probe cannot write. Follow the host’s permission process for application
control. If invocation is unavailable, deliver the JSX with the manual route:
**File → Scripts → Run Script File**. Label the result prepared, not executed.
See [Adobe’s scripting instructions](https://helpx.adobe.com/after-effects/using/scripts.html).

## Failures and recovery

Catch runtime failures at the entry point and log context. Stop dependent work
when a required operation fails. An optional effect can be omitted only when the
result still meets the brief, and its omission must be reported. Runtime catches
cannot recover from syntax errors that prevent the script from starting.

Avoid unattended alerts because they block automation. Restore temporary settings
and balance undo groups in cleanup, including after cancellation. Keep rendering
outside editing undo groups. Keep logs on disk rather than relying on a hidden
console or a bridge return value.

Save the intended version after required operations and state checks pass. When
partial work is useful, save it to a distinct recovery project and keep the run
failed. Never overwrite a source or approved final with a partial build. Report a
failed save separately from a build failure; an in-memory change is not a saved
artifact.

The caller should require all of these before marking a project saved and verified:

1. Fresh status matching this run, with no required-operation errors.
2. The intended project file exists and was freshly written.
3. Independent read-back matches the requested state: relevant composition,
   dimensions, frame rate, duration, copy, layers, effects, timing, and expressions.

Missing or malformed status is an unverified run. Read-back can inspect the live
project; re-opening a saved copy may be warranted to verify persistence, after
preserving any open work. Do not mistake a successful recovery save for completion.

## Idempotent edits

Use stable identifiers or a narrowly scoped generated-layer tag. Exclude source
layers from cleanup. Inspect the actual project before removing anything. Avoid
stacking duplicate comps, effects, prefixes, and render queue items on each retry.
Re-check the expected source and current state before a patch; when they do not
match, inspect instead of blindly replaying it.

## Rendering and delivery

Inspect actual output-module and render-settings templates in the installed host.
Do not assume a named preset exists or that its name proves the codec. A failed
preset assignment must not silently fall back to the last-used output settings.
If Media Encoder is used, explicitly verify its selected preset and output; do not
assume an extension or alpha hint selects the right format.

Preserve unrelated render-queue items. Scope the job to the intended composition,
work area, output, frame rate, dimensions, audio, and alpha requirements. Keep
render calls outside edit undo groups. Treat queue status as diagnostic evidence,
then verify the artifact separately.

For an MP4 or similar delivery, tools such as ffprobe and ffmpeg can verify metadata
and full decode when installed:

```sh
ffprobe -v error -show_format -show_streams -of json "/path/to/output.mp4"
ffmpeg -v error -i "/path/to/output.mp4" -f null -
```

Check the exit status, expected duration and media properties, and fresh output.
An image sequence needs frame-count, numbering, and decode checks appropriate to
that sequence. Inspect required copy, scene boundaries, and the entire affected
span of any privacy masks. Perform [playback review](motion-design-and-review.md)
for timing and animation quality. Report technical and creative evidence separately.
