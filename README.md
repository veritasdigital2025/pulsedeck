# PulseDeck

> A small, good-looking system monitor for your terminal. LED indicators, open ports, GPU, Docker and 11 themes in about ten rows of screen.

[![CI](https://github.com/veritasdigital2025/pulsedeck/actions/workflows/ci.yml/badge.svg)](https://github.com/veritasdigital2025/pulsedeck/actions/workflows/ci.yml)
![License: MIT](https://img.shields.io/badge/license-MIT-green)
![Python 3.9+](https://img.shields.io/badge/python-3.9%2B-blue)

**Languages:** English | [Español](README.es.md) | [Français](README.fr.md) | [Deutsch](README.de.md) | [Português](README.pt.md)

![PulseDeck running in a terminal on Windows](docs/screenshot.png)

Real capture on Windows with an NVIDIA laptop GPU. From the top: CPU, RAM, SSD and GPU rows with LEDs and bars, per-core bars, network, battery and connectivity checks on the right, the ports summary, the busiest processes, the alert log (the SSD turned red at 99%) and the clickable button bar.

<details>
<summary>Plain-text sample and mini mode</summary>

```text
╭─ ◢ PULSEDECK ◣ ──────────────────────────────────────────────────────────────────────────────────────╮
│ ● CPU ▰▰▰▱▱▱▱▱▱▱▱▱  23% ▁▂▃▂▂▄▂▃▁▂     ● NET            ↓180 KB/s ↑20 KB/s           │
│ ● RAM ▰▰▰▰▰▰▰▱▱▱▱▱  58% ▅▅▅▅▅▅▅▅▅▅     ● BAT            82% ⚡                       │
│ ● SSD ▰▰▰▰▰▰▰▰▰▱▱▱  71% 220 GB free    ● Cloudflare DNS 24ms                         │
│ ● GPU ▰▰▰▰▱▱▱▱▱▱▱▱  34% 22% VRAM 52°   ● Google HTTPS   181ms                        │
│                                        ● Ollama         12ms                         │
│                                        ● Docker         2/2 ok                       │
│ PORTS 2 local  2 reachable from network                                              │
│ python.exe 14%  chrome.exe 6%  Code.exe 3%                                           │
╰────────────────────────────── @neo · my-pc · up 0h 25m ──────────────────────────────╯
```

Mini mode (made-up numbers):

```text
 ◢ PD ◣ @neo ● CPU 23%  ● RAM 58%  ● SSD 71%  ● GPU 34%  ↓180 KB/s ↑20 KB/s
```

</details>

## Contents

- [Why PulseDeck](#why-pulsedeck)
- [Install](#install)
- [Usage](#usage)
- [Features](#features)
- [Open ports: LOCAL vs ALL](#open-ports-local-vs-all)
- [Themes](#themes)
- [Configuration](#configuration)
- [Local API](#local-api)
- [Optional AI summary](#optional-ai-summary)
- [How it works](#how-it-works)
- [Platform notes and known limits](#platform-notes-and-known-limits)
- [Privacy and security](#privacy-and-security)
- [FAQ](#faq)
- [Roadmap](#roadmap)
- [Contributing](#contributing)
- [Built by](#built-by)

## Why PulseDeck

PulseDeck is a free, open-source terminal dashboard for Windows, Linux and macOS, written in Python on top of Textual, Rich and psutil. It is for the moment when you want to know, at a glance, whether your machine is okay.

- **Glanceable.** One LED per thing that matters. Green is fine, amber is worth a look, red needs you.
- **Answers the port question.** It lists what is listening on your machine, which program owns it and whether only your PC or your whole network can reach it.
- **Small.** The full view fits in about ten rows. Mini mode is one line you can park under your editor.
- **Easy to bend.** Themes live in one file, checks and thresholds live in one YAML file, settings have a screen.
- **Private.** No telemetry, no account, no keys. Details in [Privacy and security](#privacy-and-security).

## Install

You need Python 3.9 or newer and a terminal that renders Unicode (Windows Terminal, iTerm2, GNOME Terminal, Kitty and most others). PulseDeck is not on PyPI yet, so install it from GitHub:

```bash
pipx install git+https://github.com/veritasdigital2025/pulsedeck.git
pulsedeck
```

Or from source, which is the better route if you want to tweak themes:

```bash
git clone https://github.com/veritasdigital2025/pulsedeck.git
cd pulsedeck
python -m venv .venv
# Linux/macOS: source .venv/bin/activate
# Windows PowerShell: .venv/Scripts/Activate.ps1
pip install -e .[gpu]
pulsedeck
```

The `gpu` extra pulls in `nvidia-ml-py` and only matters for NVIDIA cards. Leave it out with `pip install -e .`

If the `pulsedeck` command is not found, run `python -m pulsedeck`. If PowerShell refuses to activate the venv, run `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned` once and try again.

## Usage

```bash
pulsedeck                              # open the dashboard
pulsedeck --theme walkman --user Neo   # pick a theme and a display name
pulsedeck --mini                       # start in mini mode
pulsedeck --themes                     # list available themes
pulsedeck --api                        # also serve the local metrics API
pulsedeck --json                       # print one snapshot and exit
pulsedeck -c my-config.yaml            # use another config file
```

| Flag | Meaning |
|---|---|
| `-c`, `--config PATH` | Config file to load first (see [Configuration](#configuration)) |
| `--theme NAME` | Theme for this run. Unknown names are ignored. Not saved |
| `--user NAME` | Display name for this run, cut at 24 characters. Not saved |
| `--mini` | Start in mini mode |
| `--themes` | Print the theme list and exit |
| `--api` | Start the local API even if `api.enabled` is false |
| `--json` | Print one snapshot as JSON and exit, no interface |

Everything is also clickable. The button bar has Settings, Ports, AI, Pause, Snapshot, Mini and Quit.

| Key | Action |
|---|---|
| `s` | Open settings (username, theme with live preview, refresh rate, panels) |
| `p` | Show or hide the detailed ports table |
| `a` | Ask the local AI for a health summary (needs setup, see below) |
| `space` | Pause or resume updates |
| `e` | Save a JSON snapshot to `~/.pulsedeck/snapshots/` |
| `m` | Toggle mini mode. Clicking the mini line also expands it |
| `q` | Quit |

A terminal program cannot minimize its own window, so mini mode is the in-app answer: it shrinks the dashboard to one status line. Your terminal's own minimize button still works as usual.

## Features

| Area | What you get |
|---|---|
| CPU | System-wide usage with LED and bar, 14-sample sparkline, optional per-core bars |
| RAM | Usage with LED and bar, 14-sample sparkline |
| Disk | Usage of the drive PulseDeck runs on, with free space in GB. The row is labeled SSD, which is cosmetic |
| GPU | NVIDIA utilization, VRAM percent and temperature, with LED and bar |
| Network | Download and upload speed, in KB/s or MB/s |
| Battery | Percent and plugged-in marker on machines with a battery. Amber under 30%, red under 15% when unplugged |
| Connectivity checks | TCP connect and HTTP checks with latency, defined in YAML |
| Docker | Healthy containers out of total, when the `docker` CLI is available |
| Open ports | Listening TCP ports with scope (LOCAL or reachable), owning process and a label for well-known ports |
| Top processes | Top three by CPU, normalized by logical core count |
| Alerts | Log of the last 20 moments when CPU, RAM, disk or GPU turned red, newest shown on screen, optional terminal bell |
| Control center | Clickable buttons plus keyboard shortcuts |
| Settings screen | Username, theme with live preview, refresh rate and five panel toggles, saved between runs |
| Themes | 11 palettes, switchable live |
| Mini mode | One-line status bar, remembered between runs |
| Pause | Freeze the numbers without closing anything |
| Snapshot | Export current numbers, checks and ports to a JSON file |
| Responsive layout | Adapts to the terminal width, see [How it works](#how-it-works) |
| Local API | Prometheus text, JSON and health endpoints on localhost, off by default |
| AI summary | Optional plain-language summary from a local Ollama model, off by default |
| One-shot mode | `--json` prints a snapshot for scripts |

## Open ports: LOCAL vs ALL

The ports line splits listening ports into two groups. LOCAL means the program only accepts connections from your own machine (127.0.0.1 or ::1). ALL means it listens on every interface, so other devices on your network may be able to reach it, depending on your firewall.

Press `p` to see the table: port, scope, owning process and a plain-language label for well-known ports. A warning marker appears when a sensitive port is reachable from the network: 9222 (Chrome DevTools), 3389 (Remote Desktop), 5985 (WinRM) and the PostgreSQL ports 5432 and 5433.

A fresh Windows install already listens on a handful of ports for itself, such as 135 (RPC) and 139 and 445 (file and printer sharing). That is normal. If you do not need those, limit them with the firewall instead of disabling the services.

Built-in labels: 80 HTTP, 135 Windows RPC, 139 NetBIOS, 443 HTTPS, 445 SMB, 2179 Hyper-V VM console, 2869 UPnP/SSDP, 3389 Remote Desktop, 5040 Windows device platform, 5432 and 5433 PostgreSQL, 5985 WinRM, 8000 dev API, 9222 Chrome DevTools, 11434 Ollama. Ports from 49152 up are labeled as dynamic RPC. Anything else is shown without a label.

## Themes

| Theme | Background | Border | Accent |
|---|---|---|---|
| cyberpunk | `#0b0f1a` | `#ff2d95` | `#00e5ff` |
| synthwave | `#1a0b2e` | `#ff71ce` | `#01cdfe` |
| napster | `#0d0d0d` | `#ff6a00` | `#ffd1a1` |
| walkman | `#0e2a47` | `#c0c6cc` | `#ff8c1a` |
| tokyo-night | `#1a1b26` | `#7aa2f7` | `#bb9af7` |
| catppuccin | `#1e1e2e` | `#cba6f7` | `#89dceb` |
| dracula | `#282a36` | `#bd93f9` | `#ff79c6` |
| rose-pine | `#191724` | `#c4a7e7` | `#ebbcba` |
| nord | `#2e3440` | `#88c0d0` | `#81a1c1` |
| gruvbox | `#282828` | `#fabd2f` | `#83a598` |
| matrix | `#000000` | `#00ff41` | `#00ff41` |

The napster and walkman themes are color-inspired tributes. The walkman one borrows the blue, silver and orange of the original 1979 player. Neither is affiliated with those brands.

Add your own by putting one line into `THEMES` in `pulsedeck/themes.py`. The arguments are label, background, text, border, accent, ok, warn and bad:

```python
'mine': _t('Mine', '#101010', '#eeeeee', '#ff00aa', '#00ffaa', '#00ff66', '#ffaa00', '#ff3355'),
```

It shows up in the settings screen and in `pulsedeck --themes` right away. Each palette is also registered as a Textual theme named `pd-<name>`, so buttons, dialogs and the background follow the same colors.

## Configuration

There are two files with different jobs.

**`config.yaml`** holds what to monitor. PulseDeck reads the first one it finds, in this order: the path from `-c`, `./config.yaml`, `~/.pulsedeck.yaml`, then the one shipped with the project. Missing keys fall back to built-in defaults.

```yaml
thresholds:        # [amber, red] in percent
  cpu: [70, 90]
  ram: [75, 90]
  disk: [80, 92]
  gpu: [75, 92]
checks:
  - {name: Cloudflare DNS, type: tcp, host: 1.1.1.1, port: 53}
  - {name: Ollama, type: http, url: http://127.0.0.1:11434, timeout: 2}
docker: true
api: {enabled: false, host: 127.0.0.1, port: 9109}
ai: {enabled: false, url: http://127.0.0.1:11434, model: qwen3:4b}
```

| Key | Meaning |
|---|---|
| `thresholds.<cpu,ram,disk,gpu>` | `[amber, red]` percentages. A value below amber is green, below red is amber, otherwise red |
| `checks[]` | List of checks. `type: tcp` needs `host` and `port`, default timeout 2 s. `type: http` needs `url`, default timeout 3 s |
| `docker` | Query the `docker` CLI for container health |
| `api` | `enabled`, `host`, `port` for the local API |
| `ai` | `enabled`, `url` and `model` for the Ollama summary |

**`~/.pulsedeck/settings.json`** holds your personal choices, written by the settings screen, so updating the project never overwrites them.

| Key | Default | Meaning |
|---|---|---|
| `username` | your OS user | Name shown in the footer, up to 24 characters |
| `theme` | `cyberpunk` | One of the 11 themes |
| `interval` | `1.5` | Refresh in seconds: 0.5, 1, 1.5, 2 or 5 |
| `mini` | `false` | Start in mini mode |
| `show_gpu`, `show_ports`, `show_docker`, `show_cores` | `true`, `true`, `true`, `false` | Panel toggles |
| `bell` | `true` | Terminal bell when something turns red |

Set the environment variable `PULSEDECK_HOME` to store settings and snapshots somewhere else.

## Local API

Off by default. Start it with `pulsedeck --api` or set `api.enabled: true`. It listens on `127.0.0.1:9109`, accepts GET only and has no authentication, so keep it on localhost. Do not set `api.host` to `0.0.0.0` unless you know who can reach that port.

| Endpoint | Returns |
|---|---|
| `/metrics` | Prometheus text format |
| `/health` | `{"status":"ok"}` |
| `/ports` | Listening ports with scope, process and label, as JSON |
| `/` and any other path | Full snapshot as JSON |

Prometheus series: `pulsedeck_cpu_percent`, `pulsedeck_ram_percent`, `pulsedeck_disk_percent`, `pulsedeck_net_down_bytes`, `pulsedeck_net_up_bytes`, plus `pulsedeck_gpu_util{gpu="0"}` and `pulsedeck_gpu_temp{gpu="0"}` for each NVIDIA GPU.

```bash
curl http://127.0.0.1:9109/metrics
```

## Optional AI summary

Press `a` and PulseDeck sends the current numbers, check results and port list to a model running on your own machine through [Ollama](https://ollama.com), then shows a short plain-language summary. It is off by default. To turn it on, set `ai.enabled: true` in `config.yaml` and make sure the model named in `ai.model` is pulled. The default is `qwen3:4b`.

Under the hood it is one POST to `<ai.url>/api/generate` with `stream` set to false and a 60 second timeout. The metrics JSON is cut at 1800 characters and the checks at 800 to keep the prompt small. Nothing leaves your computer, and the quality of the answer depends on the model you choose.

## How it works

```text
 psutil  /  NVML or nvidia-smi  /  docker CLI  /  sockets
                       |
            metrics.py        checks.py            collectors
                       |
        app.py  (Textual: timers, worker threads, actions)
            |              |               |
         ui.py        screens.py        api.py
     (Rich render)   (settings modal)  (HTTP, optional)
```

| Module | Job |
|---|---|
| `__main__.py` | Command line flags, loads config and settings, starts the API and the app |
| `config.py` | Loads `config.yaml` with defaults |
| `settings.py` | Reads and writes `~/.pulsedeck/settings.json`, validates theme and interval |
| `metrics.py` | CPU, RAM, disk, network, GPU, battery, temperature, processes, listening ports |
| `checks.py` | TCP and HTTP checks, Docker status |
| `ui.py` | Pure function `render(state, width)` that returns a Rich renderable |
| `app.py` | Textual app: timers, background threads, key bindings, buttons, alerts, snapshot export |
| `screens.py` | The settings dialog |
| `themes.py` | Palettes |
| `api.py` | Threaded HTTP server for the local API |
| `ai.py` | Ollama client |

**Data sources**

| Metric | Source |
|---|---|
| CPU, per-core | `psutil.cpu_percent()` and its per-CPU variant |
| RAM | `psutil.virtual_memory().percent` |
| Disk | `psutil.disk_usage` on the root of the current drive |
| Network | Delta of `psutil.net_io_counters()` divided by the time between ticks |
| GPU | NVML through `nvidia-ml-py`: utilization, memory used and total, temperature. Falls back to `nvidia-smi --query-gpu` with a 3 second timeout |
| Battery | `psutil.sensors_battery()` |
| CPU temperature | `psutil.sensors_temperatures()`, highest reading. Collected into the JSON snapshot, not drawn on the dashboard yet |
| Processes | `psutil.process_iter`, one cached `Process` object per PID so CPU percentages are real deltas. PID 0 is skipped. The first tick only primes the counters |
| Ports | `psutil.net_connections(kind=inet)` filtered to LISTEN, de-duplicated per port and scope. PID 0 and 4 are shown as System |
| Docker | `docker ps -a --format` with a 4 second timeout |

**Refresh model.** A fast timer runs every `interval` seconds (default 1.5) and collects the cheap metrics. A slow timer runs every 6 seconds in a background thread and refreshes checks, Docker and ports, so a slow network check never freezes the screen.

**LED logic.** For each metric, a value under the amber threshold is green, under the red threshold is amber and anything above is red. Checks are red when down, amber above 500 ms and green otherwise. An HTTP check counts as up for any status below 500. Docker containers are red when unhealthy or exited, amber while starting and green otherwise.

**Alerts.** An alert is logged when CPU, RAM, disk or the first GPU moves from not red to red, once per transition. The log keeps 20 entries and the bell rings only if enabled.

**Layout breakpoints.** At 86 columns or more the system and network panels sit side by side. Below that they stack. Below 60 columns the bars shrink from 12 to 7 cells. In mini mode the network speed appears from 78 columns and the expand hint from 92.

**Files on disk.** `~/.pulsedeck/settings.json` and `~/.pulsedeck/snapshots/pulsedeck-YYYYMMDD-HHMMSS.json`. Nothing else is written.

**Dependencies.** `psutil>=5.9`, `textual>=0.86`, `pyyaml>=6`. Optional: `nvidia-ml-py>=12` (extra `gpu`) and `pytest` (extra `dev`).

**Tests.** Five tests cover the LED logic, rendering of every theme in full and mini mode, settings round trip, port listing with a TCP check, and the Prometheus output. CI runs them on Ubuntu and Windows with Python 3.10 and 3.12.

## Platform notes and known limits

- **Where it has been run:** the interface has been used on Windows with an NVIDIA laptop GPU. Linux is covered by the unit tests in CI. macOS is not covered by CI and has had little hands-on use.
- **GPU:** NVIDIA only, and only the first GPU is drawn on the dashboard. The API and JSON snapshot list all of them.
- **CPU temperature:** available mostly on Linux, and not drawn on the dashboard yet.
- **Ports on macOS:** psutil may need elevated privileges to list connections there. If access is denied the ports panel stays empty.
- **Process names:** on Windows some system processes hide details from non-admin users, so a few rows may show generic names or a PID.
- **API network rates:** the API and the dashboard share one set of counters, so `pulsedeck_net_*_bytes` is the change since the previous snapshot taken by either of them, divided by one second. Treat it as approximate.
- **Not benchmarked:** there are no published CPU or memory figures yet. The heaviest step is the process scan on every fast tick.
- **Docker:** needs the `docker` command on your PATH.

## Privacy and security

- No telemetry, no analytics, no accounts, no API keys, no outbound calls except the checks you define yourself.
- The optional API listens on `127.0.0.1` only by default. The optional AI talks to your local Ollama (`127.0.0.1:11434` by default).
- It reads system information that any user-level process can read. It does not need administrator rights and never changes your system.
- Settings and snapshots contain a display name, preferences and the numbers you see on screen. Snapshots also include the listening ports and process names, so think before sharing one.
- Found a security problem? See [SECURITY.md](SECURITY.md).

## FAQ

**Is PulseDeck free?** Yes. It is MIT licensed: use it, fork it, ship it.

**How do I see which program is using a port?** Run `pulsedeck`, press `p`, and read the process column next to the port number.

**Does it work on Windows?** Yes. Use Windows Terminal for the best rendering.

**Does it work with AMD or Intel GPUs?** Not yet. Only NVIDIA is supported today.

**Why does the SSD row show my whole drive?** It reports the usage of the drive PulseDeck runs on. The SSD label is just a label.

**How is it different from btop, htop, Glances or s-tui?** Those are excellent and mature. PulseDeck aims at a narrower job: LED-style status, port ownership with LOCAL vs network scope, a settings screen, many themes and a simple pip install on Windows. If you need deep per-process detail or remote monitoring, use one of them.

**Can I run it all the time?** Yes. Use mini mode in a small terminal pane and let the alert bell tell you when something turns red.

**Can I scrape it with Prometheus?** Yes, start it with `--api` and point Prometheus at `http://127.0.0.1:9109/metrics`.

## Roadmap

- [ ] AMD and Intel GPU support
- [ ] Draw CPU temperature on the dashboard
- [ ] Themes loaded from JSON files
- [ ] HTML export of snapshots
- [ ] Port audit mode that rates each port as normal, review or risky
- [ ] PyPI release

Ideas, not promises. Open an issue if one of these matters to you.

## Contributing

Pull requests are welcome, and a new theme is a perfectly good first PR.

```bash
pip install -e .[dev]
pytest
```

See [CONTRIBUTING.md](CONTRIBUTING.md) for the short version of the rules.

## Built by

PulseDeck is made by [Veritas Nexus Legal LLC](https://veritasnexuslegal.com/). We build and publish a few free tools like this on the side because they are fun to make and handy to have around. No upsell, no account, no catch, and more cool stuff is on the way.

## Acknowledgements

Built with [Textual](https://github.com/Textualize/textual), [Rich](https://github.com/Textualize/rich), [psutil](https://github.com/giampaolo/psutil), [PyYAML](https://pyyaml.org) and [nvidia-ml-py](https://pypi.org/project/nvidia-ml-py/). Theme palettes follow the community color schemes Tokyo Night, Catppuccin, Dracula, Rose Pine, Nord and Gruvbox. Napster and Walkman are trademarks of their respective owners.

## License

MIT. See [LICENSE](LICENSE). Copyright 2026 Veritas Nexus Legal LLC.
