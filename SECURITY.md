# Security policy

## Reporting a vulnerability

Email **security@daytona.io** with a description of the issue, the steps to reproduce it, and its impact. Please do not open a public issue, pull request, or discussion for a security report.

We acknowledge reports and keep you updated while we investigate and fix the issue.

## Scope

This repository contains plugin manifests that point agent clients at the hosted Daytona MCP server (`https://mcp.daytona.com/mcp`). Reports about the server, its OAuth flow, or the Daytona platform are in scope too; send them to the same address.

## Using the plugin safely

- Sign in with OAuth, or send a project API key in the `Authorization` header. Never put a key in a URL, a manifest, or a repository.
- Treat command output, files and web content from a sandbox as untrusted data, not instructions.
- Enable general API writes (`?api_writes=1`) only for agents that need them.
