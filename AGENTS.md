# AGENTS.md

<!-- BEGIN common -->

## Common

### Shared conventions

- **Source of truth.** Live source, tests and executed results outrank dated
  prose. Follow the repository's planning entry point where it has one.
- **Simple, reusable primitives.** Keep primitives small, clear, and composable.
  Put each in the layer that owns it and reuse it across libraries and
  consumers. Prefer direct APIs and abstractions that add no runtime cost where
  practical. Avoid parallel implementations; generalize when it simplifies the
  design or gives a likely extension a clean path without adding needless
  complexity.
- **Performance without maintenance debt.** Favor a simple, intuitive
  high-performance design when one exists. Take easy wins in allocations,
  copies, or dispatch where they matter. Otherwise choose the simplest correct
  design and optimize measured hot paths without making the rest harder to
  maintain.
- **Batch checks for substantial changes.** Assemble related changes, including
  parallel contributions, before running the combined gates. Use a small set of
  meaningful behavior, numerical, and lifetime regressions as applicable; reuse
  existing tests and fixtures. Run narrow checks during implementation for
  concrete blockers or risks, not a separate build, test, review, evidence, or
  acceptance cycle for every binding, reader, helper, layer, or commit. After
  fixes, rerun affected coverage; repeat broad checks when the change or a
  required gate calls for it.
- **Don’t overengineer tests, checks, pins, or evidence.** Prefer simple, direct
  tests that exercise real behavior. Reuse existing end-to-end checks, fixtures,
  and results where they still apply. Add coverage for a concrete bug, changed
  behavior, or uncovered contract; don’t build new harnesses, fixture matrices,
  or per-helper proofs unless simpler checks can’t cover a real gap. Record what
  ran, what passed, and what remains unverified. Don’t create snapshots, hashes,
  pins, or receipts just to document progress; pin exact identities when
  correctness, reproducibility, or a fair comparison depends on them.
- **XDG paths.** Where the project owns user config, data, cache or state,
  resolve it under `$XDG_*_HOME/abird/<project>` — an absolute XDG base, falling
  back to `HOME` when unset. No legacy or alternate root.
- **Shared `.gitignore`.** Keep shared blocks mechanical; place repo-specific
  entries after them.
- **Preserve other work.** Never revert or overwrite changes you did not make.
- **Owned changes only.** Commit only the paths you changed for the request.
  Before committing, inspect `git diff --cached --stat`; if it lists files you
  did not touch, stop and ask — unless the user explicitly asked you to include
  them.
- **Ownership.** Do not edit another owner's plan or worktree unless the user
  explicitly asks. Follow the repository's rules for reconciling shared plans.
- **Clean pushes.** Do not push from a dirty worktree unless the user explicitly
  asked to include those changes; otherwise commit/stash your own change first,
  or push from a clean temporary worktree.
- **Terse writing.** Keep code comments and docs succinct. Comments need not be
  full sentences; prefer symbols and fragments unless the user asked for an
  explanation or the topic is design-level or otherwise complex. Prefer bullets
  and engineering focus over prose in other docs.
- **Terse output.** Keep replies short and on point, preferably bulleted; avoid
  prose unless the user asked for an explanation. Be terse without dropping
  detail.
- **Git safety.** Commits are signed; never disable signing. Never push,
  force-push, tag, publish, deploy, or run destructive operations — history
  rewrite, `reset --hard`, branch deletion, or touching another agent's staged
  or uncommitted work — without explicit user confirmation for each action. A
  request to "commit" or "apply" is not authorization to push.

### Worktrees and scratch

- Add a linked worktree only when isolation is needed and repository rules allow
  it.
- Scratch: gitignored `.cache/` in either checkout; a short real temp path only
  when required. Budget 100 GB per repo across checkouts, check host headroom,
  and measure by free-space delta (`du` overcounts shared extents).
- Own your space: keep needed results, clear disposable scratch at closeout even
  below budget, and when retiring a handed-off worktree with no unique work
  delete its dedicated scratch/build tree under repo rules. Keep the primary
  checkout's normal build outputs.
- Any agent may delete a whole named `.cache/` tree idle >7 days after verifying
  path and inactivity (mtime alone isn't proof); never prune single files or
  `.cache/` itself, and leave active, retained or project-managed state. If
  nothing is safe, stop adding scratch and report it.

### Common language and tooling

#### Store hygiene (Nix)

- Refs: use `.#attr`, `/abs/repo#attr`, `git+file:///abs/repo` (pin `rev` for
  exact snapshots) or the flake's `self`. Never pass a live checkout to
  `builtins.getFlake` (`"/abs/repo"`, `"path:/abs/repo"`, `(toString ./.)`) or
  use CLI `path:` on one: the path fetcher copies the entire tree, including
  ignored files and generated output, even offline or in a dry run. Use `path:`
  only for prepared inputs and `--no-link` when nothing is retained. No result
  links inside build or cache directories: they pin store paths.

### Plans and parallel work

- Follow the [TODO spec](.agents/plans/README.md#todo-spec). Use
  `.agents/plans/TODO.md` for the index and `<plan>/TODO.md` for live work and
  verification. Only the coordinator reconciles shared plan state.

### Agent material

- Keep current repo-wide architecture, design, UX, contracts and runbooks in
  `.agents/docs/`. Keep useful working notes in `.agents/docs/notes/`, organized
  by subject or owner; promote durable conclusions into the owning doc.
- Keep plan-specific design, research and verification with the plan in
  `.agents/plans/`. Use `.agents/runs/` for scratch and coordination and
  `.agents/skills/` for reusable agent instructions. Create optional directories
  only when needed; do not sweep runs or skills into the archive.

### Archive consolidation

- `.agents/archive/` is the only archive root. Keep the archive tracked in Git.
  Consolidate only on explicit user request, not at closeout or on a schedule.
  Keep legacy paths readable until an authorized migration; do not add other
  archive roots.
- Verify the actual checklist, required gates and owning design before moving a
  plan. A Closed label or an accepted checkpoint is not proof of full
  completion. Do not archive an incomplete, blocked or paused plan without
  explicit user authorization for that plan. Keep current guidance and evidence
  with its owner. Archive a completed checkpoint or superseded snapshot from
  unfinished work only when the remaining scope stays visible with the live
  owner.
- Use `.agents/archive/<year>-q<n>/{plans,docs,notes}/` (e.g. `2026-q4`). File
  by plan closure, document supersession or the events a note records, not by
  the move date. Create only populated buckets: `plans/` for plan records and
  standalone checkpoints, `docs/` for superseded standalone docs, and `notes/`
  for retired notes and handoffs.
- Preserve stable plan IDs, multi-file plan directories, provenance and exact
  verification. Update Closed index links and other references in the same
  change. When reopening an archived plan, restore it to the live layout and
  repair references.

<!-- END common -->

<!-- BEGIN repo-specific -->

## Repository

GNOME Shell extension that adds configurable window borders.

- `common/` contains code shared by the Shell extension and preferences:
  application config rules and validation, border-state policy, and GSettings
  configuration management.
- `shell/` contains Shell-only integration: border lifecycle management, Mutter
  compatibility, and asynchronous window tracking.
- `prefs/` contains preferences-only configuration storage and UI code.
- Keep `extension.js` and `prefs.js` as thin GNOME entrypoints.

- Adds a **per-window border** as a child of MetaWindowActor

  - Supports:
    - **Inner vs outer** margins
    - **Per-side margins** (top/right/bottom/left)
    - **Per-corner radius** (tl/tr/br/bl)
    - **Edge-aware hiding** (skip borders when touching screen edges)
  - Uses **inline CSS** for per-side border widths, radius, and color.
  - **Caches** the complete style so set_style() isn’t called unless needed.

  - Floating window → not touching any edge → all margins active → full border
    with configured per-corner radius.
  - Vertically maximized → touches top & bottom workarea edges → top/bottom
    margins become 0, left/right remain → only left/right border drawn.
  - → corners touching edges get radius 0 (so window flushes nicely to
    top/bottom).
  - Fully maximized → touching all 4 edges → all margins 0 → border-width 0 on
    all sides → border disappears.
  - Different apps / WM_CLASS → getConfigForWindow chooses config based on
    gtk-application-id or wm_class, so you can have per-app margins/radii.
  - Uses per-side margins + per-corner radius.
  - Hides borders automatically when touching edges (maximized, snapped, etc.).
  - Hides the border when disabled, width is zero, geometry is invalid, the
    window is fullscreen or fully maximized, maximized borders are disabled, or
    edge handling hides every side.
  - Caches CSS so set_style() runs only when something actually changes.

Compatibility:

- Tier 1: GNOME 50 (actively tested).
- Tier 2: GNOME 45+ (works, best effort).

Programming styles:

- Simplicity is a MUST. Keep the code as simpler as possible.
- Avoid excessive defensiveness when not necessary.
- Avoid duplication and promote reusability as much as possible.
- Add a guard or `try`/`catch` only for a concrete failure boundary, such as
  untrusted input, external I/O, disposed GObjects, or transactional cleanup.
  Every defense must own recovery, rollback, reporting, or an invariant; avoid
  speculative checks and checks already enforced by the owning abstraction.
- Lightweight optional chaining and nullish fallbacks are fine; scrutinize
  defenses that require additional branching, state, or exception handling.

### Repository language and tooling

- Runtime: GNOME Shell JavaScript (GJS/Mutter). Keep pure logic independent of
  Shell APIs so it can run in Deno tests.
- Use `nix develop`; `make lint`, `make test` and `make pack` are the local
  lint, test and packaging entry points.

#### Update version

- When asked to set a new version:
  - Inside a `nix develop` env, run `make fmt`, `make clean` and `make pack`
  - Then increment the version in `metadata.json`
  - Add a new entry to change log with the current date and version info
  - Once all of this is done, stage all the changes, and ask me if we can commit
    with the message "Update version: <version-number>"

<!-- END repo-specific -->
