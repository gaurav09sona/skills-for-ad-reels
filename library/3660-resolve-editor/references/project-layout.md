# Project Layout

## User-selected roots

Do not assume a drive letter, automation workspace, project-library location, or creative-project root.

Resolve these values from the user-confirmed runtime profile:

- product or automation workspace, when needed;
- creative-project root;
- Resolve project-library identity and user-confirmed location, when applicable;
- backup, preview, final, cache, proxy, model, and temporary locations;
- approved tool installations.

A remembered or example path may be proposed but is never permission to create an artifact.

## Optional creative-project template

When the user chooses the recommended template, place it beneath the exact project root they approve:

```text
<USER_SELECTED_PROJECT_ROOT>\
├── 01_Original_Media\
├── 02_Assets\
├── 03_Scripts\
├── 04_Subtitles\
├── 05_VFX\
├── 06_Project_Files\
│   └── AI_Workspace\
│       ├── Analysis\
│       ├── Edit_Plans\
│       └── Logs\
└── 07_Exports\
    ├── Previews\
    └── Finals\
```

The template is optional. An existing project may keep its current structure.

## Placement guidance

When the template is selected:

- originals and production audio: `01_Original_Media`;
- licensed or downloaded assets, music, SFX, and graphics: `02_Assets`;
- briefs, scripts, storyboards, shot lists, and edit decisions: `03_Scripts`;
- transcripts and subtitle files: `04_Subtitles`;
- approved VFX assets: `05_VFX`;
- DRP, DRT, archives, and Resolve project artifacts: `06_Project_Files`;
- analysis, plans, and logs: the matching `AI_Workspace` subdirectory;
- review renders: `07_Exports\Previews`;
- explicitly approved finals: `07_Exports\Finals`.

Do not create missing directories or artifacts until their exact paths and purposes are approved. Do not force this mapping onto an existing project.

## Resolve Media Pool layout

- Use the user's existing Media Pool organization when working in an established project.
- For a newly created timeline, propose a dedicated timeline bin such as `Master/Timelines` and confirm it when the project has no approved convention.
- Keep timeline objects separate from source-media bins when practical.
- Move an existing timeline only with explicit approval.
- Do not physically copy selected media merely because it is used, parked, or shortlisted on a timeline.

## Naming

Use the current project profile or the user's existing naming convention. If none exists, propose a reversible versioned name and ask before creation.

Do not infer a project name, timeline, deliverable path, or naming convention from another project.
