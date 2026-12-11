# Plans

<!-- BEGIN shared TODO spec -->

## TODO spec

Start at `.agents/plans/TODO.md`, the repository-wide index. Each plan has its
own `TODO.md` for live work and verification. Git is the source of commit and
change history.

### Layout

```text
.agents/plans/
  README.md              shared planning spec
  TODO.md                index: Active / Icebox / Closed
  <plan>/README.md       scope, owners, design, decisions and research
  <plan>/TODO.md         base, committed work, open work and checks
  <plan>/HISTORY.md      optional append-only chronology
```

Use one directory per plan. Keep its ID stable across priority changes, closeout
and reopening. Existing records may be kept as references. Migrate an older plan
before resuming it unless the repository explicitly grandfathers in-progress
legacy work.

### Index — `TODO.md`

One line per plan. Keep priority in the index, not in a second queue or a
symlink. Sort Active from P0 to P2; P0 requires human promotion and a named
incident coordinator.

```markdown
## Active

- [~] P2 <plan> — @owner — <summary> — [TODO](<plan>/TODO.md)

## Icebox

- [ ] <plan> — [TODO](<plan>/TODO.md)

## Closed

- [x] <plan> — <closing-sha> — <date> — [record](<plan>/TODO.md)
```

`[ ]` open · `[~]` active · `[!]` blocked · `[x]` done.

### Plan — `README.md`

Start with `Author:`, `Co-authors:` and `Owner:` as applicable. State what the
plan covers and why. Add design, decisions, research and references as needed;
split out large sections and link them from the plan README. Keep live status in
the TODO.

### Plan — `TODO.md`

```markdown
# <plan>

Base: `<sha>`

## Committed

### `<sha>` — <what landed>

- <completed item>

## Uncommitted

- <remaining item or blocker>

## Tests and verification

- [x] <command or gate> — <result> — `<sha>`
- <remaining check>
```

- `Base:` is the commit the plan started from. Group completed work under the
  commits that landed it. Never commit solely to record that commit's hash.
- Record actual commands and results. Do not count static checks as runtime
  evidence, or partial runs as full passes. Failed, blocked, and unrun checks
  stay open.
- Close only when no work remains and required gates passed. Put the closing
  commit, date and record link under **Closed** in the index. Closeout does not
  move files. See [archive policy](../../AGENTS.md#archive-consolidation).

### History — optional `HISTORY.md`

For large or multi-agent plans, use `HISTORY.md` for noteworthy chronological
entries. Small plans can rely on Git. Existing raw event files may be retained
as linked historical records; do not create a new `events/` log or maintain a
second live checklist.

### Parallel work

The index owner owns the plan. One coordinator reconciles shared plan state with
a serialized, atomic update; agents do not append concurrently. Hand back exact
paths, results, and implementation commits when applicable. Per-run TODOs and
transient logs are scratch, not authoritative records.

<!-- END shared TODO spec -->
