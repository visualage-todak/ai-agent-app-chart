#!/usr/bin/env python3
"""Regenerate covers/*.jpg, which are not stored in the GitHub repo.

The binary cover images (104 files) could not be uploaded through the
GitHub connector, so a fresh clone has no covers/ images and the chart
falls back to initial covers. Run this once after cloning:

    python3 fetch_covers.py            # fetch every missing cover
    python3 fetch_covers.py 104 21     # fetch only these ids
    python3 build.py                   # rebuild index.html afterwards

For each id in covers_ok.json it tries, in order:
1. the recorded source image URL in covers.json (may have expired), then
2. the og:image of the original Threads/X post in data.json.

Existing files are left untouched. Ids that fail both routes keep their
initial cover; they are listed at the end so they can be retried later.
Standard library only.
"""
import json
import os
import re
import sys
import urllib.request

ROOT = os.path.dirname(os.path.abspath(__file__))
UA = {"User-Agent": "Mozilla/5.0 (compatible; ai-agent-app-chart cover fetch)"}
MAGIC = (b"\xff\xd8\xff", b"\x89PNG", b"GIF8", b"RIFF")


def fetch(url, timeout=20):
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return resp.read()


def og_image(post_url):
    html = fetch(post_url).decode("utf-8", "ignore")
    for pattern in (
        r'<meta[^>]+property=["\']og:image["\'][^>]+content=["\']([^"\']+)',
        r'<meta[^>]+content=["\']([^"\']+)["\'][^>]+property=["\']og:image["\']',
    ):
        m = re.search(pattern, html)
        if m:
            return m.group(1).replace("&amp;", "&")
    return None


def save_cover(path, data):
    if len(data) < 1024 or not data.startswith(MAGIC):
        raise ValueError(f"not an image ({len(data)} bytes)")
    with open(path, "wb") as f:
        f.write(data)


def main(argv):
    os.chdir(ROOT)
    wanted = [str(a) for a in argv] or [str(i) for i in json.load(open("covers_ok.json"))]
    posts = {str(row[0]): row[7] for row in json.load(open("data.json"))}
    sources = json.load(open("covers.json")) if os.path.exists("covers.json") else {}
    os.makedirs("covers", exist_ok=True)

    done, skipped, failed = 0, 0, []
    for id_ in wanted:
        path = os.path.join("covers", f"{id_}.jpg")
        if os.path.exists(path) and os.path.getsize(path) > 1024:
            skipped += 1
            continue
        errors = []
        candidates = []
        if id_ in sources:
            candidates.append(sources[id_])
        if id_ in posts:
            try:
                found = og_image(posts[id_])
                if found and found not in candidates:
                    candidates.append(found)
            except Exception as e:  # post page blocked/expired: try recorded URL only
                errors.append(f"og:image: {e}")
        for url in candidates:
            try:
                save_cover(path, fetch(url))
                done += 1
                break
            except Exception as e:
                errors.append(str(e))
        else:
            failed.append(id_)
            print(f"  ! {id_}: {'; '.join(errors) or 'no image source'}")

    print(f"covers: {done} fetched, {skipped} already present, {len(failed)} failed"
          + (f" ({', '.join(failed)})" if failed else ""))
    if done:
        print("Now run: python3 build.py")
    return 1 if failed and not done and not skipped else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
