#!/usr/bin/env python3
"""Check that every client manifest is valid and describes the same plugin.

Usage: python3 scripts/validate.py [--offline]

--offline skips the JSON Schema checks, which download the published schemas.
Schema checks need the `jsonschema` package.
"""

import json
import re
import sys
import time
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SERVER_URL = "https://mcp.daytona.com/mcp"
NAME = "daytona"

MANIFESTS = [
    "plugin.json",
    "mcp.json",
    ".mcp.json",
    "mcp_config.json",
    "server.json",
    "gemini-extension.json",
    ".cursor-plugin/plugin.json",
    ".claude-plugin/plugin.json",
    ".claude-plugin/marketplace.json",
    ".grok-plugin/plugin.json",
    ".antigravity-plugin/plugin.json",
    ".agents/plugins/marketplace.json",
]

SCHEMAS = {
    "plugin.json": "https://agent-plugins.org/schemas/1.0.0/plugin.schema.json",
    "mcp.json": "https://agent-plugins.org/schemas/1.0.0/mcp.schema.json",
    "server.json": "https://static.modelcontextprotocol.io/schemas/2025-12-11/server.schema.json",
    ".claude-plugin/plugin.json": "https://json.schemastore.org/claude-code-plugin-manifest.json",
}

VERSIONS = {
    "plugin.json": lambda d: d["version"],
    ".cursor-plugin/plugin.json": lambda d: d["version"],
    ".claude-plugin/plugin.json": lambda d: d["version"],
    ".claude-plugin/marketplace.json": lambda d: d["plugins"][0]["version"],
    ".grok-plugin/plugin.json": lambda d: d["version"],
    ".antigravity-plugin/plugin.json": lambda d: d["version"],
    "gemini-extension.json": lambda d: d["version"],
    "server.json": lambda d: d["version"],
}

NAMES = {
    "plugin.json": lambda d: [d["name"]],
    ".cursor-plugin/plugin.json": lambda d: [d["name"]],
    ".claude-plugin/plugin.json": lambda d: [d["name"]],
    ".claude-plugin/marketplace.json": lambda d: [d["name"], d["plugins"][0]["name"]],
    ".grok-plugin/plugin.json": lambda d: [d["name"]],
    ".antigravity-plugin/plugin.json": lambda d: [d["name"]],
    ".agents/plugins/marketplace.json": lambda d: [d["name"], d["plugins"][0]["name"]],
    "gemini-extension.json": lambda d: [d["name"]],
}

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
BINARY_SUFFIXES = {".png", ".jpg", ".jpeg", ".gif", ".webp", ".ico"}

errors = []


def fail(message):
    errors.append(message)


def load(rel):
    try:
        data = json.loads((ROOT / rel).read_text())
    except FileNotFoundError:
        fail(f"{rel}: missing")
        return None
    except ValueError as e:
        fail(f"{rel}: invalid JSON ({e})")
        return None
    if not isinstance(data, dict):
        fail(f"{rel}: must be a JSON object")
        return None
    return data


def fields(docs, getters, what, many=False):
    """Yield (rel, value) for each manifest, reporting the ones that lack the field.

    Every checked field is a string; with many=True the getter returns a list of them.
    """
    for rel, get in getters.items():
        if docs.get(rel) is None:
            continue
        try:
            value = get(docs[rel])
        except (KeyError, IndexError, TypeError):
            fail(f"{rel}: no {what}")
            continue
        if not all(isinstance(v, str) for v in (value if many else [value])):
            fail(f"{rel}: {what} must be a string, got {value!r}")
            continue
        yield rel, value


def fetch_json(url, attempts=3):
    for attempt in range(attempts):
        try:
            with urllib.request.urlopen(url, timeout=30) as resp:
                return json.load(resp)
        except (OSError, ValueError):
            if attempt + 1 < attempts:
                time.sleep(2 ** attempt * 2)
    return None


def check_schemas(docs):
    try:
        import jsonschema
    except ImportError:
        fail("schema checks need `pip install jsonschema` (or pass --offline)")
        return
    for rel, url in SCHEMAS.items():
        if docs.get(rel) is None:
            continue
        schema = fetch_json(url)
        if schema is None:
            fail(f"{rel}: could not download schema {url}")
            continue
        validator = jsonschema.validators.validator_for(schema)(schema)
        for err in validator.iter_errors(docs[rel]):
            path = "/".join(str(p) for p in err.absolute_path) or "(root)"
            fail(f"{rel}: {path}: {err.message}")


def tracked_files():
    for path in ROOT.rglob("*"):
        if path.is_file() and ".git" not in path.relative_to(ROOT).parts:
            yield path


def main():
    offline = "--offline" in sys.argv[1:]

    docs = {rel: load(rel) for rel in MANIFESTS}
    for path in tracked_files():
        rel = str(path.relative_to(ROOT))
        if path.suffix == ".json" and rel not in docs:
            load(rel)

    versions = dict(fields(docs, VERSIONS, "version"))
    if len(set(versions.values())) > 1:
        fail("versions differ: " + ", ".join(f"{k}={v}" for k, v in versions.items()))

    for rel, names in fields(docs, NAMES, "name", many=True):
        if any(n != NAME for n in names):
            fail(f"{rel}: name must be {NAME!r}, got {names}")

    for rel, url in fields(docs, SERVER_URLS, f"{NAME!r} server URL"):
        if url != SERVER_URL:
            fail(f"{rel}: server URL is {url!r}, expected {SERVER_URL!r}")

    for rel, assets in fields(docs, ASSET_FIELDS, "asset field", many=True):
        for asset in assets:
            if not (ROOT / asset).is_file():
                fail(f"{rel}: asset {asset!r} not found")

    grok = docs.get(".grok-plugin/plugin.json") or {}
    if isinstance(grok.get("mcpServers"), str) and not (ROOT / grok["mcpServers"]).is_file():
        fail(".grok-plugin/plugin.json: mcpServers file not found")

    for path in tracked_files():
        if path.suffix.lower() in BINARY_SUFFIXES:
            continue
        data = path.read_bytes()
        if b"\0" in data[:8192]:
            continue
        if SECRET.search(data.decode("utf-8", errors="ignore")):
            fail(f"{path.relative_to(ROOT)}: looks like it contains a credential")

    if not offline:
        check_schemas(docs)

    if errors:
        print("\n".join(f"error: {e}" for e in errors))
        return 1
    print(f"ok: {len(MANIFESTS)} manifests, version {next(iter(versions.values()))}, server {SERVER_URL}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
