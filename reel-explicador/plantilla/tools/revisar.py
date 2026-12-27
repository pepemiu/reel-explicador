"""Revisión del MP4 ya renderizado. Uso: python tools/revisar.py renders/<video>.mp4

- renders/revision-N.png: un fotograma cada 0,5 s con su segundo y la palabra que suena.
- Tramos casi quietos de más de 1,5 s, salto del bucle (primer fotograma frente al último) y volumen.
Las hojas hay que MIRARLAS: el script no sabe si un dibujo se entiende.
"""
import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw, ImageFont, ImageStat

sys.stdout.reconfigure(encoding="utf-8")
RAIZ = Path(__file__).resolve().parent.parent
VIDEO = Path(sys.argv[1]).resolve()
PAL = json.loads((RAIZ / "assets" / "palabras.json").read_text(encoding="utf-8"))
FPS = 4
QUIETO = 1.2     # diferencia media (0-255) por debajo de la cual un cuarto de segundo cuenta como quieto


def dif(a, b):
    return sum(ImageStat.Stat(ImageChops.difference(a, b)).mean) / 3


with tempfile.TemporaryDirectory() as tmp:
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(VIDEO), "-vf", f"fps={FPS}:round=down,scale=270:480", f"{tmp}/%04d.png"], check=True)
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(VIDEO), "-vf", "scale=270:480", "-frames:v", "1", f"{tmp}/ini.png"], check=True)
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-sseof", "-0.2", "-i", str(VIDEO), "-vf", "scale=270:480", "-update", "1", f"{tmp}/fin.png"], check=True)
    abrir = lambda p: Image.open(p).convert("RGB").copy()  # noqa: E731
    fr = [abrir(p) for p in sorted(Path(tmp).glob("[0-9]*.png"))]
    ini, fin = abrir(f"{tmp}/ini.png"), abrir(f"{tmp}/fin.png")

fuente = ImageFont.truetype(str(RAIZ / "assets" / "fonts" / "Outfit.ttf"), 20)
media = fr[::2]
for h in range(0, len(media), 20):
    hoja = Image.new("RGB", (270 * 10, 510 * 2))
    d = ImageDraw.Draw(hoja)
    for i, im in enumerate(media[h:h + 20]):
        x, y, t = (i % 10) * 270, (i // 10) * 510, (h + i) * 0.5
        pal = next((w["text"] for w in PAL if w["start"] <= t < w["end"]), "")
        hoja.paste(im, (x, y + 30))
        d.text((x + 6, y + 3), f"{t:.1f} s  {pal}", fill="#ffd23f", font=fuente)
    hoja.save(VIDEO.parent / f"revision-{h // 20 + 1}.png")

zona = (0, 135, 270, 480)      # sin subtítulos: solo cuenta el movimiento de la imagen
quieto, avisos = 0, 0
for i in range(1, len(fr) + 1):
    if i < len(fr) and dif(fr[i].crop(zona), fr[i - 1].crop(zona)) < QUIETO:
        quieto += 1
        continue
    if quieto / FPS >= 1.5:
        print(f"QUIETO  {(i - 1 - quieto) / FPS:.1f}-{(i - 1) / FPS:.1f} s")
        avisos += 1
    quieto = 0
b = dif(ini.crop(zona), fin.crop(zona))
print(f"BUCLE   diferencia {b:.1f} ({'bien' if b < 6 else 'se nota el salto'})")
log = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(VIDEO), "-af", "volumedetect", "-vn", "-f", "null", "-"], capture_output=True, text=True, encoding="utf-8", errors="replace").stderr
print("VOLUMEN", ", ".join(re.findall(r"(?:mean|max)_volume: [-\d.]+ dB", log)))
print(f"{len(fr) / FPS:.1f} s, {avisos} tramos quietos. Mira las hojas revision-*.png")
