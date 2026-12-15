# PulseDeck

> Un monitor de sistema pequeño y con buena pinta para tu terminal. Indicadores LED, puertos abiertos, GPU, Docker y 11 temas en unas diez filas de pantalla.

[![CI](https://github.com/veritasdigital2025/pulsedeck/actions/workflows/ci.yml/badge.svg)](https://github.com/veritasdigital2025/pulsedeck/actions/workflows/ci.yml)
![License: MIT](https://img.shields.io/badge/license-MIT-green)
![Python 3.9+](https://img.shields.io/badge/python-3.9%2B-blue)

**Idiomas:** [English](README.md) | Español | [Français](README.fr.md) | [Deutsch](README.de.md) | [Português](README.pt.md)

![PulseDeck funcionando en una terminal de Windows](docs/screenshot.png)

Captura real en Windows con una GPU NVIDIA de portátil. De arriba abajo: filas de CPU, RAM, SSD y GPU con LEDs y barras, barras por núcleo, red, batería y comprobaciones de conectividad a la derecha, el resumen de puertos, los procesos más activos, el registro de alertas (el SSD se puso rojo al 99%) y la barra de botones clicables.

<details>
<summary>Ejemplo en texto plano y modo mini</summary>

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

Modo mini (con números inventados):

```text
 ◢ PD ◣ @neo ● CPU 23%  ● RAM 58%  ● SSD 71%  ● GPU 34%  ↓180 KB/s ↑20 KB/s
```

La interfaz muestra los textos en inglés (PORTS, reachable from network, free).

</details>

## Contenido

- [Por qué PulseDeck](#por-qué-pulsedeck)
- [Instalación](#instalación)
- [Uso](#uso)
- [Funciones](#funciones)
- [Puertos abiertos: LOCAL vs ALL](#puertos-abiertos-local-vs-all)
- [Temas](#temas)
- [Configuración](#configuración)
- [API local](#api-local)
- [Resumen opcional con IA](#resumen-opcional-con-ia)
- [Cómo funciona](#cómo-funciona)
- [Notas de plataforma y límites conocidos](#notas-de-plataforma-y-límites-conocidos)
- [Privacidad y seguridad](#privacidad-y-seguridad)
- [Preguntas frecuentes](#preguntas-frecuentes)
- [Hoja de ruta](#hoja-de-ruta)
- [Contribuir](#contribuir)
- [Quién lo hace](#quién-lo-hace)

## Por qué PulseDeck

PulseDeck es un panel de terminal gratuito y de código abierto para Windows, Linux y macOS, escrito en Python sobre Textual, Rich y psutil. Está pensado para ese momento en que quieres saber, de un vistazo, si tu equipo está bien.

- **De un vistazo.** Un LED por cada cosa que importa. Verde es correcto, ámbar merece una mirada, rojo necesita tu atención.
- **Responde a la pregunta de los puertos.** Lista lo que escucha en tu equipo, qué programa es el dueño y si solo tu PC o toda tu red puede llegar a él.
- **Pequeño.** La vista completa cabe en unas diez filas. El modo mini es una sola línea que puedes dejar bajo tu editor.
- **Fácil de adaptar.** Los temas viven en un archivo, las comprobaciones y los umbrales en un YAML, y los ajustes tienen su propia pantalla.
- **Privado.** Sin telemetría, sin cuenta, sin claves. Detalles en [Privacidad y seguridad](#privacidad-y-seguridad).

## Instalación

Necesitas Python 3.9 o superior y una terminal que muestre Unicode (Windows Terminal, iTerm2, GNOME Terminal, Kitty y la mayoría de las demás). PulseDeck aún no está en PyPI, así que se instala desde GitHub:

```bash
pipx install git+https://github.com/veritasdigital2025/pulsedeck.git
pulsedeck
```

O desde el código fuente, que es mejor si quieres tocar los temas:

```bash
git clone https://github.com/veritasdigital2025/pulsedeck.git
cd pulsedeck
python -m venv .venv
# Linux/macOS: source .venv/bin/activate
# Windows PowerShell: .venv/Scripts/Activate.ps1
pip install -e .[gpu]
pulsedeck
```

El extra `gpu` instala `nvidia-ml-py` y solo importa para tarjetas NVIDIA. Omítelo con `pip install -e .`

Si no se encuentra el comando `pulsedeck`, ejecuta `python -m pulsedeck`. Si PowerShell no deja activar el venv, ejecuta una vez `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned` y vuelve a intentarlo.

## Uso

```bash
pulsedeck                              # abre el panel
pulsedeck --theme walkman --user Neo   # elige un tema y un nombre visible
pulsedeck --mini                       # arranca en modo mini
pulsedeck --themes                     # lista los temas disponibles
pulsedeck --api                        # sirve también la API local de métricas
pulsedeck --json                       # imprime una instantánea y sale
pulsedeck -c my-config.yaml            # usa otro archivo de configuración
```

| Opción | Significado |
|---|---|
| `-c`, `--config RUTA` | Archivo de configuración que se carga primero (ver [Configuración](#configuración)) |
| `--theme NOMBRE` | Tema para esta ejecución. Los nombres desconocidos se ignoran. No se guarda |
| `--user NOMBRE` | Nombre visible para esta ejecución, recortado a 24 caracteres. No se guarda |
| `--mini` | Arranca en modo mini |
| `--themes` | Imprime la lista de temas y sale |
| `--api` | Inicia la API local aunque `api.enabled` sea false |
| `--json` | Imprime una instantánea en JSON y sale, sin interfaz |

Todo también se puede pulsar con el ratón. La barra de botones tiene Settings, Ports, AI, Pause, Snapshot, Mini y Quit.

| Tecla | Acción |
|---|---|
| `s` | Abre los ajustes (usuario, tema con vista previa en vivo, frecuencia de refresco, paneles) |
| `p` | Muestra u oculta la tabla detallada de puertos |
| `a` | Pide a la IA local un resumen de salud (requiere configuración, ver abajo) |
| `space` | Pausa o reanuda las actualizaciones |
| `e` | Guarda una instantánea JSON en `~/.pulsedeck/snapshots/` |
| `m` | Alterna el modo mini. Hacer clic en la línea mini también la expande |
| `q` | Salir |

Un programa de terminal no puede minimizar su propia ventana, así que el modo mini es la respuesta dentro de la app: reduce el panel a una sola línea de estado. El botón de minimizar de tu terminal sigue funcionando como siempre.

## Funciones

| Área | Qué obtienes |
|---|---|
| CPU | Uso global con LED y barra, sparkline de 14 muestras y barras por núcleo opcionales |
| RAM | Uso con LED y barra, sparkline de 14 muestras |
| Disco | Uso de la unidad desde la que se ejecuta PulseDeck, con el espacio libre en GB. La fila se llama SSD, es solo una etiqueta |
| GPU | Utilización, porcentaje de VRAM y temperatura de NVIDIA, con LED y barra |
| Red | Velocidad de descarga y subida, en KB/s o MB/s |
| Batería | Porcentaje y marca de enchufado en equipos con batería. Ámbar por debajo del 30% y rojo por debajo del 15% si no está enchufado |
| Comprobaciones de conectividad | Conexiones TCP y comprobaciones HTTP con latencia, definidas en YAML |
| Docker | Contenedores sanos sobre el total, cuando existe la CLI `docker` |
| Puertos abiertos | Puertos TCP en escucha con alcance (LOCAL o accesible), proceso propietario y etiqueta para puertos conocidos |
| Procesos principales | Los tres con más CPU, normalizados por el número de núcleos lógicos |
| Alertas | Registro de los últimos 20 momentos en que CPU, RAM, disco o GPU se pusieron en rojo, la más reciente en pantalla, con campana de terminal opcional |
| Centro de control | Botones clicables y atajos de teclado |
| Pantalla de ajustes | Usuario, tema con vista previa en vivo, frecuencia de refresco y cinco interruptores de paneles, guardados entre ejecuciones |
| Temas | 11 paletas, cambiables en vivo |
| Modo mini | Barra de estado de una línea, se recuerda entre ejecuciones |
| Pausa | Congela los números sin cerrar nada |
| Instantánea | Exporta números, comprobaciones y puertos a un archivo JSON |
| Diseño adaptable | Se ajusta al ancho de la terminal, ver [Cómo funciona](#cómo-funciona) |
| API local | Endpoints de texto Prometheus, JSON y salud en localhost, apagada por defecto |
| Resumen con IA | Resumen opcional en lenguaje natural de un modelo Ollama local, apagado por defecto |
| Modo de un solo disparo | `--json` imprime una instantánea para scripts |

## Puertos abiertos: LOCAL vs ALL

La línea de puertos separa los puertos en escucha en dos grupos. LOCAL significa que el programa solo acepta conexiones desde tu propio equipo (127.0.0.1 o ::1). ALL significa que escucha en todas las interfaces, de modo que otros dispositivos de tu red podrían llegar a él, según tu cortafuegos.

Pulsa `p` para ver la tabla: puerto, alcance, proceso propietario y una etiqueta en lenguaje claro para los puertos conocidos. Aparece una marca de aviso cuando un puerto sensible es accesible desde la red: 9222 (Chrome DevTools), 3389 (Escritorio remoto), 5985 (WinRM) y los puertos de PostgreSQL 5432 y 5433.

Una instalación reciente de Windows ya escucha en unos cuantos puertos por sí misma, como el 135 (RPC) y el 139 y 445 (compartir archivos e impresoras). Es normal. Si no los necesitas, límitalos con el cortafuegos en lugar de desactivar los servicios.

Etiquetas incluidas: 80 HTTP, 135 Windows RPC, 139 NetBIOS, 443 HTTPS, 445 SMB, 2179 consola de VM de Hyper-V, 2869 UPnP/SSDP, 3389 Escritorio remoto, 5040 plataforma de dispositivos de Windows, 5432 y 5433 PostgreSQL, 5985 WinRM, 8000 API de desarrollo, 9222 Chrome DevTools, 11434 Ollama. Los puertos desde el 49152 se etiquetan como RPC dinámico. El resto se muestra sin etiqueta.

## Temas

| Tema | Fondo | Borde | Acento |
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

Los temas napster y walkman son homenajes inspirados en sus colores. El de walkman toma el azul, la plata y el naranja del reproductor original de 1979. Ninguno está afiliado a esas marcas.

Añade el tuyo poniendo una línea en `THEMES` dentro de `pulsedeck/themes.py`. Los argumentos son etiqueta, fondo, texto, borde, acento, ok, warn y bad:

```python
'mine': _t('Mine', '#101010', '#eeeeee', '#ff00aa', '#00ffaa', '#00ff66', '#ffaa00', '#ff3355'),
```

Aparece enseguida en la pantalla de ajustes y en `pulsedeck --themes`. Cada paleta también se registra como un tema de Textual llamado `pd-<nombre>`, de modo que botones, diálogos y fondo siguen los mismos colores.

## Configuración

Hay dos archivos con funciones distintas.

**`config.yaml`** define qué se monitoriza. PulseDeck lee el primero que encuentra, en este orden: la ruta de `-c`, `./config.yaml`, `~/.pulsedeck.yaml` y después el que viene con el proyecto. Las claves que falten usan valores por defecto.

```yaml
thresholds:        # [amber, red] en porcentaje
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

| Clave | Significado |
|---|---|
| `thresholds.<cpu,ram,disk,gpu>` | Porcentajes `[amber, red]`. Un valor por debajo de amber es verde, por debajo de red es ámbar y en otro caso rojo |
| `checks[]` | Lista de comprobaciones. `type: tcp` necesita `host` y `port`, con 2 s de timeout por defecto. `type: http` necesita `url`, con 3 s por defecto |
| `docker` | Consulta la CLI de `docker` para saber la salud de los contenedores |
| `api` | `enabled`, `host` y `port` de la API local |
| `ai` | `enabled`, `url` y `model` para el resumen con Ollama |

**`~/.pulsedeck/settings.json`** guarda tus preferencias personales, escritas por la pantalla de ajustes, así que actualizar el proyecto nunca las sobrescribe.

| Clave | Por defecto | Significado |
|---|---|---|
| `username` | tu usuario del sistema | Nombre que se muestra abajo, hasta 24 caracteres |
| `theme` | `cyberpunk` | Uno de los 11 temas |
| `interval` | `1.5` | Refresco en segundos: 0.5, 1, 1.5, 2 o 5 |
| `mini` | `false` | Arrancar en modo mini |
| `show_gpu`, `show_ports`, `show_docker`, `show_cores` | `true`, `true`, `true`, `false` | Interruptores de paneles |
| `bell` | `true` | Campana de terminal cuando algo se pone rojo |

Define la variable de entorno `PULSEDECK_HOME` para guardar ajustes e instantáneas en otro sitio.

## API local

Apagada por defecto. Iníciala con `pulsedeck --api` o poniendo `api.enabled: true`. Escucha en `127.0.0.1:9109`, solo acepta GET y no tiene autenticación, así que manténla en localhost. No pongas `api.host` en `0.0.0.0` salvo que sepas quién puede llegar a ese puerto.

| Endpoint | Devuelve |
|---|---|
| `/metrics` | Formato de texto Prometheus |
| `/health` | `{"status":"ok"}` |
| `/ports` | Puertos en escucha con alcance, proceso y etiqueta, en JSON |
| `/` y cualquier otra ruta | Instantánea completa en JSON |

Series de Prometheus: `pulsedeck_cpu_percent`, `pulsedeck_ram_percent`, `pulsedeck_disk_percent`, `pulsedeck_net_down_bytes`, `pulsedeck_net_up_bytes`, más `pulsedeck_gpu_util{gpu="0"}` y `pulsedeck_gpu_temp{gpu="0"}` por cada GPU NVIDIA.

```bash
curl http://127.0.0.1:9109/metrics
```

## Resumen opcional con IA

Pulsa `a` y PulseDeck envía los números actuales, los resultados de las comprobaciones y la lista de puertos a un modelo que corre en tu propio equipo mediante [Ollama](https://ollama.com), y muestra un resumen corto en lenguaje claro. Viene apagado. Para activarlo, pon `ai.enabled: true` en `config.yaml` y asegúrate de haber descargado el modelo indicado en `ai.model`. El predeterminado es `qwen3:4b`.

Por dentro es un único POST a `<ai.url>/api/generate` con `stream` en false y un timeout de 60 segundos. El JSON de métricas se corta a 1800 caracteres y las comprobaciones a 800 para mantener el prompt pequeño. Nada sale de tu equipo, y la calidad de la respuesta depende del modelo que elijas.

## Cómo funciona

```text
 psutil  /  NVML o nvidia-smi  /  CLI de docker  /  sockets
                       |
            metrics.py        checks.py            colectores
                       |
        app.py  (Textual: temporizadores, hilos, acciones)
            |              |               |
         ui.py        screens.py        api.py
     (render Rich)   (ajustes modal)  (HTTP, opcional)
```

| Módulo | Función |
|---|---|
| `__main__.py` | Opciones de línea de comandos, carga configuración y ajustes, inicia la API y la app |
| `config.py` | Carga `config.yaml` con valores por defecto |
| `settings.py` | Lee y escribe `~/.pulsedeck/settings.json`, valida tema e intervalo |
| `metrics.py` | CPU, RAM, disco, red, GPU, batería, temperatura, procesos, puertos en escucha |
| `checks.py` | Comprobaciones TCP y HTTP, estado de Docker |
| `ui.py` | Función pura `render(state, width)` que devuelve un renderable de Rich |
| `app.py` | App de Textual: temporizadores, hilos en segundo plano, atajos, botones, alertas, exportación de instantáneas |
| `screens.py` | El diálogo de ajustes |
| `themes.py` | Paletas |
| `api.py` | Servidor HTTP con hilos para la API local |
| `ai.py` | Cliente de Ollama |

**Fuentes de datos**

| Métrica | Fuente |
|---|---|
| CPU, por núcleo | `psutil.cpu_percent()` y su variante por CPU |
| RAM | `psutil.virtual_memory().percent` |
| Disco | `psutil.disk_usage` en la raíz de la unidad actual |
| Red | Diferencia de `psutil.net_io_counters()` dividida por el tiempo entre ciclos |
| GPU | NVML mediante `nvidia-ml-py`: utilización, memoria usada y total, temperatura. Si no está, usa `nvidia-smi --query-gpu` con un timeout de 3 segundos |
| Batería | `psutil.sensors_battery()` |
| Temperatura de CPU | `psutil.sensors_temperatures()`, la lectura más alta. Se recoge en la instantánea JSON y aún no se dibuja en el panel |
| Procesos | `psutil.process_iter`, con un objeto `Process` en caché por PID para que los porcentajes de CPU sean diferencias reales. Se omite el PID 0. El primer ciclo solo prepara los contadores |
| Puertos | `psutil.net_connections(kind=inet)` filtrado a LISTEN, sin duplicados por puerto y alcance. Los PID 0 y 4 se muestran como System |
| Docker | `docker ps -a --format` con un timeout de 4 segundos |

**Modelo de refresco.** Un temporizador rápido corre cada `interval` segundos (1.5 por defecto) y recoge las métricas baratas. Un temporizador lento corre cada 6 segundos en un hilo de fondo y actualiza comprobaciones, Docker y puertos, de modo que una comprobación de red lenta nunca congela la pantalla.

**Lógica de los LED.** Para cada métrica, un valor por debajo del umbral amber es verde, por debajo del umbral red es ámbar y por encima es rojo. Las comprobaciones son rojas si están caídas, ámbar por encima de 500 ms y verdes en otro caso. Una comprobación HTTP cuenta como activa con cualquier estado menor que 500. Los contenedores Docker son rojos si están unhealthy o exited, ámbar mientras arrancan y verdes en otro caso.

**Alertas.** Se registra una alerta cuando CPU, RAM, disco o la primera GPU pasan de no estar en rojo a estarlo, una vez por transición. El registro guarda 20 entradas y la campana suena solo si está activada.

**Puntos de corte del diseño.** Con 86 columnas o más, los paneles de sistema y red van lado a lado. Por debajo, se apilan. Por debajo de 60 columnas, las barras pasan de 12 a 7 celdas. En modo mini, la velocidad de red aparece desde 78 columnas y la pista de expandir desde 92.

**Archivos en disco.** `~/.pulsedeck/settings.json` y `~/.pulsedeck/snapshots/pulsedeck-YYYYMMDD-HHMMSS.json`. No se escribe nada más.

**Dependencias.** `psutil>=5.9`, `textual>=0.86`, `pyyaml>=6`. Opcionales: `nvidia-ml-py>=12` (extra `gpu`) y `pytest` (extra `dev`).

**Pruebas.** Cinco pruebas cubren la lógica de los LED, el renderizado de todos los temas en modo completo y mini, la lectura y escritura de ajustes, el listado de puertos con una comprobación TCP y la salida de Prometheus. El CI las ejecuta en Ubuntu y Windows con Python 3.10 y 3.12.

## Notas de plataforma y límites conocidos

- **Dónde se ha usado:** la interfaz se ha usado en Windows con una GPU NVIDIA de portátil. Linux está cubierto por las pruebas unitarias del CI. macOS no está cubierto por el CI y se ha usado poco en la práctica.
- **GPU:** solo NVIDIA, y en el panel solo se dibuja la primera GPU. La API y la instantánea JSON listan todas.
- **Temperatura de CPU:** disponible sobre todo en Linux, y aún no se dibuja en el panel.
- **Puertos en macOS:** psutil puede necesitar privilegios elevados para listar conexiones allí. Si se deniega el acceso, el panel de puertos queda vacío.
- **Nombres de procesos:** en Windows algunos procesos del sistema ocultan detalles a usuarios sin permisos de administrador, así que algunas filas pueden mostrar nombres genéricos o un PID.
- **Tasas de red de la API:** la API y el panel comparten un único conjunto de contadores, por lo que `pulsedeck_net_*_bytes` es el cambio desde la última instantánea tomada por cualquiera de los dos, dividido entre un segundo. Trátalo como aproximado.
- **Sin benchmarks:** todavía no hay cifras publicadas de CPU ni de memoria. El paso más pesado es el análisis de procesos en cada ciclo rápido.
- **Docker:** necesita el comando `docker` en tu PATH.

## Privacidad y seguridad

- Sin telemetría, sin analítica, sin cuentas, sin claves de API y sin llamadas salientes salvo las comprobaciones que definas tú.
- La API opcional escucha solo en `127.0.0.1` por defecto. La IA opcional habla con tu Ollama local (`127.0.0.1:11434` por defecto).
- Lee información del sistema que cualquier proceso de usuario puede leer. No necesita derechos de administrador y nunca modifica tu sistema.
- Los ajustes y las instantáneas contienen un nombre visible, preferencias y los números que ves en pantalla. Las instantáneas también incluyen los puertos en escucha y los nombres de procesos, así que piensa antes de compartir una.
- ¿Has encontrado un problema de seguridad? Mira [SECURITY.md](SECURITY.md).

## Preguntas frecuentes

**¿PulseDeck es gratis?** Sí. Tiene licencia MIT: úsalo, bútalo y distríbuyelo.

**¿Cómo veo qué programa usa un puerto?** Ejecuta `pulsedeck`, pulsa `p` y lee la columna de proceso junto al número de puerto.

**¿Funciona en Windows?** Sí. Usa Windows Terminal para un mejor renderizado.

**¿Funciona con GPU AMD o Intel?** Todavía no. Hoy solo se admite NVIDIA.

**¿Por qué la fila SSD muestra toda mi unidad?** Informa del uso de la unidad desde la que se ejecuta PulseDeck. La etiqueta SSD es solo una etiqueta.

**¿En qué se diferencia de btop, htop, Glances o s-tui?** Esas herramientas son excelentes y maduras. PulseDeck apunta a un trabajo más acotado: estado estilo LED, propietario de cada puerto con alcance LOCAL o de red, pantalla de ajustes, muchos temas y una instalación sencilla con pip en Windows. Si necesitas mucho detalle por proceso o monitorización remota, usa una de ellas.

**¿Puedo dejarlo siempre abierto?** Sí. Usa el modo mini en un panel pequeño de la terminal y deja que la campana te avise cuando algo se ponga rojo.

**¿Puedo leerlo con Prometheus?** Sí, inícialo con `--api` y apunta Prometheus a `http://127.0.0.1:9109/metrics`.

## Hoja de ruta

- [ ] Soporte para GPU AMD e Intel
- [ ] Dibujar la temperatura de CPU en el panel
- [ ] Temas cargados desde archivos JSON
- [ ] Exportación de instantáneas a HTML
- [ ] Modo de auditoría de puertos que califique cada puerto como normal, revisar o arriesgado
- [ ] Publicación en PyPI

Son ideas, no promesas. Abre un issue si alguna te importa.

## Contribuir

Las pull requests son bienvenidas, y un tema nuevo es una muy buena primera PR.

```bash
pip install -e .[dev]
pytest
```

Consulta [CONTRIBUTING.md](CONTRIBUTING.md) para la versión corta de las reglas.

## Quién lo hace

PulseDeck lo hace [Veritas Nexus Legal LLC](https://veritasnexuslegal.com/). Construimos y publicamos algunas herramientas gratuitas como esta, en paralelo, porque son divertidas de hacer y útiles de tener a mano. Sin ventas cruzadas, sin cuenta, sin letra pequeña, y vienen más cosas cool en camino.

## Agradecimientos

Construido con [Textual](https://github.com/Textualize/textual), [Rich](https://github.com/Textualize/rich), [psutil](https://github.com/giampaolo/psutil), [PyYAML](https://pyyaml.org) y [nvidia-ml-py](https://pypi.org/project/nvidia-ml-py/). Las paletas siguen los esquemas de color de la comunidad Tokyo Night, Catppuccin, Dracula, Rose Pine, Nord y Gruvbox. Napster y Walkman son marcas registradas de sus respectivos dueños.

## Licencia

MIT. Ver [LICENSE](LICENSE). Copyright 2026 Veritas Nexus Legal LLC.
