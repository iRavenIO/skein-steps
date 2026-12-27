<picture>
  <source media="(prefers-color-scheme: dark)" srcset="../../docs/logo/skein-white.svg">
  <img src="../../docs/logo/skein-ink.svg" alt="Skein" width="168">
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
uv add "skein-steps-http @ git+https://github.com/iRavenIO/skein-steps#subdirectory=packages/http"
```

It brings the `http` driver ([skein-drivers](https://github.com/iRavenIO/skein-drivers/blob/main/docs/http.md)).

## Settings

```yaml
# config/drivers/http.yaml
base_url: https://api.example.com/v1
```

The token of the service comes from the environment: `SKEIN_DRIVERS__HTTP__TOKEN`. For a service without one, say `auth: none`.

## The steps

| Step | Line | Safe to repeat |
|---|---|---|
| [`get_response`](../../wiki/step-get_response.md) | `GIVEN the response of GET {url}` | yes |
| [`send_post`](../../wiki/step-send_post.md) | `WHEN {body:any} is sent with POST to {url}` | no |
| [`send_put`](../../wiki/step-send_put.md) | `WHEN {body:any} is sent with PUT to {url}` | yes |
| [`send_patch`](../../wiki/step-send_patch.md) | `WHEN {body:any} is sent with PATCH to {url}` | no |
| [`send_delete`](../../wiki/step-send_delete.md) | `WHEN {body:any} is sent with DELETE to {url}` | yes |
| [`delete_address`](../../wiki/step-delete_address.md) | `WHEN a DELETE is sent to {url}` | yes |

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

What the steps give and refuse: [docs/steps.md](../../docs/steps.md#skein-steps-http). What happens when the answer to a `POST` is lost: [Send something once](../../docs/steps.md#send-something-once).

## Test

```console
uv run pytest packages/http -q
uv run skein lint packages/http
```

The tests use the fake of the driver. The package was not run against a real service.
