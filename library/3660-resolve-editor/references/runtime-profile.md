# Runtime Profile

Resolve the current environment before connecting to Resolve, selecting a project library, creating an artifact, or choosing an optional tool.

## Configuration sources

Configuration may come from:

- an explicitly selected workstation profile;
- an explicitly selected project profile;
- user instructions for the current task;
- read-only runtime discovery.

Use this precedence:

```text
Non-overridable safety policy
        ↓
Product defaults
        ↓
Confirmed workstation profile
        ↓
Confirmed project profile
        ↓
Explicit current-task instruction
```

Lower layers may specialize preferences but cannot disable source protection, path confirmation, manual-edit protection, project boundaries, or the keyboard-shortcut prohibition.

## Required environment identity

Before a Resolve session, identify as relevant:

- Resolve product, edition, version, and executable or adapter;
- project-library type, name, and user-confirmed location when applicable;
- allowed project or projects;
- active project and working timeline;
- protected projects and timelines;
- project root and approved persistent output locations;
- project format, language, and delivery intent;
- registered tools permitted for the current project.

Ask only for information needed by the requested operation. Do not force complete onboarding for a script-only or read-only task.

## Project-library rules

- Do not ship or infer a default library.
- The user selects the library and allowed project scope.
- Do not manipulate project-library storage directly.
- Creating, connecting, switching, migrating, renaming, or deleting a library requires an exact operation brief and explicit approval.
- If location is not safely exposed or relevant, record only the confirmed library identity instead of guessing a path.
- Never substitute a similarly named or recently used library.

## Path and example rules

- Values such as `USER_SELECTED_PROJECT_ROOT` are documentation placeholders, never executable paths.
- A remembered path may be proposed, but every persistent artifact still needs exact path confirmation.
- Do not create missing profile, project, cache, proxy, model, backup, or export directories silently.
- Keep credentials and tokens outside portable product profiles.

## Tool selection

Choose tools by declared capability from the current profile:

1. Resolve the user-selected external registry.
2. Confirm that the adapter ID exists exactly once.
3. Confirm that the workstation enables the adapter and the current project does not exclude it.
4. Confirm the adapter identity and health state.
5. Confirm local or cloud execution and data exposure.
6. Confirm inputs, outputs, and persistent-file behavior.
7. Confirm source-modification risk and rollback.
8. Obtain any capability-specific approval.

Prefer an already available local adapter when quality and capability are sufficient. Do not silently install, update, enable, substitute, or fall back to another tool.

## Missing or conflicting configuration

When required values are missing or conflict:

1. state the exact unresolved value;
2. report any safe read-only evidence;
3. recommend a value or discovery action when possible;
4. ask the user to confirm;
5. stop before the affected write or connection.

Do not resolve a material conflict by copying a value from another project or workstation.

## Product helpers

When bundled product scripts are available:

- use [setup-profile.ps1](../../../scripts/setup-profile.ps1) to preview a workstation profile;
- use [doctor.ps1](../../../scripts/doctor.ps1) to inspect a selected profile without starting configured programs.
- use [register-tool.ps1](../../../scripts/register-tool.ps1) to preview an optional adapter registration.

Treat script preview as a proposal, not active configuration. Before invoking setup write mode, confirm the exact profile path and existing-file effect. Before writing a diagnostic report, confirm the exact report path. Default diagnostic output should remain transient.
