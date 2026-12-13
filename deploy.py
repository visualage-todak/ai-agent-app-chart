import base64, json, pathlib, subprocess, sys, time
root = pathlib.Path(__file__).parent
HELPER = str(pathlib.Path.home() / "workspace/custom-connectors/custom.vercel-api/bin/vercel.py")
import os
TEAM = os.environ.get("VERCEL_TEAM_ID", "")
PROJECT = "ai-agent-app-chart"

files = ["index.html", "invites.html", "api/_shared.js", "api/_invites.js",
         "api/likes.js", "api/like.js", "api/register.js", "api/postlikes.js",
         "api/invites.js", "api/invite-action.js"]
covers_ok = json.loads((root / "covers_ok.json").read_text())
# 없는 썸네일은 건너뛴다(그 앱은 이니셜 커버로 보임).
files += [f"covers/{i}.jpg" for i in covers_ok if (root / f"covers/{i}.jpg").exists()]
payload = {
    "name": PROJECT, "project": PROJECT, "target": "production",
    "projectSettings": {"framework": None},
    "files": [{"file": rel,
               "data": base64.b64encode((root / rel).read_bytes()).decode(),
               "encoding": "base64"} for rel in files],
}
pf = root / "_deploy.json"
pf.write_text(json.dumps(payload))
print("payload files", len(files), "bytes", pf.stat().st_size)
TOKEN = os.environ.get("VERCEL_TOKEN", "")


class R:  # subprocess 결과와 같은 모양으로 맞춘다
    def __init__(self, code, out): self.returncode, self.stdout, self.stderr = code, out, ""


def api(method, path, body_file=None):
    """VERCEL_TOKEN이 있으면(GitHub Actions) Vercel API를 직접, 없으면 기존 도우미를 쓴다."""
    if not TOKEN:
        args = ["python3", HELPER, method, path] + (["@" + str(body_file)] if body_file else [])
        return subprocess.run(args, capture_output=True, text=True, timeout=600)
    import urllib.request, urllib.error
    data = pathlib.Path(body_file).read_bytes() if body_file else None
    req = urllib.request.Request("https://api.vercel.com" + path, data=data, method=method,
                                 headers={"Authorization": f"Bearer {TOKEN}", "Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=600) as resp:
            return R(0, resp.read().decode())
    except urllib.error.HTTPError as e:
        return R(1, e.read().decode())


r = api("POST", f"/v13/deployments?teamId={TEAM}", pf)
try:
    j = json.loads(r.stdout)
except Exception:
    print("non-json", r.stdout[:500], r.stderr[:500]); sys.exit(1)
if r.returncode != 0:
    print("deploy failed", json.dumps(j)[:1000]); sys.exit(1)
dep_id = j["id"]; print("deployment", dep_id, j.get("readyState"), j.get("alias"))
for _ in range(30):
    time.sleep(5)
    r = api("GET", f"/v13/deployments/{dep_id}?teamId={TEAM}")
    j = json.loads(r.stdout)
    print("state", j.get("readyState"), j.get("alias"))
    if j.get("readyState") in ("READY", "ERROR", "CANCELED"):
        break
print("FINAL", j.get("readyState"), j.get("alias"))
if j.get("readyState") != "READY":
    sys.exit(1)
