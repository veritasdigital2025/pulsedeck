"""Color palettes. Add your own by appending an entry to THEMES."""
def _t(label, bg, fg, border, accent, ok, warn, bad, surface=None, panel=None, dim="#6b7280"):
    return {"label": label, "bg": bg, "fg": fg, "border": border, "accent": accent, "ok": ok,
            "warn": warn, "bad": bad, "surface": surface or bg, "panel": panel or bg, "dim": dim}

THEMES = {
    "cyberpunk": _t("Cyberpunk", "#0b0f1a", "#e6edf3", "#ff2d95", "#00e5ff", "#39ff14", "#ffb000", "#ff2d55", "#121829", "#161d33"),
    "synthwave": _t("Synthwave", "#1a0b2e", "#f2e9ff", "#ff71ce", "#01cdfe", "#05ffa1", "#fffb96", "#ff3864", "#241041", "#2d1650"),
    "napster": _t("Napster (inspired)", "#0d0d0d", "#f5f5f5", "#ff6a00", "#ffd1a1", "#5be37d", "#ffb000", "#ff3b30", "#161616", "#1d1d1d"),
    "walkman": _t("Walkman (inspired)", "#0e2a47", "#e8eef4", "#c0c6cc", "#ff8c1a", "#5be37d", "#ffb000", "#ff4d4d", "#123558", "#163e66"),
    "tokyo-night": _t("Tokyo Night", "#1a1b26", "#a9b1d6", "#7aa2f7", "#bb9af7", "#9ece6a", "#e0af68", "#f7768e", "#1f2335", "#24283b"),
    "catppuccin": _t("Catppuccin Mocha", "#1e1e2e", "#cdd6f4", "#cba6f7", "#89dceb", "#a6e3a1", "#f9e2af", "#f38ba8", "#181825", "#313244"),
    "dracula": _t("Dracula", "#282a36", "#f8f8f2", "#bd93f9", "#ff79c6", "#50fa7b", "#f1fa8c", "#ff5555", "#21222c", "#343746"),
    "rose-pine": _t("Rose Pine", "#191724", "#e0def4", "#c4a7e7", "#ebbcba", "#9ccfd8", "#f6c177", "#eb6f92", "#1f1d2e", "#26233a"),
    "nord": _t("Nord", "#2e3440", "#d8dee9", "#88c0d0", "#81a1c1", "#a3be8c", "#ebcb8b", "#bf616a", "#3b4252", "#434c5e"),
    "gruvbox": _t("Gruvbox", "#282828", "#ebdbb2", "#fabd2f", "#83a598", "#b8bb26", "#fe8019", "#fb4934", "#32302f", "#3c3836"),
    "matrix": _t("Matrix", "#000000", "#b6ffb6", "#00ff41", "#00ff41", "#00ff41", "#d6ff00", "#ff3030", "#041004", "#071a07"),
}
DEFAULT_THEME = "cyberpunk"

def get(name):
    return THEMES.get(name, THEMES[DEFAULT_THEME])
