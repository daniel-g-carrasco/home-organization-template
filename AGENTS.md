# Working in this repository

A reusable model for organising a home folder: three roots (`~/data`, `~/dev`,
`~/scratch`), data organised by object, sync pairs per domain. Start from
`docs/target-layout.md`.

## Rules

- **Generic content only.** No personal names, employers, clients, towns, tax
  codes or account names: this repository is public. Use neutral examples
  (`banks/main-bank`, `vehicles/family-car`).
- **Dry run, apply, verify.** A script that moves files prints its plan without
  arguments and acts only with `--apply`.
- **`~/scratch` is never a parking place.** Moving the only copy of a file
  there is deleting it with a delay.
- **No secrets in `~/data`**, and none in this repository.
- Keep `llm/skills/home-layout/SKILL.md` in step with `docs/target-layout.md`:
  it is the short version an AI assistant reads.
- Commits in English, no AI attribution lines, no em dash.
