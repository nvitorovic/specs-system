# /init-specs

Initialize a spec system in a chosen folder. Creates SPECS-GUIDE.md (generated from system rules), one MILESTONE, one ROADMAP, one ROADMAP-BUGS index, and one SPECS phase file — all with correct front matter and structure.

---

## What this command does

1. Ask the user which folder to use (default: `SPECS/` in the project root).
2. Ask for the project name and one-line description — used in generated files.
3. Create the following files in that folder:
   - `SPECS-GUIDE.md` — generated from the rules in this command (not a static copy)
   - `MILESTONE-1.md` — first milestone stub with SMART definition
   - `ROADMAP-1.md` — first roadmap stub, Phase 1 pre-filled
   - `ROADMAP-1-BUGS.md` — bug index for Roadmap 1
   - `SPECS-1-P1.md` — Phase 1 spec stub

Do not overwrite any file that already exists. Warn instead.

---

## Interaction flow

Ask both questions up front in a single message:

```
Which folder should I use for the specs? (default: SPECS/)
What is the project name and one-line description?
```

Wait for the user's answers before creating any files.

---

## System rules (source of truth)

These rules define the spec system. SPECS-GUIDE.md is generated from them — do not diverge.

---

### File types

| File pattern | Purpose |
|---|---|
| `MILESTONE-N.md` | Single milestone: SMART definition, target date, list of roadmaps it contains. |
| `ROADMAP-N.md` | Multi-phase feature area. Belongs to a milestone. Links to its SPECS files. |
| `ROADMAP-N-BUGS.md` | Index of bug file links for Roadmap N. No inline content. |
| `BUG-NNN.md` | Individual bug report. Evidence, cause, impact only — no implementation steps. |
| `SPECS-N-Px.md` | Single-phase implementation spec. One agent runs it start-to-finish. |
| `REQUESTS-NNN.md` | Raw user feedback transcript. Input material only — never implement directly. |

---

### Hierarchy

```
MILESTONE-N.md
  └── ROADMAP-N.md
        ├── SPECS-N-P1.md
        ├── SPECS-N-P2.md
        └── ROADMAP-N-BUGS.md
              ├── → BUG-001.md
              └── → BUG-002.md
```

---

### Front matter — MILESTONE-N.md

```yaml
---
milestone: "N"
name: Short milestone name
date: YYYY-MM-DD
status: planned | in-progress | complete | cancelled
roadmaps:
  - ROADMAP-N.md
  - ROADMAP-M.md
---
```

Body: SMART definition table (see Milestone Content Rules).

---

### Front matter — ROADMAP-N.md

```yaml
---
roadmap: "N"
date: YYYY-MM-DD
milestone: MILESTONE-N.md
status: draft | partial | complete
phases:
  - phase: 1
    ref: SPECS-N-P1.md
    for: nenad | claude-code
    scope: One-line description of what this phase covers
    status: not-started | in-progress | complete | not-implemented
  - phase: 2
    ...
---
```

**Rules:**
- `milestone` references the MILESTONE-N.md file this roadmap belongs to
- Phase entries do not repeat `milestone` — it is inherited from the roadmap header
- Each phase must have a `ref` pointing to its spec file

---

### Front matter — SPECS-N-Px.md

```yaml
---
phase: N
for: nenad | claude-code
roadmap: ROADMAP-N.md
milestone: MILESTONE-N.md
status: not-started | in-progress | complete | not-implemented
scope: One-line summary of files/areas touched
---
```

**`for` values:**
- `nenad` — manual work: provisioning, config, content, external services
- `claude-code` — implementation work an AI coding agent executes

---

### Front matter — BUG-NNN.md

```yaml
---
type: bug
discovered: YYYY-MM-DD
roadmap: ROADMAP-N.md | none
milestone: MILESTONE-N.md | none
status: unconfirmed | confirmed | fixed
severity: low | medium | high | critical
scope: Files to check or affected area
---
```

**Rules:**
- `roadmap: none` for cross-cutting or infra bugs not tied to a specific roadmap
- Bugs with a roadmap are linked from `ROADMAP-N-BUGS.md`
- Bugs with `roadmap: none` are linked from `BUGS-GENERAL.md`

---

### Front matter — ROADMAP-N-BUGS.md

```yaml
---
type: bug-index
roadmap: ROADMAP-N.md
---
```

Body: markdown list of links to individual bug files only. No inline bug content.

```markdown
- [BUG-001 — Short title](BUG-001.md)
- [BUG-002 — Short title](BUG-002.md)
```

---

### Status values

| Value | Meaning |
|---|---|
| `not-started` | Spec written, no implementation begun |
| `in-progress` | Partially implemented |
| `complete` | Fully implemented and verified in code |
| `not-implemented` | Marked complete but code inspection shows otherwise |
| `draft` | Spec not finalized — awaiting review |
| `unconfirmed` | Bug reported but not verified |
| `confirmed` | Bug verified in code |
| `fixed` | Bug resolved |

`complete` means verified in actual source files — not just that the spec was written.

---

### Milestone content rules

Body of `MILESTONE-N.md` must contain a SMART definition table:

| Criterion | Question to answer |
|---|---|
| **Specific** | What exactly will be true when this milestone is done? |
| **Measurable** | What is the concrete evidence of completion? |
| **Achievable** | What makes this realistic given current resources? |
| **Relevant** | Why does this matter for the product or business? |
| **Realistic** | What are the constraints — time, people, dependencies? |
| **Time-bound** | Target date (must match front matter `date`) |

After the table: a `## Roadmaps` section listing in-scope roadmaps with one-line descriptions.

---

### Spec content rules

- Describe what needs to exist and what the correct behavior is. No implementation steps.
- No code samples, CSS blocks, or function signatures — that is the implementing agent's job.
- Accepted: acceptance criteria, file names, data model field names, ASCII layout sketches.
- Scoped so one agent can run it start-to-finish without asking questions.

---

### When to create each file type

- **REQUESTS-NNN** — never implement from it. Always convert to a spec or roadmap first.
- **ROADMAP-N** — only when work breaks into multiple distinct phases. Single-phase work gets a standalone SPECS file.
- **SPECS-N-Px** — one agent, one phase, one coherent set of changes.

---

### Agent workflow — after finishing implementation

1. Print 3–5 bullet summary of what was done. No prose preamble.
2. Ask: "Move SPECS-X-PY to `complete`?"
3. On confirmation, update atomically:
   - `SPECS-X-PY.md` front matter: `status: complete`
   - `ROADMAP-N.md` phase entry: `status: complete`

Never mark complete without user confirmation. Never update only one location.

---

## File templates

### SPECS-GUIDE.md

Generate this file's content from the system rules above — do not copy verbatim. Write it as a clean reference document addressed to an agent or human author. Sections: File Types, Hierarchy, Front Matter Rules (one per file type), Status Values, Content Rules, Agent Workflow. Tone: direct, no preamble.

---

### MILESTONE-1.md

```markdown
---
milestone: "1"
name: {{PROJECT_NAME}} — First Milestone
date: TBD
status: planned
roadmaps:
  - ROADMAP-1.md
---

# MILESTONE-1 — {{PROJECT_NAME}}: First Milestone

## SMART Definition

| Criterion | Definition |
|---|---|
| **Specific** | Describe exactly what will be true when this milestone is done |
| **Measurable** | How do you verify it? What is the concrete evidence? |
| **Achievable** | What makes this realistic given current resources? |
| **Relevant** | Why does this milestone matter for the product/business? |
| **Realistic** | What are the constraints — time, people, dependencies? |
| **Time-bound** | TBD — set a target date when scope is confirmed |

---

## Roadmaps

- **ROADMAP-1** — {{PROJECT_DESCRIPTION}}
```

---

### ROADMAP-1.md

```markdown
---
roadmap: "1"
date: {{TODAY}}
milestone: MILESTONE-1.md
status: draft
phases:
  - phase: 1
    ref: SPECS-1-P1.md
    for: claude-code
    scope: Replace with a one-line description of what Phase 1 covers
    status: not-started
---

# ROADMAP-1 — {{PROJECT_NAME}}

{{PROJECT_DESCRIPTION}}
```

---

### ROADMAP-1-BUGS.md

```markdown
---
type: bug-index
roadmap: ROADMAP-1.md
---

# ROADMAP-1 Bugs

_(no bugs yet)_
```

---

### SPECS-1-P1.md

```markdown
---
phase: 1
for: claude-code
roadmap: ROADMAP-1.md
milestone: MILESTONE-1.md
status: not-started
scope: Replace with files/areas this phase touches
---

# SPECS-1-P1 — {{PROJECT_NAME}}: Phase 1

## Overview

Describe what this phase delivers in 2–3 sentences.

---

## Acceptance Criteria

- [ ] Criterion 1
- [ ] Criterion 2

---

## Out of Scope

_(list anything explicitly deferred to a later phase)_
```

---

## After creating files

Print a short confirmation:

```
Created in <folder>/:
  SPECS-GUIDE.md     — authoring rules reference
  MILESTONE-1.md     — first milestone stub (fill in SMART criteria + target date)
  ROADMAP-1.md       — first roadmap stub
  ROADMAP-1-BUGS.md  — bug index for Roadmap 1
  SPECS-1-P1.md      — Phase 1 spec stub

Next: fill in MILESTONE-1.md SMART criteria and target date, then set scope in ROADMAP-1.md and SPECS-1-P1.md.
```

If any file was skipped because it already existed, list it under "Skipped (already exists):".
