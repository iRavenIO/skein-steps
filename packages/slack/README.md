<picture>
  <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/iRavenIO/skein-steps/main/docs/logo/skein-white.svg">
  <img src="https://raw.githubusercontent.com/iRavenIO/skein-steps/main/docs/logo/skein-ink.svg" alt="Skein" width="168">
</picture>

# skein-steps-slack

Steps for [Skein](https://github.com/iRavenIO/Skein) that send messages and files to Slack, and read a channel.

```skein
FLOW: Say that the report is ready

  THEN The report is ready. is posted to the channel {input.channel}
    AS [message]
  RETURN {message.ts}
```

```text
$ skein run flows/report.skein --input channel=C123ABC456 --driver slack=skein_drivers_slack:ScriptedSlack
flows/report.skein  1 line

ok       line 3  The report is ready. is posted to the                     1.1 s
                 channel {input.channel}

passed   1 line in 1.1 s
         returned value: "1503435956.000247"
         metrics: driver_calls 1
         see it with: skein show 20261225-054716-d45e
```

This run posts nothing: `ScriptedSlack` is a fake with recorded answers. Without `--driver`, and with a token ([Settings](#settings)), the same flow posts the message.

## The files of this flow

`skein.toml` names the package and the driver:

```toml
[use]
steps = ["skein-steps-slack"]

[drivers.slack]
use = "skein_drivers_slack:SlackApi"
```

## Install

```console
uv add skein-steps-slack    # or: pip install skein-steps-slack
```

It brings the `slack` driver ([skein-drivers](https://github.com/iRavenIO/skein-drivers/blob/main/docs/slack.md)).

## Settings

The token of your Slack app comes from the environment: `SKEIN_DRIVERS__SLACK__TOKEN`. The app must be a member of the channel, and needs the scopes `chat:write` (messages), `files:write` (files) and `channels:history` (reading a public channel).

The steps have no settings of their own. These are the settings of the [slack driver](https://github.com/iRavenIO/skein-drivers/blob/main/docs/slack.md), in `config/drivers/slack.yaml`:

| Setting | Default | What it is |
|---|---|---|
| `token` | none, needed | the secret, from the environment |
| `base_url` | `https://slack.com/api` | the address of the Web API |
| `auth` | `bearer` | how the token is sent |
| `timeout` | `30` | seconds without an answer before a request stops |
| `ca_file` | none | a file with the certificates to trust |
| `client_certificate` | none | a certificate for the client |
| `client_key` | none | its key |
| `max_answer_mb` | `64` | the largest answer, in MB |
| `user_agent` | `skein-drivers-slack/<version>` | the name that the service sees |
| `page_size` | `200` | entries in one page of a list |
| `max_pages` | `100` | the most pages of one list |

## The steps

| Step | Line | Safe to repeat |
|---|---|---|
| [`post_message`](https://github.com/iRavenIO/skein-steps/blob/main/wiki/step-post_message.md) | `THEN {text} is posted to the channel {channel}` | no |
| [`reply_to_message`](https://github.com/iRavenIO/skein-steps/blob/main/wiki/step-reply_to_message.md) | `THEN {text} is posted as a reply to {message:json}` | no |
| [`upload_file`](https://github.com/iRavenIO/skein-steps/blob/main/wiki/step-upload_file.md) | `THEN the file {file:file} is uploaded to the channel {channel}` | no |
| [`read_messages`](https://github.com/iRavenIO/skein-steps/blob/main/wiki/step-read_messages.md) | `GIVEN the messages of the channel {channel} since {time}` | yes |

What each step does:

- `post_message`: Post a message to a channel of Slack. It is never repeated, because that would post it twice. Gives `ts`, `channel`, `message`.
- `reply_to_message`: Post a reply in the thread of a message. A reply to a reply goes to the same thread. It is never repeated, because that would post it twice. Gives `ts`, `channel`, `message`.
- `upload_file`: Upload a file to Slack and show it in a channel. It is never repeated, because that would show it twice. Gives `id`.
- `read_messages`: Read the messages of a channel after a time, as a file of JSON lines, the oldest first. The replies in a thread are not among them. Gives `file`, `count`.

A flow that a schedule can start again and again. Each message gets one reply:

```skein
FLOW: Confirm each question

  GIVEN the messages of the channel {config.channel} since {input.since}
    AS [read]
  RUN the reply to each of them [Reply]

  SCENARIO OUTLINE: Reply
    THEN We got your question. is posted as a reply to {message}
      AS [answer]
      ONCE for the message {message.ts}

    PER [message] IN {read.file}
```

A channel is an id such as `C123ABC456`, not a name. What the steps give and refuse: [docs/steps.md](https://github.com/iRavenIO/skein-steps/blob/main/docs/steps.md#skein-steps-slack). What happens when nobody knows whether a message arrived: [Send something once](https://github.com/iRavenIO/skein-steps/blob/main/docs/steps.md#send-something-once).

## Limits

- A channel is an id, not a name.
- `&`, `<` and `>` are shown as they are, so a line cannot mention a person or give a link a name.
- Slack cuts a text at 40,000 characters. Upload a long text as a file.
- `read_messages` leaves out the replies in threads.
- No step has a natural key: give `ONCE` a value.

## Faults

| What you see | What to do |
|---|---|
| `not_in_channel` | Add the app to the channel. |
| `missing_scope` | Give the app the scope and install it again. |
| `'<value>' is no time: ...` | Write a date, a time in ISO 8601 or the `ts` of a message. |
| `` a message to reply to has the texts `channel` and `ts` `` | Give the output `message` of a line that posted, or a row of `read_messages`. |
| A line with `ONCE` fails with `interrupted`, and later runs stop there | Nobody knows whether it arrived. Look in the service. If it did not, run `skein once list`, then `skein once forget <key>`. |

## Test

From a clone of the repository:

```console
uv run pytest packages/slack -q
uv run skein lint packages/slack
```

The tests use the fake of the driver. The package was not run against a real Slack.
