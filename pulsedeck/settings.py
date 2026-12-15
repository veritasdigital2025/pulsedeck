import json, os, getpass
from .themes import THEMES, DEFAULT_THEME

HOME = os.environ.get("PULSEDECK_HOME") or os.path.join(os.path.expanduser("~"), ".pulsedeck")
FILE = os.path.join(HOME, "settings.json")
INTERVALS = [0.5, 1.0, 1.5, 2.0, 5.0]

def _user():
    try: return getpass.getuser()
    except Exception: return "user"

def defaults():
    return {"username": _user(), "theme": DEFAULT_THEME, "interval": 1.5, "mini": False,
            "show_gpu": True, "show_ports": True, "show_docker": True, "show_cores": False, "bell": True}

def load():
    d = defaults()
    try:
        with open(FILE, encoding="utf-8") as f:
            d.update(json.load(f))
    except Exception:
        pass
    if d["theme"] not in THEMES: d["theme"] = DEFAULT_THEME
    if d["interval"] not in INTERVALS: d["interval"] = 1.5
    d["username"] = (str(d["username"]).strip() or _user())[:24]
    return d

def save(d):
    try:
        os.makedirs(HOME, exist_ok=True)
        with open(FILE, "w", encoding="utf-8") as f:
            json.dump(d, f, indent=2)
        return True
    except Exception:
        return False
