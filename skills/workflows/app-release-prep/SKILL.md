---
name: app-release-prep
description: >
  Runs the read-only pre-flight gate before packaging an Expo app for release: identifiers and versions,
  eas.json production profile, environment variables and secrets, permission purpose strings,
  runtimeVersion for OTA, test ladder, and a release-like build tried on a real device, with a
  read-only readiness checker. Use for "ready to build for production?", "prepare for TestFlight",
  "pre-release checklist", "why did my production build behave differently". Not for running
  eas build or submit once the user just wants it run (use eas-app-stores), CI YAML (use eas-workflows) or store listing and
  review risk (use app-store-launch).
---

# App release prep

Packaging is the last cheap place to catch a broken release. Before spending EAS build minutes and a
store review cycle, confirm the project is configured for production, passes its tests, and behaves
correctly in a release-like build. This skill ends where `eas-app-stores` begins.

## When to use

- Before the first production build, before each release, or when a production build differs from development.

**When not to use:** running the builds and submissions (`eas-app-stores`); writing pipelines
(`eas-workflows`); listing copy and review risk (`app-store-launch`).

## Workflow

1. **Inspect.** Run the agent CLI `status` for the SDK and Expo Go status. Read `app.json` or `app.config.*`,
   `eas.json`, `package.json`, `.env*` and `.gitignore`. Note managed vs prebuilt (`ios/` and `android/` committed).
2. **Run the readiness checker** (path relative to this skill folder):
   ```bash
   python3 scripts/check_release_readiness.py .
   ```
   Exit 0: no errors. Fix each `ERROR` (a production build or review would fail) and each real `WARNING`;
   say why any other does not apply. It reads static JSON config only; read dynamic `app.config.*` by hand.
3. **Run the test ladder** from `app-testing` (its `scripts/verify.sh`). A red layer blocks the release.
4. **Review the config by hand** against the Release checklist in `references/release-checklist.md`: things a
   script cannot see (privacy manifests, backend URLs, feature flags, analytics consent).
5. **Build and try a release-like build.** Use a `preview` (internal distribution) profile through
   `eas-app-stores`, or a local release configuration, and ask the user to install it on a real device and
   walk the core flows: first launch with no data, sign in, offline, background and return, update over an older
   install. Ask them to report crashes and anything that differs from development.
6. **Handoff:** checker output, test layers run, the build ID tried, the user's device report, then the next
   step: `eas-app-stores` for the production build and submission. Do not start a production build or a
   submission unless the user asked for it.

## Patterns

### Profiles that separate concerns

```json
{
  "cli": { "appVersionSource": "remote" },
  "build": {
    "development": { "developmentClient": true, "distribution": "internal" },
    "preview": { "distribution": "internal", "env": { "EXPO_PUBLIC_API_URL": "https://staging.example.com" } },
    "production": { "autoIncrement": true, "env": { "EXPO_PUBLIC_API_URL": "https://api.example.com" } }
  }
}
```

Production must not be a development client, and must not point at a local or staging backend.

### Env var rules

```text
EXPO_PUBLIC_*   inlined into the JS bundle: readable by anyone who downloads the app. Never put secrets here.
build secrets   EAS secrets / environment, used at build time only; never committed, never in eas.json.
server secrets  stay on the server. The app holds user tokens, not API master keys.
```

## Gotchas

- **Production build works in development, crashes in release.** Dev-only code paths, missing release env vars,
  minification, or a native module not in the build. Test a preview build before production.
- **Secret in an `EXPO_PUBLIC_` variable.** Rotate it; it is already public once shipped.
- **Version already used.** The stores reject a repeated build number. Use `autoIncrement` with remote versions (see `eas-app-stores`).
- **OTA configured after the fact.** `runtimeVersion` must be set in the build that users install, or updates will never reach it (see `eas-update`).
- **Default permission strings.** Reviewers reject vague purposes. Set a specific reason for each permission the app really uses; remove packages that are not used.
- **Localhost or staging URL in production.** The checker scans `eas.json` production env and `.env.production`.
- **Debug code ships.** Search for `__DEV__` branches that expose menus, test accounts or verbose logging.
- **Only tested on the simulator.** Push, in-app purchase, camera, biometrics and background behavior need a device.

## Resources

- Read `references/release-checklist.md` for the manual checks in step 4.
- Run `python3 scripts/check_release_readiness.py --help` for options.

## Related skills

- `app-testing`: the ladder this gate runs first. `app-assets`: icon and splash checker.
- `eas-app-stores` (official): builds, signing, submission. `eas-update` (official): OTA configuration.
- `eas-workflows` (official): automate this gate in CI. `expo-dev-client`: development builds.
- `app-store-launch`: review risk and listing after a build exists.

## Version notes

Last verified 2026-11-29. EAS CLI options and the `eas.json` schema evolve (for example `appVersionSource` is expected to be set);
confirm with the agent CLI help and the EAS docs for the installed version. Running EAS builds uses plan resources; see the
costs note in `eas-app-stores`.
