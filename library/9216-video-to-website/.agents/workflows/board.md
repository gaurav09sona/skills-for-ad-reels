---
description: Agent board execution method — lane-based task decomposition for modular, parallel agent work with dependency tracking and status management.
---

# Agent Board Execution Method

A structured approach to breaking down complex projects into parallel lanes of work that multiple agents (or sequential agent sessions) can execute independently while respecting dependencies.

## When to Use

Use the board method when:
- The project has **5+ distinct tasks** across multiple files/domains
- Work can be **parallelized** into independent lanes
- You need **progress tracking** across sessions
- Multiple agents may collaborate on the same project

## Board File Structure

Create a `board.md` in the project root with this structure:

### 1. Header Block

```markdown
# [Project Name] — Agent Board

> **Project**: [One-sentence description]
> **Tech Stack**: [Key technologies]
> **Project Root**: [Path]
```

### 2. Full Plan Section

Write a comprehensive plan covering:
- **Concept**: What the project is and how it works
- **Architecture**: Key technical decisions and patterns
- **Content/Copy**: Any text content needed (sales copy, UI labels, etc.)
- **Key Technical Features**: Notable implementation details

### 3. Board Rules Section

Include these standard rules (customize as needed):

```markdown
## Board Rules

1. **Pick a Lane**: Pick ONE unblocked lane with the heaviest workload. Mark tasks `🔵 IN PROGRESS` with timestamp.
2. **Dependencies**: A task is **blocked** if ANY task in its `Depends` column is not `✅ DONE`. Only pick unblocked tasks.
3. **One agent per lane**: Don't pick tasks from a lane another agent is actively working in.
4. **Mark completion**: When finished, mark `✅ DONE` with completion timestamp.
5. **Atomic commits**: Each task should result in working, testable code.
6. **Escalate blockers**: If stuck >10 minutes, add `⚠️ BLOCKED` with a note.
7. **No skipping**: Complete tasks in order within a lane.
```

### 4. Lane Sections

Each lane groups related tasks by domain:

```markdown
## Lane [Letter] — [Domain Name]

**Files**: [Files this lane touches]
**Goal**: [What this lane accomplishes]

| # | Task | Status | Depends | Notes |
|---|------|--------|---------|-------|
| [Letter].[Number] | [Task name] | ⬜ TODO | [Dependencies] | [Details] |
```

### 5. Execution Order Section

Show the dependency graph:

```markdown
## Execution Order

A.1 → A.2 → A.3
B.1 → B.2 (depends on A.3)
C.1 → C.2 (parallel with B)

**Critical path**: A.1 → A.2 → A.3 → B.1 → B.2
```

## Status Values

| Status | Meaning |
|--------|---------|
| `⬜ TODO` | Not started |
| `🔵 IN PROGRESS` | Agent is working on it (include timestamp) |
| `✅ DONE` | Complete (include timestamp) |
| `⚠️ BLOCKED` | Stuck — needs help or dependency |

## Best Practices

1. **Lane size**: 3-10 tasks per lane. More than 10 → split into sub-lanes.
2. **Task granularity**: Each task = 5-30 minutes of work. Smaller is better for tracking.
3. **Dependencies**: Keep cross-lane dependencies minimal. Design lanes to be as independent as possible.
4. **Notes column**: Be specific. Include file paths, API signatures, CSS values — anything the implementing agent needs.
5. **Agent summary**: Include a table showing which lanes map to which files for quick orientation.

## Example: Minimal Board

```markdown
# My App — Agent Board

> **Project**: Todo app with auth and real-time sync
> **Tech Stack**: Next.js + Supabase

## Board Rules
[Standard rules from above]

## Lane A — Database & Auth
| # | Task | Status | Depends | Notes |
|---|------|--------|---------|-------|
| A.1 | Create users table | ⬜ TODO | — | Supabase migration |
| A.2 | Create todos table | ⬜ TODO | A.1 | FK to users |
| A.3 | RLS policies | ⬜ TODO | A.2 | Users see only own todos |

## Lane B — UI Components
| # | Task | Status | Depends | Notes |
|---|------|--------|---------|-------|
| B.1 | Todo list component | ⬜ TODO | A.2 | Fetches from Supabase |
| B.2 | Add todo form | ⬜ TODO | B.1 | Inserts via Supabase |
| B.3 | Auth UI | ⬜ TODO | A.1 | Login/signup with Supabase Auth |
```
