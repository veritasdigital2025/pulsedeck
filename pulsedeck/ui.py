import socket, time, psutil
from rich.text import Text
from rich.table import Table
from rich.panel import Panel
from rich.console import Group
from .metrics import led
from . import themes

SP = "▁▂▃▄▅▆▇█"
HOST = socket.gethostname()

def spark(h, n=14):
    return "".join(SP[min(7, max(0, int(v / 12.5)))] for v in h[-n:])

def meter(v, color, dim, w=12):
    f = max(0, min(w, round(v / 100 * w)))
    return Text("▰" * f, style=color) + Text("▱" * (w - f), style=dim)

def fmt_rate(b):
    return f"{b/1048576:.1f} MB/s" if b > 1048576 else f"{b/1024:.0f} KB/s"

def uptime():
    s = int(time.time() - psutil.boot_time())
    return f"{s//86400}d {s%86400//3600}h" if s > 86400 else f"{s//3600}h {s%3600//60}m"

def _c(P, name):
    return {"green": P["ok"], "yellow": P["warn"], "red": P["bad"]}[name]

def mini(st, P, width=100):
    s, th, S = st["snap"], st["cfg"]["thresholds"], st["set"]
    t = Text(no_wrap=True, overflow="ellipsis")
    t.append(f" ◢ PD ◣ @{S['username']} ", style=f"bold {P['border']}")
    items = [("CPU", s["cpu"], "cpu"), ("RAM", s["ram"], "ram"), ("SSD", s["disk"], "disk")]
    if S["show_gpu"] and s["gpu"]:
        items.append(("GPU", s["gpu"][0]["util"], "gpu"))
    for label, v, key in items:
        c = _c(P, led(v, th[key]))
        t.append("● ", style=f"bold {c}"); t.append(f"{label} {v:.0f}%  ", style=P["fg"])
    if width >= 78:
        t.append(f"↓{fmt_rate(s['down'])} ↑{fmt_rate(s['up'])}", style=P["accent"])
    if width >= 92:
        t.append("  [m] expand", style=P["dim"])
    return t

def render(st, width=100):
    cfg, s, S = st["cfg"], st["snap"], st["set"]
    th = cfg["thresholds"]
    P = themes.get(S["theme"])
    if not s:
        return Panel("starting...", border_style=P["border"])
    if st["mini"]:
        return mini(st, P, width)
    bw = 12 if width >= 60 else 7
    L = Table.grid(padding=(0, 1))
    def row(label, v, key, extra=""):
        c = _c(P, led(v, th[key]))
        L.add_row(Text("●", style=f"bold {c}"), Text(label, style=f"bold {P['fg']}"), meter(v, c, P["dim"], bw),
                  Text(f"{v:3.0f}%", style=c), Text(extra, style=P["accent"]))
    row("CPU", s["cpu"], "cpu", spark(st["hist"]["cpu"]))
    row("RAM", s["ram"], "ram", spark(st["hist"]["ram"]))
    row("SSD", s["disk"], "disk", f"{s['disk_free']:.0f} GB free")
    if S["show_gpu"]:
        for g in s["gpu"][:1]:
            row("GPU", g["util"], "gpu", f"{g['vram']:.0f}% VRAM {g['temp']:.0f}°")
    if S["show_cores"] and s.get("cores"):
        L.add_row("", Text("CORES", style=f"bold {P['fg']}"), Text("".join(SP[min(7, int(v / 12.5))] for v in s["cores"]), style=P["accent"]), "", "")
    R = Table.grid(padding=(0, 1))
    R.add_row(Text("●", style=f"bold {P['ok']}"), Text("NET", style=f"bold {P['fg']}"),
              Text(f"↓{fmt_rate(s['down'])} ↑{fmt_rate(s['up'])}", style=P["accent"]))
    b = s.get("battery")
    if b:
        bc = P["bad"] if b["percent"] < 15 and not b["plugged"] else (P["warn"] if b["percent"] < 30 and not b["plugged"] else P["ok"])
        R.add_row(Text("●", style=f"bold {bc}"), Text("BAT", style=f"bold {P['fg']}"),
                  Text(f"{b['percent']:.0f}%{' ⚡' if b['plugged'] else ''}", style=bc))
    for c in st["chk"][:5]:
        ms = f"{c['ms']:.0f}ms" if c["ms"] else "DOWN"
        col = _c(P, c["color"])
        R.add_row(Text("●", style=f"bold {col}"), Text(c["name"], style=P["fg"]), Text(ms, style=col))
    if S["show_docker"] and st["dock"]:
        bad = sum(1 for d in st["dock"] if d["color"] != "green")
        col = P["bad"] if bad else P["ok"]
        R.add_row(Text("●", style=f"bold {col}"), Text("Docker", style=P["fg"]), Text(f"{len(st['dock'])-bad}/{len(st['dock'])} ok", style=col))
    if width >= 86:
        outer = Table.grid(padding=(0, 3)); outer.add_row(L, R)
        parts = [outer]
    else:
        parts = [L, Text(""), R]
    ports = st["ports"]
    if S["show_ports"] and ports is not None:
        exp = [p for p in ports if p["scope"] != "local"]
        warn = [p for p in exp if p["port"] in (9222, 3389, 5985, 5432, 5433)]
        line = Text()
        line.append("PORTS ", style=f"bold {P['fg']}")
        line.append(f"{len(ports)-len(exp)} local", style=P["ok"])
        line.append("  ")
        line.append(f"{len(exp)} reachable from network", style=P["warn"] if exp else P["ok"])
        if warn:
            line.append("  ⚠ " + ",".join(str(p["port"]) for p in warn), style=P["bad"])
        parts.append(line)
        if st["show_detail"]:
            pt = Table(box=None, padding=(0, 1), header_style=P["accent"])
            for h in ("port", "scope", "process", "what"):
                pt.add_column(h)
            for p in sorted(ports, key=lambda p: (p["scope"] == "local", p["port"]))[:18]:
                c = P["ok"] if p["scope"] == "local" else P["warn"]
                pt.add_row(str(p["port"]), Text(p["scope"].upper(), style=c), p["proc"][:20], p["note"])
            parts.append(pt)
    tc = "  ".join(f"{n[:14]} {c:.0f}%" for c, n in s["top"])
    parts.append(Text(tc, style=P["dim"]))
    if st["alerts"]:
        ts, msg = st["alerts"][-1]
        parts.append(Text(f"⚠ {ts} {msg}", style=P["bad"]))
    if st["ai"]:
        parts.append(Panel(Text(st["ai"], style=P["fg"]), title="AI", border_style=P["accent"]))
    title = "◢ PULSEDECK ◣" + ("  ⏸ PAUSED" if st["paused"] else "")
    return Panel(Group(*parts), title=title, title_align="left",
                 subtitle=f"@{S['username']} · {HOST} · up {uptime()}",
                 border_style=P["border"], padding=(0, 1))
