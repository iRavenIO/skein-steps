## What this changes

<!-- Which steps, and the feature lines they make possible. -->

## Checklist

- [ ] One step per file, created with `scripts/new.py` and registered in `skein.steps`.
- [ ] The pattern reads as a sentence; no existing step in `skein catalog` already does this.
- [ ] Description, a description per parameter, typed outputs, at least one example line.
- [ ] `drivers` lists exactly the capabilities called; `dry_outputs` set when a dry run skips the step.
- [ ] Large files are streamed, not returned as outputs.
- [ ] Tests on fakes for each outcome and one feature test; no network outside tests marked `live`.
- [ ] `uv run skein docs packages/* --out wiki/` was run; the wiki and `STEPS.md` diffs are in this PR.
- [ ] `make check` passes.
- [ ] No change to an existing pattern, output or code. If there is one, it is explained here and needs a new major version.
