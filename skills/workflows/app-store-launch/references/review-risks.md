# Review-risk audit

Contents: Apple · Google Play · both · how to answer a rejection

Verify each rule against the current official text; numbers and wording change. Mark every row pass, fail or unknown with evidence.

## Apple (App Review Guidelines)

| Risk | What reviewers check | Evidence in an Expo app |
|------|----------------------|-------------------------|
| Crashes and broken flows | the app launches and the main flows work | release-like build on a device; test ladder (see `app-testing`) |
| Incomplete info | a working demo account, live backend, notes for hidden features | `review-notes.md` |
| Minimum functionality | more than a repackaged website | native features in use; real offline or device value |
| Account deletion | apps that create accounts must let users start deletion in-app | a Settings route that calls the delete endpoint |
| Sign-in options | third-party or social login needs an equivalent privacy-preserving option (for example Sign in with Apple) | auth providers in code |
| In-app purchase | digital content and subscriptions use Apple's purchase system | payments SDK usage; no external pay links for digital goods unless the current rules allow |
| Permissions | purpose strings explain a specific use; requested at point of need | plugin options or `infoPlist` strings; where the prompt is triggered |
| Privacy labels | nutrition labels match actual collection, including SDKs | `privacy-answers.md` built from code and SDK list |
| Tracking | App Tracking Transparency prompt only if tracking across apps | `expo-tracking-transparency` present only when needed |
| Privacy manifest | required-reason API declarations for the app and listed third-party SDKs | `ios.privacyManifests` and each SDK's manifest |
| Export compliance | encryption question answered | `ios.config.usesNonExemptEncryption` |
| Metadata accuracy | screenshots and text match the build; no other platforms' names; no placeholder text | `screenshots.md`, `listing.md` |
| Kids and health claims | extra rules if the app targets children or makes medical claims | audience in the product doc |
| User-generated content | reporting, blocking and moderation if users can post | UGC features in the route tree |

## Google Play

| Risk | What is checked | Evidence |
|------|-----------------|----------|
| Data safety form | collection and sharing declared accurately, including SDKs | `privacy-answers.md` |
| Account and data deletion | in-app path and a web link for deletion requests | Settings route; deletion URL in the form |
| Target API level | new apps and updates must target a recent Android API level | the Expo SDK's default; confirm in the build output and Console |
| Permissions | only what the app needs; sensitive ones (location in background, SMS, call log, all-files access) need a declaration | `android.permissions`, merged manifest |
| Content rating | questionnaire completed honestly | audience and content in the product doc |
| Billing | digital goods through Play Billing | payments SDK |
| Testing requirement for new personal accounts | a closed test with a minimum number of testers for a minimum period before production | check Play Console's current rule |
| Store listing | accurate title, short and full description, graphics; no misleading claims | `listing.md` |
| Ads and families | extra declarations for ad SDKs and child-directed apps | SDK list, audience |

## Both

- A privacy policy URL that works and describes real collection; a support URL or email that is answered.
- Third-party SDK disclosures: analytics, crash reporting, ads, auth, payments, maps. List every SDK and its data.
- Permission prompts triggered at the moment of need with the purpose in the prompt text.
- App behaves with no network and with permissions denied.

## Answering a rejection

1. Read the cited guideline number and the reviewer's exact message; quote it in your notes.
2. Reproduce on the build they tested; do not assume the cause.
3. Fix the app or the metadata. If the app is right and the reviewer misread, answer politely in Resolution Center with the steps and evidence.
4. Resubmit through `eas-app-stores` only after the user approves. A new binary is not needed for metadata-only fixes.
