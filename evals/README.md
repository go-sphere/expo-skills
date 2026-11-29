# Trigger evals

`evals/triggers.json` holds realistic requests. Each says which skill should be picked from its
`name` and `description` alone (`should`), which neighbour should win instead (`near-miss`), which
skills a request needs together (`combo`), or that no skill applies (`none`). The format and scoring
follow awesome-gamedev-agent-skills; official skills may appear in `expected` (names starting
`expo-` or `eas-`).

```bash
python scripts/run-trigger-evals.py --check      # offline: schema, ids, coverage (3 should + 1 near-miss per skill)
```

## Score with a judge

The judge sees this repo's skills **and the official ones**, so collisions show up. Run from an empty
folder so the judge does not load skills itself:

```bash
cd "$(mktemp -d)"
python /path/to/repo/scripts/run-trigger-evals.py --root /path/to/repo \
  --extra-skills /path/to/expo-skills/plugins/expo/skills \
  --judge-cmd "claude -p --model haiku" --jobs 6
```

`expo-overview` is loaded first by design and is ignored when scoring (`--ignore NAME` to change).
Judges vary between runs and models; compare runs of the same judge and treat a few points as noise.
Look at which skill is named in each failure rather than at the totals.

## When you add or change a skill

Add 3 should prompts and 1 near-miss prompt, plus a near-miss for the neighbour it is most likely to
steal from. When you change a description, run its prompts and its neighbours' before and after.
