#!/usr/bin/env python3
"""Rebuilds index.json from the store.json asset of every oshi-engine release.

A module version keeps the artifacts of the first release that shipped it,
so rebuilding the same module version in a later engine release does not
change its checksum in the index.
"""

import json
import os
import sys
import urllib.request

REPO = os.environ.get("ENGINE_REPO", "oshiengine/oshi-engine")
TOKEN = os.environ.get("GITHUB_TOKEN", "")


def get(url: str) -> bytes:
    req = urllib.request.Request(url, headers={"User-Agent": "oshi-modules-sync"})
    if TOKEN and url.startswith("https://api.github.com/"):
        req.add_header("Authorization", f"Bearer {TOKEN}")
    with urllib.request.urlopen(req, timeout=60) as r:
        return r.read()


def releases():
    page = 1
    while True:
        batch = json.loads(get(f"https://api.github.com/repos/{REPO}/releases?per_page=100&page={page}"))
        if not batch:
            return
        yield from batch
        page += 1


def main() -> int:
    found = [r for r in releases() if not r.get("draft")]
    found.sort(key=lambda r: r.get("published_at") or "")
    modules: dict[str, dict] = {}
    for rel in found:
        asset = next((a for a in rel.get("assets", []) if a["name"] == "store.json"), None)
        if asset is None:
            continue
        fragment = json.loads(get(asset["browser_download_url"]))
        for mod in fragment.get("modules", []):
            entry = modules.setdefault(mod["id"], {**mod, "releases": []})
            # Newest metadata wins, older releases stay.
            for key in ("name", "kind", "description", "homepage"):
                if key in mod:
                    entry[key] = mod[key]
            known = {r["version"] for r in entry["releases"]}
            for r in mod.get("releases", []):
                if r["version"] not in known:
                    entry["releases"].append(r)
    index = {"version": 1, "modules": sorted(modules.values(), key=lambda m: m["id"])}
    with open("index.json", "w") as f:
        json.dump(index, f, indent=2)
        f.write("\n")
    print(f"{len(index['modules'])} modules from {len(found)} releases")
    return 0


if __name__ == "__main__":
    sys.exit(main())
