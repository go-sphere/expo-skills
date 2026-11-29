# Release checklist

Contents: identity · config · privacy · runtime · behavior · evidence

## Identity

- [ ] Bundle identifier and Android package are final (they cannot change after the first store release).
- [ ] `expo.version` is the user-facing version; build numbers are managed by EAS (`appVersionSource: remote`) or bumped by hand.
- [ ] App name and icon are final; the icon passes the assets checker (see `app-assets`).

## Config

- [ ] `eas.json` has separate development, preview and production profiles.
- [ ] Production profile: not a development client, correct backend URL, no test keys.
- [ ] No secrets in `EXPO_PUBLIC_*`, `app.json` `extra`, or committed `.env` files.
- [ ] `scheme` is set for deep links; universal links and App Links files are served if used.
- [ ] Unused permissions and unused native packages removed.

## Privacy

- [ ] Each permission has a specific purpose string (the user-facing reason from the product doc).
- [ ] iOS privacy manifest entries cover the required-reason APIs the app and its dependencies use (`ios.privacyManifests`); check each SDK's own manifest.
- [ ] Export compliance answered (`ITSAppUsesNonExemptEncryption`) so uploads do not stop at a question.
- [ ] A list of every data type collected and every third-party SDK, ready for the store privacy forms (see `app-store-launch`).
- [ ] Analytics and crash reporting respect the user's consent where required.

## Runtime

- [ ] If OTA updates are used: `expo-updates` installed, `runtimeVersion` policy chosen, update URL set, channel per profile.
- [ ] Error reporting works in a release build (source maps uploaded if used).
- [ ] The test ladder is green (see `app-testing`).

## Behavior (on a release-like build, real device)

- [ ] First launch with no data, and with no network.
- [ ] Sign in, sign out, account deletion path (required by stores when the app has accounts).
- [ ] Background, return, kill and relaunch; restored state is sane.
- [ ] Update over the previous version keeps user data (see `app-storage`).
- [ ] Push notifications, purchases and camera work if the app has them.
- [ ] Dark mode, large text, small phone, tablet if supported.

## Evidence to hand off

Checker output, ladder output, build ID and platform tried, device and OS, the user's report.
