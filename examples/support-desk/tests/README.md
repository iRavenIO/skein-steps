# `tests`

`test_support_desk.py` copies the project and runs the flow with a mail server, a GitLab and a Slack that only keep what they got. It covers the ten tickets, the two ways to a person, a ticket that was mailed before, a second run, a dry run, a mail whose fate is unknown, a summary that Slack does not take, a run that fails, and the documented command.

```console
uv run pytest examples/support-desk -q
```
