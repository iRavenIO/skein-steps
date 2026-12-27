# `flows`

`review-merged.skein` is one round: it lists what was merged in `{config.project}` since the last round, and runs the scenario `Review` for each merge request. It takes no inputs, because a schedule gives none, and returns how many merge requests it found.

[How nothing is missed or done twice](../README.md#how-nothing-is-missed-or-done-twice).
