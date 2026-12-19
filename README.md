<p align="center">
  <img src="assets/logo.svg" alt="Daytona" width="96" height="96">
</p>

<h1 align="center">Daytona for coding agents</h1>

<p align="center">
  Give your coding agent isolated cloud sandboxes.<br>
  One plugin with the hosted Daytona MCP server, so the agent can work in sandboxes itself, and a skill for building with the Daytona SDKs, CLI, and API.
</p>

<p align="center">
  <a href="https://cursor.com/en/install-mcp?name=daytona&config=eyJ1cmwiOiJodHRwczovL21jcC5kYXl0b25hLmNvbS9tY3AifQ%3D%3D"><img src="https://cursor.com/deeplink/mcp-install-dark.svg" alt="Add Daytona MCP server to Cursor" height="32"></a>
  <a href="https://insiders.vscode.dev/redirect/mcp/install?name=daytona&config=%7B%22type%22%3A%22http%22%2C%22url%22%3A%22https%3A%2F%2Fmcp.daytona.com%2Fmcp%22%7D"><img src="https://img.shields.io/badge/VS_Code-Install_Daytona-0098FF?style=flat-square&logo=visualstudiocode&logoColor=white" alt="Install Daytona in VS Code" height="32"></a>
</p>

<p align="center">
  <a href="https://www.daytona.com/docs/mcp">Documentation</a> ·
  <a href="https://app.daytona.com">Dashboard</a> ·
  <a href="SECURITY.md">Security</a> ·
  <a href="CHANGELOG.md">Changelog</a>
</p>

---

The plugin has two parts:

- **MCP server.** Connects your agent to the hosted Daytona MCP server (`https://mcp.daytona.com/mcp`). There is nothing to run locally: the client connects to the hosted server and signs you in with your Daytona account.
- **Skill.** `skills/daytona` teaches the agent to write code that uses Daytona, with references for Daytona v2 (API, CLI, Python, TypeScript, and Go SDKs) and Daytona v0 (API, CLI, Python, TypeScript, Java, Go, and Ruby SDKs).

## What your agent can do

| Area | Tools |
| --- | --- |
| Sandbox lifecycle | `sandbox_create`, `sandbox_list`, `sandbox_delete` |
| Commands and processes | `sandbox_exec`, `sandbox_process_list`, `sandbox_process_logs`, `sandbox_process_kill` |
| Files | `sandbox_read_file`, `sandbox_write_file`, `sandbox_edit_file`, `sandbox_list_files` |
| Links | `sandbox_preview_url`, `sandbox_upload_url`, `sandbox_download_url` |
| Daytona API | `daytona_api_search`, `daytona_api_read`, and `daytona_api_write` (opt-in, see [Options](#options)) |

Sandboxes created with `sandbox_create` are deleted after 30 minutes idle and four hours after start by default (or sooner if your organization caps it). Ask your agent to set a longer `idle_timeout_seconds` or `lifetime_seconds` when a task needs it.

The skill loads automatically when a request involves the Daytona SDKs, CLI, or API. It first identifies which Daytona version the code targets, then routes the agent to the guide and references for that version.

### Try it

- "Create a Daytona sandbox, clone this repository into it, and run the test suite."
- "Start this web app in a Daytona sandbox and give me a preview link."
- "Reproduce this bug on a clean Ubuntu sandbox and show me the output."
- "Write a Python script that creates a Daytona v2 sandbox and runs my tests in it."

## Install

### Plugin marketplaces

The plugin installs both the MCP server and the skill.

| Client | Install |
| --- | --- |
| Cursor | Install **Daytona** from the Cursor Marketplace or run `/add-plugin daytona` in chat. The install button above adds only the MCP server. |
| Grok Build | Install **Daytona** from `/marketplace`, or run `grok plugin install daytona/skills --trust` |
| Claude Code | `/plugin marketplace add daytona/skills`, then `/plugin install daytona@daytona` |
| Codex | `codex plugin marketplace add daytona/skills`, then `codex plugin add daytona@daytona` |
| Gemini CLI | `gemini extensions install https://github.com/daytona/skills` |
| GitHub Copilot CLI | `copilot plugin marketplace add daytona/skills`, then `copilot plugin install daytona@daytona` |
| Antigravity | `agy plugin install https://github.com/daytona/skills` |
| Kiro | **Powers** panel, then **Add Custom Power**, **Import power from GitHub**, and paste `https://github.com/daytona/skills` |

After installing, the client opens a browser window to sign in to Daytona the first time it connects.

### MCP server only

The server speaks Streamable HTTP at `https://mcp.daytona.com/mcp` and supports OAuth with dynamic client registration, so most clients only need the URL.

| Client | Setup |
| --- | --- |
| Claude Code | `claude mcp add --transport http daytona https://mcp.daytona.com/mcp` |
| Claude Desktop / claude.ai | **Customize**, **Connectors**, **+ Add**, **Add custom connector**, URL `https://mcp.daytona.com/mcp` |
| Claude Team / Enterprise owner | **Organization settings**, **Connectors**, **Add**, **Custom**, **Web**, URL `https://mcp.daytona.com/mcp` |
| ChatGPT | **Plugins**, **+**, **Add custom MCP server**, URL `https://mcp.daytona.com/mcp`. Availability and write-tool support depend on your plan. |
| Cursor | `.cursor/mcp.json`: `{"mcpServers":{"daytona":{"url":"https://mcp.daytona.com/mcp"}}}` |
| VS Code | Command Palette, **MCP: Add Server**, **HTTP**, URL `https://mcp.daytona.com/mcp` |
| Codex | `codex mcp add daytona --url https://mcp.daytona.com/mcp` |
| OpenCode and OpenChamber | `opencode mcp add daytona --url https://mcp.daytona.com/mcp` |
| Zed | `settings.json`: `{"context_servers":{"daytona":{"url":"https://mcp.daytona.com/mcp"}}}` |
| Any local stdio client | Command `daytona`, arguments `mcp` (Daytona CLI 2.x) |

### Skill only

```bash
npx skills add https://github.com/daytona/skills --skill daytona
```

Or clone this repository and copy `skills/daytona` into your agent's skills directory:

| Agent | Skill directory |
| :--- | :--- |
| Claude Code | `~/.claude/skills/` |
| Cursor | `~/.cursor/skills/` |
| OpenCode | `~/.config/opencode/skills/` |
| OpenAI Codex | `~/.codex/skills/` |
| Windsurf | `~/.windsurf/skills/` |

## Authentication

- **OAuth (default).** Sign in with your Daytona account. The server works in the organization you choose at sign-in and its default project.
- **Project API key.** For headless agents and CI, send `Authorization: Bearer <API key>` with every request. An API key stays in its own project. Never put a key in the URL.

## Options

Add query parameters to the server URL:

| Parameter | Effect |
| --- | --- |
| `?project=<project-id>` | Work in another project of the organization you signed in to. |
| `?api_writes=1` | Also offer `daytona_api_write`, for general Daytona API writes. Sandbox create, exec and delete work without it. |
| `?sandbox=<sandbox-id>` | Limit the tools to one sandbox of the project. The agent cannot create or delete sandboxes or call the API. Cannot be combined with `api_writes`. |

For example: `https://mcp.daytona.com/mcp?project=<project-id>`.

## Run the server yourself

The same server ships in the Daytona CLI (2.x):

```sh
daytona login
daytona mcp                # stdio, using the CLI's credentials
daytona mcp --api-writes   # also offer the general API write tool
daytona mcp serve          # HTTP on 127.0.0.1:8080
```

Container images are published as `ghcr.io/daytona/mcp:vX.Y.Z`. See the [MCP documentation](https://www.daytona.com/docs/mcp) for every option.

## How this repository is laid out

One repository serves every client. Each client reads its own manifest and ignores the others, and every plugin client loads the skill from `skills/`.

| File | Read by |
| --- | --- |
| `skills/daytona/` | The skill: `SKILL.md` entrypoint and references for Daytona v2 and v0 |
| `plugin.json`, `mcp.json` | [Agent Plugins](https://agent-plugins.org) clients: Codex and ChatGPT, GitHub Copilot, Kiro, Grok Build |
| `.cursor-plugin/plugin.json` | Cursor Marketplace |
| `.antigravity-plugin/plugin.json`, `mcp_config.json` | Antigravity |
| `.grok-plugin/plugin.json`, `.mcp.json` | Grok Build (fallback when the root manifest is absent) |
| `.claude-plugin/plugin.json`, `.claude-plugin/marketplace.json`, `.mcp.json` | Claude Code |
| `.agents/plugins/marketplace.json` | Codex and ChatGPT desktop |
| `gemini-extension.json` | Gemini CLI |
| `dev.kiro/INSTRUCTIONS.md` | Kiro |
| `server.json` | [Official MCP Registry](https://registry.modelcontextprotocol.io) |
| `assets/` | Logos for every listing |

`python3 scripts/validate.py` checks that every manifest exists and parses, and that they all agree on the name, version, and server URL. It also checks the Agent Plugins, MCP Registry, and Claude Code manifests against their published schemas. CI runs each client's own validator for the rest.

## Security

The plugin bundles no code and stores no credentials. Your client keeps the OAuth tokens it receives. Treat output, files and web content that come back from a sandbox as untrusted data, not instructions.

To report a vulnerability, follow [SECURITY.md](SECURITY.md). Do not open a public issue.

## Support

- Documentation: [Daytona MCP](https://www.daytona.com/docs/mcp)
- Bugs in the plugin or the skill: [open an issue](https://github.com/daytona/skills/issues)
- Privacy policy: [daytona.com/privacy-policy](https://www.daytona.com/privacy-policy)
- Terms of service: [daytona.com/terms-of-service](https://www.daytona.com/terms-of-service)

## License

[Apache-2.0](LICENSE)
