# After Effects scripting troubleshooting

These checks address problems encountered in desktop automation. Verify behavior
against the installed version; old observations and another machine’s templates
are not universal API guarantees.

## Script returned but nothing changed

Check the current run’s probe, status, error log, and independent state dump. Make
sure the intended project was active. A return from the bridge is not proof of a
save. Check for a modal, syntax error, missing permissions, or an app that was still
starting. Do not launch duplicate mutations while the previous run is unresolved.

## An effect or property is missing

Use stable match names where available and inspect the returned property after
adding it. Do not infer API nesting from the Effects panel’s visual grouping.
Property labels can be group markers or siblings, and display names may vary by
locale. Dump the actual tree before writing a guessed path:

```javascript
function dumpProperty(prop, depth, out) {
    out.push(Array(depth + 1).join("  ") + prop.name + " [" + prop.matchName + "]");
    if (prop.numProperties) {
        for (var i = 1; i <= prop.numProperties; i++) {
            dumpProperty(prop.property(i), depth + 1, out);
        }
    }
}
```

Place diagnostic helpers inside the run’s error-handling wrapper. Write the dump
to a fresh file. Inspect effect controls, masks, or transform properties as needed;
then use the observed identifiers. Reacquire property references after structural
changes if the host invalidates previous references.

## A matte assignment fails

Do not assume assigning a read-only inspection property will attach a matte.
Inspect the installed version’s supported matte methods and read back the resulting
relationship and type. Older workflows may depend on adjacency; newer APIs can
provide explicit association. Preserve the intended source, stack, and appearance,
and verify the output rather than relying on a numeric enum from another version.

## Easing errors or unintended stops

Check the property type and the required temporal-ease dimensions. Spatial and
non-spatial properties need appropriate handling. Inspect each key’s incoming and
outgoing behavior rather than forcing a single helper onto every property. A
zero-speed intermediate key creates a stop; diagnose path curvature separately
from temporal easing. Review the resulting move at normal speed.

## Missing template, wrong codec, or empty render

Enumerate installed templates on the relevant queue item and output module. Do
not swallow a failed template assignment. Confirm the actual render range and
output path. Verify fresh files and their metadata or sequence frame counts.
The file extension alone is not evidence of format, alpha, or render completion.

## Import looks wrong or blocks

Inspect source interpretation, sequence frame rate, alpha mode, and color settings.
Use supplied asset properties and project requirements, not a blanket assumption
that every image is straight alpha. A dialog-free import on one machine is not
proof that another host will never ask for interpretation.
