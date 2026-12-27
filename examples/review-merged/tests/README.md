# `tests`

`test_review_merged.py` copies the project and runs several rounds in one run store. It covers two rounds that overlap, the time of `{last.started}`, a round without news, a review that fails and comes again, a change that the model refuses, changes that are too large, a dry run, the files of the trigger writers `crontab` and `gitlab-ci`, and the documented command.

```console
uv run pytest examples/review-merged -q
```
