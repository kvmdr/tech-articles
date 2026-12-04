"""Publish or update every devto/*.md article on dev.to, then on the blog.

Each file holds dev.to front matter (title, published, tags, cover_image).
dev.to ids are kept in devto/ids.json and blog (Hashnode) ids in
hashnode/ids.json, so a file is created once and updated on later pushes,
never posted twice. The blog copy points back to dev.to as the original.
If images/<cover name>-1600x840.png exists it is used as the blog cover,
because the blog crops covers to that shape.
"""
import json
import os
import pathlib
import re
import sys
import time
import urllib.error
import urllib.request

ROOT = pathlib.Path(__file__).resolve().parent.parent
DEVTO_API = "https://dev.to/api/articles"
HN_API = "https://gql-beta.hashnode.com/"
HN_PUBLICATION = "6b0cac95db614eaaad6c0965"
UA = "kvmdr-tech-articles"
devto_key = os.environ.get("DEVTO_API_KEY", "")
hn_token = os.environ.get("HASHNODE_TOKEN", "")


def load(p):
    return json.loads(p.read_text()) if p.exists() else {}


def save(p, d):
    p.parent.mkdir(exist_ok=True)
    p.write_text(json.dumps(d, indent=2) + "\n")


def http(method, url, body, headers):
    """Send one request; on HTTP 429 wait and retry, up to 4 tries."""
    for attempt in range(4):
        req = urllib.request.Request(url, data=json.dumps(body).encode() if body is not None else None,
                                     method=method, headers={"Content-Type": "application/json",
                                                             "User-Agent": UA, **headers})
        try:
            with urllib.request.urlopen(req, timeout=30) as r:
                return json.loads(r.read())
        except urllib.error.HTTPError as e:
            if e.code != 429 or attempt == 3:
                raise
            wait = int(e.headers.get("Retry-After") or 0) or 35
            print(f"rate limited by {url.split('/')[2]}, waiting {wait}s")
            time.sleep(wait)


def front_matter(md):
    m = re.match(r"^---\n(.*?)\n---\n", md, re.S)
    fm = {}
    if m:
        for line in m.group(1).splitlines():
            if ":" in line:
                k, v = line.split(":", 1)
                fm[k.strip()] = v.strip()
    body = md[m.end():].lstrip() if m else md
    return fm, body


def hn(query, variables):
    res = http("POST", HN_API, {"query": query, "variables": variables}, {"Authorization": hn_token})
    if res.get("errors"):
        raise RuntimeError(json.dumps(res["errors"])[:400])
    return res["data"]


devto_ids_p, hn_ids_p = ROOT / "devto" / "ids.json", ROOT / "hashnode" / "ids.json"
devto_ids, hn_ids = load(devto_ids_p), load(hn_ids_p)
failed = False

if not devto_key:
    print("DEVTO_API_KEY secret is not set, skipping.")
    sys.exit(0)

# CHANGED_FILES (set by the workflow on push) lists the devto/*.md files changed in
# that push. Only those, plus articles not yet on dev.to, are sent, so a push does
# not resend every article and trip dev.to's rate limit. A manual run (no
# CHANGED_FILES) sends everything.
changed_env = os.environ.get("CHANGED_FILES")
changed = None if changed_env is None else {pathlib.Path(p).name for p in changed_env.split()}
sent = 0

for md_path in sorted((ROOT / "devto").glob("*.md")):
    name, md = md_path.name, md_path.read_text()
    if changed is not None and name not in changed and name in devto_ids:
        continue
    if sent:
        time.sleep(5)
    sent += 1
    fm, body = front_matter(md)
    h = {"api-key": devto_key, "Accept": "application/vnd.forem.api-v1+json"}
    try:
        payload = {"article": {"body_markdown": md}}
        if name in devto_ids:
            res = http("PUT", f"{DEVTO_API}/{devto_ids[name]}", payload, h)
            print(f"dev.to updated {name}: {res.get('url')}")
        else:
            res = http("POST", DEVTO_API, payload, h)
            devto_ids[name] = res["id"]
            save(devto_ids_p, devto_ids)
            print(f"dev.to created {name}: {res.get('url')}")
        devto_url = res.get("url")
    except urllib.error.HTTPError as e:
        failed = True
        print(f"dev.to error {name}: HTTP {e.code} {e.read().decode()[:300]}")
        continue

    if not hn_token or fm.get("published", "").lower() != "true":
        continue
    cover = fm.get("cover_image", "")
    wide = re.sub(r"\.png$", "-1600x840.png", cover)
    if wide != cover and (ROOT / "images" / wide.rsplit("/", 1)[-1]).exists():
        cover = wide
    tags = [t.strip() for t in fm.get("tags", "").split(",") if t.strip()]
    inp = {"title": fm.get("title", "").strip('"'), "contentMarkdown": body,
           "originalArticleURL": devto_url, "coverImage": cover or None,
           "tags": [{"slug": t, "name": t} for t in tags]}
    try:
        if name in hn_ids:
            inp["id"] = hn_ids[name]
            d = hn("mutation($input: UpdatePostInput!){updatePost(input:$input){post{url}}}", {"input": inp})
            print(f"blog updated {name}: {d['updatePost']['post']['url']}")
        else:
            inp["publicationId"] = HN_PUBLICATION
            d = hn("mutation($input: PublishPostInput!){publishPost(input:$input){post{id url}}}", {"input": inp})
            hn_ids[name] = d["publishPost"]["post"]["id"]
            save(hn_ids_p, hn_ids)
            print(f"blog created {name}: {d['publishPost']['post']['url']}")
    except Exception as e:
        failed = True
        print(f"blog error {name}: {str(e)[:300]}")

sys.exit(1 if failed else 0)
