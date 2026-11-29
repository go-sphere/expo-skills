# Contributing

## Principles

- **Process, not APIs.** A skill here says what to do in which order and how to know it is done. If the
  content is an Expo API or setup rule, it belongs to the official `expo-*` / `eas-*` skills: link to
  them instead of copying.
- **One job per skill**, with a "Not for" clause in the description that names the neighbour that owns
  the nearby work.
- **Every workflow ends with a check the agent can run** (script, test, grep, build log), or says
  "ask the user to try it on a device and report".
- **Do not pin what goes stale.** SDK numbers, store limits and policies go in "Version notes" with a date,
  and tell the agent to read the docs for the project's SDK.

## Skill format

- Directory name equals frontmatter `name`; only `name` and `description` in the frontmatter.
- Description: at most 1024 characters, aim for 300 to 700, third person, what it does and when, ending
  with "Not for ... (use other-skill)". No angle brackets.
- Body under 500 lines with the sections: When to use, Workflow, Gotchas (symptom, cause, fix), Related skills,
  Version notes. Move depth to `references/` and link each reference from `SKILL.md`.
- Scripts: stdlib only, read-only, no network, `--help`, exit 0 clean, 1 errors, 2 wrong target.
- Add `agents/openai.yaml` (`display_name`, `short_description` of 25 to 64 characters, `default_prompt` that mentions `$skill-name`).
- Use `npx --yes @expo/agent-cli@latest <cmd>` for Expo CLI commands and `npx --yes eas-cli@latest <cmd>` for EAS.

## Adding a skill

1. Create `skills/<category>/<name>/SKILL.md` (use the `app-` prefix; never `expo-` or `eas-`).
2. Add it to the `expo-flow` bundle and its category bundle in `.claude-plugin/marketplace.json`.
3. Add it to the README tables and to the flow table in `skills/flow/app-flow/SKILL.md`.
4. Add 3 should and 1 near-miss prompt to `evals/triggers.json` (see `evals/README.md`).
5. Run `python scripts/validate-skills.py --strict` and `python scripts/run-trigger-evals.py --check`.
