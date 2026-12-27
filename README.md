# reel-explicador

Skill de Claude Code que convierte cualquier tema en un vídeo vertical explicativo de 50–60 s (1080×1920): investiga con fuentes públicas, escribe el guion, diseña un mundo ilustrado propio del tema, lo anima con cambios de cámara y subtítulos karaoke, y lo renderiza con [HyperFrames](https://github.com/heygen-com/hyperframes).

## Instalación

Copia la carpeta `reel-explicador/` en `~/.claude/skills/` (global) o en `.claude/skills/` de tu proyecto.

## Requisitos

- Claude Code
- Node.js (HyperFrames se ejecuta con `npx`)
- Python 3
- FFmpeg
- Una voz en off (la skill no genera ninguna; hay un script opcional `voz-edge.py`)
- Efectos de sonido propios en `plantilla/assets/sfx/` (ver `LEEME.md`)

## Uso

Pídele a Claude: «hazme un vídeo explicando por qué…» o «¿quién cobra más, A o B?».

## Licencia

MIT. La fuente Outfit incluida se distribuye bajo SIL Open Font License 1.1.
