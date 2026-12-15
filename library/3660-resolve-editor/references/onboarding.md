# Resolve Onboarding

Use this flow only when the user requests a Resolve capability and the current
task has no verified workstation profile or usable MCP registration.

## User experience

The user must not edit code, JSON, TOML, environment variables, or MCP client
configuration. Gather decisions in chat, show recommendations and tradeoffs,
then invoke guarded helpers after approval.

Creative work remains available while Resolve setup is incomplete.

## Discovery

Run the bundled plugin-root `scripts/discover-environment.ps1` before reaching
an environment conclusion. Base the summary on its structured evidence.
Supplemental version probes are allowed when they remain read-only, but label
them separately. Do not substitute ad hoc searches for the bundled discovery
or omit a successful Codex MCP result for the current working directory.

Treat results as candidates, not authorization. Report:

- operating system and PowerShell support;
- Codex, Node, npm, npx, and Python command candidates;
- each detected Resolve executable with its evidence source, version, and
  running state;
- Codex Resolve MCP registrations effective for the current working directory,
  their launch paths, enabled state, and whether their launch references exist;
- FFmpeg/ffprobe found in the system command path, supplied profile, or an
  existing MCP-specific `PATH`;
- whether a workstation profile was located, not merely whether one was found
  in the current workspace;
- missing prerequisites and limitations.

Use this discovery order:

1. user-confirmed hints and supplied profiles;
2. Codex Resolve MCP registrations effective for the current working directory;
3. the executable path of a currently running Resolve process;
4. Windows installed-application registration;
5. standard locations and command `PATH`.

A standard-location match is not a default selection. If multiple candidates
exist, show them and ask the user which installation is authoritative.

Do not scan arbitrary disks. Use only explicit hints, supplied profiles,
existing Codex MCP metadata, the running Resolve process, registered
applications, standard locations, and command discovery.

Use precise state language:

- `located`: evidence exists at a verified path;
- `not-located`: discovery lacks a path; this does not prove non-installation;
- `inspection-failed`: the relevant source could not be queried;
- `unavailable`: use only when a required command or verified path is actually
  absent.

Never convert `not-located` into “not installed,” “does not exist,” or “not
registered.” In particular, inspect `codex mcp list --json` in the current
working directory before proposing MCP installation. State that its result is
scope-sensitive: a registration visible in another workspace may not be
effective here, and absence here does not prove global absence.

## Decisions to collect

Ask for or confirm:

- conversation and project-file language;
- workstation profile path;
- project root;
- Resolve executable;
- project library identity, type, location when applicable, allowed projects,
  and write permission;
- Resolve MCP install root;
- npm cache path;
- Python choice when more than one compatible interpreter exists;
- FFmpeg and ffprobe locations when requested capabilities need them;
- live MCP enablement;
- Codex registration scope: `user` for all tasks using the current Codex home,
  or `workspace` for one exact trusted workspace;
- the exact workspace root when workspace scope is selected;
- advanced MCP enablement as a separate choice, plus its approved
  offline/database capability scope;
- dependency update policy.

State expected disk use and network behavior before installation. Do not infer
a persistent path from an example or from another user.

If a compatible enabled MCP registration is effective in the current workspace
and its launch references are present, propose validation and reuse before
installation. If none is visible, say “not located in the current workspace”
and ask whether the user has an existing installation or profile to reuse.
Do not reinstall merely because the current workspace lacks a profile.

## Approval sequence

Keep these approvals separate:

1. create or replace a workstation profile;
2. access the network and install the pinned MCP dependency;
3. add or replace Codex MCP registrations;
4. run a live read-only Resolve connection test;
5. enable project-library writes;
6. perform the requested Resolve mutation.

An approval at one stage does not grant a later stage.

## Installation

Read the dependency lock and verify that the requested package name, version,
registry, and integrity match it. Use `scripts/install-resolve-mcp.ps1` in
preview mode first. Never use `latest`.

Do not install from a developer checkout, a dirty repository, or an
unverified archive. Do not place a virtual environment, npm cache, or managed
tool tree inside the portable plugin.

## Codex registration

Use `scripts/configure-codex-mcp.ps1` in preview mode first. The user must
choose either user scope or one exact workspace scope before a registration
plan is generated. Never infer the scope from the current directory.

The preview must show:

- the exact target `config.toml` path;
- whether the file and its parent directory already exist;
- every MCP name, command, argument, working directory, environment variable,
  startup timeout, and tool timeout;
- whether Advanced MCP is omitted or separately enabled;
- detected name conflicts and the reload requirement.

The helper appends only the approved MCP sections, preserves unrelated Codex
configuration, and validates the result by asking Codex to read the selected
scope. It restores the original target file if validation fails. It never
silently creates a missing `.codex` directory: directory creation must be
shown and approved explicitly with `-CreateConfigDirectory`.

If a registration name already exists, inspect it and ask whether to preserve
and validate it or choose another name. Version 0.4.2 does not automatically
replace a registration because removing the old entry before adding the new
one creates an avoidable rollback risk.

After registration, ask the user to start a new Codex task before relying on
the new MCP tool surface.

Do not describe an MCP server containing write-capable tools as “read-only
MCP.” Instead, state that the initial session is restricted to read-only tool
calls by the skill policy, project-library writes remain disabled, and every
later mutation requires the separate Resolve write gate.

## Resolve manual boundary

If required, guide the user to:

`DaVinci Resolve Studio > Preferences > System > General > External scripting using > Local`

The exact menu wording can vary by Resolve version. Never select `Network` and
never modify keyboard shortcuts.

## Completion

Onboarding is complete only when:

- the approved profile exists and passes the doctor;
- the selected MCP registrations resolve to the approved installation;
- a read-only capability or connection check succeeds;
- unresolved optional dependencies are clearly reported;
- no Resolve write has occurred.
