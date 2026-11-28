---
name: daytona
description: Creates and manages cloud sandboxes on Daytona v2 through the SDKs, CLI, and REST API, and guides Daytona v0 to v2 migrations. Use for Daytona sandbox, secure code execution, SDK, API, CLI, or migration tasks. Defaults new projects to v2 (daytona.v2, api.daytona.com; Python, TypeScript, and Go), while preserving existing v0 integrations (app.daytona.io; Python, TypeScript, Java, Go, and Ruby).
---

## What is Daytona

Daytona provides sandboxes for AI agents: isolated runtime environments, each with its own kernel, filesystem, network stack, and allocated vCPU, RAM, and disk. Agents install packages, run servers, compile code, and manage processes inside sandboxes.

Daytona has two platform versions with different SDK entry points, API hosts, and sandbox lifecycles. Each version has its own guide and reference files in this skill. Do not mix calls or examples from the two versions.

## Pick the Version

Check which version the code or project targets before you write or change it.

| | **Daytona v2** | **Daytona v0** |
|---|---|---|
| SDK entry point | Python/TypeScript: `daytona.v2.create()`; Go: `client.Create(ctx, image, opts)` | SDK `0.x`: `daytona.create()`; Python/TypeScript SDK `2.x`: `daytona.v0.create()` |
| SDK version | Python and TypeScript `2.x`; Go `2.x` (`go.daytona.com/sdk/v2`) | Python and TypeScript `0.x`, or `2.x` through `daytona.v0`; legacy Go, Java, and Ruby `0.x` |
| SDK languages | Python, TypeScript, Go | Python, TypeScript, Java, Go, Ruby |
| API base URL | `https://api.daytona.com` | `https://app.daytona.io/api` |
| Dashboard | `https://app.daytona.com` | `https://app.daytona.io` |
| Linux sandbox lifecycle | Ephemeral by default. Persistent Linux sandboxes support stop/start and pause/resume. No archive. | Container stop/start/archive; VM lifecycle differs by class |
| CLI install (macOS) | `brew install daytonaio/cli/daytona` | `brew install daytonaio/cli/daytona-v0` |

1. **New code:** default to Daytona v2 unless the user explicitly requests v0. Use `api.daytona.com` and the v2 guide below.
2. **Existing code:** preserve its platform unless migration is requested. Inspect calls and API hosts before relying on package versions. SDK `2.x` contains both `.v0` and `.v2`; installing it does not migrate workloads.
3. **Go:** `go.daytona.com/sdk/v2` targets v2 only, without `.v0` or `.v2` namespaces. The legacy `github.com/daytona/clients/sdk-go` module targets v0.
4. **Java or Ruby:** the available SDKs target v0. For a v2 project, use the documented REST API or a supported v2 SDK instead of silently switching platforms.

## Implementation guardrails

- Use a project API key for v2 sandbox operations. Check its project and permission scopes before diagnosing missing resources.
- Load trusted `.env` files into the process environment before constructing a v2 client. Only `DAYTONA_V2_API_URL` overrides its endpoint; `DAYTONA_API_URL` does not.
- Choose persistence at creation: Python `daytona.v2.create(persistent=True)` or TypeScript `daytona.v2.create({ persistent: true })`. Deletion still discards sandbox files.
- Use v2 images for filesystem templates and v2 snapshots for supported runtime-state captures. Do not translate v0 snapshot calls by name alone.
- Check runtime, region, volume, and lifecycle constraints before moving a workflow. A documented capability is not proof of availability to an organization.

## Guides

| Version | Guide | References |
|---|---|---|
| Daytona v2 | [daytona-v2/README.md](./references/daytona-v2/README.md) | `./references/daytona-v2/`: `python-sdk/`, `typescript-sdk/`, `platform/`, `cli/`, `api/` |
| Daytona v0 | [daytona-v0/README.md](./references/daytona-v0/README.md) | `./references/daytona-v0/`: `python-sdk/`, `typescript-sdk/`, `java-sdk/`, `go-sdk/`, `ruby-sdk/`, `platform/`, `cli.md`, `api/` |

Read the guide for the selected version first. It covers setup, SDK essentials, common patterns, limits, and an index of its reference files. Links in each guide are relative to that guide's folder.

## Migrate without changing platforms accidentally

1. For a Python or TypeScript **SDK 0.x → 2.x upgrade**, follow [upgrade-to-v2.md](./references/daytona-v0/python-sdk/upgrade-to-v2.md). Keep calls on `.v0` until an intentional workload migration.
2. For **v0 → v2 application changes**, compare the [method migration reference](https://github.com/daytona/clients/blob/main/upgrade/MIGRATION.md) and the v2 guide. Update behavior, parameters, result consumers, and lifecycle policy together.
3. For **organization resources and archived sandbox imports**, follow [migrate-from-v0.md](./references/daytona-v2/platform/migrate-from-v0.md). Imports and SDK upgrades are separate operations.

Read the current [Go v2 guide](https://www.daytona.com/docs/go-sdk.md) for Go implementations. Keep v0 references available for existing integrations and migration comparisons.
