"""Escenas de ESTE vídeo. Lo que hay es una DEMO corta (aviones) que enseña a usar el motor:
se borra entera y se escribe el mundo del tema nuevo. No la recicles cambiando textos.

Uso: python tools/palabras.py && python tools/construir_escenas.py
"""
from motor import *  # noqa: F401,F403

# ================================================================== dibujos del tema
NUBE = Pieza('<svg viewBox="0 0 420 200" width="420" height="200"><g fill="#fff"><ellipse cx="210" cy="140" rx="200" ry="55"/><circle cx="140" cy="100" r="70"/><circle cx="235" cy="80" r="78"/><circle cx="315" cy="115" r="55"/></g><ellipse cx="210" cy="165" rx="180" ry="28" fill="#b9d3ee"/></svg>', 420, 200)
ARBOL = Pieza('<svg viewBox="0 0 200 320" width="200" height="320"><rect x="88" y="200" width="24" height="120" fill="#6b4226"/><circle cx="100" cy="120" r="95" fill="#1f7a44"/><circle cx="75" cy="95" r="60" fill="#35a862"/><circle cx="62" cy="78" r="26" fill="#6fd694"/></svg>', 200, 320)
HANGAR = Pieza('<svg viewBox="0 0 620 380" width="620" height="380"><path d="M0 380V170Q310-60 620 170V380Z" fill="#e8edf5"/><path d="M0 170Q310-60 620 170V205Q310-25 0 205Z" fill="#ff8a3d"/><rect x="90" y="190" width="440" height="190" fill="#33415f"/><path d="M200 190V380M310 190V380M420 190V380" stroke="#566a94" stroke-width="8"/><g fill="#ffe08a"><rect x="120" y="215" width="55" height="40"/><rect x="445" y="215" width="55" height="40"/></g></svg>', 620, 380)
TORRE = Pieza('<svg viewBox="0 0 260 720" width="260" height="720"><path d="M95 720L108 200H152L165 720Z" fill="#dfe6f0"/><path d="M130 200H152L165 720H130Z" fill="#aab6c8"/><path d="M20 90H240L205 215H55Z" fill="#2b3a5c"/><path d="M34 105H226L212 160H48Z" fill="#8fe0ff"/><rect x="10" y="66" width="240" height="28" rx="10" fill="#ff5a4e"/><path d="M130 66V0" stroke="#dfe6f0" stroke-width="8"/><circle cx="130" cy="6" r="12" fill="#ff3b3b"/></svg>', 260, 720)
AVION_ATRAS = '<g><path d="M450 235L20 300L20 322L450 300L880 322L880 300Z" fill="#c7d2e2"/><path d="M450 235L20 300L450 262L880 300Z" fill="#fff"/><path d="M450 170L275 196L275 210L450 205L625 210L625 196Z" fill="#dfe6f0"/><path d="M438 20H462L472 180H428Z" fill="#ff5a4e"/><circle cx="450" cy="250" r="82" fill="#f7f9fc"/><path d="M450 168A82 82 0 0 1 450 332Z" fill="#cdd8e8"/><circle cx="450" cy="250" r="26" fill="#5a6a86"/><g><circle cx="265" cy="318" r="42" fill="#42506e"/><circle cx="265" cy="318" r="25" fill="#ffb347"/><circle cx="635" cy="318" r="42" fill="#42506e"/><circle cx="635" cy="318" r="25" fill="#ffb347"/></g></g>'
AVION_LADO = '<g><path d="M70 70L30 0H95L190 95Z" fill="#ff5a4e"/><path d="M40 110Q60 80 160 78H720Q840 82 880 135Q850 185 700 188H230Q90 180 40 110Z" fill="#f7f9fc"/><path d="M60 135Q250 160 872 142Q840 186 700 188H230Q110 180 60 135Z" fill="#c7d2e2"/><path d="M790 100Q835 108 852 126H790Z" fill="#2b3a5c"/><g fill="#4a90d9">' + "".join(f'<rect x="{x}" y="105" width="20" height="26" rx="8"/>' for x in range(230, 750, 42)) + '</g><path d="M560 150L330 290H400L650 165Z" fill="#9fb0c8"/><rect x="455" y="205" width="120" height="50" rx="25" fill="#42506e"/><rect x="560" y="205" width="18" height="50" rx="8" fill="#ffb347"/></g>'
BOLA = '<div style="width:100%; height:100%; border-radius:50%; background:radial-gradient(circle at 35% 30%, #fff, #8fd3ff 55%, #3b8fd9)"></div>'


def frasco(id, titulo, n):
    """Tarro de cristal con n bolas de aire de 30."""
    b = "".join(f'<circle cx="{62 + (i % 5) * 59}" cy="{492 - (i // 5) * 62}" r="27" fill="#7cc8ff" stroke="#fff" stroke-width="5"/>' for i in range(n))
    return svg(id, 360, 640, f'<rect x="20" y="100" width="320" height="440" rx="44" fill="#cfeaff40" stroke="#fff" stroke-width="12"/><rect x="60" y="62" width="240" height="50" rx="14" fill="#ffd23f"/>{b}<path d="M50 150V470" stroke="#fff" stroke-width="14" stroke-linecap="round" opacity=".6"/><rect x="0" y="560" width="360" height="80" rx="20" fill="#10203c"/><text x="180" y="616" text-anchor="middle" font-family="Outfit" font-weight="900" font-size="48" fill="#fff">{titulo}</text>')


ASIENTO = Pieza('<svg viewBox="0 0 190 330" width="190" height="330"><rect x="20" y="20" width="150" height="230" rx="36" fill="#2f63d6"/><rect x="38" y="36" width="114" height="64" rx="20" fill="#f7f9fc"/><rect x="0" y="220" width="190" height="70" rx="24" fill="#2450b0"/><path d="M35 290V330M155 290V330" stroke="#5a6a86" stroke-width="14"/></svg>', 190, 330)
VENTANA = Pieza('<svg viewBox="0 0 180 260" width="180" height="260"><rect x="4" y="4" width="172" height="252" rx="80" fill="#c3cddd"/><rect x="26" y="26" width="128" height="208" rx="62" fill="#2d6fe0"/><path d="M26 170Q90 130 154 180V175A62 60 0 0 1 90 234A62 60 0 0 1 26 175Z" fill="#fff"/></svg>', 180, 260)

# ================================================================== el mundo: un vuelo, de la pista a la altura
PISTA = Zona("pista", abierta=True, largo=9000, cielo="linear-gradient(#27327f, #a04fa0 26%, #ff8a5c 38%, #ffd28a 43%)", niebla="#ffb877",
             suelo="linear-gradient(90deg, transparent 42%, #fff 42% 42.4%, #48506a 42.4% 57.6%, #fff 57.6% 58%, transparent 58%), repeating-linear-gradient(0deg, #3f9b5c 0 260px, #4bb06a 260px 520px)",
             laterales=(HANGAR, TORRE, ARBOL, ARBOL), cada=900, lado=720)
BAJO = Zona("bajo", abierta=True, largo=7000, cielo="linear-gradient(#1f7fe0, #6cc0ff 34%, #dff3ff 43%)", niebla="#dff3ff",
            suelo="repeating-linear-gradient(90deg, #62b85a 0 500px, #8fce5f 500px 900px, #e6c65a 900px 1200px)", laterales=(ARBOL,), cada=420, lado=900)
ALTO = Zona("alto", abierta=True, largo=6000, cielo="linear-gradient(#050a2c, #123a9c 40%, #4aa0ff 62%, #d5efff 72%)", suelo="")
CABINA = Zona("cabina", ancho=1080, alto=1150, cielo="#dfe6f0", suelo="repeating-linear-gradient(0deg, #33457a 0 200px, #3b508c 200px 400px)", techo="#eef2f8", pared="linear-gradient(#f4f7fb, #cfd8e6)",
              filas=(0.55,), piezas=(VENTANA,), separacion=150, laterales=(ASIENTO,), cada=330, lado=200)
POSE0 = {"y": -40, "z": 0}

# ================================================================== escenas
RAYAS = "".join(f'<div class="w3 raya" style="width:26px; height:240px; background:#fff"></div>' for _ in range(14))


def pista():
    """Mismo arranque en la primera escena y en el bucle."""
    return PISTA.con(RAYAS + svg("avion", 900, 370, AVION_ATRAS))


PISTA_JS = r"""
      pon("#avion", 540, 1010, -350);
      $$(".raya").forEach((r, i) => gsap.set(r, { x: 527, y: SUELO - 121, z: 500 - i * 480, rotationX: 90 }));
"""

E1 = escena([pista()], PISTA_JS + r"""
      abre("pista", """ + json.dumps(POSE0) + r""");
      tl.to(".raya", { z: "+=1500", duration: 2.2, ease: "power1.in" }, 0);
      vibra("#avion", 0, at("vuelan"), 0.5);
      cam("pista", 0, 1.1, { z: 160, y: 60 }, "power1.in");
      // despega y la cámara sube con él, ladeándose
      vuela("#avion", at("vuelan") - 0.25, 1.9, { y: -1500, z: -900, rotation: -9 }, "power2.inOut");
      cam("pista", at("vuelan") - 0.15, 1.8, { y: -2250, z: -150, rx: 6, rz: 5 });
      estampaAltura();
      function estampaAltura() { pop("#p11", at("once") - 0.1); }
""", pildora("p11", "11 km", "de altura", "#ffd23f", 1190))

E2 = escena([BAJO.con(svg("lado", 900, 300, AVION_LADO))], r"""
      pon("#lado", 540, 900, -300);
      nube("bajo", 9, """ + json.dumps(NUBE.html) + r""", 420, 200, { x0: -1200, x1: 2200, y0: 200, y1: 700, z0: -3800, z1: -1200 });
      entra("bajo", "atraviesa", encuadre("#lado", { ancho: 0.72, ry: 14, y: 1000 }));
      mira("bajo", 0.55, at("aire") - 0.2, "#lado", { ancho: 0.8, ry: -10, y: 1020 }, "sine.inOut");
      // «por el aire»: el aire se hace visible, espeso, y viene de frente
      const v = { x0: -100, x1: 2600, y0: 900, y1: 1500, z0: -420, z1: -180 }, aire = nube("bajo", 170, """ + json.dumps(BOLA) + r""", 46, 46, v);
      tl.fromTo(aire, { opacity: 0 }, { opacity: 1, duration: 0.3 }, at("aire") - 0.15);
      tl.fromTo(aire, { x: 500 }, { x: -1500, duration: DUR - at("aire"), ease: "none", immediateRender: false }, at("aire") - 0.15);
      mira("bajo", at("aqui") - 0.1, 1.2, "#lado", { ancho: 0.62, rx: -16, y: 1040 });
      // «hay que apartarlo»: primer plano del morro empujando
      mira("bajo", at("cada") - 0.2, 0.8, "#lado", { ancho: 1.35, ry: -20, dx: 230, y: 1040 });
      vibra("#lado", at("cada"), DUR - at("cada"), 0.9);
""")

E3 = escena([ALTO.con(frasco("abajo", "SUELO", 30) + frasco("arriba", "11 KM", 9))], r"""
      nube("alto", 60, '<div style="width:100%;height:100%;border-radius:50%;background:#fff"></div>', 9, 9, { x0: -1500, x1: 2600, y0: -900, y1: 700, z0: -2600, z1: -900 });
      nube("alto", 7, """ + json.dumps(NUBE.html) + r""", 420, 200, { x0: -900, x1: 2000, y0: 1500, y1: 1800, z0: -1800, z1: -500 });
      pon("#abajo", 330, 760, -100); pon("#arriba", 760, 760, -100);
      entra("alto", "sube", { x: -150, z: 0 });
      cam("alto", 0.6, DUR - 0.6, { x: 60, z: 150, ry: 6 });
      pop("#abajo", 0.1); pop("#arriba", at("kilometros") - 0.2);
      tl.to("#abajo", { opacity: 0.55, duration: 0.3 }, at("tercio") - 0.1);
      tl.fromTo("#arriba", { scale: 1 }, { scale: 1.12, duration: 0.25, immediateRender: false }, at("tercio") - 0.1);
      pop("#p30", at("tercio") - 0.1);
""", pildora("p30", "30 %", "del aire que hay abajo", arriba=1560))

E4 = escena([CABINA.con(pantalla3("panel", """<svg viewBox="0 0 580 350" width="100%" height="100%"><rect width="580" height="350" fill="#0f2036"/><path d="M90 260A200 200 0 0 1 490 260" fill="none" stroke="#ff5a4e" stroke-width="44"/><path d="M90 260A200 200 0 0 1 190 87" fill="none" stroke="#3ddc84" stroke-width="44"/>
      <g id="aguja"><path d="M278 260L290 95L302 260Z" fill="#fff"/><circle cx="290" cy="260" r="26" fill="#fff"/></g><text x="290" y="330" text-anchor="middle" font-family="Outfit" font-weight="800" font-size="44" fill="#fff">COMBUSTIBLE</text></svg>"""))], r"""
      pon("#panel", 540, 720, -500);
      entra("cabina", "barrido", { z: -300 });
      mira("cabina", 0.5, 1.1, "#panel", { ancho: 0.72, y: 1000, ry: -8 });
      gsap.set("#aguja", { svgOrigin: "290 260", rotation: 58 });
      tl.to("#aguja", { rotation: -58, svgOrigin: "290 260", duration: 0.8, ease: "back.out(1.4)" }, at("combustible") - 0.35);
""")

E5 = escena([ALTO.con(svg("sube", 900, 370, AVION_ATRAS) + "".join(svg(f"f{i}", 90, 190, '<path d="M45 0L90 70H62V190H28V70H0Z" fill="#3ddc84"/>') for i in range(4))), pista()], PISTA_JS + r"""
      nube("alto", 60, '<div style="width:100%;height:100%;border-radius:50%;background:#fff"></div>', 9, 9, { x0: -1500, x1: 2600, y0: -1400, y1: 700, z0: -2600, z1: -900 });
      nube("alto", 8, """ + json.dumps(NUBE.html) + r""", 420, 200, { x0: -900, x1: 2000, y0: 1300, y1: 1700, z0: -1800, z1: -500 });
      pon("#sube", 540, 1000, -200);
      entra("alto", "gira", encuadre("#sube", { ancho: 0.7, y: 1080 }));
      // «subir más»: sube deprisa y la cámara lo mira desde abajo
      vuela("#sube", at("subir") - 0.1, 1, { y: 500 });
      mira("alto", at("subir") - 0.1, 1.1, "#sube", { ancho: 0.8, rx: 18, y: 1000 });
      cam("alto", at("mas") + 0.35, at("sostenerse") - at("mas") - 0.4, { x: -170, rz: -4, ry: 7 });
      // «las alas necesitan aire»: flechas de sustentación que se quedan cortas
      [170, 340, 740, 910].forEach((x, i) => { pon("#f" + i, x, 830, -190); pop("#f" + i, at("alas") + i * 0.07); tl.to("#f" + i, { scaleY: 0.3, opacity: 0.5, transformOrigin: "50% 100%", duration: 0.6 }, at("sostenerse") - 0.5); });
      vibra("#sube", at("sostenerse") - 0.4, 0.9, 5);
      vuela("#sube", at("sostenerse") - 0.2, 0.9, { y: 760, rotation: 14 }, "power2.in");
      bucle("alto", "pista", at("asi") + 0.25, """ + json.dumps(POSE0) + r""", { y: -900, z: -900, rx: -10 });
""")

ESCENAS = calcular_escenas({"e1": 0, "e2": 1, "e3": 3, "e4": 4, "e5": 5})
SFX = [("whoosh", 0.0, 0.3), ("whoosh", t_palabra("vuelan"), 0.3), ("pop", t_palabra("once"), 0.4), ("whoosh-short", ESCENAS[1][1], 0.3), ("impact-bass-1", t_palabra("apartarlo"), 0.4),
       ("whoosh-short", ESCENAS[2][1], 0.3), ("pop", t_palabra("tercio"), 0.4), ("whoosh-short", ESCENAS[3][1], 0.3), ("chime", t_palabra("combustible"), 0.35),
       ("whoosh-short", ESCENAS[4][1], 0.3), ("impact-bass-1", t_palabra("sostenerse"), 0.4), ("whoosh", t_palabra("asi"), 0.3)]

if __name__ == "__main__":
    construir({"e1": E1, "e2": E2, "e3": E3, "e4": E4, "e5": E5}, ESCENAS, SFX)
