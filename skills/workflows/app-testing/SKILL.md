---
name: app-testing
description: >
  Sets up and runs automated checks for an Expo app in layers: typecheck, lint and expo-doctor,
  jest-expo unit and component tests, Expo Router route tests, a bundle smoke export, and
  Maestro end-to-end flows, then wires them into one verify script and CI. Use for "add tests",
  "write a Maestro flow", "jest-expo setup", "test this screen", "run checks before I release",
  or red CI. Not for choosing a CI provider's YAML (use eas-workflows), driving a remote
  simulator (use eas-simulator) or profiling slowness (use app-performance).
---

# App testing

Give an Expo app a cheap-to-expensive ladder of checks that an agent can run itself and a pipeline
can repeat. Each layer catches a different failure; run the cheap ones on every change and the
expensive ones before a release.

## When to use

- Adding tests, writing an end-to-end flow, turning a spec's acceptance checks into tests, fixing
  red CI, or answering "is this safe to release".

**When not to use:** authoring EAS Workflow YAML (`eas-workflows`); remote simulators (`eas-simulator`).

## The ladder

| Layer | Catches | Command (run through the agent CLI where it is an Expo CLI command) | Speed |
|-------|---------|-----------------------------------------------------------------------|-------|
| 1 Static | type errors, lint, bad dependency versions | `npx tsc --noEmit` · agent CLI `lint` · `npx expo-doctor@latest` | seconds |
| 2 Unit / component | logic and rendering | `npx jest` (preset `jest-expo`, React Native Testing Library) | seconds |
| 3 Routes | navigation and params | `renderRouter` from `expo-router/testing-library` in jest | seconds |
| 4 Bundle smoke | unresolved imports, Metro and config errors | agent CLI `export --platform ios` then `android` | tens of seconds |
| 5 End to end | real flows on a simulator or device | `maestro test <flows dir>` | minutes |

## Workflow

1. **Inspect.** Read `package.json` scripts and dev dependencies, the jest config, any `.maestro/` or
   `flows/` folder, and `docs/features/*/spec.md` acceptance checks. Reuse what exists.
2. **Set up the missing layers** the smallest way:
   - Layer 2: install with the agent CLI `install` so versions match the SDK:
     `jest-expo`, `jest`, `@types/jest`, `@testing-library/react-native`. Add
     `"jest": { "preset": "jest-expo" }` to `package.json` and a `"test": "jest"` script.
   - Layer 5: install Maestro (a separate CLI, not an npm package). Flows are YAML files addressing
     elements by `testID` (`id:` in a flow) or visible text. Add `testID` props where a screen has
     no stable text.
3. **Write tests from the specs.** One test per acceptance check, named after it. Test behavior the
   user sees (text, roles, navigation result), not implementation (state variables, hooks).
4. **Mock the native edge, not the logic.** Mock native modules (camera, location, notifications)
   and the network; keep storage real with an in-memory or temp database where possible.
5. **Run the ladder** with `scripts/verify.sh` (path relative to this skill folder). It runs layers
   1, 2 and 4 and reports each; run layer 5 yourself when a simulator or device is available.
6. **Report** which layers ran, which were skipped and why, and the failing output verbatim.

## Patterns

### Component test

```tsx
import { render, screen, userEvent } from '@testing-library/react-native';
import { NoteForm } from '../components/note-form';

test('saves a note when Save is pressed', async () => {
  const onSave = jest.fn();
  render(<NoteForm onSave={onSave} />);
  const user = userEvent.setup();
  await user.type(screen.getByLabelText('Title'), 'Milk');
  await user.press(screen.getByRole('button', { name: 'Save' }));
  expect(onSave).toHaveBeenCalledWith({ title: 'Milk' });
});
```

### Route test

```tsx
import { Text } from 'react-native';
import { renderRouter, screen } from 'expo-router/testing-library';

test('home shows the list', () => {
  renderRouter({ index: () => <Text>Home</Text>, 'note/[id]': () => <Text>Note</Text> });
  expect(screen).toHavePathname('/');
});
```

### Maestro flow

```yaml
# flows/capture-note.yaml
appId: com.example.app        # Expo Go uses host.exp.Exponent
---
- launchApp:
    clearState: true
- tapOn: "New note"
- inputText: "Milk"
- tapOn:
    id: "save-button"
- assertVisible: "Milk"
```

## Gotchas

- **Snapshot tests everywhere.** They pass on any change and fail on every change. Prefer assertions.
- **Querying by implementation.** Use roles, labels and text; they double as an accessibility check.
- **Timers and animations.** Use jest fake timers for logic; do not test animation curves. Test the
  end state.
- **Native module not mocked.** "Cannot read property of undefined" from a `NativeModules` call: mock
  that module in a jest setup file.
- **Maestro flaky on timing.** Use `assertVisible` with the built-in wait, not fixed sleeps, and `clearState`
  for a known start.
- **Passing locally, failing in CI.** Dependency drift. Run `npx expo-doctor@latest` and the agent CLI
  `install` check, and commit the lockfile.
- **Green tests, broken bundle.** Jest does not run Metro. Layer 4 is the only check for it.
- **No real-device check.** Layers 1 to 5 cannot judge feel. Ask the user to try the build and report.

## Resources

- Run `scripts/verify.sh --help` for options. Set `EXPO_CMD` to override the Expo CLI runner.

## Related skills

- `app-docs`: acceptance checks to turn into tests.
- `eas-workflows` (official): put the ladder into CI; `eas-simulator`: a remote simulator for layer 5.
- `expo-dev-client` (official): development builds for flows that need native modules.
- `app-release-prep`: runs this ladder as its first gate.

## Version notes

Last verified 2026-11-29.

- `expo-router/testing-library` and the `jest-expo` preset ship with the Expo packages; read the docs
  for the project's SDK (agent CLI `docs:search`) before copying imports.
- Testing Library's `userEvent` API needs a current `@testing-library/react-native`.
