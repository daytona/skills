# Contributing

Thanks for helping improve the Daytona plugin. This repository holds the `daytona` skill and the plugin manifests; the MCP server itself lives in the Daytona CLI. The skill references under `skills/daytona/references/` are refreshed by automated pull requests.

## Making a change

1. Edit the skill or the manifest for the client you are changing. Keep the server URL, version and description consistent across manifests.
2. Run the checks:

   ```sh
   pip install jsonschema
   python3 scripts/validate.py
   ```

   The schema checks download the published schemas. Pass `--offline` to skip them and run only the consistency checks, which need no packages.

3. Test the plugin in the client you changed (see [Testing locally](#testing-locally)).
4. Open a pull request that says which clients you tested.

## Releasing

1. Bump `version` in every manifest (the validator fails if they differ).
2. Add an entry to `CHANGELOG.md`.
3. Merge to `main` and tag the release `vX.Y.Z`.
4. Update marketplace listings that pin a commit, such as the Grok Build catalog.

## Testing locally

| Client | Command |
| --- | --- |
| Cursor | Copy or symlink the repository to `~/.cursor/plugins/local/daytona`, then reload the window. |
| Grok Build | `grok plugin validate .`, then `grok plugin install . --trust` |
| Claude Code | `claude plugin validate . --profile directory`, then `claude plugin marketplace add .` and `claude plugin install daytona@daytona` |
| Codex | `codex plugin marketplace add .`, then `codex plugin add daytona@daytona` |
| Gemini CLI | `gemini extensions validate .`, then `gemini extensions link .` |
| GitHub Copilot CLI | `copilot plugin marketplace add .`, then `copilot plugin install daytona@daytona` |
| Antigravity | `agy plugin validate .`, then `agy plugin install .`. `--strict` fails on the other clients' files by design. |
| Kiro | `kiro-cli powers install .`, or **Powers**, **Add Custom Power**, **Import power from a folder** |

Clients without a plugin format, such as OpenCode, only register the server URL, so they cannot test a change in this repository.
