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
files += [f"covers/{i}.jpg" for i in covers_ok]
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
r = subprocess.run(["python3", HELPER, "POST", f"/v13/deployments?teamId={TEAM}", "@" + str(pf)],
                   capture_output=True, text=True, timeout=600)
try:
    j = json.loads(r.stdout)
except Exception:
    print("non-json", r.stdout[:500], r.stderr[:500]); sys.exit(1)
if r.returncode != 0:
    print("deploy failed", json.dumps(j)[:1000]); sys.exit(1)
dep_id = j["id"]; print("deployment", dep_id, j.get("readyState"), j.get("alias"))
for _ in range(30):
    time.sleep(5)
    r = subprocess.run(["python3", HELPER, "GET", f"/v13/deployments/{dep_id}?teamId={TEAM}"],
                       capture_output=True, text=True, timeout=120)
    j = json.loads(r.stdout)
    print("state", j.get("readyState"), j.get("alias"))
    if j.get("readyState") in ("READY", "ERROR", "CANCELED"):
        break
print("FINAL", j.get("readyState"), j.get("alias"))
