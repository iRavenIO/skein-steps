# `steps`

The steps that belong to this project only. One step per file.

| File | Line |
|---|---|
| [answer.py](answer.py) | `WHEN the answer to {text} is written from {passages:file}`: a model writes the mail. The tone and what it may promise are here. |
| [post_summary.py](post_summary.py) | `THEN the summary of {rows:file} is posted to the channel {channel}`: counts mails, issues and failed tickets, and posts one sentence to Slack. |
