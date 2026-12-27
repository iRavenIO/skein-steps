<picture>
  <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/iRavenIO/skein-steps/main/docs/logo/skein-white.svg">
  <img src="https://raw.githubusercontent.com/iRavenIO/skein-steps/main/docs/logo/skein-ink.svg" alt="Skein" width="168">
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
uv add skein-steps-email    # or: pip install skein-steps-email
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

The steps have no settings of their own. These are the settings of the [email driver](https://github.com/iRavenIO/skein-drivers/blob/main/docs/email.md), in `config/drivers/email.yaml`:

| Setting | Default | What it is |
|---|---|---|
| `host` | none, needed | the mail server |
| `port` | none | 587 for `starttls`, 465 for `tls`, 25 for `none` |
| `username` | empty | the name for the login; empty means no login |
| `password` | none | the secret, from the environment; needed with a `username` |
| `from_address` | none, needed | the sender |
| `security` | `starttls` | `starttls`, `tls` or `none` |
| `timeout` | `30` | seconds without an answer before the driver stops |

## The steps

| Step | Line |
|---|---|
| [`send_email`](https://github.com/iRavenIO/skein-steps/blob/main/wiki/step-send_email.md) | `THEN the email {body} is sent to {to} with subject {subject}` |
| [`send_email_with_files`](https://github.com/iRavenIO/skein-steps/blob/main/wiki/step-send_email_with_files.md) | `THEN the email {body} is sent to {to} with subject {subject} with the files {files:files}` |
| [`send_email_text`](https://github.com/iRavenIO/skein-steps/blob/main/wiki/step-send_email_text.md) | `THEN the email is sent to {to} with subject {subject}`, and the message as the doc string |
| [`send_email_text_with_files`](https://github.com/iRavenIO/skein-steps/blob/main/wiki/step-send_email_text_with_files.md) | `THEN the email is sent to {to} with subject {subject} with the files {files:files}`, and the message as the doc string |

What each step does:

- `send_email`: Send a message to one address. The id is the one the mail server took, not a proof that the message arrived. Gives `id`.
- `send_email_with_files`: Send a message with files to one address. Gives `id`.
- `send_email_text`: Send the doc string of the line as a message to one address. Gives `id`.
- `send_email_text_with_files`: Send the doc string of the line as a message, with files, to one address. Gives `id`.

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

What the steps give and refuse: [docs/steps.md](https://github.com/iRavenIO/skein-steps/blob/main/docs/steps.md#skein-steps-email). What happens when nobody knows whether a message went out: [Send something once](https://github.com/iRavenIO/skein-steps/blob/main/docs/steps.md#send-something-once).

## Limits

- One line sends to one address. For several people, run an outline over the addresses.
- `id` says that the mail server took the message, not that it arrived.
- The steps send plain text, without copies or HTML.

## Faults

| What you see | What to do |
|---|---|
| `the message has no text: write it in the line or as its doc string` | Write the message. |
| `there is no file to attach` | The glob or list of `with the files` is empty. |
| The driver refuses the address | Give one address per line. |
| The login fails | Set `username` and `SKEIN_DRIVERS__EMAIL__PASSWORD`. |
| A line with `ONCE` fails with `interrupted`, and later runs stop there | Nobody knows whether it arrived. Look in the service. If it did not, run `skein once list`, then `skein once forget <key>`. |

## Test

From a clone of the repository:

```console
uv run pytest packages/email -q
uv run skein lint packages/email
```

The tests use the fake of the driver. The package was not run against a real mail server.
