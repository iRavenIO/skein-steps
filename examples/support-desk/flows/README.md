# `flows`

`answer-tickets.skein` answers every ticket of `--input tickets=<file>` and returns the file `rows.jsonl`: one row per ticket, with the id of the mail or the address of the issue. A ticket that failed has the row `null`.

| Scenario | What it does |
|---|---|
| the first lines | index the help pages, answer the tickets, tell the team |
| `Answer ticket` | one pass per ticket: label, passages, answer, check, mail |
| `Escalate` | opens an issue for a person |
| `Report failure` | tells the team that the run failed |

[What each line shows](../README.md#what-the-flow-shows).
