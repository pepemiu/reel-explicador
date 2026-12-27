"""Voz PROVISIONAL con Edge TTS para montar y medir tiempos.

La voz final la genera el usuario en la web de ElevenLabs.
Uso (desde la carpeta del proyecto):
    python tools/voz-edge.py [voz] [rate]
    p. ej. python tools/voz-edge.py es-ES-AlvaroNeural +12%
Escribe assets/voz.mp3.
"""
import asyncio
import sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")

import edge_tts

sys.path.insert(0, str(Path(__file__).parent))
from guion_lib import texto_hablado  # noqa: E402

RAIZ = Path(__file__).resolve().parent.parent
VOZ = sys.argv[1] if len(sys.argv) > 1 else "es-ES-AlvaroNeural"
RATE = sys.argv[2] if len(sys.argv) > 2 else "+12%"


async def main() -> None:
    texto = texto_hablado(RAIZ / "guion.txt")
    destino = RAIZ / "assets" / "voz.mp3"
    await edge_tts.Communicate(texto, VOZ, rate=RATE).save(str(destino))
    print(f"{destino} ({VOZ}, {RATE}): {len(texto.split())} palabras")


asyncio.run(main())
