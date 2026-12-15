import socket, time, subprocess, shutil, urllib.request

def tcp(host, port, timeout=2):
    t = time.perf_counter()
    try:
        with socket.create_connection((host, int(port)), timeout=timeout):
            return True, (time.perf_counter() - t) * 1000
    except OSError:
        return False, None

def http(url, timeout=3):
    t = time.perf_counter()
    try:
        with urllib.request.urlopen(url, timeout=timeout) as r:
            return r.status < 500, (time.perf_counter() - t) * 1000
    except Exception as e:
        code = getattr(e, "code", None)
        if code and code < 500:
            return True, (time.perf_counter() - t) * 1000
        return False, None

def run(check):
    if check.get("type") == "tcp":
        ok, ms = tcp(check["host"], check["port"], check.get("timeout", 2))
    else:
        ok, ms = http(check["url"], check.get("timeout", 3))
    color = "red" if not ok else ("yellow" if ms and ms > 500 else "green")
    return {"name": check["name"], "ok": ok, "ms": ms, "color": color}

def docker_status():
    if not shutil.which("docker"):
        return None
    try:
        s = subprocess.run(["docker", "ps", "-a", "--format", "{{.Names}}|{{.Status}}"],
                           capture_output=True, text=True, timeout=4)
        if s.returncode != 0: return []
        out = []
        for l in s.stdout.strip().splitlines():
            n, st = l.split("|", 1)
            c = "red" if "unhealthy" in st or st.startswith("Exited") else ("yellow" if "starting" in st else "green")
            out.append({"name": n, "status": st, "color": c})
        return out
    except Exception:
        return []
