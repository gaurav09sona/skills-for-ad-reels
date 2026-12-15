# Shot review and repair

## Review the whole shot

Inspect the clip at normal speed, then inspect defects frame by frame. Check beginning, middle, and end; a clean thumbnail cannot prove temporal consistency.

Compare the take with its recipe, current reference versions, adjacent selected shots, and audio cue timing. Record each defect with a shot ID, take ID, frame range, severity, and proposed repair.

| Defect class | Look for | Targeted responses |
| --- | --- | --- |
| Identity | Face drift, changed proportions, lost markings, different costume | Correct reference inputs, simplify competing subjects, use a controlled rig or another verified reference mechanism. |
| Anatomy and contact | Extra limbs, grip changes, foot sliding, interpenetration, floating props | Restage for clear contact, simplify action, split coverage, adjust rig/contact keys, or repair the affected interval. |
| Motion | Jitter, accidental reversals, unmotivated acceleration, frozen secondary action | Clarify key poses and trajectory, reduce contradictory movement, adjust curves, or regenerate the smallest coherent shot. |
| Staging and camera | Wrong focal subject, unreadable action, unwanted cut, inconsistent camera path | Correct the start composition, reduce camera complexity, specify a coherent move, or use a controlled camera. |
| Continuity | Wrong prop hand, reversed travel, changed damage, lighting jump | Match entering/leaving states and adjacent frames; revise the shot or motivate the change. |
| Style and lighting | Material drift, inconsistent line quality, shifting palette, flicker | Reuse verified art assets and lighting references; correct source artwork or controlled scene settings. |
| Timing | Missing beat, insufficient frames, rushed reaction, excessive hold | Revise performance timing, select a deliberate trim, add motivated coverage, or change sequence allocation. |
| Audio and lip-sync | Wrong speaker, doubled audio, mouth drift, unnatural stretch | Use selected dialogue, verify cue alignment and stream treatment, and repair the relevant performance. |
| Technical output | Missing/corrupt file, wrong size/rate, silent expected audio, incomplete frame range | Inspect job state, retrieve the real output, conform a derivative, or rerender the missing range. |

## Choose the smallest sound repair

Prefer a change that addresses a diagnosed cause. Repeating the same request indefinitely is not a repair strategy.

Keep a useful take when its defect is local and repair is supported. Preserve the source, create a new derivative or take version, and compare the repaired region plus neighboring frames.

For generative edits, verify that fixing one defect did not change identity, prop state, camera, or timing elsewhere. For curve or rig edits, check adjacent keys and all visible contacts.

Use a different production route when the requirement needs control the current tool does not expose. Propose a storyboard change only if it preserves the intended beat; identify any material creative compromise.

## Retry accounting

Read the project's retry and cost limits before each new batch. Count attempts by shot and record a clear failure category.

If the job outcome is uncertain, inspect the existing job or artifact before resubmitting. A timeout does not prove failure.

After the configured retry threshold, stop automatic repetition for that shot and report the concrete blocker. Continue independent shots when useful and authorized.

Avoid retrying every clip after a local change. Mark actual dependencies and regenerate only affected assets or shots.

## Review evidence

Record measured metadata separately from declared intent. Keep `requested_duration_frames` distinct from an observed frame count.

Use a real media probe when available. If frame count cannot be measured, keep it unknown until the output is conformed or inspected through another reliable tool. Do not turn an estimate into exact metadata.

Record actual path, file size, decodability, dimensions, rate behavior, duration, audio presence, and selected source interval when relevant. Do not use metadata inspection as a substitute for visual and sound review.

Keep a selected take's provenance: tool/version, input assets, prompt or recipe revision, actual settings, returned job identifier, and edit history. Do not include private credentials or signed access URLs in project documentation.

## Acceptance and locking

Use the requested style and story purpose as acceptance criteria. Do not optimize only for polish while allowing a wrong action or missing story beat.

Mark a known blocking defect `needs_revision`. Use `reviewed` for an agent's completed inspection. Lock the take only under the project's defined acceptance rules and record who made the decision.

Never infer user approval from silence. Also avoid requiring a new approval for every routine shot when the user already authorized autonomous production.

When handing off a selected take, identify any remaining nonblocking issue and its practical effect. Preserve alternate takes if they offer real editorial value.
