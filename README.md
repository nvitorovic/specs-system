# specs-system

A lightweight, file-based spec and project tracking system for AI-assisted development. No database, no SaaS — just Markdown files, a browser dashboard, and a Claude Code slash command.

---

## What's in this repo

| File | Purpose |
|---|---|
| `init-specs.md` | Claude Code slash command (`/init-specs`) — scaffolds a full spec system in any project folder |
| `dashboard.html` | Browser dashboard — renders milestones, roadmaps, phases, and bugs |
| `data.js` | Data file for the dashboard — edit this to reflect your project state |

---

## How it works

The spec system is built around a strict file hierarchy:

```
MILESTONE-N.md
  └── ROADMAP-N.md
        ├── SPECS-N-P1.md
        ├── SPECS-N-P2.md
        └── ROADMAP-N-BUGS.md
              ├── → BUG-001.md
              └── → BUG-002.md
```

Each file type has a defined front matter schema and content rules. Claude Code enforces them — no prose improvisation, no implementation steps in specs.

---

## Quick start

### 1. Initialize a spec system in your project

Copy `init-specs.md` to `~/.claude/commands/init-specs.md`, then run:

```
/init-specs
```

Claude will ask for the target folder and project name, then scaffold:
- `SPECS-GUIDE.md` — authoring rules reference
- `MILESTONE-1.md` — first milestone stub (SMART definition table)
- `ROADMAP-1.md` — first roadmap stub
- `ROADMAP-1-BUGS.md` — bug index
- `SPECS-1-P1.md` — Phase 1 spec stub

### 2. Run the dashboard

Open `dashboard.html` in a browser alongside `data.js`. Update `data.js` to reflect your actual milestones, roadmaps, phases, and bugs.

The dashboard supports live filtering by status (All / In Progress / Not Started / Complete / Bugs only).

---

## Design principles

- **Specs describe what, not how.** No code samples, no implementation steps — that's the implementing agent's job.
- **One agent, one phase.** Each SPECS file is scoped so a single Claude Code session can run it start-to-finish without asking questions.
- **`complete` means verified.** Not "the spec was written" — verified in actual source files.
- **Never implement from REQUESTS files.** Raw feedback transcripts go into REQUESTS-NNN.md. Always convert to a spec first.

---

## File type reference

| Pattern | Purpose |
|---|---|
| `MILESTONE-N.md` | Single milestone with SMART definition and target date |
| `ROADMAP-N.md` | Multi-phase feature area belonging to a milestone |
| `ROADMAP-N-BUGS.md` | Bug index for a roadmap — links only, no inline content |
| `BUG-NNN.md` | Individual bug report — evidence, cause, impact |
| `SPECS-N-Px.md` | Single-phase implementation spec |
| `REQUESTS-NNN.md` | Raw user feedback — input material only |

Full authoring rules live in `init-specs.md` and in the generated `SPECS-GUIDE.md` inside each initialized project.
