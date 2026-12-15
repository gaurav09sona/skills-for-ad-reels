# Render operations: working rules

How renders are run, watched and handed over. Settings live in the ledger and decision engine; this page is about practice.

## Drafts and stills
- Studies render stills, not sequences. Draft at about 640 px for your own checks; render the chosen hero frames at delivery size (for example 1920, denoised) for the user. No frame sequences or movies unless the user asks.
- Finished work must pass the quality check before the user sees it as finished: any delivery-size or quality render, still or frame. Earlier drafts still go to the user, with the check's notes beside them.
- No text printed inside a render, board, contact sheet or still: no study tags, version or round codes, names, dates or captions about the work. The design's own type is fine. Labels live in file names and sidecar notes.

## Finals
- Before a final starts, read its actual settings from a dry build, not the job's label, and show the card: resolution; sampling and denoise; added grain or noise, motion blur and DOF; frame count and estimated GPU hours; and a red-flags list (sampling below hero, size below delivery, added grain, a draft lane, anything carried over from a draft, CPU fallback).
- "Same look as the draft" means the same look settings, never the same sampling tier. A final never runs at a draft tier.
- No start without the user's OK on that card.

## Time limits
- Estimate a quality render's time from the draft (pixels times samples, plus the slowest tiles) and set any cap well above it. Never let a short timeout kill a booked quality render partway.
- If a queue runs late, let the render finish rather than cut it to keep a schedule.
- Tell the user before a render that will take hours.

## Detached renders
- A queued or detached render is a claim, not proof. Run a watcher that ends on the first output frame or the first exit; report start and end times only after a frame exists.
- A chain stops on the first failed chunk; never roll on.
- To stop a chain run from `screen`, `screen -X quit` is not enough: the inner shell can survive as an orphan and keep launching. Find it with `ps -axo pid,etime,command | grep <script>`, kill it, and check `ps` again.
- On macOS, `seq -s,` leaves a trailing separator: strip it (`F=${F%,}`), and have frame parsers skip empty items.

## Device and speed records
- A CPU render where the GPU should work is a red flag. Judge each render record by its device field, never by its date.
- Split speed records by exact Redshift version before predicting times.
- Freeing a render machine: quit plain idle apps with no unsaved work, by normal quit. Never quit sync clients, IT or security agents, system daemons, or any app that may hold unsaved work.
- On a machine someone also works at, start long renders only after it has sat idle for a while. When the person comes back, finish the current frame, then wait for the machine to go idle again.

## Headless C4D (c4dpy)
- c4dpy asks for a licence method on stdin; pipe the answer in (`printf "1\n" | c4dpy script.py` for a signed-in Maxon App).
- macOS has no `timeout`; watch the PID in a background loop instead.
- c4dpy can fail on script paths with unusual characters: copy the script to a plain path, write outputs there, copy back.
- `MakeTag(type)` inserts the tag first. Pass `op.GetLastTag()` as the predecessor or later texture tags get overridden.
- Redshift area light hidden from camera but still lighting: if the visible-in-render flag alone doesn't hide it, set camera ray contribution scale to 0.

## Keep the evidence
- Save renders into the project's own folder, never only in a scratchpad or /tmp. Keep every explored direction, before and after pairs and the proof frames behind each decision.
