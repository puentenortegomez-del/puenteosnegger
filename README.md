# InvisionX Dash

`invisionxdash` es el frontend nativo para consola de **InvisionX OS**. Está construido con Python 3.11+ y PySide6/Qt 6, con una interfaz de 10 pies basada en la identidad visual **Emerald Obsidian** y un diseño biselado a 45°.

Está preparado para ejecutarse sobre Gamescope/Wayland, Steam Linux y sistemas Linux convencionales. También puede arrancar en modo demostración cuando no encuentra Steam, para probar toda la interfaz sin configuración adicional.

## Estado actual

- **Versión:** Build 100 — Genesis
- **Código:** Python con PySide6
- **Modo:** Escritorio/Steam Linux con interfaz sin marco y opción de pantalla completa
- **Datos:** Biblioteca real de Steam o catálogo demostrativo de 54 juegos
- **Entrada:** Teclado, evdev, pygame/SDL y mandos compatibles
- **Controles visuales:** Leyenda Xbox integrada en el pie de pantalla
- **Covers:** Descarga dinámica desde Steam, caché local y fallback procedural

## Características implementadas

### Interfaz principal

- Cabecera superior con identidad InvisionX, reloj, perfil, batería y estado técnico.
- Rail lateral **Magnetic Spine** inspirado en consolas clásicas.
- Pestañas: Inicio, Biblioteca, Proton, Emuladores y Sistema.
- Fondo oscuro con haces geométricos, parrilla tecnológica y acentos esmeralda.
- Widgets nativos pintados mediante `QPainter` y rutas poligonales.
- Sin bordes redondeados ni WebViews.
- Telemetría inferior siempre visible.
- Footer con leyenda contextual de botones y teclas.

### Carrusel 2.5D

- Portadas verticales 2:3.
- Portada principal con borde láser y brillo.
- Elementos siguientes en profundidad y perspectiva horizontal.
- Reflejo especular inferior.
- Cambio animado mediante resorte/suavizado.
- Carga de covers reales desde Steam.
- Caché persistente en `~/.cache/invisionxdash/covers`.
- Covers procedurales si no existe conexión o no se encuentra una portada.

### Biblioteca

- Rejilla de juegos con filtros rápidos.
- Filtros: Todos, Instalados, Steam, Heroic, Emuladores y Favoritos.
- Navegación por cruceta, WASD y flechas.
- Buscador instantáneo con teclado virtual.
- Tarjetas seleccionables con indicador láser.

### Proton

- Lista de juegos instalados o demostrativos.
- Selector de versiones Proton y compatibilidad nativa.
- Opciones para GameMode, MangoHud y caché de shaders.
- Estado de compatibilidad Verificado/Jugable.
- Navegación propia por filas y parámetros.
- Flechas arriba/abajo para seleccionar juegos.
- Flechas izquierda/derecha para cambiar versión Proton.
- Enter/A para abrir el selector.

### Emuladores

- Consolas: PS2, GameCube/Wii, PSP, N64, SNES, Mega Drive y Arcade.
- Integración con RetroArch.
- Navegación por carrusel de consolas.
- Búsqueda de ROMs instaladas en `~/ROMs/<sistema>`.
- Indicador de estado de RetroAchievements.

### Sistema

- Centro de actualizaciones OTA con consulta remota de manifiesto.
- Línea temporal de Builds 100, 150, 200, 250 y 300.
- Descarga y preparación de paquetes.
- Ajustes conceptuales de resolución, refresco, escalado y nitidez.
- Estado de red y Bluetooth.
- Resumen de almacenamiento por categorías.

### Guía InvisionX

Se abre con `X`, `G`, `H`, el botón central/Guide o `Esc` para cerrar.

Incluye:

- Inicio y multitarea.
- Rendimiento en tiempo real.
- Selector de limitador FPS.
- Control TDP.
- Interruptor AMD FSR.
- Logros y capturas.
- Captura de pantalla mediante `grim` cuando está disponible.
- Suspender, reiniciar y apagar mediante `systemd-logind`.

### Telemetría

- Temperatura CPU/GPU mediante `/sys/class/thermal`.
- Batería mediante `/sys/class/power_supply`.
- FPS, uso GPU/CPU y estado FSR.
- Actualización periódica en segundo plano sin bloquear la interfaz.
- Valores simulados seguros si la plataforma no expone sensores reales.

### Steam y lanzadores

- Escaneo de `~/.local/share/Steam/steamapps/libraryfolders.vdf`.
- Lectura de manifiestos `appmanifest_*.acf`.
- Extracción de appid y nombre.
- Lanzamiento mediante `steam -applaunch <appid>`.
- Integración base para Heroic/Epic/GOG.
- Integración base para RetroArch y ROMs locales.

### OTA

El servicio consulta un archivo `version.json` remoto compatible con:

```json
{
  "latest_build": 150,
  "codename": "Nexus",
  "increment": 50,
  "release_date": "2026-12-09",
  "package_url": "https://example.com/invisionxdash.tar.zst",
  "sha256": "...",
  "changelog": ["Nueva biblioteca", "Arte 2:3"]
}

```

Incluye descarga progresiva y comprobación SHA-256.

### Audio sintético

- Navegación cristalina.
- Barrido al cambiar pestaña.
- Acorde de confirmación.
- Tono grave de retroceso.
- Acorde de logro/inicio.
- Síntesis en memoria con pygame/numpy, sin archivos de audio externos.

### Animaciones

- Secuencia de arranque de aproximadamente 2.5 segundos.
- Fade y deslizamiento al cambiar vistas principales.
- Entrada animada de metadatos del juego activo.
- Deslizamiento del carrusel con curva `OutCubic`.
- Deslizamiento animado de la Guía desde el borde izquierdo.
- Toasts Xbox con entrada elástica y descarte automático.

## Controles

### Mandos

| Acción | Botón Xbox equivalente |
|---|---|
| Confirmar / lanzar | A |
| Atrás / cerrar Guía | B |
| Buscar | Y |
| Abrir/cerrar Guía | X o botón central/Guide |
| Cambiar pestaña | LB / RB |
| Navegar | Cruceta o stick izquierdo |
| Inicio rápido | F1–F5 no disponible en mando |

Los nombres físicos pueden variar según el fabricante. El backend normaliza los mandos más comunes mediante pygame y evdev.

### Teclado

| Acción | Teclas |
|---|---|
| Confirmar | Enter, Espacio |
| Atrás | Escape, Backspace |
| Navegar izquierda/derecha | Flechas o A/D |
| Navegar arriba/abajo | Flechas o W/S |
| Buscar | `/`, F, Y |
| Guía | G, H, X, tecla Menu |
| Pestaña anterior | Q, Tab+Shift, `[`, PageUp |
| Pestaña siguiente | E, Tab, `]`, PageDown |
| Inicio | F1 o 1 |
| Biblioteca | F2 o 2 |
| Proton | F3 o 3 |
| Emuladores | F4 o 4 |
| Sistema | F5 o 5 |

El filtro global de teclado evita que los controles queden retenidos dentro de widgets secundarios como listas, combos o selectores.

## Gestión del doble input

El sistema dispone de un único administrador central de entrada:

- pygame es el backend preferido cuando detecta un mando.
- evdev actúa como fallback si pygame no detecta mandos.
- Nunca se ejecutan simultáneamente ambos backends para el mismo mando.
- Existe debounce por acción.
- Las repeticiones direccionales se cancelan al soltar la tecla o el eje.
- Los eventos QEvent de teclado se liberan globalmente, incluso dentro de widgets hijos.
- Los hilos de entrada se cierran al salir de la aplicación.

## Arquitectura

```text
invisionxdash/
├── main.py                  # Punto de entrada y ventana principal
├── __main__.py              # Ejecutable mediante python -m
├── __init__.py
├── core/
│   ├── input_manager.py     # Teclado, evdev y pygame
│   ├── audio_engine.py      # Síntesis de audio
│   ├── toast_manager.py     # Notificaciones tipo consola
│   └── power_manager.py     # Suspend/Reboot/PowerOff
├── data/
│   ├── models.py            # Game, Build y acciones
│   └── demo_data.py         # Catálogo demostrativo y sensores simulados
├── services/
│   ├── steam_scanner.py     # Biblioteca Steam
│   ├── heroic_service.py    # Epic/GOG mediante Heroic
│   ├── emulator_service.py  # RetroArch y ROMs
│   ├── sensor_reader.py     # Sensores Linux
│   ├── update_service.py    # OTA y SHA-256
│   └── cover_resolver.py    # Descarga y caché de portadas
├── ui/
│   ├── theme.py
│   ├── boot_screen.py
│   ├── guide/
│   │   └── guide_overlay.py
│   ├── views/
│   │   ├── home_view.py
│   │   ├── library_view.py
│   │   ├── proton_view.py
│   │   ├── emulator_view.py
│   │   └── system_view.py
│   └── widgets/
│       ├── beveled_widget.py
│       ├── carousel_2d.py
│       ├── telemetry_strip.py
│       ├── top_header.py
│       ├── left_rail.py
│       ├── footer_prompts.py
│       └── virtual_keyboard.py
└── resources/
    ├── fonts/
    └── icons/

```

## Requisitos

- Linux recomendado.
- Python 3.11 o superior.
- PySide6 6.5 o superior.
- pygame 2.5 o superior.
- numpy 1.24 o superior.
- evdev 1.6 o superior.
- dbus-next 0.2.3 o superior.

Dependencias definidas en `requirements.txt`:

```text
PySide6>=6.5
pygame>=2.5
numpy>=1.24
evdev>=1.6
dbus-next>=0.2.3

```

## Instalación

Desde la raíz del proyecto:

```bash
python3 -m venv .venv
./.venv/bin/python -m pip install -r requirements.txt

```

## Ejecución

Como módulo:

```bash
./.venv/bin/python -m invisionxdash

```

Desde el directorio del paquete:

```bash
cd invisionxdash
python3 main.py

```

También existe:

```bash
cd invisionxdash
./.venv/bin/python main.py

```

## Ejecución sobre Gamescope

Ejemplo básico:

```bash
gamescope -W 1920 -H 1080 -f -- ./.venv/bin/python -m invisionxdash

```

La aplicación funciona también en escritorios convencionales y en modo off-screen para pruebas:

```bash
QT_QPA_PLATFORM=offscreen SDL_AUDIODRIVER=dummy ./.venv/bin/python -m invisionxdash

```

## Energía

Las acciones rápidas utilizan `busctl` para comunicarse con `systemd-logind`:

```bash
busctl call org.freedesktop.login1 /org/freedesktop/login1 org.freedesktop.login1.Manager Suspend b true
busctl call org.freedesktop.login1 /org/freedesktop/login1 org.freedesktop.login1.Manager Reboot b true
busctl call org.freedesktop.login1 /org/freedesktop/login1 org.freedesktop.login1.Manager PowerOff b true

```

## Capturas

La Guía intenta ejecutar `grim`. Para sistemas tradicionales se puede reemplazar por `maim`, `gnome-screenshot` o `spectacle` en `guide_overlay.py`.

La ruta predeterminada es:

```text
/tmp/invisionx_capture.png

```

## Validación

Compilar todos los módulos:

```bash
./.venv/bin/python -m compileall -q invisionxdash

```

Comprobación básica fuera de pantalla:

```bash
QT_QPA_PLATFORM=offscreen SDL_AUDIODRIVER=dummy ./.venv/bin/python -m invisionxdash

```

## Cachés y datos locales

- Covers: `~/.cache/invisionxdash/covers`
- Steam: `~/.local/share/Steam/steamapps`
- ROMs: `~/ROMs/<sistema>`
- Captura temporal: `/tmp/invisionx_capture.png`

## Modo demostración

Si no se detectan juegos Steam o Heroic, se cargan automáticamente:

- 54 juegos ficticios realistas.
- Portadas reales por appid de Steam.
- Fallback de covers procedurales.
- Telemetría simulada.
- Perfil `PlayerOne`.
- Batería simulada al 88%.
- Datos de ejemplo para logros y horas jugadas.

## Mejoras futuras recomendadas

- Integración completa de Epic/GOG mediante Heroic.
- Registro persistente de perfiles locales.
- Achievements Steam y RetroAchievements unificados.
- Quick Resume mediante `SIGSTOP`/`SIGCONT`.
- Limitador de FPS por juego.
- Control real de TDP y MangoHud.
- Escalado FSR/NIS a nivel compositor.
- Actualización silenciosa con particiones A/B.
- Streaming Moonlight/Sunshine.
- Sonido sintético configurable.
- Emparejamiento Bluetooth real.
- Vista Reactiva con arte ambiental del juego activo.
