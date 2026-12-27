<picture>
  <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/iRavenIO/skein-steps/main/docs/logo/skein-white.svg">
  <img src="https://raw.githubusercontent.com/iRavenIO/skein-steps/main/docs/logo/skein-ink.svg" alt="Skein" width="168">
</picture>

# skein-steps-http

Steps for [Skein](https://github.com/iRavenIO/Skein) that call any REST API, for a service that has no step package of its own.

```skein
FLOW: Read a note

  GIVEN the response of GET /notes/{input.id}
    AS [note]
  RETURN {note.json.title}
```

```text
$ skein run flows/note.skein --input id=7 --driver http=fake:fakes/http.yaml
flows/note.skein  1 line

ok       line 3  the response of GET /notes/{input.id}                     1.1 s
         answered

passed   1 line in 1.1 s
         returned value: "Buy milk"
         metrics: driver_calls 1
         see it with: skein show 20261225-054659-364e
```

This run asks no service: `--driver` puts a fake in its place. Without that option, and with the address of an API ([Settings](#settings)), the same flow asks that API.

## The files of this flow

`skein.toml` names the package and the driver:

```toml
[use]
steps = ["skein-steps-http"]

[drivers.http]
use = "skein_drivers_http:HttpApi"
```

`fakes/http.yaml` is what the fake answers:

```yaml
answers:
  get:
    status: 200
    headers: {}
    body: {id: 7, title: Buy milk}
```

## Install

```console
uv add skein-steps-http    # or: pip install skein-steps-http
```

It brings the `http` driver ([skein-drivers](https://github.com/iRavenIO/skein-drivers/blob/main/docs/http.md)).

## Settings

```yaml
# config/drivers/http.yaml
base_url: https://api.example.com/v1
```

The token of the service comes from the environment: `SKEIN_DRIVERS__HTTP__TOKEN`. For a service without one, say `auth: none`.

The steps have no settings of their own. These are the settings of the [http driver](https://github.com/iRavenIO/skein-drivers/blob/main/docs/http.md), in `config/drivers/http.yaml`:

| Setting | Default | What it is |
|---|---|---|
| `base_url` | none, needed | the address of the API |
| `token` | none | the secret, from the environment; needed unless `auth` is `none` |
| `auth` | `bearer` | `bearer`, `basic`, `header:<name>` or `none` |
| `allowed_hosts` | `[]` | more hosts that may be asked than the one of `base_url` |
| `timeout` | `30` | seconds without an answer before a request stops |
| `ca_file` | none | a file with the certificates to trust |
| `client_certificate` | none | a certificate for the client |
| `client_key` | none | its key |
| `max_answer_mb` | `64` | the largest answer, in MB |
| `user_agent` | `skein-drivers-http/<version>` | the name that the service sees |

## The steps

| Step | Line | Safe to repeat |
|---|---|---|
| [`get_response`](https://github.com/iRavenIO/skein-steps/blob/main/wiki/step-get_response.md) | `GIVEN the response of GET {url}` | yes |
| [`send_post`](https://github.com/iRavenIO/skein-steps/blob/main/wiki/step-send_post.md) | `WHEN {body:any} is sent with POST to {url}` | no |
| [`send_put`](https://github.com/iRavenIO/skein-steps/blob/main/wiki/step-send_put.md) | `WHEN {body:any} is sent with PUT to {url}` | yes |
| [`send_patch`](https://github.com/iRavenIO/skein-steps/blob/main/wiki/step-send_patch.md) | `WHEN {body:any} is sent with PATCH to {url}` | no |
| [`send_delete`](https://github.com/iRavenIO/skein-steps/blob/main/wiki/step-send_delete.md) | `WHEN {body:any} is sent with DELETE to {url}` | yes |
| [`delete_address`](https://github.com/iRavenIO/skein-steps/blob/main/wiki/step-delete_address.md) | `WHEN a DELETE is sent to {url}` | yes |

What each step does:

- `get_response`: Read an address of a REST API. An answer above 64 KiB, or one that is neither JSON nor text, is only in the file. A doc string holds headers, as YAML. Gives `status`, `body`, `json`, `file`, `only_in_file`.
- `send_post`: Send a value to an address of a REST API with POST. It is never repeated, because sending it twice can do the thing twice. A doc string holds headers, as YAML. Gives `status`, `body`, `json`, `file`, `only_in_file`.
- `send_put`: Put a value at an address of a REST API, in place of what is there. A doc string holds headers, as YAML. Gives `status`, `body`, `json`, `file`, `only_in_file`.
- `send_patch`: Change a part of what is at an address of a REST API. It is never repeated, because sending it twice can do the thing twice. A doc string holds headers, as YAML. Gives `status`, `body`, `json`, `file`, `only_in_file`.
- `send_delete`: Delete at an address of a REST API that takes a body with DELETE. Without a body, the line is `WHEN a DELETE is sent to {url}`. A doc string holds headers, as YAML. Gives `status`, `body`, `json`, `file`, `only_in_file`.
- `delete_address`: Delete what is at an address of a REST API, without a body. A doc string holds headers, as YAML. Gives `status`, `body`, `json`, `file`, `only_in_file`.

With `ONCE`, a second run sends nothing:

```skein
FLOW: Save a note once

  WHEN {input.note} is sent with POST to /notes
    AS [saved]
    ONCE for the note {input.id}
  RETURN {saved.body}
```

Every step gives `status`, `body` (the answer as text), `json` (the answer as data), `file` (the whole answer) and `only_in_file`. A doc string holds headers, as YAML:

```skein
FLOW: Change a note that nobody else changed

  GIVEN the response of GET /notes/{input.id}
    AS [note]
  WHEN {input.change} is sent with PATCH to /notes/{input.id}
    """
    If-Match: "{note.json.version}"
    """
    AS [changed]
    ONCE for the change {input.change_id}
  RETURN {changed.status}
```

What the steps give and refuse: [docs/steps.md](https://github.com/iRavenIO/skein-steps/blob/main/docs/steps.md#skein-steps-http). What happens when the answer to a `POST` is lost: [Send something once](https://github.com/iRavenIO/skein-steps/blob/main/docs/steps.md#send-something-once).

## Limits

- `body` and `json` are empty for an answer above 64 KiB or one that is no text; `file` has it.
- A file cannot be sent as a body.
- A reference in a doc string is filled in before the headers are read, so a text with a line break can add a header. Do not put a text from outside there.
- No step has a natural key: give `ONCE` a value.

## Faults

| What you see | What to do |
|---|---|
| `the headers are not YAML: ...` | Write one `Name: value` per line in the doc string. |
| `the body cannot be sent as JSON: ...` | Send a value that JSON can hold. |
| The line fails with an answer of 400 or above | Check the address, the token and `auth`. |
| The driver refuses the host | Add it to `allowed_hosts`. |
| A line with `ONCE` fails with `interrupted`, and later runs stop there | Nobody knows whether it arrived. Look in the service. If it did not, run `skein once list`, then `skein once forget <key>`. |

## Test

From a clone of the repository:

```console
uv run pytest packages/http -q
uv run skein lint packages/http
```

The tests use the fake of the driver. The package was not run against a real service.
