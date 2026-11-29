---
name: app-prototype
description: >
  Builds a throwaway Expo prototype in about an hour to answer one question, such as "is this
  flow usable on a phone?": a one-question brief, a mock-data slice running in Expo Go, a
  device playtest and a keep, kill or retune call. Use for "prototype this app idea", "just get
  something on my phone", or whether to keep prototype code. Not for the production build of a
  kept feature (use expo-router, expo-native-ui and the stage skills), docs (use app-docs) or
  restructuring an existing app (use expo-project-structure).
---

# App prototype

Get one flow onto a real phone fast, to learn whether it is worth building. The output is a
**decision** (keep, kill or retune) written in the repo, not an app. The agent writes the brief,
builds the smallest thing that answers it, and asks the user to try it on a device; the user's
report decides.

## When to use

- Validating one flow or interaction (onboarding, capture, a gesture, a list that must feel fast),
  de-risking an idea, or comparing two approaches before committing.

**When not to use:** production features, which belong to the engine skills and later stages;
store work (`app-release-prep`).

## Workflow

1. **Write the brief first** to `prototypes/<idea>/BRIEF.md` (Pattern 1) and confirm it: one
   question, the core flow, keep and kill signals, a timebox. Two questions mean two prototypes.
2. **Default to throwaway.** Mock data in a module, no backend, no auth, no design system, one or two
   screens. Pick "keep" structure only if the user says the code will grow.
3. **Contain it.** Scaffold a separate project with the agent CLI `new` (see `expo-overview`) inside
   `prototypes/<idea>/`, or a throwaway branch. The real app never imports it.
4. **Expo Go first.** Run the agent CLI `status`: if it says the project runs in Expo Go, stay there
   (no native build, scan the QR code). Move to a development build only when the question *needs* a
   native module. Remote push, for instance, does not work in Expo Go on Android.
5. **Mock only what the question touches.** Fake the network with a delayed promise (300 to 800 ms),
   so loading states are real. Use system fonts, default controls (`expo-ui` for native pickers and
   sheets) and no custom art.
6. **Instrument the question.** If it is speed, log time-to-first-success; if it is a gesture, log
   attempts. Put tunables (durations, thresholds) at the top of the file.
7. **Run it yourself first** (Verify), then **ask the user to try it on a phone** without
   explanation and report: did they do the core flow unprompted, how long it took, where they
   hesitated, what felt off. Real touch beats the simulator for anything gesture-based.
8. **Decide against the brief** and append to `BRIEF.md`: keep (schedule a rewrite in the real app
   and write the spec with `app-docs`), kill (one line on what was learned), or retune (change one
   value and try again).

## Patterns

### 1. BRIEF.md

```text
QUESTION:   The one thing this must prove, ideally yes/no.
CORE FLOW:  The 2 to 4 steps the user repeats.
RUNTIME:    Expo Go | development build (because ...)
THROWAWAY:  yes (default) | no, because ...
TIMEBOX:    e.g. 60 min; stop when it ends, even if unfinished.
KEEP IF:    observable signal.
KILL IF:    observable signal.
RESULT:     <date> keep | kill | retune - evidence from the device test
```

### 2. Mock the backend with real latency

```ts
// prototypes/<idea>/lib/fake-api.ts
const sleep = (ms: number) => new Promise((r) => setTimeout(r, ms));

export async function listItems() {
  await sleep(500); // tunable: makes loading states visible
  return [{ id: '1', title: 'First' }, { id: '2', title: 'Second' }];
}
```

### 3. Keep, kill or retune

```text
KEEP when, with default styling:
  - a fresh user completes the flow on a phone within about 30 s, unprompted, and
  - they reach for it again without being asked.
KILL when:
  - the flow only works after it is explained, or
  - it needs systems far beyond the prototype (accounts, sync, payments) to be useful, or
  - styling is being added to avoid admitting the flow is confusing.
RETUNE when one value is clearly off: change it and try again.
```

## Verify

Run these yourself before handing the prototype to the user:

1. The dev server starts through the agent CLI with no red screen and no errors in the terminal.
   If you have a simulator, open it (see `eas-simulator` when none is local) and walk the flow.
2. The flow completes: start, do the verb, succeed or fail, start again.
3. Instrumented values appear and change as expected.
4. Nothing outside `prototypes/<idea>/` changed (`git status` or a search for imports of it).
5. `BRIEF.md` has a RESULT line after the user's device test.

## Gotchas

- **Styling too early.** A pretty screen hides a confusing flow and delays the verdict.
- **No kill criteria.** Without a written "kill if", every prototype "has potential".
- **Building the platform.** Auth, settings and a real API are not the question. Stub them.
- **The spike becomes the app.** A keep authorizes a rewrite in the real project, not a copy-paste.
- **Judging only in a simulator.** Scrolling feel, keyboard behavior and touch targets are only
  honest on a device. Ask the user to try it and report.
- **Native module in the prototype by habit.** It forces a development build. Prove the idea in Expo
  Go with a mock, then add the module if the idea survives.
- **Only the author tests.** One uncoached person finds more in two minutes than an hour of self-use.

## Related skills

- `app-docs`: write the spec for a kept prototype.
- `app-polish`: feel and feedback, only after the flow is proven.
- `expo-examples` (official): a canonical integration to adapt when the question is "does library X work for us".
- `expo-overview` (official): scaffolding, SDK detection, Expo Go limits.

## Version notes

Last verified 2026-11-29. Expo Go limits change with the SDK (for example remote push on Android since
SDK 53). Run the agent CLI `status` for the project's actual answer rather than trusting this list.
