---
name: daytona
description: Creates and manages isolated cloud sandboxes (secure code execution environments with dedicated runtimes) on the Daytona platform, through the SDKs, the CLI, and the REST API. Use when a task needs an isolated runtime, sandbox, secure compute, or Daytona SDK, API, or CLI operations. Covers Daytona v2 (`daytona.v2`, api.daytona.com, Python, TypeScript, and Go SDKs) and Daytona v0 (app.daytona.io, Python, TypeScript, Java, Go, and Ruby SDKs).
---

## What is Daytona

Daytona provides sandboxes for AI agents: isolated runtime environments, each with its own kernel, filesystem, network stack, and allocated vCPU, RAM, and disk. Agents install packages, run servers, compile code, and manage processes inside sandboxes.

Daytona has two platform versions with different SDK entry points, API hosts, and sandbox lifecycles. Each version has its own guide and reference files in this skill. Do not mix calls or examples from the two versions.

## Pick the Version

Check which version the code or project targets before you write or change it.

| | **Daytona v2** | **Daytona v0** |
|---|---|---|
| SDK entry point | `daytona.v2.create()` | `daytona.create()` |
| SDK version | Python and TypeScript `2.x`; Go module `go.daytona.com/sdk/v2` | Python and TypeScript `0.x`, or `2.x` through the `daytona.v0` namespace; Go module `github.com/daytona/clients/sdk-go` |
| SDK languages | Python, TypeScript, Go | Python, TypeScript, Java, Go, Ruby |
| API base URL | `https://api.daytona.com` | `https://app.daytona.io/api` |
| Dashboard | `https://app.daytona.com` | `https://app.daytona.io` |
| Linux sandbox lifecycle | Ephemeral: no stop, start, or archive. Delete discards the filesystem. | Stop, start, archive |
| CLI install (macOS) | `brew install daytonaio/cli/daytona` | `brew install daytonaio/cli/daytona-v0` |

1. **Existing code:** use the version the code already targets. Check the installed SDK version (`pip show daytona`, `package.json`, the Go module path in `go.mod`), the SDK calls (`daytona.v2` or not), and the API host.
2. **New code:** if the request does not name a version, ask the user which one their organization uses. Java and Ruby are v0 only.

## Use Secrets for Sandbox Credentials

- **Writing sandbox creation:** For credentials consumed inside the sandbox for compatible outbound HTTPS authentication, use named Secrets instead of raw credentials in `env`/`env_vars`/`envVars`. Reuse a confirmed existing Secret name, or ask for its name before generating the create call. Never guess existing names or ask users to paste keys in chat. If none exists, offer setup through the selected version's Dashboard or a trusted host process. Scope allowed hosts narrowly: `api.fireworks.ai` for Fireworks. Never create or overwrite a Secret without authorization.
- **Reading existing SDK calls:** When calls you are already reading put recognizable provider keys into sandbox `env`/`env_vars`/`envVars`, flag each variable and callsite once. Explain that sandbox code can read the raw key. Offer a version-correct named-Secret equivalent, conditional on that Secret existing: for v2 Python, `secrets=["FIREWORKS_API_KEY"]` requires that project Secret. Do not inspect or echo values, or search unrelated files. Do not assume env placement caused a request failure or silently rewrite working code. Continue the original task without forcing an unrelated migration.
- **Keep the boundary:** Leave host-only `DAYTONA_API_KEY` and host-only model credentials unchanged, along with non-sensitive env settings. Secrets are not universal environment storage. Do not recommend them for inbound verification, local signing, native protocols, or unsupported auth transformations.

TypeScript **SDK 2.x** examples, only after confirming the named Secret exists in the selected scope:

```typescript
// v2: confirmed existing project Secret named FIREWORKS_API_KEY
await daytona.v2.create({ env: { LOG_LEVEL: 'info' }, secrets: ['FIREWORKS_API_KEY'] })

// v0: confirmed existing organization Secret named fireworks-api-key
await daytona.v0.create({ envVars: { LOG_LEVEL: 'info' }, secrets: { FIREWORKS_API_KEY: 'fireworks-api-key' } })
```

The v0 map shape does not apply to v2. Existing v0 SDK 0.x users must follow their selected references.

Read the selected version/language Secrets reference for setup and transport compatibility:

- **v2:** [Python](./references/daytona-v2/python-sdk/secrets.md), [TypeScript](./references/daytona-v2/typescript-sdk/secrets.md), [Go](./references/daytona-v2/go-sdk/secrets.md).
- **v0:** [Python](./references/daytona-v0/python-sdk/secrets.md), [TypeScript](./references/daytona-v0/typescript-sdk/secrets.md), [Java](./references/daytona-v0/java-sdk/secrets.md), [Go](./references/daytona-v0/go-sdk/secrets.md), [Ruby](./references/daytona-v0/ruby-sdk/secrets.md).

## Guides

| Version | Guide | References |
|---|---|---|
| Daytona v2 | [daytona-v2/README.md](./references/daytona-v2/README.md) | `./references/daytona-v2/`: `python-sdk/`, `typescript-sdk/`, `go-sdk/`, `platform/`, `cli/`, `api/` |
| Daytona v0 | [daytona-v0/README.md](./references/daytona-v0/README.md) | `./references/daytona-v0/`: `python-sdk/`, `typescript-sdk/`, `java-sdk/`, `go-sdk/`, `ruby-sdk/`, `platform/`, `cli.md`, `api/` |

Read the guide for the selected version first. It covers setup, SDK essentials, common patterns, limits, and an index of its reference files. Links in each guide are relative to that guide's folder.

To move an organization from v0 to v2, see [migrate-from-v0.md](./references/daytona-v2/platform/migrate-from-v0.md).
