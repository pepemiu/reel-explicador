"""Lectura del guion.txt de un reel explicador.

Formato de cada línea:  [ETIQUETA] texto con *clave* y {cifra en pantalla}
- Las líneas vacías o que empiezan por # se ignoran.
- [ETIQUETA] (GANCHO, DATO, MECANISMO, GIRO, VEREDICTO, BUCLE) es opcional.
- *palabra* marca la palabra clave (selección azul en el subtítulo).
- {texto} es una nota para la pantalla: no se lee ni se subtitula.
"""
import re
from pathlib import Path

ETIQUETA = re.compile(r"^\s*\[([A-ZÁÉÍÓÚÑ]+)\]\s*")
NOTA = re.compile(r"\{[^}]*\}")


def frases(ruta: Path) -> list[dict]:
    out = []
    for linea in ruta.read_text(encoding="utf-8").splitlines():
        if not linea.strip() or linea.lstrip().startswith("#"):
            continue
        m = ETIQUETA.match(linea)
        beat = m.group(1) if m else ""
        texto = NOTA.sub("", linea[m.end():] if m else linea)
        texto = re.sub(r"\s+", " ", texto).strip()
        out.append({"beat": beat, "texto": texto})
    return out


def texto_hablado(ruta: Path) -> str:
    """Texto para el TTS: sin marcas."""
    return " ".join(f["texto"].replace("*", "") for f in frases(ruta))


def tokens(ruta: Path) -> list[dict]:
    """Palabras del subtítulo con su marca de clave, beat y fin de frase."""
    out = []
    for fi, f in enumerate(frases(ruta)):
        partes = f["texto"].split(" ")
        for pi, p in enumerate(partes):
            clave = "*" in p
            out.append({
                "text": p.replace("*", ""),
                "clave": clave,
                "beat": f["beat"],
                "frase": fi,
                "fin_frase": pi == len(partes) - 1,
            })
    return out


def norm(s: str) -> str:
    s = s.lower().replace("€", "euros")
    return re.sub(r"[^0-9a-záéíóúüñ]", "", s)
