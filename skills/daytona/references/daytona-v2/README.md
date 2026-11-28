# Daytona v2

## What is Daytona v2

Daytona provides sandboxes for agents: hardware-isolated virtual machines, each with its own kernel, filesystem, network stack, and allocated CPU, RAM, and disk. Linux Firecracker microVMs are the default. The platform also documents Windows, macOS, and GPU runtimes; availability depends on the organization, region, and plan. A running sandbox exposes a toolbox for code and command execution, sessions, file system and git operations, and computer use.

Every sandbox belongs to a **project**. A project API key reaches only the sandboxes, images, snapshots, volumes, and secrets of its own project.

**Scope:** This guide covers Daytona v2 (`app.daytona.com`, `api.daytona.com`) and SDK 2.x. Python and TypeScript share a root client with `.v2` and `.v0` namespaces. Go uses a separate v2 module.

## Using v0 from the v2 SDK

Send new Python and TypeScript operations through `daytona.v2`. Use `daytona.v0` only for existing v0 integrations; Python needs `pip install "daytona[v0-sdk]>=2,<3"`. Import root clients from `daytona` or `@daytona/sdk`. Import v2 types from `daytona.v2` or `@daytona/sdk/v2`, and v0 types from `daytona.v0` or `@daytona/sdk/v0`.

An [SDK 0.x → 2.x upgrade](../daytona-v0/python-sdk/upgrade-to-v2.md) keeps workloads on `.v0`; it does not move resources or change platform behavior. For workload changes, compare the public [method migration reference](https://github.com/daytona/clients/blob/main/upgrade/MIGRATION.md). For organization resources and archived sandbox imports, see [migrate-from-v0.md](./platform/migrate-from-v0.md).

## Before You Start

1. **SDK installed?** Use `pip install "daytona>=2,<3"` (Python 3.10+) or `npm install @daytona/sdk@2` (Node.js 22.15+). A Python or TypeScript `0.x` package targets v0. See [Go installation](#sdk-essentials-go) for its separate module.
2. **API key loaded?** Set `DAYTONA_API_KEY` in the process environment before creating the client. Native v2 clients do not load `.env` files. Load one explicitly with Python's `python-dotenv` or Node's `--env-file=.env`; see [authentication](./python-sdk/authentication.md). Create keys at [Daytona Dashboard > API Keys](https://app.daytona.com/dashboard/keys).
3. **Permissions granted?** Creating sandboxes and using their toolbox require `write:sandboxes`. Cleanup separately requires `delete:sandboxes`; write does not grant delete. Image, snapshot, and volume operations need their own [scopes](./python-sdk/api-keys.md#scopes).

Native v2 defaults to `https://api.daytona.com`. Set `DAYTONA_V2_API_URL` before client creation only when selecting another v2 endpoint. SDK 2.x ignores `DAYTONA_API_URL` for routing; it is not a v2 override. Pass the region per create, not in root client configuration. See the current [Python](https://www.daytona.com/docs/python-sdk.md#configure-the-client), [TypeScript](https://www.daytona.com/docs/typescript-sdk.md), and [Go](https://www.daytona.com/docs/go-sdk.md#configure-the-client) configuration docs.

## Sandbox Lifetime

Linux sandboxes are **ephemeral by default**: their lifecycle timeout deletes them, and they cannot stop/start or pause/resume. Choose persistence at creation with Python `daytona.v2.create(persistent=True)` or TypeScript `daytona.v2.create({ persistent: true })`; it cannot be enabled later.

| Persistent Linux action | Preserves | Behavior |
|---|---|---|
| Stop, then start | Disk | New boot; running processes and memory are lost |
| Pause, then resume | Disk, processes, and memory | Continues the saved boot; reconnect external clients as needed |
| Delete | Independently stored images, snapshots, and volumes | Permanently discards the sandbox's writable disk and memory |

Persistence is not a backup. Attached volumes prevent Linux pause, fork, and memory snapshots; use stop/start instead. Linux supports disk and bucket volumes, macOS supports disk volumes only, and Windows/GPU sandboxes do not attach volumes. See [persistence.md](./python-sdk/persistence.md) and [volumes.md](./python-sdk/volumes.md).

The wall-clock lifetime starts when a sandbox runs and restarts on start/resume; activity does not extend it. Python and TypeScript v2 lifecycle values use **seconds**, not legacy v0 auto-stop minutes. A per-create policy overrides the project's lifecycle default; otherwise the platform default is 300 seconds, bounded by the organization's maximum. The default action deletes ephemeral Linux sandboxes and pauses persistent Linux sandboxes. Set the intended action explicitly, especially when attaching volumes.

The usual lifetime maximum is 86,400 seconds, but effective organization/plan policy governs it. Over-limit requests are refused, not silently shortened. Idle policy is separate. Daytona v2 has **no archive state and no delete-after-stop timer**. Inspect the effective policy and current [lifecycle defaults](./python-sdk/projects.md#lifecycle-defaults) rather than copying v0 timers.

This self-contained example creates a persistent Linux sandbox, stops and starts it, then deletes **only that sandbox**:

```python
from daytona import Daytona

with Daytona() as daytona:
    sandbox = daytona.v2.create(
        persistent=True,
        lifecycle_policy={"timeout_seconds": 3600, "on_timeout": "stop"},
    )
    try:
        sandbox.wait(until="started", timeout=120)
        sandbox.stop()
        sandbox.start()
    finally:
        sandbox.delete()
```

To retain a workspace across application runs, save its ID and delete it only when finished. Closing a root client releases connections; it does **not** stop or delete sandboxes. Current [billing docs](https://www.daytona.com/docs/billing.md#sandbox-billing) and the [pricing FAQ](https://www.daytona.com/pricing) disagree on retained stopped/paused state charges. Confirm the applicable metering before quoting those costs; independently retained volumes, images, and snapshots need separate cleanup.

## SDK Essentials: Python

### Create a client and a sandbox

```python
from daytona import Daytona
from daytona.v2 import Resources

# Reads DAYTONA_API_KEY; exiting closes connections, not the sandbox
with Daytona() as daytona:
    sandbox = daytona.v2.create(
        name="my-sandbox",
        resources=Resources(cpu=1, memory=2, disk=20),  # cores, GiB, GiB
        lifecycle_policy={"timeout_seconds": 3600, "on_timeout": "delete"},
    )
    print(sandbox.id, sandbox.state)
```

`create()` waits up to `wait_seconds` (default `60`) for the sandbox to start. If the sandbox has not started in time, or fails, `create()` returns it without raising. Check `sandbox.state` (`started` when ready) or call `sandbox.wait(until="started", timeout=60)`.

For async code, use `AsyncDaytona` with `async with` and `await` every call.

The following Python fragments assume an open `daytona` root client and a `started` sandbox. Run them inside its `with` block. A sandbox handle from a closed client cannot make requests; reconnect by ID through a new client's `.v2.get(...)`.

### Run commands

```python
response = sandbox.process.run("ls -la")
print(response.exit_code, response.stdout, response.stderr, response.reason)

# Caller waits at most 30 seconds; the server kills the process tree after 60
response = sandbox.process.run("ls -la", timeout=30, execution_timeout=60)
```

`timeout` bounds the caller's wait, not execution. If it expires while the command runs, `reason` is `"timed_out"` and `exit_code` is `None`; the command continues. `execution_timeout` is the server-side deadline that kills the process tree; omitted or `0` means none. Results also expose `output` and `logs`. TypeScript uses `timeoutSeconds`, `executionTimeoutSeconds`, and `exitCode`.

A transport failure during command submission does not prove the command failed to start. Do not blindly replay non-idempotent commands. Reconcile process state or application-side effects first; use a saved process handle when one is available. See [process execution](./python-sdk/process-execution.md).

### Run code

```python
response = sandbox.run_code('print("Hello World")')
print(response.logs.stdout)
if response.error:
    print(response.error.name, response.error.value)
```

`run_code` runs Python (default), TypeScript, or JavaScript through a language kernel. Runs without a context share one kernel per language, so variables persist between runs. Pass `isolated=True` for a run with no shared state, or create an interpreter context with `sandbox.interpreter.create_context(language="python")` for per-user state. See [code-execution.md](./python-sdk/code-execution.md).

### File operations

```python
sandbox.fs.write_text("/tmp/data.txt", "Hello, Daytona!")
print(sandbox.fs.read_text("/tmp/data.txt"))

files = sandbox.fs.list("/tmp")
for f in files.items:
    print(f.name, f.is_dir, f.size)

# Stream large files between local disk and the sandbox
sandbox.fs.upload_file("local.csv", "/tmp/data.csv")
sandbox.fs.download_file("/tmp/result.bin", "result.bin")
```

These are scratch paths, not an assumed image workspace. Choose persistent storage for files that must survive deletion.

### Delete

```python
sandbox.delete()

# Or by ID, without fetching the sandbox first
daytona.v2.delete("{sandboxId}")
```

### Find existing sandboxes

```python
sandbox = daytona.v2.get("{sandboxId}")          # reads the control plane, always current
found = daytona.v2.find_by_name("my-sandbox")    # list, newest first; reads the search index
for sandbox in daytona.v2.iter():                # every sandbox in the project
    print(sandbox.id, sandbox.name, sandbox.state)
```

Search and `find_by_name` read an eventually consistent index: a sandbox created 2 to 3 seconds ago can be missing. Use `get` or an unfiltered `list` to read your own writes.

For the full Python SDK, see [python-sdk/README.md](./python-sdk/README.md).

## SDK Essentials: TypeScript

The TypeScript SDK (`@daytona/sdk`) mirrors the Python API with camelCase names. Resource types, builders, and errors for v2 are imported from `@daytona/sdk/v2`.

```typescript
import { Daytona } from '@daytona/sdk'

const daytona = new Daytona()
try {
  const sandbox = await daytona.v2.create({
    lifecyclePolicy: { timeoutSeconds: 3600, onTimeout: 'delete' },
  })
  try {
    if (sandbox.state !== 'started') {
      throw new Error(`Sandbox is not ready: ${sandbox.state}`)
    }

    const run = await sandbox.process.run('ls -la', {
      timeoutSeconds: 30,
      executionTimeoutSeconds: 60,
    })
    console.log(run.exitCode, run.stdout, run.stderr, run.reason)

    const code = await sandbox.runCode('print("Hello World")')
    console.log(code.logs.stdout)

    await sandbox.fs.writeText('/tmp/data.txt', 'Hello, Daytona!')
    console.log(await sandbox.fs.readText('/tmp/data.txt'))
  } finally {
    await sandbox.delete() // Deletes only this example's sandbox
  }
} finally {
  await daytona.close() // Releases connections even if sandbox cleanup fails
}
```

Examples use top-level `await`, which needs an ES module project (`npm pkg set type=module`). For the full TypeScript SDK, see [typescript-sdk/README.md](./typescript-sdk/README.md).

## SDK Essentials: Go

Use Go 1.26+ and install `go get go.daytona.com/sdk/v2@latest`. Import `go.daytona.com/sdk/v2`; its package name is `daytona`. This v2-only module calls methods directly on its client, without `.v0` or `.v2` namespaces. The legacy `github.com/daytona/clients/sdk-go` module targets v0, not v2.

Use the current official [Go SDK guide](https://www.daytona.com/docs/go-sdk.md), [client reference](https://www.daytona.com/docs/go-sdk/daytona.md), and [sandbox reference](https://www.daytona.com/docs/go-sdk/sandbox.md). Go uses `context.Context` and `time.Duration`, rather than Python/TypeScript timeout numbers. Close the client separately from deleting its sandboxes.

## Common Patterns

These snippets are separate alternatives, not one cleanup-managed program. Reuse an open root client, and track the sandboxes and images each alternative creates for explicit cleanup.

### Custom environments

A sandbox create does not pull from a registry. It boots a registered image by name or ID, or the platform default image when none is given. Register an image first, or build one and create the sandbox in one call.

```python
from daytona.v2 import ImageBuilder

# One-off: build an anonymous image from a Dockerfile and create the sandbox from it
sandbox = daytona.v2.create_from_build(
    ImageBuilder.from_dockerfile("FROM python:3.12-slim\nRUN pip install requests\n")
)

# Reusable: build a named image declaratively, then create sandboxes from it by name
builder = (
    ImageBuilder.from_registry("python:3.12-slim")
    .pip_install("requests", "numpy>=1.26")
    .env({"LOG_LEVEL": "debug"})
    .workdir("/app")
)
image = daytona.v2.images.build(builder, name="my-env")
sandbox = daytona.v2.create("my-env")

# Registry image: pull it under a name, wait until ready, then create
image = daytona.v2.images.pull("python:3.12-slim", name="python-3.12")
while image.status not in ("ready", "failed"):
    image = daytona.v2.images.get(image.id, wait="ready")
if image.status == "failed":
    raise RuntimeError(image.error)
sandbox = daytona.v2.create("python-3.12")
```

```typescript
import { ImageBuilder } from '@daytona/sdk/v2'

const sandbox = await daytona.v2.createFromBuild(
  ImageBuilder.fromDockerfile('FROM python:3.12-slim\nRUN pip install requests\n'),
)
```

A create from an image that is not ready fails, so wait for `ready` after a pull, build, or capture. Repeat builds of the same Dockerfile and build context reuse the earlier build. See [images.md](./python-sdk/images.md).

### Capture and reuse state

| Need | Use | Captures |
|---|---|---|
| Start many sandboxes with the same files and packages | `sandbox.capture_image(name=...)`, then `daytona.v2.create(name)` | Filesystem |
| Resume running processes and memory | `sandbox.create_snapshot(name)`, then `daytona.v2.create_from_snapshot(name)` | Memory and disk |
| Keep data across sandboxes | Volumes, attached at create | Files on the volume |

A Linux memory snapshot requires a **running, resumable source**: a persistent sandbox, one restored from a memory snapshot, or one created from an image that was not captured from a sandbox. It must have **no attached volumes**. Windows and macOS do not support these Linux memory snapshots. Capture runs asynchronously; poll `daytona.v2.snapshots.get(id, wait="ready")` or `daytona.v2.images.get(id, wait="ready")` until `ready` or `failed`, and handle failure before reuse. See [snapshots.md](./python-sdk/snapshots.md).

Linux disk volumes are private filesystem copies, not immediately shared folders. Commit/pull publishes and refreshes changes; the final commit on sandbox deletion can publish asynchronously after deletion reports complete. Confirm publication before a successor depends on it. Bucket volumes instead access shared object storage directly. Deleting a sandbox leaves its volume, but deleting a managed volume is destructive, not a backup strategy. See [volumes.md](./python-sdk/volumes.md).

### Long-running processes

```python
handle = sandbox.process.start("python -m http.server 8000", tag="web")
result = handle.wait(timeout=120)   # returns with reason "timed_out" if still running
for frame in handle.logs().items:
    print(f"[{frame.channel}] {frame.data}", end="")
handle.kill()                        # SIGTERM by default
sandbox.process.kill_all(tag="web")  # stop every process started with the tag

# Persist the handle and reconnect from another worker
saved = handle.to_json()
handle = sandbox.process.connect(saved)
```

Use a session (`sandbox.process.create_session()`) when commands must share the working directory and environment. Command deadlines, caller wait budgets, and sandbox idle expiry are separate controls. Check current [idle-activity rules](https://www.daytona.com/docs/linux-sandboxes.md#timeouts); use `sandbox.reset_idle_timer()` when work does not count as activity. Resetting idle activity does not extend the wall-clock lifetime. See [process-execution.md](./python-sdk/process-execution.md) and [log-streaming.md](./python-sdk/log-streaming.md).

### Preview URLs

Sandboxes expose HTTP services on preview URLs. A port becomes a private endpoint when you first request its preview link.

- **Token-authenticated:** Python `sandbox.ports.preview_link(port)`, TypeScript `sandbox.ports.previewLink(port)`. Returns `.url` and `.token`. Send the token in the `x-daytona-preview-token` header. With a project API key, the SDK returns a **port-scoped** credential: request credentials separately for every port, and refresh expired tokens by requesting the link again.
- **Signed URL (shareable):** Python `sandbox.ports.signed_preview_link(port, expires_in_seconds=3600)`, TypeScript `sandbox.ports.signedPreviewLink(...)`. The token is embedded in the URL. The server default expiry is 60 seconds, so set it explicitly.
- **Public:** Python `sandbox.ports.expose(port, public=True)`, TypeScript `sandbox.ports.expose(...)`. No credential needed.

See [preview.md](./python-sdk/preview.md).

### Share access to one sandbox

Create a short-lived sandbox access token instead of handing out a project API key. It is limited to the operations and ports you grant, and lasts 1 hour by default and 24 hours at most.

```python
token = sandbox.create_access_token(operations=["toolbox:fs", "ssh"], ttl_seconds=900)
```

## REST API

Platform requests go to `https://api.daytona.com` with `Authorization: Bearer $DAYTONA_API_KEY`. Toolbox requests (processes, files, git, computer use) go to the sandbox's `toolbox_proxy_url` followed by the sandbox ID.

```bash
# Create a sandbox, then wait until it is running
curl 'https://api.daytona.com/sandboxes' --request POST \
  --header 'Content-Type: application/json' \
  --header "Authorization: Bearer $DAYTONA_API_KEY" --data '{}'
curl 'https://api.daytona.com/sandboxes/{sandboxId}?wait=running&timeout_ms=60000' \
  --header "Authorization: Bearer $DAYTONA_API_KEY"

# Run code through the toolbox; {toolboxProxyUrl} is toolbox_proxy_url from the sandbox response
curl '{toolboxProxyUrl}/{sandboxId}/processes?waitMs=30000&logs=text' --request POST \
  --header 'Content-Type: application/json' \
  --header "Authorization: Bearer $DAYTONA_API_KEY" \
  --data '{"kind": "code", "language": "python", "code": "print(\"Hello World\")"}'
```

The API reports detailed statuses (`running`, `failed`, `lost`) where the SDKs report states (`started`, `error`). Lists return `next_cursor`; pass it as `cursor` for the next page. Every endpoint, with its required permission: [api/README.md](./api/README.md).

## Errors

The SDK errors derive from `DaytonaError`, which carries a `code` field (for example `LIMIT_EXCEEDED`, `SESSION_NOT_FOUND`). Import the v2 error classes from `daytona.v2` (Python) or `@daytona/sdk/v2` (TypeScript).

| Error | Cause |
|---|---|
| `RequestTimeoutError` | A wait, such as `sandbox.wait()` or an image wait with `timeout`, ran out |
| `SandboxTerminalStateError` | `sandbox.wait()` saw `destroying`, `destroyed`, or `error` before the target state |
| `LimitExceededError` | Organization capacity/policy limit reached (HTTP 429, `LIMIT_EXCEEDED`); free capacity or change the named limit |
| `RateLimitError` | HTTP 429: inspect `code`; `RATE_LIMITED` is request throttling, while `OVERLOADED` is queue admission pressure |
| `BadRequestError` | Invalid arguments, sometimes raised before any request is sent |

An exception raised by code in `run_code` is not an SDK error; it is returned in `response.error`. Full lists: [python-sdk/reference/errors.md](./python-sdk/reference/errors.md), [typescript-sdk/reference/errors.md](./typescript-sdk/reference/errors.md).

For `RATE_LIMITED` and `OVERLOADED`, honor `Retry-After`/`retry_after_seconds` (TypeScript `retryAfterSeconds`) when retrying a safe operation. Authentication throttling requires fixing credentials first. `LIMIT_EXCEEDED` has no `Retry-After`; waiting alone does not raise the limit. See the current [rate-limit contract](https://www.daytona.com/docs/limits.md#rate-limit-errors).

## Limits

`cpu`, `memory`, and `disk` in `Resources` are guaranteed resources, reserved and billed as a floor. `cpu_max`, `memory_max`, and `disk_max` cap usage. CPU is in **cores**: one core is two vCPUs only where SMT is available and enabled, and one vCPU otherwise. Memory and disk use GiB. See [resource configuration](./python-sdk/linux-sandboxes.md#resources) and the current [billing units](https://www.daytona.com/docs/billing.md#sandbox-billing).

Disk defaults and minima are not reproduced here; confirm accepted values for the deployment rather than guessing from inconsistent default/minimum tables. Request the intended disk size explicitly.

### Check volatile constraints live

- **Availability:** A runtime's documentation does not establish access for a particular organization, region, or plan. Read the live [regions](https://www.daytona.com/docs/regions.md#list-regions), [hardware catalogs](https://www.daytona.com/docs/api/daytona/catalog.md), and plan entitlements before choosing capacity. Read effective organization usage/limits with `daytona.v2.get_limits()` or `daytona.v2.getLimits()`; this requires `read:limits`. See [limits](./python-sdk/limits.md) and [plan lookup](https://www.daytona.com/docs/billing.md#get-the-plan).
- **Release versus deployment:** A merged change or closed issue is not proof of a published SDK release or a deployed server capability. Check the installed package, [published releases](https://github.com/daytona/clients/releases), and the target deployment separately.
- **Billing and credits:** Confirm current prices, credit eligibility, expiry, and wallet balances through [billing](https://www.daytona.com/docs/billing.md) and [pricing](https://www.daytona.com/pricing). If public pages and the account disagree, confirm with Daytona before promising costs or credits. Do not promise free credits.
- **Integration gaps:** Public issues remain open as of 2026-11-28: [#671](https://github.com/daytona/clients/issues/671) tracks Windows sandbox creation missing from the SDKs/CLI; [#394](https://github.com/daytona/clients/issues/394) concerns TypeScript `Image` local-file helpers in ESM bundles under Next.js/Turbopack and standalone output. These scoped reports do not establish that all Windows operations or all v2 image operations fail. Check their status and the released package; no workaround is assumed here.

## Quick Decision Tree

| I need to... | Start here |
|---|---|
| Run code or commands in an isolated environment | SDK Essentials above, then `./<lang>-sdk/process-execution.md` and `code-execution.md` |
| Keep a sandbox across sessions, or act when idle | Sandbox Lifetime above, then `./<lang>-sdk/linux-sandboxes.md#persistence` and `#timeouts` |
| Build a custom environment (packages, OS, Dockerfile) | `./<lang>-sdk/images.md` |
| Start sandboxes with processes already running | `./<lang>-sdk/snapshots.md` |
| Keep files after a sandbox is deleted | `./<lang>-sdk/persistence.md` and `volumes.md` |
| Control outbound network access | `./<lang>-sdk/network-limits.md` |
| Give sandbox code credentials without exposing them | `./<lang>-sdk/secrets.md` |
| Expose an HTTP service | `./<lang>-sdk/preview.md` |
| Drive a desktop or browser | `./<lang>-sdk/computer-use.md` and `vnc-access.md` |
| Run Docker inside a sandbox | `./<lang>-sdk/docker.md` |
| SSH into a sandbox | `./<lang>-sdk/ssh-access.md` |
| Run a macOS, Windows, or GPU sandbox | `./<lang>-sdk/macos-sandboxes.md`, `./platform/windows-sandboxes.md`, `./platform/gpu-sandboxes.md` |
| Use cheaper capacity that can be reclaimed | `./<lang>-sdk/preemption.md` |
| Run thousands of sandboxes concurrently | `./<lang>-sdk/scale.md` |
| Move from Daytona v0 | `./platform/migrate-from-v0.md` |
| Upgrade the Python/TypeScript SDK while keeping v0 workloads | [SDK upgrade guide](../daytona-v0/python-sdk/upgrade-to-v2.md) |

Replace `<lang>-sdk` with `python-sdk` or `typescript-sdk`.

## Feature Guides (per-SDK)

Each SDK folder holds the same feature guides with examples in that language. Sections that the SDK does not support keep their CLI and API examples. Use `./<lang>-sdk/<filename>`.

| Filename | Topic |
|---|---|
| `quickstart.md` | Install the SDK, create a first sandbox |
| `authentication.md` | Authenticate the SDKs, CLI, and API |
| `sandboxes.md` | Create, list, search, get, label sandboxes; resources; access tokens; metrics; logs |
| `linux-sandboxes.md` | Linux sandbox parameters, lifecycle, wait, delete, timeouts |
| `macos-sandboxes.md` | macOS sandboxes on reserved Macs |
| `isolation.md` | Runtime, network, and project isolation |
| `persistence.md` | Keep filesystem and memory state beyond a sandbox |
| `scale.md` | Sandbox scalability and concurrency |
| `preemption.md` | Spot sandboxes that Daytona can reclaim |
| `snapshots.md` | Capture and restore memory and disk of a running sandbox |
| `images.md` | Pull, build, capture, and convert images |
| `registries.md` | Private container registry credentials |
| `volumes.md` | Persistent storage that outlives a sandbox |
| `regions.md` | Regions where sandboxes run |
| `network-limits.md` | Outbound network policy |
| `file-system-operations.md` | List, read, write, upload, download, search, watch files; presigned URLs |
| `git-operations.md` | Clone, commit, push, status |
| `code-execution.md` | Run Python, TypeScript, JavaScript through kernels; interpreter contexts |
| `process-execution.md` | Commands, background processes, sessions |
| `pty.md` | Pseudo terminal sessions |
| `log-streaming.md` | Stream process logs while they run |
| `computer-use.md` | Desktop automation (mouse, keyboard, screenshots, accessibility tree) |
| `docker.md` | Docker Engine inside a sandbox |
| `web-terminal.md` | Browser terminal |
| `ssh-access.md` | SSH with an access token or API key |
| `vnc-access.md` | Graphical desktop in the browser |
| `vpn-connections.md` | Connect sandboxes to private networks |
| `preview.md` | Preview URLs for exposed ports |
| `secrets.md` | Inject project secrets into sandbox network traffic |
| `audit-logs.md` | Audit log of user actions |
| `opentelemetry.md` | Export logs, traces, and metrics over OpenTelemetry |
| `organizations.md` | Organizations, members, roles |
| `projects.md` | Projects, lifecycle defaults, budgets |
| `api-keys.md` | Project and organization API keys |
| `limits.md` | Sandbox, organization, and rate limits |
| `bring-your-own-compute.md` | Regions whose sandboxes run on hosts in your own Kubernetes cluster |

## SDK Reference

Class and method reference, one file per module, in `./<lang>-sdk/reference/`:

| File | Module |
|---|---|
| `daytona.md` | Root client, `DaytonaConfig`, `daytona.v2` namespace: create, get, list, search, delete |
| `sandbox.md` | Sandbox handle: state, lifecycle, labels, access tokens, metrics |
| `process.md` | Commands, processes, sessions, PTY |
| `interpreter.md` | Code execution and interpreter contexts |
| `file-system.md` | File system operations |
| `git.md` | Git operations |
| `computer-use.md` | Desktop automation |
| `ports.md` | Exposed ports and preview links |
| `docker.md` | Docker Engine status |
| `image.md` | Images and `ImageBuilder` |
| `snapshot.md` | Snapshots |
| `volume.md` | Volumes |
| `secret.md` | Secrets |
| `reservations.md` | Mac reservations for macOS sandboxes |
| `mac-models.md` | Mac model catalog |
| `errors.md`, `shared-errors.md` | Error classes |
| `types.md` | Shared types, such as storage limits and API key context |

Python: [python-sdk/README.md](./python-sdk/README.md). TypeScript: [typescript-sdk/README.md](./typescript-sdk/README.md).

## Platform Reference

| File | Description |
|---|---|
| [agent-skills.md](./platform/agent-skills.md) | Installing this agent skill |
| [architecture.md](./platform/architecture.md) | Platform architecture overview |
| [billing.md](./platform/billing.md) | Billing, wallet, and usage |
| [gpu-sandboxes.md](./platform/gpu-sandboxes.md) | GPU sandboxes and checkpoints |
| [windows-sandboxes.md](./platform/windows-sandboxes.md) | Windows sandboxes |
| [migrate-from-v0.md](./platform/migrate-from-v0.md) | Migration summary and v0 sandbox import |
| [playground.md](./platform/playground.md) | Browser playground for the TypeScript SDK |
| [sso.md](./platform/sso.md) | Single sign-on and directory sync |

## CLI Reference

Install with `brew install daytonaio/cli/daytona` (macOS) or the install script in [cli/README.md](./cli/README.md), then run `daytona login --token "$DAYTONA_API_KEY" --api-url https://api.daytona.com`.

| File | Commands |
|---|---|
| [cli/README.md](./cli/README.md) | Installation and global flags |
| [cli/login-and-context.md](./cli/login-and-context.md) | `login`, `logout`, `profile`, `whoami` |
| [cli/sandboxes-and-resources.md](./cli/sandboxes-and-resources.md) | `sandbox`, `image`, `snapshot`, `volume`, `region`, `reservation`, `cpu-type`, `mac-model` |
| [cli/organization-management.md](./cli/organization-management.md) | `org`, `project`, `member`, `invite`, `role`, `key`, `org-key`, `secret`, `registry`, `service-account`, `audit`, `billing` |
| [cli/other.md](./cli/other.md) | `completion`, `config`, `docs`, `version` |

## API Reference

Endpoint index for the Daytona API and the Toolbox API: [api/README.md](./api/README.md). One file per tag (`api/sandboxes.md`, `api/images.md`, `api/toolbox-processes.md`, ...), with request and response schemas in `api/schemas.md` and `api/toolbox-schemas.md`.
