<picture>
  <source media="(prefers-color-scheme: dark)" srcset="../../docs/logo/skein-white.svg">
  <img src="../../docs/logo/skein-ink.svg" alt="Skein" width="168">
</picture>

# skein-steps-email

Steps for [Skein](https://github.com/iRavenIO/Skein) that send an email, with or without files.

```skein
FLOW: Confirm a ticket

  THEN the email is sent to {input.email} with subject We got your question
    """
    Hello,

    we got your question and answer it today.
    """
    AS [mail]
  RETURN {mail.id}
```

```text
$ skein run flows/confirm.skein --input email=ada@example.com --driver email=fake:fakes/email.yaml
flows/confirm.skein  1 line

ok       line 3  the email is sent to {input.email} with subject We        0.7 s
                 got your question

passed   1 line in 0.7 s
         returned value: "<1@example.com>"
         metrics: driver_calls 1
         see it with: skein show 20261225-054637-2ee5
```

This run sends nothing: `--driver` puts a fake in the place of the mail server. Without that option, and with a mail server ([Settings](#settings)), the same flow sends the email.

## The files of this flow

`skein.toml` names the package and the driver:

```toml
[use]
steps = ["skein-steps-email"]

[drivers.email]
use = "skein_drivers_email:SmtpEmail"
```

`fakes/email.yaml` is what the fake answers:

```yaml
answers:
  send:
    id: "<1@example.com>"
```

## Install

```console
uv add "skein-steps-email @ git+https://github.com/iRavenIO/skein-steps#subdirectory=packages/email"
```

It brings the `email` driver ([skein-drivers](https://github.com/iRavenIO/skein-drivers/blob/main/docs/email.md)).

## Settings

```yaml
# config/drivers/email.yaml
host: smtp.example.com
username: support
from_address: Support <support@example.com>
```

The password comes from the environment: `SKEIN_DRIVERS__EMAIL__PASSWORD`.

## The steps

| Step | Line |
|---|---|
| [`send_email`](../../wiki/step-send_email.md) | `THEN the email {body} is sent to {to} with subject {subject}` |
| [`send_email_with_files`](../../wiki/step-send_email_with_files.md) | `THEN the email {body} is sent to {to} with subject {subject} with the files {files:files}` |
| [`send_email_text`](../../wiki/step-send_email_text.md) | `THEN the email is sent to {to} with subject {subject}`, and the message as the doc string |
| [`send_email_text_with_files`](../../wiki/step-send_email_text_with_files.md) | `THEN the email is sent to {to} with subject {subject} with the files {files:files}`, and the message as the doc string |

No step here is safe to repeat: each has one attempt, and a dry run sends nothing.

With `ONCE`, a second run sends nothing either:

```skein
FLOW: Confirm a ticket once

  THEN the email is sent to {input.email} with subject We got your question
    """
    Hello,

    we got your question about {input.subject}.
    """
    AS [mail]
    ONCE for this address and subject
  RETURN {mail.id}
```

`ONCE` without a value means once for the address and the subject; give it a value, such as `ONCE for the ticket {ticket.id}`, when one person can get the same subject twice.

What the steps give and refuse: [docs/steps.md](../../docs/steps.md#skein-steps-email). What happens when nobody knows whether a message went out: [Send something once](../../docs/steps.md#send-something-once).

## Test

```console
uv run pytest packages/email -q
uv run skein lint packages/email
```

The tests use the fake of the driver. The package was not run against a real mail server.
