import argparse, json
from . import config, metrics, api, settings, themes

def main():
    ap = argparse.ArgumentParser(prog="pulsedeck", description="Free terminal control center")
    ap.add_argument("-c", "--config"); ap.add_argument("--json", action="store_true", help="print one snapshot and exit")
    ap.add_argument("--api", action="store_true", help="enable local metrics API")
    ap.add_argument("--theme", help="theme name"); ap.add_argument("--user", help="display name")
    ap.add_argument("--mini", action="store_true", help="start in mini mode")
    ap.add_argument("--themes", action="store_true", help="list themes")
    a = ap.parse_args()
    if a.themes:
        for k, v in themes.THEMES.items(): print(f"{k:12} {v['label']}")
        return
    cfg = config.load(a.config)
    if a.json:
        metrics.snapshot(); print(json.dumps(metrics.snapshot(), default=str, indent=2)); return
    sett = settings.load()
    if a.theme in themes.THEMES: sett["theme"] = a.theme
    if a.user: sett["username"] = a.user[:24]
    if a.mini: sett["mini"] = True
    if a.api or cfg.get("api", {}).get("enabled"):
        c = cfg.get("api", {}); api.start(c.get("host", "127.0.0.1"), c.get("port", 9109))
    from .app import PulseDeck
    PulseDeck(cfg, sett).run()

if __name__ == "__main__":
    main()
