import os, json, time, threading
from datetime import datetime
from textual.app import App, ComposeResult
from textual.containers import Horizontal
from textual.theme import Theme
from textual.widgets import Static, Button
from . import metrics, checks, ai, ui, themes, settings
from .screens import SettingsScreen

BUTTONS = [("b_settings", "⚙ Settings"), ("b_ports", "⛶ Ports"), ("b_ai", "✦ AI"), ("b_pause", "⏸ Pause"),
           ("b_snap", "⤓ Snapshot"), ("b_mini", "▁ Mini"), ("b_quit", "✕ Quit")]

class PulseDeck(App):
    CSS = """
    #main {height: auto; width: 100%;}
    #bar {height: 1; width: 100%; margin-top: 1;}
    #bar Button {height: 1; min-width: 8; border: none; padding: 0 1; margin-right: 1; text-style: bold;}
    """
    BINDINGS = [("q", "quit", "Quit"), ("s", "settings", "Settings"), ("a", "ask_ai", "AI"),
                ("p", "toggle_ports", "Ports"), ("space", "toggle_pause", "Pause"),
                ("e", "snapshot", "Snapshot"), ("m", "toggle_mini", "Mini")]
    TITLE = "PulseDeck"

    def __init__(self, cfg, sett):
        super().__init__()
        self.st = {"cfg": cfg, "set": sett, "snap": {}, "chk": [], "dock": None, "ports": None,
                   "hist": {"cpu": [], "ram": []}, "ai": "", "show_detail": False, "paused": False,
                   "mini": bool(sett.get("mini")), "alerts": []}
        self.last = time.time()
        self.prev = {}
        self.timer = None
        self._prev_theme = sett["theme"]

    def compose(self) -> ComposeResult:
        yield Static(id="main")
        with Horizontal(id="bar"):
            for bid, label in BUTTONS:
                yield Button(label, id=bid)

    def on_mount(self):
        for k, p in themes.THEMES.items():
            self.register_theme(Theme(name=f"pd-{k}", primary=p["border"], secondary=p["accent"], accent=p["accent"],
                                      foreground=p["fg"], background=p["bg"], success=p["ok"], warning=p["warn"],
                                      error=p["bad"], surface=p["surface"], panel=p["panel"], dark=True))
        self.apply_theme(self.st["set"]["theme"])
        metrics.snapshot()
        self.timer = self.set_interval(self.st["set"]["interval"], self.tick)
        self.set_interval(6, self.slow)
        self.slow()
        self.query_one("#bar").display = not self.st["mini"]

    def apply_theme(self, name):
        self.st["set"]["theme"] = name
        self.theme = f"pd-{name}"
        self.redraw()

    def redraw(self):
        self.query_one("#main", Static).update(ui.render(self.st, self.size.width or 100))

    def on_resize(self, event):
        if self.st["snap"]:
            self.redraw()

    def slow(self):
        def work():
            cfg = self.st["cfg"]
            self.st["chk"] = [checks.run(c) for c in cfg.get("checks", [])]
            self.st["dock"] = checks.docker_status() if cfg.get("docker") and self.st["set"]["show_docker"] else None
            self.st["ports"] = metrics.listening()
        threading.Thread(target=work, daemon=True).start()

    def tick(self):
        now = time.time(); dt = now - self.last; self.last = now
        if self.st["paused"]:
            return
        s = self.st["snap"] = metrics.snapshot(dt)
        for k in ("cpu", "ram"):
            self.st["hist"][k].append(s[k]); del self.st["hist"][k][:-60]
        self.check_alerts(s)
        self.redraw()

    def check_alerts(self, s):
        th = self.st["cfg"]["thresholds"]
        vals = {"CPU": (s["cpu"], "cpu"), "RAM": (s["ram"], "ram"), "SSD": (s["disk"], "disk")}
        if s["gpu"]:
            vals["GPU"] = (s["gpu"][0]["util"], "gpu")
        for name, (v, key) in vals.items():
            red = metrics.led(v, th[key]) == "red"
            if red and not self.prev.get(name):
                self.st["alerts"].append((datetime.now().strftime("%H:%M"), f"{name} critical: {v:.0f}%"))
                del self.st["alerts"][:-20]
                if self.st["set"]["bell"]:
                    self.bell()
            self.prev[name] = red

    # actions
    def action_settings(self):
        self._prev_theme = self.st["set"]["theme"]
        self.push_screen(SettingsScreen(dict(self.st["set"])), self._after_settings)

    def _after_settings(self, res):
        if res is None:
            self.apply_theme(self._prev_theme)
            return
        self.st["set"].update(res)
        settings.save(self.st["set"])
        if self.timer: self.timer.stop()
        self.timer = self.set_interval(res["interval"], self.tick)
        self.apply_theme(res["theme"])
        self.slow()
        self.notify("Settings saved")

    def action_toggle_ports(self):
        self.st["show_detail"] = not self.st["show_detail"]; self.redraw()

    def action_toggle_pause(self):
        self.st["paused"] = not self.st["paused"]
        try: self.query_one("#b_pause", Button).label = "▶ Resume" if self.st["paused"] else "⏸ Pause"
        except Exception: pass
        self.redraw()

    def action_toggle_mini(self):
        self.st["mini"] = not self.st["mini"]
        self.st["set"]["mini"] = self.st["mini"]
        settings.save(self.st["set"])
        self.query_one("#bar").display = not self.st["mini"]
        self.redraw()

    def action_ask_ai(self):
        a = self.st["cfg"].get("ai", {})
        if not a.get("enabled"):
            self.st["ai"] = "AI is off. Set ai.enabled: true in config.yaml (needs Ollama)."
            self.redraw(); return
        self.st["ai"] = "Thinking..."; self.redraw()
        def work():
            ctx = dict(self.st["snap"]); ctx["ports"] = self.st["ports"]
            self.st["ai"] = ai.explain(ctx, self.st["chk"], a)
        threading.Thread(target=work, daemon=True).start()

    def action_snapshot(self):
        d = os.path.join(settings.HOME, "snapshots")
        try:
            os.makedirs(d, exist_ok=True)
            p = os.path.join(d, "pulsedeck-" + datetime.now().strftime("%Y%m%d-%H%M%S") + ".json")
            with open(p, "w", encoding="utf-8") as f:
                json.dump({"user": self.st["set"]["username"], "time": datetime.now().isoformat(),
                           "snapshot": self.st["snap"], "checks": self.st["chk"], "ports": self.st["ports"]},
                          f, indent=2, default=str)
            self.notify("Saved " + p)
        except Exception as e:
            self.notify(f"Snapshot failed: {e}", severity="error")

    def on_button_pressed(self, event):
        {"b_settings": self.action_settings, "b_ports": self.action_toggle_ports, "b_ai": self.action_ask_ai,
         "b_pause": self.action_toggle_pause, "b_snap": self.action_snapshot, "b_mini": self.action_toggle_mini,
         "b_quit": self.exit}.get(event.button.id, lambda: None)()

    def on_click(self, event):
        if self.st["mini"]:
            self.action_toggle_mini()
