"""Tiempos por palabra de la voz y subtítulos del reel.

1. Transcribe assets/voz.mp3 (o el audio que se pase) con faster-whisper medium en español.
2. Alinea lo transcrito con guion.txt por posición: las palabras del guion mandan, así que
   las marcas, las cifras y las *claves* salen bien aunque Whisper se equivoque.
3. Escribe assets/palabras.json, mete los grupos de subtítulo en compositions/subtitulos.html
   (entre <!--GRUPOS--> y <!--/GRUPOS-->) y ajusta data-duration de los elementos con
   data-auto-dur en index.html.

Uso (desde la carpeta del proyecto):
    python tools/palabras.py [audio] [tempo] [retraso]
Con tempo != 1 (p. ej. 1.1) acelera el audio; con retraso (p. ej. 0.6) añade ese silencio al
principio para que respire la apertura. El resultado se guarda en assets/voz.mp3.
Sin argumentos vuelve a alinear assets/voz.mp3 tal cual. Después: python tools/construir_escenas.py
"""
import difflib
import html
import json
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")

sys.path.insert(0, str(Path(__file__).parent))
from guion_lib import norm, tokens  # noqa: E402

RAIZ = Path(__file__).resolve().parent.parent
AUDIO = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else RAIZ / "assets" / "voz.mp3"
TEMPO = float(sys.argv[2]) if len(sys.argv) > 2 else 1.0
RETRASO = float(sys.argv[3]) if len(sys.argv) > 3 else 0.0

MAX_PALABRAS = 7      # por grupo
MAX_CARACTERES = 46   # ≈ 2 líneas de Outfit 58 px en 860 px
PAUSA_COMA = 0.15     # una coma con esta pausa abre grupo nuevo
COLA_FINAL = 0.6      # segundos que siguen tras la última palabra


def preparar_audio() -> Path:
    destino = RAIZ / "assets" / "voz.mp3"
    if TEMPO != 1.0 or RETRASO:
        tmp = Path(tempfile.mkdtemp()) / "voz.mp3"
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(AUDIO),
                        "-filter:a", f"atempo={TEMPO},adelay={int(RETRASO * 1000)}:all=1", "-b:a", "160k", str(tmp)], check=True)
        shutil.copy(tmp, destino)
    elif AUDIO != destino:
        shutil.copy(AUDIO, destino)
    return destino


def transcribir(audio: Path) -> list[dict]:
    from faster_whisper import WhisperModel
    modelo = WhisperModel("medium", device="cpu", compute_type="int8")
    segs, _ = modelo.transcribe(str(audio), language="es", word_timestamps=True)
    out = []
    for s in segs:
        for w in s.words or []:
            if norm(w.word):
                out.append({"n": norm(w.word), "s": w.start, "e": w.end})
    return out


def alinear(guion: list[dict], oidas: list[dict]) -> None:
    a = [norm(t["text"]) for t in guion]
    b = [w["n"] for w in oidas]
    for blk in difflib.SequenceMatcher(a=a, b=b, autojunk=False).get_matching_blocks():
        for k in range(blk.size):
            g, w = guion[blk.a + k], oidas[blk.b + k]
            g["start"], g["end"] = round(w["s"], 3), round(w["e"], 3)
    # Huecos (cifras dichas distinto, errores de Whisper): reparto por longitud entre vecinos.
    i = 0
    while i < len(guion):
        if "start" in guion[i]:
            i += 1
            continue
        j = i
        while j < len(guion) and "start" not in guion[j]:
            j += 1
        t0 = guion[i - 1]["end"] if i > 0 else 0.0
        t1 = guion[j]["start"] if j < len(guion) else (oidas[-1]["e"] if oidas else t0 + 0.4 * (j - i))
        pesos = [max(1, len(norm(t["text"]))) for t in guion[i:j]]
        total, acc = sum(pesos), t0
        for t, p in zip(guion[i:j], pesos):
            d = (t1 - t0) * p / total
            t["start"], t["end"] = round(acc, 3), round(acc + d, 3)
            acc += d
        i = j


def reparar_apretadas(guion: list[dict]) -> int:
    """Si Whisper no oye las últimas palabras de una frase, alarga la anterior y las deja a 0 s
    («dos» 1,4 s y «por uno, pregúntate:» en el mismo instante). Se reparte el tramo entre todas."""
    arregladas, i = 0, 0
    while i < len(guion):
        j = i + 1
        while j < len(guion) and guion[j]["end"] - guion[j]["start"] < 0.05:
            j += 1
        if j - i > 1:
            tramo = guion[i:j]
            t0, t1 = tramo[0]["start"], max(t["end"] for t in tramo)
            if j < len(guion):
                t1 = max(t1, guion[j]["start"])
            pesos = [len(norm(t["text"])) + 1 for t in tramo]
            for t, p in zip(tramo, pesos):
                d = (t1 - t0) * p / sum(pesos)
                t["start"], t["end"] = round(t0, 3), round(t0 + d, 3)
                t0 += d
            arregladas += j - i
        i = j
    return arregladas


def agrupar(guion: list[dict]) -> list[list[dict]]:
    grupos, actual = [], []
    for i, t in enumerate(guion):
        actual.append(t)
        sig = guion[i + 1] if i + 1 < len(guion) else None
        chars = sum(len(x["text"]) + 1 for x in actual)
        cierra = (
            sig is None
            or t["fin_frase"]
            or re.search(r"[.?!:;…]$", t["text"])
            or (t["text"].endswith(",") and sig["start"] - t["end"] >= PAUSA_COMA)
            or len(actual) >= MAX_PALABRAS
            or chars + len(sig["text"]) > MAX_CARACTERES
        )
        if cierra:
            grupos.append(actual)
            actual = []
    return grupos


def html_grupos(grupos: list[list[dict]], fin: float) -> str:
    filas = []
    for gi, g in enumerate(grupos):
        s = max(0.0, g[0]["start"] - 0.05)
        e = grupos[gi + 1][0]["start"] - 0.05 if gi + 1 < len(grupos) else fin
        palabras = []
        for t in g:
            txt = html.escape(t["text"])
            attrs = f'data-s="{t["start"]:.3f}" data-e="{t["end"]:.3f}"'
            if t["clave"]:
                palabras.append(f'<span class="w k" {attrs}>{txt}<i class="sel"><b></b><b></b></i></span>')
            else:
                palabras.append(f'<span class="w" {attrs}>{txt}</span>')
        filas.append(f'      <div class="cg" id="g{gi}" data-s="{s:.3f}" data-e="{e:.3f}">{" ".join(palabras)}</div>')
    return "\n".join(filas)


def main() -> None:
    audio = preparar_audio()
    guion = tokens(RAIZ / "guion.txt")
    oidas = transcribir(audio)
    alinear(guion, oidas)
    if arregladas := reparar_apretadas(guion):
        print(f"AVISO: {arregladas} palabras con tiempo estimado; escúchalas en la revisión")
    # Whisper suele «comerse» el silencio inicial y estira la primera palabra hasta 0 s.
    if guion and guion[0]["end"] - guion[0]["start"] > 0.6:
        guion[0]["start"] = round(guion[0]["end"] - 0.3, 3)
    fin = round(guion[-1]["end"] + COLA_FINAL, 2)
    grupos = agrupar(guion)

    (RAIZ / "assets" / "palabras.json").write_text(
        json.dumps([{k: t[k] for k in ("text", "start", "end", "clave", "beat")} for t in guion],
                   ensure_ascii=False, indent=1), encoding="utf-8")

    sub = RAIZ / "compositions" / "subtitulos.html"
    src = sub.read_text(encoding="utf-8")
    src = re.sub(r"<!--GRUPOS-->.*?<!--/GRUPOS-->",
                 lambda _: "<!--GRUPOS-->\n" + html_grupos(grupos, fin) + "\n      <!--/GRUPOS-->",
                 src, flags=re.S)
    sub.write_text(src, encoding="utf-8")

    idx = RAIZ / "index.html"
    src = idx.read_text(encoding="utf-8")
    src = re.sub(r'(<[^>]*data-auto-dur[^>]*?data-duration=")[^"]*(")', rf"\g<1>{fin}\g<2>", src)
    src = re.sub(r'(<[^>]*data-duration=")[^"]*("[^>]*data-auto-dur)', rf"\g<1>{fin}\g<2>", src)
    idx.write_text(src, encoding="utf-8")

    huecos = sum(1 for t in guion if "start" not in t)
    print(f"{len(guion)} palabras, {len(grupos)} grupos, duración {fin} s, Whisper oyó {len(oidas)} palabras")
    print("Beats:")
    vistos = set()
    for t in guion:
        if t["beat"] and t["beat"] not in vistos:
            vistos.add(t["beat"])
            print(f"  {t['beat']:<10} {t['start']:6.2f} s  «{t['text']}…»")
    print("Claves:", ", ".join(f"{t['text']} @{t['start']:.2f}" for t in guion if t["clave"]))
    if huecos:
        print(f"AVISO: {huecos} palabras sin tiempo")


if __name__ == "__main__":
    main()
