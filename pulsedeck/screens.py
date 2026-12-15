from textual.app import ComposeResult
from textual.screen import ModalScreen
from textual.containers import Vertical, VerticalScroll, Horizontal
from textual.widgets import Label, Input, Select, Checkbox, Button
from .themes import THEMES
from .settings import INTERVALS

SWITCHES = [("show_gpu", "Show GPU"), ("show_ports", "Show ports summary"), ("show_docker", "Show Docker"),
            ("show_cores", "Per-core bars"), ("bell", "Alert bell on red")]

class SettingsScreen(ModalScreen):
    DEFAULT_CSS = """
    SettingsScreen {align: center middle;}
    #dlg {width: 58; height: auto; max-height: 90%; background: $panel; border: round $primary; padding: 1 2;}
    #dlg Label {margin-top: 1;}
    #dlg Checkbox {border: none; height: 1; padding: 0; margin-top: 0; background: transparent;}
    #btns {height: 3; margin-top: 1;}
    #btns Button {margin-right: 2;}
    """
    BINDINGS = [("escape", "cancel", "Cancel")]

    def __init__(self, s):
        super().__init__()
        self.s = dict(s)

    def compose(self) -> ComposeResult:
        with VerticalScroll(id="dlg"):
            yield Label("⚙  PulseDeck settings")
            yield Label("Username")
            yield Input(value=self.s["username"], id="username", max_length=24)
            yield Label("Theme (live preview)")
            yield Select([(v["label"], k) for k, v in THEMES.items()], value=self.s["theme"],
                         allow_blank=False, id="theme")
            yield Label("Refresh rate")
            yield Select([(f"{x}s", x) for x in INTERVALS], value=self.s["interval"],
                         allow_blank=False, id="interval")
            yield Label("Panels")
            for key, label in SWITCHES:
                yield Checkbox(label, value=bool(self.s[key]), id=key)
            with Horizontal(id="btns"):
                yield Button("Save", variant="success", id="save")
                yield Button("Cancel", id="cancel")

    def on_select_changed(self, event):
        if event.select.id == "theme" and event.value is not None:
            self.app.apply_theme(event.value)

    def on_button_pressed(self, event):
        event.stop()
        if event.button.id == "save":
            r = dict(self.s)
            r["username"] = (self.query_one("#username", Input).value.strip() or self.s["username"])[:24]
            r["theme"] = self.query_one("#theme", Select).value
            r["interval"] = self.query_one("#interval", Select).value
            for key, _ in SWITCHES:
                r[key] = self.query_one(f"#{key}", Checkbox).value
            self.dismiss(r)
        else:
            self.dismiss(None)

    def action_cancel(self):
        self.dismiss(None)
