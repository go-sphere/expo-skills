# App docs templates

Contents: PRODUCT.md · feature spec · decision rows · writing rules

## PRODUCT.md

```markdown
# <App name>

**One line:** <what it does for whom, in one sentence>
**Platforms:** iOS <min> · Android <min> · Web <yes/no>      **Runtime:** Expo Go | development build (why)
**Core loop:** <what the user does every session, 2 to 3 steps>

## Pillars
1. <what the app must be great at>
2. <what it refuses to do>

## Feature index
| Feature | Status | Routes | Depends on |
|---------|--------|--------|------------|
| [Sign in](features/sign-in/spec.md) | idea | /(auth)/sign-in | - |
| [Capture note](features/capture-note/spec.md) | specced | /capture | storage |

## Navigation map
app/
  (tabs)/index.tsx        Home
  (tabs)/settings.tsx     Settings
  capture.tsx             modal

## Data and permissions
| Data | Where stored | Leaves device? | Why |
|------|--------------|----------------|-----|
| notes | SQLite | no | core feature |

| Permission | Reason shown to user |
|------------|----------------------|
| Camera | "Scan a receipt to attach it to a note." |

## Architecture
<only when shared code exists: auth, sync, data layer, error handling>

## Decisions
| Date | Decision | Why | Alternatives |
|------|----------|-----|--------------|
```

## Feature spec: features/<slug>/spec.md

```markdown
# <Feature title>
**Status:** specced

**Goal:** <the user outcome in one sentence>
**Screens and routes:** <route -> what the screen shows>
**Rules:** <behavior, limits, numbers; mark guesses [ASSUMPTION]>
**Data:** <what is stored, schema version, offline behavior>
**Permissions:** <permission -> reason string>
**States:** loading · empty · error · offline · success (one line each)

## Acceptance checks
- [ ] <observable behavior a test or a person can confirm>
- [ ] <proven by: path/to/test or "manual: ask the user to...">
```

A ticked box needs a proof: a test name you read, or the user's report. Do not tick on trust.

## Decision rows

One row per choice that someone might reverse later: date, decision, the reason, what was rejected.
Put it where the project already keeps notes; with no docs, add it to the nearest README section.

## Writing rules

- One fact, one home. Link, do not copy numbers.
- Short sentences, concrete numbers, no marketing words.
- Edit the affected section; do not regenerate the whole file.
- Slugs are permanent; titles can change.
