import os, tempfile
os.environ["PULSEDECK_HOME"] = tempfile.mkdtemp()
from pulsedeck import metrics, checks, api, ui, themes, settings, config

def _state(theme, mini=False):
    s = metrics.snapshot(); s = metrics.snapshot()
    sett = settings.defaults(); sett["theme"] = theme; sett["show_cores"] = True
    return {"cfg": config.load(), "set": sett, "snap": s, "chk": [{"name": "x", "ok": True, "ms": 5, "color": "green"}],
            "dock": [{"name": "d", "status": "Up", "color": "green"}],
            "ports": [{"port": 135, "scope": "all", "proc": "svchost.exe", "note": "Windows RPC"}],
            "hist": {"cpu": [1, 50], "ram": [3, 4]}, "ai": "", "show_detail": True, "paused": False,
            "mini": mini, "alerts": [("00:00", "CPU critical: 95%")]}

def test_led():
    assert metrics.led(10, [70, 90]) == "green" and metrics.led(95, [70, 90]) == "red"

def test_all_themes_render():
    assert len(themes.THEMES) >= 10
    for t in themes.THEMES:
        assert ui.render(_state(t)) is not None
        assert ui.render(_state(t, mini=True)) is not None

def test_settings_roundtrip():
    d = settings.defaults(); d["username"] = "Neo"; d["theme"] = "walkman"
    assert settings.save(d)
    assert settings.load()["username"] == "Neo" and settings.load()["theme"] == "walkman"

def test_ports_and_tcp():
    assert isinstance(metrics.listening(), list)
    assert checks.tcp("127.0.0.1", 1, 0.3)[0] is False

def test_prom():
    assert "pulsedeck_cpu_percent" in api.prometheus(metrics.snapshot())
