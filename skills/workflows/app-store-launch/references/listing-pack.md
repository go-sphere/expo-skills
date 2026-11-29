# Launch pack templates

Contents: files · field limits · listing.md · privacy-answers.md · screenshots.md · rollout.md

Files live in `docs/store/` and are drafts for the user to enter in the consoles.

## Field limits (verify in the consoles; they change)

| Field | Apple | Google Play |
|-------|-------|-------------|
| Name / title | 30 characters | 30 characters |
| Subtitle / short description | subtitle 30 | short description 80 |
| Description | 4000 | 4000 |
| Promotional text | 170 | n/a |
| Keywords | 100 (comma separated, no spaces) | n/a (use the description) |
| What's new | 4000 | 500 |

Count each field with a script, not by eye, for example `python3 -c "import sys; print(len(sys.argv[1]))" "the field text"`.

## listing.md

```markdown
# Listing
## Name (<=30)
## Subtitle (<=30) / Short description (<=80)
## Promotional text (<=170, Apple)
## Description (<=4000)
First two lines carry the pitch. Short paragraphs, one benefit each, no claims the build cannot back up.
## Keywords (<=100, Apple)
## What's new
## Support URL · Privacy policy URL · Marketing URL
## Category · Content rating notes
```

## privacy-answers.md

```markdown
# Privacy answers (derived from code on <date>)
| Data type | Collected? | Linked to user? | Used for | Source (file or SDK) | Shared with |
|-----------|-----------|-----------------|----------|----------------------|-------------|
| Email | yes | yes | account | app/(auth)/sign-up.tsx | none |
| Crash logs | yes | no | diagnostics | crash SDK | processor |
| Usage analytics | yes | no | analytics | analytics SDK | processor |
## Tracking: yes / no (reason)
## Account deletion: in-app path and web URL
## Unknowns for the user to confirm
```

Build this from the product doc's data table, then verify against `package.json` for every SDK that collects data.

## screenshots.md

```markdown
# Screenshot plan (5 to 6 per platform)
| # | Screen / state | Caption (one benefit) | Source build | Done |
|---|----------------|-----------------------|--------------|------|
Rules: captured from the release-like build, real UI, status bar clean, sizes per the current consoles, localized if the listing is.
```

## rollout.md

```markdown
# Rollout
1. Internal testing: <testers>, build <id>, exit criteria: no crash in core flows for 2 days.
2. Beta: TestFlight external group / Play closed track, size and duration.
3. Production: Apple phased release (7-day) / Play staged rollout 5% -> 20% -> 50% -> 100%.
4. Watch: crash-free sessions, cold start, key funnel (see `eas-observe`); OTA adoption (`eas-update-insights`).
5. Halt criteria: crash rate above <x>% or a broken core flow -> pause rollout, ship a fix.
6. Hotfix path: JS-only fix via OTA (`eas-update`) if allowed, else a new build.
```
