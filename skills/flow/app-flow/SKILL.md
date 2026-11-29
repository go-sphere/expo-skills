---
name: app-flow
description: >
  Plans the order of work for building and shipping an Expo app: detects the project stage from
  files (docs/, app/, eas.json, tests) and names which stage skill (docs, prototype, assets, polish,
  storage, performance, testing, release prep, store launch) and which official expo-* / eas-* skills
  to read together. Use only when the user asks what to do next, in what order, or about the whole
  lifecycle. Not for a single concrete task such as a route, a table or a build (use that stage skill
  or the official leaf skill), or for SDK setup and API how-tos (use expo-overview).
---

# App flow: the stage router for Expo app development

This repo adds the **process layer** around Expo's official skills. The official `expo-*` and
`eas-*` skills own APIs and setup rules. The skills here own *what to do in which order and how
to know it is done*: docs, prototype, assets, polish, storage, performance, testing, release prep
and store launch. Load both: this router picks the stage skill, `expo-overview` picks the official
leaf skills.

## When to use

- When the user asks what to do next, in what order, or how the whole lifecycle fits together.
- When a request spans several stages and you must decide which stage skill leads.

**When not to use:** once a stage skill is loaded and the task is inside it, work from that skill.
Re-route only when the task moves to another stage.

## Stage detection

Read these before routing. Do not ask what the files already answer.

| Signal | Means | Stage |
|--------|-------|-------|
| no `package.json` with `expo` | nothing built yet | 1 docs or 2 prototype |
| `docs/PRODUCT.md` exists | docs already kept | keep them in sync (stage 1) |
| `prototypes/` folder | a throwaway is running | 2 prototype: decide keep, kill or retune |
| `app/` routes and screens, no `eas.json` | in development | 3 to 6 by the request |
| `jest` config, `.maestro/` or `flows/` | tests exist | 7 testing |
| `eas.json` with a `production` profile | packaging started | 8 release prep |
| `ios.bundleIdentifier` set, store assets in `docs/store/` | near launch | 9 store launch |

## The flow

| # | Stage | Skill (this repo) | Read together (official) |
|---|-------|-------------------|--------------------------|
| 1 | Write the product doc | `app-docs` | `expo-project-structure` when scaffolding |
| 2 | Prototype one question | `app-prototype` | `expo-overview` (agent CLI `new`), `expo-examples`, `expo-router`, `expo-ui` |
| 3 | Produce app assets | `app-assets` | `expo-native-ui` (icons, media), `expo-design-system` |
| 4 | Polish interaction feel | `app-polish` | `expo-animation`, `expo-ui`, `expo-native-ui` |
| 5 | Persist data | `app-storage` | `expo-data-fetching` (sync, offline), `expo-native-ui` `references/storage.md` |
| 6 | Optimize performance | `app-performance` | `eas-observe`, `expo-animation`, `expo-upgrade` (React Compiler) |
| 7 | Automate testing | `app-testing` | `eas-simulator`, `eas-workflows`, `expo-dev-client` |
| 8 | Prepare the release build | `app-release-prep` | `eas-app-stores`, `expo-dev-client`, `eas-update` |
| 9 | Launch in the stores | `app-store-launch` | `eas-app-stores`, `eas-update-insights`, `eas-observe` |

Stages are a default order, not a gate. A bug fix needs only stage 7; a slow list needs only
stage 6. Each stage skill says what "done" looks like.

## Ownership on shared requests

| Request | Owner | The other skill's part |
|---------|-------|------------------------|
| "make this animation smooth" | `expo-animation` | `app-polish`: *which* moments need feedback; `app-performance`: if it drops frames |
| "where do I save this data" | `app-storage` | `expo-native-ui` storage reference: API snippets; `expo-data-fetching`: server sync |
| "app icon and splash" | `app-assets` | `expo-native-ui`: in-app images and SF Symbols |
| "build and submit to TestFlight" | `eas-app-stores` | `app-release-prep`: pre-flight first; `app-store-launch`: review risk and listing |
| "set up CI" | `eas-workflows` | `app-testing`: which checks the pipeline must run |
| "app is slow" | `app-performance` | `eas-observe`: field data from real users |
| "which UI component" | `expo-ui` | nothing from this repo |

## Rules shared by every stage skill

- **Run Expo commands through the agent CLI** as `expo-overview` says:
  `npx --yes @expo/agent-cli@latest <command>` where you would run `npx expo <command>`, and run its
  `--help` before the first use. EAS commands stay `npx --yes eas-cli@latest <command>`.
- **Read the SDK version first** (`status` command or `package.json`) and read docs for that SDK,
  not `latest`. Facts that depend on an SDK are labelled in each skill's Version notes.
- **Try Expo Go first** and move to a development build only when a native module needs it.
- **Nothing here authorizes a release.** Builds, submissions, OTA publishes and store form changes
  stay inside what the user asked for; ask before any outward-facing step.

## Gotchas

- **Loading all nine skills "to be safe".** Pick the one stage skill plus its official partners.
- **Skipping `expo-overview`.** SDK detection, package install rules and Expo Go limits live there.
- **Treating the flow as waterfall.** Prototype and docs loop: a kept prototype updates the doc; a
  playtest changes the doc; the doc changes the test plan.
- **Routing a polish or performance request to the wrong stage.** "Feels sluggish" is polish if
  the delay is missing feedback, performance if frames drop. Measure in `app-performance` first.

## Version notes

Last verified 2026-11-29. Written against Expo agent CLI conventions in the official `expo-overview`
skill. Stage skills avoid pinning an SDK number; each states what to check for the project's SDK.
