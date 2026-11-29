---
name: app-polish
description: >
  Audits and improves how an Expo app feels to use: instant press feedback, a haptics map,
  loading, empty, error and offline states, optimistic updates, keyboard and safe-area behavior,
  touch targets, accessibility labels and reduced motion, ordered by user-visible impact. Use
  for "make it feel native", "it feels laggy or flat", "polish this screen", "add loading and
  empty states", "accessibility pass". Not for writing animations or gestures (use
  expo-animation), choosing components (use expo-ui) or dropped frames (use app-performance).
---

# App polish

The mobile counterpart of "game feel". A screen feels good when every touch gets an immediate,
proportionate response and every state (loading, empty, error, offline) is designed. This skill
decides **which moments need feedback and in what order to fix them**; `expo-animation` writes
the motion and `expo-ui` supplies the native controls.

## When to use

- "Feels flat or laggy", "make it feel native", a polish or accessibility pass on a screen or flow,
  adding states a screen lacks.

**When not to use:** implementing the animation (`expo-animation`); picking a component (`expo-ui`);
measuring dropped frames (`app-performance`); tokens and consistency (`expo-design-system`).

## Workflow

1. **Inspect.** Read the screen and its route, the components it uses and the app's design tokens.
   Run the grep audit (Pattern 1) to list the cheap findings.
2. **Walk the flow as a user** and list each moment where nothing happens, something jumps, or the
   user waits without a signal. If you cannot run the app, ask the user to try the flow on a device and
   report where it felt wrong.
3. **Rank by impact** with the feel budget (Pattern 2): fix missing feedback first, then states, then motion.
4. **Fix in order**, using the official skills for implementation: motion and haptics code from
   `expo-animation`, native controls from `expo-ui`, tokens from `expo-design-system`.
5. **Check:** re-run the grep audit; typecheck; run the flow again. Then ask the user to feel-check on a
   device: press, flick, interrupt mid-transition, rotate, turn on Reduce Motion and larger text, and report.
6. **Handoff:** what changed per moment, what still needs a device judgment.

## Patterns

### 1. Grep audit (run from the project root)

```bash
# Touchables with no accessible name or role
grep -rnE "<(Pressable|TouchableOpacity)" app src components --include=*.tsx | grep -vE "accessibility(Label|Role)"
# Legacy touchables and tiny hit areas
grep -rnE "TouchableOpacity|TouchableHighlight|hitSlop=\{\{ *(top|bottom|left|right): *[0-9]\b" app src components --include=*.tsx
# Fetches with no visible loading or error handling nearby
grep -rnE "useQuery|useSWR|fetch\(" app src --include=*.tsx -l
# Spinner-only waits and silent failures
grep -rnE "catch *\(.*\) *\{ *\}|ActivityIndicator" app src components --include=*.tsx
```

### 2. Feel budget

| Moment | Target | Fix |
|--------|--------|-----|
| Touch down to visible response | under 100 ms | pressed style on `Pressable` (opacity or scale), not after the handler |
| Action to result | under 1 s | optimistic update; roll back with a visible error |
| Wait over about 300 ms | show progress | skeleton shaped like the content; spinner only for short, unknown waits |
| Commit (toggle, send, delete) | one haptic plus the visual | `expo-haptics` via the `expo-animation` haptic map |
| Destructive action | undo, not "are you sure" | snackbar with Undo for 5 s; confirm only for irreversible actions |

### 3. Every data screen has five states

```text
loading   skeleton matching the layout (no layout jump when data arrives)
empty     one sentence + the action that fills it
error     what failed + Retry; keep stale data visible if any
offline   say so; queue writes if the app supports it (see app-storage)
success   the normal view
```

## Gotchas

- **Feedback after the network call.** The user sees nothing for 400 ms and taps again. Respond on press, then work.
- **Spinner replaces content on refresh.** Keep old data and show a small refresh indicator.
- **Layout jumps when data loads.** Reserve space with skeletons or fixed heights; images need dimensions.
- **Haptics as the only feedback.** They are off or absent for many users. Pair with a visual.
- **Keyboard covers the input.** Use a keyboard-aware container or the screen's scroll behavior; test on the smallest phone with the keyboard open.
- **Safe areas ignored.** Content under the notch or home indicator; use safe-area insets, not fixed paddings.
- **Touch targets under 44 pt (iOS) or 48 dp (Android).** Add padding or `hitSlop`.
- **Motion ignores Reduce Motion.** Respect the system setting; `expo-animation` shows the reduced-motion hook.
- **Truncated at large text sizes.** Test with the largest accessibility text size; avoid fixed heights on text containers.
- **Empty list shows a blank screen.** Add an empty component with the next action.

## Resources

- Re-run Pattern 1 after each pass; there is no bundled script because the useful output is the user's device test.

## Related skills

- `expo-animation` (official): springs, gestures, transitions, the haptic map.
- `expo-ui` (official): native sheets, pickers, menus with built-in feedback.
- `expo-design-system` (official): tokens so polish stays consistent.
- `app-performance`: when "laggy" means dropped frames; `app-storage`: offline queue.

## Version notes

Last verified 2026-11-29. Touch-target minimums follow Apple HIG (44 pt) and Material (48 dp); re-check if the guidelines change.
