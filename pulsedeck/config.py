import os, yaml
DEFAULT = os.path.join(os.path.dirname(os.path.dirname(__file__)), "config.yaml")
BASE = {"interval": 1.5,
        "thresholds": {"cpu": [70, 90], "ram": [75, 90], "disk": [80, 92], "gpu": [75, 92], "temp": [75, 90]},
        "checks": [], "docker": True, "api": {}, "ai": {}}
def load(path=None):
    cfg = dict(BASE)
    for p in (path, "config.yaml", os.path.expanduser("~/.pulsedeck.yaml"), DEFAULT):
        if p and os.path.isfile(p):
            with open(p, encoding="utf-8") as f:
                cfg.update(yaml.safe_load(f) or {})
            break
    return cfg
