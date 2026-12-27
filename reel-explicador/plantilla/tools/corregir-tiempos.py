"""Corrige a mano palabras mal alineadas y rehace los subtítulos. No toca el audio.

python tools/corregir-tiempos.py ver 26 30                 palabras (con su número) y silencios entre esos segundos
python tools/corregir-tiempos.py 104=27.70-28.00 105=…     número=inicio-fin, en segundos

Se ejecuta después de palabras.py y antes de construir_escenas.py.
"""
import json
import re
import subprocess
import sys

ARGS = sys.argv[1:]
sys.argv = sys.argv[:1]   # palabras.py lee sus propios argumentos al importarse
import palabras as P  # noqa: E402

F = P.RAIZ / "assets/palabras.json"
T = json.loads(F.read_text(encoding="utf-8"))


def ver(a: float, b: float) -> None:
    for i, w in enumerate(T):
        if w["end"] >= a and w["start"] <= b:
            print(f'{i:4} {w["start"]:7.2f} {w["end"]:7.2f}  {w["text"]}')
    voz = P.RAIZ / "assets/voz.mp3"
    if voz.exists():
        log = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(voz), "-af", "silencedetect=n=-38dB:d=0.1", "-f", "null", "-"],
                             capture_output=True, text=True, encoding="utf-8", errors="replace").stderr
        ini, fin = (re.findall(rf"silence_{k}: ([\d.]+)", log) for k in ("start", "end"))
        print("silencios:", ", ".join(f"{float(x):.2f}-{float(y):.2f}" for x, y in zip(ini, fin) if float(y) >= a and float(x) <= b))


def corregir(cambios: list[str]) -> None:
    for c in cambios:
        m = re.fullmatch(r"(\d+)=([\d.]+)-([\d.]+)", c)
        if not m or int(m[1]) >= len(T) or float(m[2]) >= float(m[3]):
            sys.exit(f"No entiendo «{c}». Formato: número=inicio-fin")
        T[int(m[1])].update(start=float(m[2]), end=float(m[3]))
    for i, (x, y) in enumerate(zip(T, T[1:])):
        if y["start"] < x["end"] - 0.02:
            sys.exit(f'Se pisan {i} «{x["text"]}» ({x["end"]}) y {i + 1} «{y["text"]}» ({y["start"]}). No he guardado nada')
    g = P.tokens(P.RAIZ / "guion.txt")
    if [w["text"] for w in g] != [w["text"] for w in T]:
        sys.exit("guion.txt ha cambiado: ejecuta antes palabras.py")
    for x, y in zip(g, T):
        x["start"], x["end"] = y["start"], y["end"]
    F.write_text(json.dumps(T, ensure_ascii=False, indent=1), encoding="utf-8")
    s = P.RAIZ / "compositions/subtitulos.html"
    nuevo = "<!--GRUPOS-->\n" + P.html_grupos(P.agrupar(g), round(g[-1]["end"] + P.COLA_FINAL, 2)) + "\n      <!--/GRUPOS-->"
    s.write_text(re.sub(r"<!--GRUPOS-->.*?<!--/GRUPOS-->", lambda _: nuevo, s.read_text(encoding="utf-8"), flags=re.S), encoding="utf-8")
    print(f"{len(cambios)} palabras corregidas")


if len(ARGS) == 3 and ARGS[0] == "ver":
    ver(float(ARGS[1]), float(ARGS[2]))
elif ARGS and ARGS[0] != "ver":
    corregir(ARGS)
else:
    sys.exit(__doc__)
