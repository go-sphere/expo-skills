---
name: app-performance
description: >
  Measures and fixes Expo app performance in order: confirm it in a production-like build, split
  JS-thread vs UI-thread vs render vs startup problems, then apply the biggest fix (list
  virtualization, re-renders and React Compiler, image sizing, startup work, bundle size). Use for
  "app is slow", "list janky", "slow startup", "dropped frames", "bundle too big", "memory
  growing". Not for writing animations (use expo-animation), production field metrics setup
  (use eas-observe) or missing feedback in the UI (use app-polish).
---

# App performance

Measure first, then fix the biggest cause. Most mobile slowness is one of four things: too much work
on the JS thread, too many renders, oversized images or lists, and slow startup. Guessing wastes days.

## When to use

- Jank, slow screens or startup, big bundles, memory growth, battery complaints, "it is fast on my phone and slow on theirs".

**When not to use:** motion implementation (`expo-animation`); collecting field metrics (`eas-observe`); UI that merely
lacks feedback (`app-polish`).

## Workflow

1. **Reproduce in a production-like build.** Development mode is much slower and misleads. Use a release or preview
   build on a real mid-range device, or at minimum run the bundle in production mode. Note device, OS, SDK
   and build type.
2. **Classify the problem** (Pattern 1) from what you see, then confirm with one measurement: React Native
   DevTools profiler for renders and JS time, the dev menu performance monitor for JS vs UI frame rate, Xcode
   Instruments or Android Studio profiler for native, and Expo Atlas for bundle contents (agent CLI
   `docs:search atlas` for the SDK's setup).
3. **Pick the biggest fix** from Pattern 2, one at a time, and re-measure after each. Keep a short before and after table.
4. **Guard it.** Add a budget or a test where possible (list item count, bundle size in CI).
5. **Check:** the same scenario, same device, same build type, compared with the baseline. Ask the user to confirm
   on the slow device and report; numbers from a simulator do not count for frame rate.
6. **Handoff:** before and after numbers, what changed, what remains.

## Patterns

### 1. Classify

| Symptom | Likely cause | First measurement |
|---------|--------------|-------------------|
| Whole screen stutters while scrolling a list | rows too heavy, no virtualization, images | profiler: render time per row; check list component |
| Taps feel late, animations hitch together | JS thread busy | perf monitor: JS FPS low, UI FPS fine |
| Animation drops but JS is idle | UI thread or overdraw (blur, shadows, large layers) | native profiler |
| A screen renders many times | state or context changes high in the tree | profiler: why did this render |
| Slow cold start | too much work before first render, big bundle | startup trace; Atlas |
| Memory grows | unreleased listeners, images, unbounded lists | native memory graph |

### 2. Fixes by impact

1. **Lists:** use `FlashList` or `FlatList`, never `ScrollView` plus `map` for long data; stable keys; light rows; memoize row
   callbacks; no entering animations on recycled rows. Check the list library's current guidance for the SDK.
2. **Re-renders:** enable the React Compiler if the SDK supports it (see `expo-upgrade` `references/react-compiler.md`), select
   narrow slices from stores, split context, move state down.
3. **Images:** use `expo-image`, serve the size you display, set dimensions, use a placeholder, and avoid decoding huge originals.
4. **JS thread work:** defer heavy parsing and loops until after interactions; move to a native module or a background task if truly heavy.
5. **Startup:** import less at the root, lazy-load heavy screens and libraries, keep the splash until the first useful screen
   is ready, and mark time-to-interactive (see `eas-observe`).
6. **Bundle size:** inspect with Atlas, remove or replace heavy dependencies, avoid importing whole libraries for one function.
7. **Animation on the UI thread:** drive visual changes with Reanimated shared values, not state (see `expo-animation`).

## Gotchas

- **Measuring in development mode.** Dev builds include warnings, checks and slower JS. Always compare release-like builds.
- **Optimizing without a baseline.** Record the number first, or you cannot tell if it helped.
- **Memoizing everything.** It adds cost. Fix the cause (state placement, list size) before adding memo.
- **Console logging in hot paths.** Logging in render or scroll handlers is slow, even in production builds if left in.
- **Fast on flagship, slow on the target device.** Test on the slowest device you support.
- **Image URLs too large.** A 4000 px photo in a 100 px avatar costs memory and decode time on every scroll.
- **Native list inside a ScrollView.** It disables virtualization. Use the list's header and footer instead.
- **Blaming React Native for a network wait.** Check the network time first; show progress (see `app-polish`).

## Resources

- There is no bundled script: the evidence is a before and after measurement on the same device and build type.

## Related skills

- `expo-animation` (official): UI-thread motion. `eas-observe` (official): field startup and TTI metrics.
- `expo-upgrade` (official): React Compiler and New Architecture migration notes.
- `app-polish`: perceived speed; `app-testing`: regression tests for budgets.

## Version notes

Last verified 2026-11-29. Profiling tool names and the list library's API change between releases; read the docs for the project's
SDK (agent CLI `docs:search`) instead of relying on remembered flags.
