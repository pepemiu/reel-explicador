"""Acorta las pausas largas de la locución sin tocar la velocidad de la voz.

Las referencias hablan a ~185 palabras/min con pausas de ~0,25 s entre frases. ElevenLabs
deja ~0,5 s, que en 16 frases suman 5-6 s de aire. Este script deja cada pausa > MIN en
DEJAR segundos (conserva el principio y el final de la pausa para no cortar respiraciones).

Uso: python tools/recortar-pausas.py entrada.mp3 salida.mp3 [dejar=0.25]
"""
import re
import subprocess
import sys

ENTRADA, SALIDA = sys.argv[1], sys.argv[2]
DEJAR = float(sys.argv[3]) if len(sys.argv) > 3 else 0.25
MIN = 0.35
UMBRAL = "-40dB"

log = subprocess.run(
    ["ffmpeg", "-hide_banner", "-i", ENTRADA, "-af", f"silencedetect=n={UMBRAL}:d={MIN}", "-f", "null", "-"],
    capture_output=True, text=True).stderr
ini = [float(x) for x in re.findall(r"silence_start: ([\d.]+)", log)]
fin = [float(x) for x in re.findall(r"silence_end: ([\d.]+)", log)]
dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", ENTRADA],
                           capture_output=True, text=True).stdout)

# tramos que se conservan
tramos, cursor = [], 0.0
for s, e in zip(ini, fin):
    if s < 0.05:          # silencio inicial: lo dejamos en 0,05 s
        cursor = max(0.0, e - 0.05)
        continue
    corte_ini = s + DEJAR * 0.6
    corte_fin = e - DEJAR * 0.4
    if corte_fin > corte_ini:
        tramos.append((cursor, corte_ini))
        cursor = corte_fin
tramos.append((cursor, dur))

partes = "".join(f"[0:a]atrim={a:.3f}:{b:.3f},asetpts=PTS-STARTPTS[p{i}];" for i, (a, b) in enumerate(tramos))
filtro = partes + "".join(f"[p{i}]" for i in range(len(tramos))) + f"concat=n={len(tramos)}:v=0:a=1[out]"
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", ENTRADA, "-filter_complex", filtro,
                "-map", "[out]", "-b:a", "192k", SALIDA], check=True)
nuevo = sum(b - a for a, b in tramos)
print(f"{len(tramos) - 1} pausas acortadas: {dur:.2f} s -> {nuevo:.2f} s")
