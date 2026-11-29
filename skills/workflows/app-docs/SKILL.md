---
name: app-docs
description: >
  Writes and maintains an Expo app's product docs: a one-page PRODUCT.md with a feature index,
  short per-feature specs (screens, routes, data, permissions, offline behavior) and a checker
  that keeps index, statuses and links true. Use for "write a PRD", "spec this feature", "plan
  the app before coding", or syncing docs after a change. Not for building a feature when no
  docs were asked for (use app-prototype), README or API docs, or store listing copy
  (use app-store-launch).
---

# App docs

Keep the app's design written down in as few words as will stay true. One page says what the app
is and indexes its features. Each feature gets a short spec. Every route, permission and number in
the docs matches the code. Docs nobody maintains are worse than none, so write less, edit in place,
and sync after each change.

## When to use

- The user asks for a PRD, product doc, spec or plan, or the project already has `docs/PRODUCT.md`
  and a feature is being designed, changed, built or cut.
- A request to *build* something is not a request for docs. Build it, then offer docs in one line.

**When not to use:** READMEs, code comments and API docs; store copy (`app-store-launch`); picking
UI components (`expo-ui`).

## Workflow

1. **Look first.** Find existing docs (`docs/`, `PRODUCT.md`, `specs/`, a wiki folder) and keep their
   folder, language and format. Read the chat and, if code exists, `app/` (the Expo Router tree),
   `package.json`, `app.json` and `git log`. Never ask what the repo already answers.
2. **Sort the project.** *No docs*: only a request for docs starts them. *Docs in this layout*
   (index plus `features/<slug>/spec.md`): use the modes below. *Docs in any other form*: edit them in
   place in their own format and do not restructure.
3. **Pick the mode:**

   | The user wants | Mode |
   |---|---|
   | docs, and there are none | **A. Draft** PRODUCT.md plus specs for the 2 or 3 core-loop features |
   | a new feature written up | **B. New feature** spec |
   | a feature changed after testing or feedback | **C. Change** (edit in place, set status) |
   | docs to match code just written | **D. Sync** from the diff and the route tree |

4. **Write** from `references/templates.md`. Mobile specifics that must be in the docs: target
   platforms and minimum OS, Expo Go vs development build (native modules), routes, permissions
   with the user-facing reason, data stored and where, offline behavior, data collected (this feeds
   the store privacy answers later).
5. **Verify.** Run the checker (path relative to this skill folder; use `python` if `python3` is missing):
   ```bash
   python3 scripts/check_docs.py docs
   ```
   Exit 0: no errors. Exit 1: fix each `ERROR` and each real `WARNING`. Exit 2: wrong folder. Then reread
   every route, package name and number you touched against the code or the user's message.
   For mode D also compare routes: list files under `app/` and check each route the docs name exists.
6. **Hand off** in a few lines: files changed, the substance in 2 to 4 lines, the `[ASSUMPTION]`s and
   the questions that really matter. No unrequested to-dos. Do not commit unless asked.

## What to write, and when

| Moment | Write |
|---|---|
| "Write a PRD" | `PRODUCT.md` (one page, real content) plus a `spec.md` for the core-loop features, numbers and rules marked `[ASSUMPTION]`. Other features are index rows with status `idea` |
| A feature is designed | its `features/<slug>/spec.md` |
| A feature first gets code | set status `in progress`; add acceptance checks (these become tests in `app-testing`) |
| Shared code appears (auth, sync, data layer) | one section in `PRODUCT.md` named *Architecture*; split a file only when it outgrows a page |

Statuses, same words everywhere: `idea` → `specced` → `in progress` → `shipped`, plus
`changed - code pending` and `cut`. A status lives in the index row and the spec's `**Status:**`
header; the checker flags disagreement.

**Questions.** Ask at most one short round, none if the user said "just draft it". Ask only what you
must not guess: who the user is and the core job, target platforms, and whether accounts or a backend
exist. Number them, give 2 to 4 options with a recommendation first, and fill every other gap with a
default marked `[ASSUMPTION]`.

## Gotchas

- **Twenty files for "write a PRD".** One page plus specs for the core loop only.
- **An empty template.** Pillars and feature names with no rules give nothing to build or argue with.
  Propose real flows, with starting numbers, marked `[ASSUMPTION]`.
- **Routes in the docs drift from `app/`.** Sync mode D compares them; Expo Router file names *are* the
  URLs, so a renamed file is a changed spec.
- **Permissions without reasons.** The OS prompt text and the store review both need a specific
  purpose. Write it once in the spec and reuse it in `app-release-prep`.
- **A plain doc got restructured.** Edit where it is; the checker's `no-index` is only a note.
- **Two docs disagree on a number.** It was copied. Give each fact one home and link to it.
- **Slugs renamed.** Never rename a feature folder; change the title instead so links keep working.

## Resources

- Read `references/templates.md` when creating `PRODUCT.md` or a feature spec.
- Run `python3 scripts/check_docs.py --help` for options.

## Related skills

- `app-prototype`: find out if an idea is worth a spec; write the spec once it is kept.
- `app-testing`: turns a spec's acceptance checks into tests.
- `expo-project-structure` (official): where files go in a new Expo Router app.
- `app-flow`: the stage router.

## Version notes

Last verified 2026-11-29. Layout is repo-neutral; no SDK-specific behavior.
