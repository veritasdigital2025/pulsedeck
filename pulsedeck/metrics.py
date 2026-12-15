import psutil, shutil, subprocess, os
try:
    import pynvml
    pynvml.nvmlInit(); _NV = True
except Exception:
    _NV = False

NCPU = psutil.cpu_count() or 1
_procs = {}
_last = {"net": None}

KNOWN = {
    135: "Windows RPC", 139: "NetBIOS", 445: "SMB / file sharing", 2869: "UPnP / SSDP",
    5040: "Windows device platform", 2179: "Hyper-V / VM console", 3389: "Remote Desktop",
    5985: "WinRM", 5432: "PostgreSQL", 5433: "PostgreSQL (alt)", 8000: "Dev API",
    9222: "Chrome DevTools (debug)", 11434: "Ollama", 80: "HTTP", 443: "HTTPS",
}

def led(value, th):
    a, r = th
    return "green" if value < a else ("yellow" if value < r else "red")

def gpu():
    if _NV:
        try:
            out = []
            for i in range(pynvml.nvmlDeviceGetCount()):
                h = pynvml.nvmlDeviceGetHandleByIndex(i)
                n = pynvml.nvmlDeviceGetName(h)
                n = n.decode() if isinstance(n, bytes) else n
                u = pynvml.nvmlDeviceGetUtilizationRates(h).gpu
                m = pynvml.nvmlDeviceGetMemoryInfo(h)
                t = pynvml.nvmlDeviceGetTemperature(h, 0)
                out.append({"name": n, "util": u, "vram": m.used * 100 / m.total, "temp": t})
            return out
        except Exception:
            return []
    if shutil.which("nvidia-smi"):
        try:
            s = subprocess.run(["nvidia-smi", "--query-gpu=name,utilization.gpu,memory.used,memory.total,temperature.gpu",
                                "--format=csv,noheader,nounits"], capture_output=True, text=True, timeout=3).stdout
            res = []
            for line in s.strip().splitlines():
                n, u, mu, mt, t = [x.strip() for x in line.split(",")]
                res.append({"name": n, "util": float(u), "vram": float(mu) * 100 / float(mt), "temp": float(t)})
            return res
        except Exception:
            return []
    return []

def temp():
    try:
        t = psutil.sensors_temperatures()
        vals = [x.current for v in t.values() for x in v if x.current]
        return max(vals) if vals else None
    except Exception:
        return None

def battery():
    try:
        b = psutil.sensors_battery()
        return None if b is None else {"percent": b.percent, "plugged": bool(b.power_plugged)}
    except Exception:
        return None

def net_rate(dt):
    c = psutil.net_io_counters()
    p = _last["net"]; _last["net"] = c
    if not p or dt <= 0: return 0.0, 0.0
    return (c.bytes_recv - p.bytes_recv) / dt, (c.bytes_sent - p.bytes_sent) / dt

def top_procs(n=3):
    res, alive = [], set()
    for p in psutil.process_iter(["pid", "name"]):
        pid = p.info["pid"]
        alive.add(pid)
        if pid == 0:
            continue
        pr = _procs.get(pid)
        if pr is None:
            pr = _procs[pid] = p
            try: pr.cpu_percent(None)
            except Exception: pass
            continue
        try:
            res.append((pr.cpu_percent(None) / NCPU, p.info["name"] or "?"))
        except Exception:
            _procs.pop(pid, None)
    for k in list(_procs):
        if k not in alive: _procs.pop(k, None)
    res.sort(reverse=True)
    return res[:n]

def snapshot(dt=1.0):
    vm = psutil.virtual_memory()
    d = psutil.disk_usage(os.path.abspath(os.sep))
    down, up = net_rate(dt)
    return {
        "cpu": psutil.cpu_percent(), "cores": psutil.cpu_percent(percpu=True),
        "ram": vm.percent, "disk": d.percent, "disk_free": d.free / 2**30,
        "temp": temp(), "gpu": gpu(), "battery": battery(),
        "down": down, "up": up, "top": top_procs(3),
    }

def _scope(ip):
    if ip in ("127.0.0.1", "::1"): return "local"
    if ip in ("0.0.0.0", "::"): return "all"
    return "lan"

def listening():
    seen = {}
    try:
        conns = psutil.net_connections(kind="inet")
    except Exception:
        return []
    for c in conns:
        if c.status != "LISTEN" or not c.laddr:
            continue
        name = "System" if c.pid in (0, 4) else "?"
        if c.pid and c.pid > 4:
            try: name = psutil.Process(c.pid).name()
            except Exception: name = "pid %s" % c.pid
        seen.setdefault((c.laddr.port, _scope(c.laddr.ip)), name)
    out = []
    for (port, scope), name in sorted(seen.items()):
        note = KNOWN.get(port) or ("RPC dynamic" if port >= 49152 else "")
        out.append({"port": port, "scope": scope, "proc": name, "note": note})
    return out
