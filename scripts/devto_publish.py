"""Publish or update every devto/*.md article on dev.to.

Each file holds dev.to front matter (title, published, tags, cover_image).
The dev.to article id for each file is kept in devto/ids.json, so a file is
created once and updated on later pushes, never posted twice.
"""
import json
import os
import pathlib
import sys
import urllib.error
import urllib.request

API = "https://dev.to/api/articles"
key = os.environ.get("DEVTO_API_KEY", "")
if not key:
    print("DEVTO_API_KEY secret is not set, skipping dev.to publish.")
    sys.exit(0)

root = pathlib.Path(__file__).resolve().parent.parent / "devto"
ids_path = root / "ids.json"
ids = json.loads(ids_path.read_text()) if ids_path.exists() else {}


def call(method, url, body):
    req = urllib.request.Request(
        url,
        data=json.dumps(body).encode(),
        method=method,
        headers={"api-key": key, "Content-Type": "application/json",
                 "Accept": "application/vnd.forem.api-v1+json",
                 "User-Agent": "kvmdr-tech-articles"},
    )
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.loads(r.read())


failed = False
for md in sorted(root.glob("*.md")):
    body = {"article": {"body_markdown": md.read_text()}}
    name = md.name
    try:
        if name in ids:
            res = call("PUT", f"{API}/{ids[name]}", body)
            print(f"updated {name}: {res.get('url')}")
        else:
            res = call("POST", API, body)
            ids[name] = res["id"]
            ids_path.write_text(json.dumps(ids, indent=2) + "\n")
            print(f"created {name}: {res.get('url')}")
    except urllib.error.HTTPError as e:
        failed = True
        print(f"error {name}: HTTP {e.code} {e.read().decode()[:300]}")

sys.exit(1 if failed else 0)
