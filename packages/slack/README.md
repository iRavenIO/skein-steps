<picture>
  <source media="(prefers-color-scheme: dark)" srcset="../../docs/logo/skein-white.svg">
  <img src="../../docs/logo/skein-ink.svg" alt="Skein" width="168">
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
uv add "skein-steps-slack @ git+https://github.com/iRavenIO/skein-steps#subdirectory=packages/slack"
```

It brings the `slack` driver ([skein-drivers](https://github.com/iRavenIO/skein-drivers/blob/main/docs/slack.md)).

## Settings

The token of your Slack app comes from the environment: `SKEIN_DRIVERS__SLACK__TOKEN`. The app must be a member of the channel, and needs the scopes `chat:write` (messages), `files:write` (files) and `channels:history` (reading a public channel).

## The steps

| Step | Line | Safe to repeat |
|---|---|---|
| [`post_message`](../../wiki/step-post_message.md) | `THEN {text} is posted to the channel {channel}` | no |
| [`reply_to_message`](../../wiki/step-reply_to_message.md) | `THEN {text} is posted as a reply to {message:json}` | no |
| [`upload_file`](../../wiki/step-upload_file.md) | `THEN the file {file:file} is uploaded to the channel {channel}` | no |
| [`read_messages`](../../wiki/step-read_messages.md) | `GIVEN the messages of the channel {channel} since {time}` | yes |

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

A channel is an id such as `C123ABC456`, not a name. What the steps give and refuse: [docs/steps.md](../../docs/steps.md#skein-steps-slack). What happens when nobody knows whether a message arrived: [Send something once](../../docs/steps.md#send-something-once).

## Test

```console
uv run pytest packages/slack -q
uv run skein lint packages/slack
```

The tests use the fake of the driver. The package was not run against a real Slack.
