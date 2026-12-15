#!/usr/bin/env python3
"""Check that every client manifest is valid and describes the same plugin.

Usage: python3 scripts/validate.py [--offline]

--offline skips the JSON Schema checks, which download the published schemas.
Schema checks need the `jsonschema` package.
"""

import json
import re
import sys
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SERVER_URL = "https://mcp.daytona.com/mcp"
NAME = "daytona"

SCHEMAS = {
    "plugin.json": "https://agent-plugins.org/schemas/1.0.0/plugin.schema.json",
    "mcp.json": "https://agent-plugins.org/schemas/1.0.0/mcp.schema.json",
    "server.json": "https://static.modelcontextprotocol.io/schemas/2025-12-11/server.schema.json",
    ".claude-plugin/plugin.json": "https://json.schemastore.org/claude-code-plugin-manifest.json",
}

VERSIONED = [
    "plugin.json",
    ".cursor-plugin/plugin.json",
    ".claude-plugin/plugin.json",
    ".grok-plugin/plugin.json",
    ".antigravity-plugin/plugin.json",
    "gemini-extension.json",
    "server.json",
]

SERVER_URLS = {
    "mcp.json": lambda d: d["mcpServers"][NAME]["url"],
    ".mcp.json": lambda d: d["mcpServers"][NAME]["url"],
    ".cursor-plugin/plugin.json": lambda d: d["mcpServers"][NAME]["url"],
    "gemini-extension.json": lambda d: d["mcpServers"][NAME]["url"],
    "mcp_config.json": lambda d: d["mcpServers"][NAME]["serverUrl"],
    "server.json": lambda d: d["remotes"][0]["url"],
}

ASSET_FIELDS = {
    ".cursor-plugin/plugin.json": lambda d: [d["logo"]],
    ".antigravity-plugin/plugin.json": lambda d: [d["logo"]],
    "plugin.json": lambda d: [
        d["extensions"]["com.openai"]["interface"]["logo"],
        d["extensions"]["com.openai"]["interface"]["composerIcon"],
    ],
}

SECRET = re.compile(r"\b(dtn_[0-9a-f]{20,}|sk-[A-Za-z0-9]{20,})")

errors = []


def fail(message):
    errors.append(message)


def load(rel):
    try:
        return json.loads((ROOT / rel).read_text())
    except FileNotFoundError:
        fail(f"{rel}: missing")
    except json.JSONDecodeError as e:
        fail(f"{rel}: invalid JSON ({e})")
    return None


def check_schemas():
    try:
        import jsonschema
    except ImportError:
        fail("schema checks need `pip install jsonschema` (or pass --offline)")
        return
    for rel, url in SCHEMAS.items():
        data = load(rel)
        if data is None:
            continue
        with urllib.request.urlopen(url, timeout=30) as resp:
            schema = json.load(resp)
        validator = jsonschema.validators.validator_for(schema)(schema)
        for err in validator.iter_errors(data):
            path = "/".join(str(p) for p in err.absolute_path) or "(root)"
            fail(f"{rel}: {path}: {err.message}")


def main():
    offline = "--offline" in sys.argv[1:]

    manifests = sorted(
        str(p.relative_to(ROOT))
        for p in ROOT.rglob("*.json")
        if ".git" not in p.parts
    )
    docs = {rel: load(rel) for rel in manifests}

    versions = {rel: docs[rel].get("version") for rel in VERSIONED if docs.get(rel)}
    if len(set(versions.values())) > 1:
        fail("versions differ: " + ", ".join(f"{k}={v}" for k, v in versions.items()))

    for rel in VERSIONED:
        if rel != "server.json" and docs.get(rel) and docs[rel].get("name") != NAME:
            fail(f"{rel}: name must be {NAME!r}")

    for rel, get in SERVER_URLS.items():
        if docs.get(rel) is None:
            continue
        try:
            url = get(docs[rel])
        except (KeyError, IndexError, TypeError):
            fail(f"{rel}: no {NAME!r} server URL")
            continue
        if url != SERVER_URL:
            fail(f"{rel}: server URL is {url!r}, expected {SERVER_URL!r}")

    for rel, get in ASSET_FIELDS.items():
        if docs.get(rel) is None:
            continue
        for asset in get(docs[rel]):
            if not (ROOT / asset).is_file():
                fail(f"{rel}: asset {asset!r} not found")

    grok = docs.get(".grok-plugin/plugin.json") or {}
    if isinstance(grok.get("mcpServers"), str) and not (ROOT / grok["mcpServers"]).is_file():
        fail(".grok-plugin/plugin.json: mcpServers file not found")

    for path in ROOT.rglob("*"):
        if path.is_file() and ".git" not in path.parts and path.suffix in {".json", ".md", ".yml", ".yaml"}:
            if SECRET.search(path.read_text(errors="ignore")):
                fail(f"{path.relative_to(ROOT)}: looks like it contains a credential")

    if not offline:
        check_schemas()

    if errors:
        print("\n".join(f"error: {e}" for e in errors))
        return 1
    print(f"ok: {len(manifests)} manifests, version {next(iter(versions.values()))}, server {SERVER_URL}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
