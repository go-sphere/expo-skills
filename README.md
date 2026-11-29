# awesome-expo-agent-skills

**A development-flow layer for building Expo apps with AI coding agents.** Nine small skills and a
stage router that cover the work *around* the code: write the product doc, prototype one question,
make the assets, polish the feel, persist data, optimize, test, prepare the release and launch in
the stores.

It is built to run **next to the official [expo/skills](https://github.com/expo/skills)**. Expo's
`expo-*` and `eas-*` skills own APIs and setup rules; these skills own the order of work and the
check that tells you each stage is done. Nothing here re-teaches an Expo API: each skill hands off
to the official skill that owns it.

The shape follows [awesome-gamedev-agent-skills](https://github.com/gamedev-skills/awesome-gamedev-agent-skills),
translated from games to apps.

## The flow

| # | Stage | Skill | Game-dev counterpart | Read together (official) |
|---|-------|-------|----------------------|--------------------------|
| 1 | Write the product doc | [`app-docs`](skills/workflows/app-docs/SKILL.md) | `game-docs` | `expo-project-structure` |
| 2 | Prototype one question | [`app-prototype`](skills/workflows/app-prototype/SKILL.md) | `prototype-fast` | `expo-overview`, `expo-examples`, `expo-ui` |
| 3 | Produce app assets | [`app-assets`](skills/disciplines/app-assets/SKILL.md) | `create-game-assets` | `expo-native-ui`, `expo-design-system` |
| 4 | Polish interaction feel | [`app-polish`](skills/disciplines/app-polish/SKILL.md) | `game-feel` | `expo-animation`, `expo-ui` |
| 5 | Persist data | [`app-storage`](skills/disciplines/app-storage/SKILL.md) | `save-systems` | `expo-data-fetching` |
| 6 | Optimize performance | [`app-performance`](skills/disciplines/app-performance/SKILL.md) | `performance-optimization` | `eas-observe`, `expo-upgrade` |
| 7 | Automate testing | [`app-testing`](skills/workflows/app-testing/SKILL.md) | automated tests | `eas-simulator`, `eas-workflows` |
| 8 | Prepare the release build | [`app-release-prep`](skills/workflows/app-release-prep/SKILL.md) | packaging | `eas-app-stores`, `eas-update` |
| 9 | Launch in the stores | [`app-store-launch`](skills/workflows/app-store-launch/SKILL.md) | `steam-publish` / `itch-publish` | `eas-app-stores`, `eas-update-insights` |
| - | Pick the stage | [`app-flow`](skills/flow/app-flow/SKILL.md) | `router` | `expo-overview` |

Stages are a default order, not a gate: a slow list needs only stage 6, a bug fix only stage 7.

## Skills

| Skill | What it delivers | Bundled check |
|-------|------------------|---------------|
| `app-flow` | Detects the project stage from files and names the stage skill plus the official skills to read with it | none |
| `app-docs` | One-page `PRODUCT.md`, feature index, short specs with routes, data and permissions | `scripts/check_docs.py` (index, status and link checker) |
| `app-prototype` | One-question throwaway on Expo Go with mock data, device test, keep, kill or retune | verify list in the skill |
| `app-assets` | Style brief, deterministic normalization, icon, adaptive icon, splash, notification icon, screenshots | `scripts/check_app_assets.py` (sizes, alpha, missing files) |
| `app-polish` | Feel budget, five data states, haptics and feedback map, accessibility, grep audit | grep audit in the skill |
| `app-storage` | Store per data type, SQLite `user_version` migrations, versioned blobs, reinstall and backup behavior | migration test recipe |
| `app-performance` | Production-like measurement, classify, fix by impact (lists, renders, images, startup, bundle) | before and after table |
| `app-testing` | Ladder: types, lint, doctor, jest-expo, route tests, bundle smoke, Maestro | `scripts/verify.sh` |
| `app-release-prep` | Identifiers, `eas.json` profiles, env and secrets, permission strings, OTA config, release-like build | `scripts/check_release_readiness.py` |
| `app-store-launch` | Review-risk audit, privacy answers, listing copy, review notes, rollout plan | evidence rows and limits in the skill |

## Install

Use the `skills` CLI or the Claude Code plugin marketplace. Replace `OWNER` with the GitHub owner
that hosts this repo.

```bash
# any agent
npx skills add OWNER/awesome-expo-agent-skills

# Claude Code
claude plugin marketplace add OWNER/awesome-expo-agent-skills
claude plugin install expo-flow@awesome-expo-agent-skills
```

Install the official plugin too:

```text
/plugin marketplace add expo/skills
/plugin install expo
```

Bundles: `expo-flow` (everything), `expo-flow-router`, `expo-flow-workflows`, `expo-flow-disciplines`.

Skill names use the `app-` prefix on purpose. The `expo-` and `eas-` prefixes belong to Expo's own
skills, and a shared prefix would collide when both sets are installed.

## How it works with the official skills

1. `expo-overview` handles Expo setup rules: agent CLI commands, SDK detection, Expo Go limits.
2. `app-flow` reads the project (`docs/`, `app/`, `eas.json`, tests) and names the stage.
3. The stage skill runs its workflow and calls the official leaf skill for any API work.
4. The stage ends with a check the agent can run (a script, a test, a grep), and, where feel or a
   device matters, a request to the user to try the build and report.

Every command that would be `npx expo <cmd>` is written as
`npx --yes @expo/agent-cli@latest <cmd>`, following `expo-overview`. EAS commands stay on
`npx --yes eas-cli@latest`.

## Repository layout

```
skills/flow/        app-flow (stage router)
skills/workflows/   app-docs, app-prototype, app-testing, app-release-prep, app-store-launch
skills/disciplines/ app-assets, app-polish, app-storage, app-performance
scripts/            validate-skills.py, run-trigger-evals.py
evals/              triggers.json (45 prompts) and how to score them
.claude-plugin/     marketplace.json
```

Each skill is `SKILL.md` plus optional `references/`, `scripts/` and `agents/openai.yaml`.

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md). Validate before a pull request:

```bash
python scripts/validate-skills.py --strict
python scripts/run-trigger-evals.py --check
```

Trigger evals (`evals/`) can also be scored with a judge model against these skills plus the official ones.

## License

[MIT](LICENSE)
