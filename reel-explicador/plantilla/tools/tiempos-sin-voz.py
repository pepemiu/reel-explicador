"""Tiempos ESTIMADOS por palabra, sin ningún audio, para montar antes de tener la voz.
Uso: python tools/tiempos-sin-voz.py [segundos]   Al llegar la voz: tools/palabras.py lo sustituye todo."""
import sys
SEG = float(sys.argv[1]) if len(sys.argv) > 1 else 59.0
sys.argv = sys.argv[:1]
import palabras as P  # noqa: E402
import json, re  # noqa: E402

g = P.tokens(P.RAIZ / "guion.txt")
t = 0.0
for w in g:
    d = 0.11 + 0.052 * len(P.norm(w["text"]))
    w["start"], w["end"] = t, t + d
    t += d + (0.34 if re.search(r"[.?!:]$", w["text"]) else 0.16 if re.search(r"[,;]$", w["text"]) else 0)
k = (SEG - 0.6 - 0.6) / g[-1]["end"]
for w in g:
    w["start"], w["end"] = round(0.6 + w["start"] * k, 3), round(0.6 + w["end"] * k, 3)
fin = round(g[-1]["end"] + 0.6, 2)
(P.RAIZ / "assets/palabras.json").write_text(json.dumps([{c: w[c] for c in ("text", "start", "end", "clave", "beat")} for w in g], ensure_ascii=False, indent=1), encoding="utf-8")
s = P.RAIZ / "compositions/subtitulos.html"
s.write_text(re.sub(r"<!--GRUPOS-->.*?<!--/GRUPOS-->", lambda _: "<!--GRUPOS-->\n" + P.html_grupos(P.agrupar(g), fin) + "\n      <!--/GRUPOS-->", s.read_text(encoding="utf-8"), flags=re.S), encoding="utf-8")
i = P.RAIZ / "index.html"
x = i.read_text(encoding="utf-8")
x = re.sub(r'(<[^>]*data-auto-dur[^>]*?data-duration=")[^"]*(")', rf"\g<1>{fin}\g<2>", x)
x = re.sub(r'(<[^>]*data-duration=")[^"]*("[^>]*data-auto-dur)', rf"\g<1>{fin}\g<2>", x)
i.write_text(x, encoding="utf-8")
f = -1
for w in g:
    if w["frase"] != f:
        f = w["frase"]; print(f, w["start"], w["text"])
print("fin", fin)
