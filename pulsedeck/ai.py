import json, urllib.request

def explain(snapshot, checks, cfg):
    prompt = ("You are a concise sysadmin. In max 5 bullet points, explain the health of this machine "
              "and what to fix first.\nMetrics: " + json.dumps(snapshot, default=str)[:1800] +
              "\nChecks: " + json.dumps(checks, default=str)[:800])
    body = json.dumps({"model": cfg["model"], "prompt": prompt, "stream": False}).encode()
    req = urllib.request.Request(cfg["url"].rstrip("/") + "/api/generate", body, {"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            return json.loads(r.read())["response"]
    except Exception as e:
        return f"AI unavailable: {e}"
