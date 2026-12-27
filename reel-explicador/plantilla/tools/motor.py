"""Motor de reels explicativos: mundos 3D (CSS), cámara y piezas. NO contiene ningún tema.

Cada vídeo define su mundo en tools/construir_escenas.py:
    from motor import *
    CALLE = Zona("calle", abierta=True, cielo="...", suelo="...", laterales=[...])
    E1 = escena([CALLE.con(objetos)], js="...", pantalla="...")
    construir({"e1": E1, ...}, calcular_escenas({"e1": 0, ...}), SFX)

Orden: voz → python tools/palabras.py → python tools/construir_escenas.py
La referencia de todas las funciones está en references/motor.md.
"""
import json
import re
import sys
import unicodedata
from dataclasses import dataclass, field, replace
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, str(Path(__file__).parent))
from guion_lib import tokens as _tokens  # noqa: E402

RAIZ = Path(__file__).resolve().parent.parent
_pal = RAIZ / "assets" / "palabras.json"
if not _pal.exists():
    sys.exit("Falta assets/palabras.json: genera la voz y ejecuta antes python tools/palabras.py")
PAL = json.loads(_pal.read_text(encoding="utf-8"))
_TOK = _tokens(RAIZ / "guion.txt")
if [t["text"] for t in _TOK] != [p["text"] for p in PAL]:
    sys.exit("guion.txt ha cambiado desde la última alineación: ejecuta python tools/palabras.py")
FIN = round(PAL[-1]["end"] + 0.6, 2)
INI_FRASE = {}
for _t, _p in zip(_TOK, PAL):
    INI_FRASE.setdefault(_t["frase"], _p["start"])


def _limpia(s):
    s = unicodedata.normalize("NFD", s.lower())
    return re.sub(r"[^0-9a-z]", "", "".join(c for c in s if not unicodedata.combining(c)))


def calcular_escenas(cortes, desfase=None):
    """{"e1": 0, "e2": 2, …}: frase del guion con la que empieza cada escena (corta 0,15 s antes)."""
    desfase = desfase or {}
    ini = [0.0 if k == 0 else round(INI_FRASE[f] - 0.15 + desfase.get(s, 0), 2) for k, (s, f) in enumerate(cortes.items())]
    return [(s, ini[k], ini[k + 1] if k + 1 < len(ini) else FIN) for k, s in enumerate(cortes)]


def t_palabra(p, n=1, antes=0.1):
    """Segundo global de la n-ésima vez que se dice p en TODO el vídeo (para los efectos de sonido)."""
    v = [w["start"] for w in PAL if _limpia(w["text"]) == _limpia(p)]
    if len(v) < n:
        sys.exit(f"t_palabra: «{p}» (n={n}) no está en el guion")
    return max(0.0, round(v[n - 1] - antes, 2))


# ------------------------------------------------------------------ mundo
@dataclass(frozen=True)
class Pieza:
    """Un dibujo (HTML o SVG) con su tamaño en px. Sirve para llenar paredes y laterales."""
    html: str
    w: int
    h: int


@dataclass(frozen=True)
class Zona:
    """Un sitio del mundo. Cerrada = pasillo o sala con paredes; abierta = exterior con cielo.

    Medidas en px de pantalla en z = 0. El suelo está en y = 1456 y el punto de fuga en y = 806.
    """
    id: str
    abierta: bool = False
    ancho: int = 900
    alto: int = 1250
    largo: int = 5200
    cielo: str = "#1b1f2c"            # fondo CSS detrás de todo
    suelo: str = "#d9dee7"            # fondo CSS del suelo; None = sin suelo
    techo: str = "#2a2f42"            # solo zonas cerradas
    luces: str = "#fffdf3"            # paneles de luz del techo; "" = sin luces
    pared: str = "#dde3ec"
    filas: tuple = ()                 # alturas (0 = arriba, 1 = suelo) donde se apoyan las piezas de pared
    piezas: tuple = ()                # Pieza de pared, elegidas al azar con semilla fija
    separacion: int = 10
    balda: str = ""                   # fondo CSS de la balda; "" = sin balda
    laterales: tuple = ()             # Pieza de pie a los dos lados (árboles, casas, columnas, máquinas)
    cada: int = 520                   # distancia en z entre laterales
    lado: int = 620                   # distancia del centro a los laterales
    fondo: str = ""                   # HTML del plano del fondo (skyline, puerta, montaña), centrado
    niebla: str = ""                  # color en el que se pierde el suelo a lo lejos
    objetos: str = ""                 # HTML de los objetos de la escena (clase w3)
    frente: str = ""                  # primer plano pegado a la cámara (volante, manos, ventanilla)

    def con(self, objetos="", **kw):
        """La misma zona con objetos: el decorado no cambia entre escenas."""
        return replace(self, objetos=objetos, **kw)

    def html(self):
        z, izq, der, arriba = self.id, 540 - self.ancho // 2, 540 + self.ancho // 2, 1456 - self.alto
        anchura = 9000 if self.abierta else self.ancho
        p, largo = [], self.largo + 1700        # 1700 px por detrás de la cámara, para poder retroceder
        if self.suelo:
            capa = f"linear-gradient(transparent 25%, {self.niebla} 92%), " if self.niebla else ""
            p.append(f'<div class="plano3" style="left:{540 - anchura // 2}px; top:1456px; width:{anchura}px; height:{largo}px; '
                     f'transform-origin:50% 0; transform:translateZ(2600px) rotateX(-90deg); background:{capa}{self.suelo}"></div>')
        if not self.abierta:
            luces = "".join(f'<div style="position:absolute; left:27%; width:46%; top:{y}px; height:110px; border-radius:10px; '
                            f'background:{self.luces}; box-shadow:0 0 60px 20px {self.luces}88"></div>' for y in range(300, largo, 640)) if self.luces else ""
            p.append(f'<div class="plano3" style="left:{izq}px; top:{arriba}px; width:{self.ancho}px; height:{largo}px; '
                     f'transform-origin:50% 0; transform:translateZ(2600px) rotateX(-90deg); background:{self.techo}">{luces}</div>')
            est = f"width:{largo}px; height:{self.alto}px; top:{arriba}px; background:{self.pared}"
            p.append(f'<div class="plano3" id="{z}-pi" style="left:{izq}px; {est}; transform-origin:0 50%; transform:translateZ(2600px) rotateY(90deg)"></div>')
            p.append(f'<div class="plano3" id="{z}-pd" style="left:{der - largo}px; {est}; transform-origin:100% 50%; transform:translateZ(2600px) rotateY(-90deg)"></div>')
        if self.fondo:
            p.append(f'<div class="plano3" style="left:540px; top:1456px; width:0; height:0; transform:translateZ({900 - self.largo}px)">'
                     f'<div style="position:absolute; bottom:0; left:0; transform:translateX(-50%)">{self.fondo}</div></div>')
        return (f'\n    <div class="zona" id="{z}" style="background:{self.cielo}"><div class="cabeceo" id="{z}-c"><div class="giro" id="{z}-g">'
                f'<div class="mundo" id="{z}-m">\n' + "\n".join(p) + f'\n<div class="grupo3" id="{z}-l"></div>\n{self.objetos}\n</div></div></div>'
                f'<div class="frente" id="{z}-f">{self.frente}</div></div>')

    def js(self):
        d = dict(filas=[round(f * self.alto) for f in self.filas], piezas=[vars(x) for x in self.piezas], sep=self.separacion, balda=self.balda,
                 lat=[vars(x) for x in self.laterales], cada=self.cada, lado=self.lado, largo=self.largo, alto=self.alto)
        return f'      decorado("{self.id}", {json.dumps(d, ensure_ascii=False)});\n'


def fachada(rotulo, muro="#f4dcb8", acento="#e5383b", toldo="#2fae61", interior="#ffe7b0", dentro=""):
    """Edificio con puertas correderas, para temas en los que se ENTRA en un sitio (banco, farmacia, museo…).
    Devuelve HTML para Zona.con(...). En JS: pon("#fachada", 540, "suelo", -700); abrePuertas(t)."""
    ventana = f'position:absolute; top:330px; width:200px; height:330px; border:12px solid #5b6476; background:radial-gradient(#fff8e6, {interior})'
    hoja = "position:absolute; top:300px; width:240px; height:500px; border:9px solid #8f9aae; background:linear-gradient(115deg, #cde8ffaa, #a0c8f055 42%, #ffffffaa 48%, #a0c8f055 56%)"
    return f"""<div class="w3" id="fachada" style="width:1080px; height:800px; background:linear-gradient({muro}, {muro}cc); border-radius:14px 14px 0 0; box-shadow:0 0 90px #0006">
      <div style="{ventana}; left:50px"></div><div style="{ventana}; right:50px"></div>
      <div style="position:absolute; left:300px; top:300px; width:480px; height:500px; overflow:hidden; background:radial-gradient(#fffdf0, {interior})">{dentro}</div>
      <div style="{hoja}; left:300px" id="hojaI"></div><div style="{hoja}; left:540px" id="hojaD"></div>
      <div style="position:absolute; left:-20px; right:-20px; top:180px; height:100px; border-radius:0 0 26px 26px; background:repeating-linear-gradient(90deg, {toldo} 0 70px, #f7f3ea 70px 140px); box-shadow:0 16px 24px #0005"></div>
      <div style="position:absolute; left:140px; right:140px; top:40px; height:110px; border-radius:18px; background:{acento}; color:#fff; font-weight:900; font-size:66px;
        display:flex; align-items:center; justify-content:center; box-shadow:0 0 50px {acento}cc">{rotulo}</div></div>"""


# ------------------------------------------------------------------ piezas genéricas (HTML)
def svg(id, w, h, contenido, clase="w3"):
    """Dibujo propio del tema. Es la pieza principal: dibuja aquí lo que cuenta el guion."""
    return f'<div class="{clase}" id="{id}" style="width:{w}px; height:{h}px"><svg viewBox="0 0 {w} {h}" width="{w}" height="{h}" style="overflow:visible">{contenido}</svg></div>'


def cartel(id, texto, atras="", w=460, h=210, color="#e5383b", tinta="#fff", color_atras="#3ddc84", px=84):
    """Cartel colgante. Con atras, voltea() enseña la otra cara."""
    b = f'<div class="cara atras" style="background:{color_atras}; color:#08321a">{atras}</div>' if atras else ""
    return f'<div class="w3 cartel" id="{id}" style="width:{w}px; height:{h}px; font-size:{px}px"><div class="cara" style="background:{color}; color:{tinta}">{texto}</div>{b}</div>'


def rotulo(id, texto, sub="", w=420, h=240, color="#ffd23f", tinta="#111", px=110):
    """Placa con un dato: precio, porcentaje, nombre."""
    s = f'<i>{sub}</i>' if sub else ""
    return f'<div class="w3 rotulo" id="{id}" style="width:{w}px; height:{h}px; background:{color}; color:{tinta}">{s}<b style="font-size:{px}px">{texto}</b></div>'


def pantalla3(id, contenido, w=620, h=390):
    """Monitor, tele o panel: el contenido es HTML libre."""
    return f'<div class="w3 monitor" id="{id}" style="width:{w}px; height:{h}px"><div>{contenido}</div></div>'


def caja3d(id, w, h, f, color="#d99a55", lado="#a86d30", tapa="#efbd7d", frente=""):
    """Volumen de verdad (6 caras): aguanta planos en órbita y picados."""
    c = "position:absolute; left:50%; top:50%;"
    def cara(a, b, tr, col, dentro=""):
        return f'<div style="{c} width:{a}px; height:{b}px; margin:{-b / 2}px 0 0 {-a / 2}px; background:{col}; transform:{tr}">{dentro}</div>'
    return (f'<div class="w3 vol" id="{id}" style="width:{w}px; height:{h}px">' + cara(w, h, f"translateZ({f / 2}px)", color, frente) + cara(w, h, f"rotateY(180deg) translateZ({f / 2}px)", color)
            + cara(f, h, f"rotateY(90deg) translateZ({w / 2}px)", lado) + cara(f, h, f"rotateY(-90deg) translateZ({w / 2}px)", lado)
            + cara(w, f, f"rotateX(90deg) translateZ({h / 2}px)", tapa) + "</div>")


def pildora(id, num, lab="", color="#3ddc84", arriba=1240):
    """Cifra en pantalla (fuera del mundo), solo si no cabe en un objeto."""
    l = f"<i>{lab}</i>" if lab else ""
    return f'<div class="pildora" id="{id}" style="top:{arriba}px"><span><b style="color:{color}">{num}</b>{l}</span></div>'


def sello(id, texto, color="#e5383b", arriba=1180):
    return f'<div class="sello" id="{id}" style="top:{arriba}px"><span style="color:{color}; border-color:{color}">{texto}</span></div>'


CSS = r"""
    @font-face { font-family: "Outfit"; src: url("assets/fonts/Outfit.ttf"); font-weight: 100 900; }
    #root { position: absolute; inset: 0; overflow: hidden; font-family: "Outfit", sans-serif; background: #0d1017; }
    .zona { position: absolute; inset: 0; overflow: hidden; perspective: 800px; perspective-origin: 540px 806px; opacity: 0; }
    .cabeceo, .giro, .mundo, .grupo3 { position: absolute; left: 0; top: 0; width: 1080px; height: 1920px; transform-style: preserve-3d; }
    .cabeceo, .giro { transform-origin: 540px 806px 800px; }
    .plano3 { position: absolute; } .w3 { position: absolute; left: 0; top: 0; }
    .vol, .cartel { transform-style: preserve-3d; }
    .frente { position: absolute; inset: 0; pointer-events: none; }
    .velo { position: absolute; inset: 0; z-index: 5; pointer-events: none;
      background: linear-gradient(rgba(8,10,20,.78), rgba(8,10,20,.42) 26%, transparent 38%), radial-gradient(85% 65% at 50% 52%, transparent 60%, rgba(0,0,0,.45)); }
    #estela { position: absolute; inset: 0; z-index: 36; opacity: 0; pointer-events: none;
      background: repeating-linear-gradient(0deg, transparent 0 26px, rgba(255,255,255,.5) 26px 30px, transparent 30px 71px), linear-gradient(90deg, #fff9, #fff3 50%, #fff9); }
    #destello { position: absolute; inset: 0; z-index: 37; opacity: 0; background: #fff8e8; pointer-events: none; }
    .cartel .cara { position: absolute; inset: 0; border-radius: 18px; border: 7px solid #fff; display: flex; align-items: center; justify-content: center; text-align: center;
      font-weight: 900; line-height: 1; backface-visibility: hidden; box-shadow: 0 18px 30px #0005; }
    .cartel .atras { transform: rotateY(180deg); }
    .cartel::before { content: ""; position: absolute; left: 12%; right: 12%; bottom: 100%; height: 600px; border-left: 5px solid #9aa3b2; border-right: 5px solid #9aa3b2; }
    .rotulo { display: flex; flex-direction: column; align-items: center; justify-content: center; border-radius: 22px; box-shadow: 0 16px 34px #0006, inset 0 3px 0 #ffffff80; }
    .rotulo b { font-weight: 900; line-height: 1; letter-spacing: -2px; } .rotulo i { font-style: normal; font-weight: 800; font-size: 36px; letter-spacing: 3px; }
    .monitor { border-radius: 24px; background: #15171d; padding: 18px; box-shadow: 0 24px 40px #0007, inset 0 0 0 4px #3a3f4c; }
    .monitor > div { position: relative; width: 100%; height: 100%; border-radius: 12px; overflow: hidden; background: #0f2036; color: #fff; }
    .pildora, .sello { position: absolute; left: 0; width: 1080px; display: flex; justify-content: center; z-index: 12; }
    .pildora span { display: flex; flex-direction: column; align-items: center; padding: 18px 44px 20px; border-radius: 26px; background: #15181de6; box-shadow: 0 10px 30px #0007; }
    .pildora b { font-weight: 900; font-size: 120px; line-height: 1; letter-spacing: -3px; } .pildora i { font-style: normal; font-weight: 600; font-size: 38px; color: #ffffffc7; }
    .sello span { padding: 12px 34px; border: 10px double; border-radius: 16px; background: #140a0cd9; font-weight: 900; font-size: 84px; white-space: nowrap; }
    .moneda { position: absolute; z-index: 9; width: 130px; height: 42px; border-radius: 50%; background: radial-gradient(60% 70% at 40% 35%, #fff3b0, #f1c232 45%, #b8860b); box-shadow: 0 8px 0 #9a6f0c, 0 11px 14px #0005; }
    .capa { grid-area: 1 / 1; opacity: 0; }
"""

JS = r"""
      const limpia = (s) => s.toLowerCase().normalize("NFD").replace(/[\u0300-\u036f]/g, "").replace(/[^0-9a-z]/g, "");
      // segundo local de la n-ésima vez que se dice la palabra DENTRO de esta escena
      const at = (p, n = 1) => { let k = 0; for (const [t, s] of PAL) if (s >= OFF - 0.05 && limpia(t) === limpia(p) && ++k === n) return s - OFF; throw new Error("at: falta «" + p + "» n=" + n); };
      const $ = (s) => document.querySelector(s), $$ = (s) => [...document.querySelectorAll(s)];
      const azar = (txt) => { let h = 7; for (const c of txt) h = (h * 31 + c.charCodeAt(0)) % 2147483647; return () => (h = (h * 16807) % 2147483647) / 2147483647; };
      const rnd = azar("escena" + OFF);
      const P = 800, HOR = 806, SUELO = 1456, OBJ = {};
      const tl = gsap.timeline({ paused: true });
      const crea = (html, w, h, clase = "w3") => { const d = document.createElement("div"); d.className = clase; d.style.width = w + "px"; d.style.height = h + "px"; d.innerHTML = html; return d; };

      // ---- decorado: la semilla es el nombre de la zona, así que sale igual en todas las escenas
      function decorado(z, o) {
        const r = azar(z), una = (l) => l[Math.floor(r() * l.length)];
        if (o.piezas.length) ["-pi", "-pd"].forEach((s) => {
          const w = $("#" + z + s); if (!w) return;
          o.filas.forEach((y) => {
            let x = 10;
            while (x < o.largo + 1700) { const p = una(o.piezas), e = crea(p.html, p.w, p.h); e.style.left = x + "px"; e.style.top = y - p.h + "px"; w.appendChild(e); x += p.w + o.sep; }
            if (o.balda) { const b = crea("", o.largo + 1700, 28); b.style.top = y + "px"; b.style.background = o.balda; b.style.boxShadow = "0 10px 16px #0004"; w.appendChild(b); }
          });
        });
        const g = $("#" + z + "-l");
        if (o.lat.length) for (let d = 300 + Math.ceil(1500 / o.cada) * o.cada; d > 900 - o.largo; d -= o.cada) [-1, 1].forEach((l) => {
          const p = una(o.lat), e = crea(p.html, p.w, p.h); g.appendChild(e);
          gsap.set(e, { x: 540 + l * (o.lado + p.w / 2 + r() * 120) - p.w / 2, y: SUELO - p.h, z: d - r() * o.cada * 0.4 });
        });
      }
      // ---- objetos. y = borde superior en px, o "suelo" para apoyarlo
      function pon(sel, x, y, z = 0, extra = {}) {
        const e = $(sel); if (!e) throw new Error("pon: no existe " + sel);
        const w = e.offsetWidth, h = e.offsetHeight, yy = y === "suelo" ? SUELO - h : y;
        OBJ[sel] = { x, y: yy, z, w, h }; gsap.set(sel, Object.assign({ x: x - w / 2, y: yy, z }, extra));
      }
      function vuela(sel, t, dur, a, ease = "power2.inOut") {   // mueve un objeto a otro punto del mundo
        const o = OBJ[sel], n = Object.assign({}, o, a, a.y === "suelo" ? { y: SUELO - o.h } : {}); OBJ[sel] = Object.assign({}, o, { x: n.x, y: n.y, z: n.z });
        const { x, y, z, w, h, ...resto } = n; tl.to(sel, Object.assign({ x: x - w / 2, y, z, duration: dur, ease }, resto), t);
      }
      // reparte n copias por un volumen del mundo (aire, polvo, gente, hojas). Con la cámara en marcha, fluyen
      function nube(z, n, html, w, h, v) {
        const r = azar(z + n + html.length), g = document.createElement("div"); g.className = "grupo3"; $("#" + z + "-m").appendChild(g);
        for (let i = 0; i < n; i++) { const e = crea(html, w, h); g.appendChild(e); const q = (a, b) => a + r() * (b - a); gsap.set(e, { x: q(v.x0, v.x1), y: q(v.y0, v.y1), z: q(v.z0, v.z1), scale: 0.6 + r() * 0.8 }); }
        return g;
      }
      // ---- cámara. Pose: x derecha, y abajo, z avance (px); ry mira a la derecha, rx mira arriba, rz ladea (grados)
      const POSE = {};
      const partes = (z, p) => [["-m", { x: -p.x, y: -p.y, z: p.z }], ["-g", { rotationY: p.ry }], ["-c", { rotationX: p.rx, rotationZ: p.rz }]].map(([s, v]) => ["#" + z + s, v]);
      const CERO = { x: 0, y: 0, z: 0, rx: 0, ry: 0, rz: 0 }, completa = (z, p) => Object.assign({}, CERO, POSE[z], p);
      function camIni(z, p = {}) { POSE[z] = completa(z, p); partes(z, POSE[z]).forEach(([s, v]) => gsap.set(s, v)); }
      function cam(z, t, dur, p, ease = "sine.inOut") { POSE[z] = completa(z, p); partes(z, POSE[z]).forEach(([s, v]) => tl.to(s, Object.assign({ duration: dur, ease, overwrite: false }, v), t)); }
      function camSalto(z, t, p) { POSE[z] = completa(z, p); partes(z, POSE[z]).forEach(([s, v]) => tl.set(s, v, t)); }
      // pose que encuadra un objeto: ocupa `ancho` del cuadro, centrado en y; ry/rx orbitan a su alrededor
      function encuadre(sel, { ancho = 0.6, y = 1060, ry = 0, rx = 0, rz = 0, dx = 0 } = {}) {
        const o = OBJ[sel]; if (!o) throw new Error("encuadre: coloca antes " + sel);
        const k = (ancho * 1080) / o.w, d = P / k, a = (ry * Math.PI) / 180, b = (rx * Math.PI) / 180;
        const ex = o.x + dx - d * Math.cos(b) * Math.sin(a), ey = o.y + o.h / 2 + d * Math.sin(b) - (y - HOR) / k, ez = o.z + d * Math.cos(b) * Math.cos(a);
        return { x: ex - 540, y: ey - HOR, z: P - ez, ry, rx, rz };
      }
      const mira = (z, t, dur, sel, o = {}, ease = "power3.inOut") => cam(z, t, dur, encuadre(sel, o), ease);
      // ---- transiciones
      const ve = (z, t) => { if (t <= 0) gsap.set("#" + z, { opacity: 1 }); else tl.set("#" + z, { opacity: 1 }, t); };
      const capa = (sel, t, sube, baja, max = 1) => { if (sube) tl.fromTo(sel, { opacity: 0 }, { opacity: max, duration: sube, ease: "power1.in", immediateRender: false }, t - sube); tl.fromTo(sel, { opacity: max }, { opacity: 0, duration: baja, ease: "power2.out", immediateRender: t <= 0 && !sube }, t); };
      const DESDE = { barrido: { ry: 48 }, barridoIzq: { ry: -48 }, cae: { rx: 38, y: -520 }, sube: { rx: -38, y: 420 }, atraviesa: { z: -900 }, retrocede: { z: 1100 }, gira: { rz: 28, z: -500 } };
      const VA = { barrido: { ry: -48 }, barridoIzq: { ry: 48 }, cae: { rx: -38, y: 420 }, sube: { rx: 38, y: -520 }, atraviesa: { z: 900 }, retrocede: { z: -1100 }, gira: { rz: -28, z: 500 } };
      const suma = (p, d) => { const q = Object.assign({}, p); for (const k in d) q[k] = (q[k] || 0) + d[k]; return q; };
      const luzDe = (m) => (m === "atraviesa" || m === "retrocede" ? "#destello" : "#estela");
      function entra(z, modo, pose, t = 0, dur = 0.55) {   // la cámara llega a la zona con ese movimiento y se queda en pose
        const p = Object.assign({}, CERO, pose); ve(z, t);   // sin heredar la pose de la visita anterior
        if (t <= 0) camIni(z, suma(p, DESDE[modo])); else camSalto(z, t, suma(p, DESDE[modo]));
        cam(z, t, dur, p, "power3.out"); if (t <= 0) capa(luzDe(modo), 0, 0, 0.32);
      }
      function cambia(a, b, t, modo, pose) {                // sale de la zona a y entra en la b (corte tapado en t)
        const s = POSE[a]; cam(a, t - 0.3, 0.3, suma(s, VA[modo]), "power3.in"); capa(luzDe(modo), t, 0.16, 0.34); tl.set("#" + a, { opacity: 0 }, t); entra(b, modo, pose, t);
      }
      const abre = (z, pose) => { ve(z, 0); camIni(z, pose); };                                         // primera escena: fotograma 0
      function bucle(a, z, t, pose0, desde = { z: -1400 }) {  // última escena: vuelve al fotograma 0 exacto justo al acabar
        capa("#destello", t, 0.2, 0.45); if (a !== z) tl.set("#" + a, { opacity: 0 }, t); ve(z, t);
        const p = Object.assign({}, CERO, pose0); camSalto(z, t, suma(p, desde)); cam(z, t, DUR - t, p, "power2.out");
      }
      // ---- animación de objetos
      const pop = (sel, t, a = 1) => tl.fromTo(sel, { scale: 0, opacity: 0 }, { scale: a, opacity: 1, duration: 0.4, ease: "back.out(2.2)" }, t);
      const cuelga = (sel, t) => { gsap.set(sel, { transformOrigin: "50% -600px" }); tl.fromTo(sel, { rotationX: -70, opacity: 0 }, { rotationX: 0, opacity: 1, duration: 0.6, ease: "back.out(2)" }, t); tl.fromTo(sel, { rotationZ: 0 }, { rotationZ: 2, duration: 0.5, yoyo: true, repeat: 3, ease: "sine.inOut", immediateRender: false }, t + 0.6); };
      const voltea = (sel, t) => { gsap.set(sel, { transformOrigin: "50% 50%" }); tl.to(sel, { rotationY: 180, duration: 0.55, ease: "back.out(1.6)" }, t); };
      const estampa = (sel, t, giro = -5) => tl.fromTo(sel, { scale: 2.6, opacity: 0, rotation: giro * 3 }, { scale: 1, opacity: 1, rotation: giro, duration: 0.25, ease: "power4.in" }, t - 0.2);
      const quita = (sel, t) => tl.to(sel, { opacity: 0, duration: 0.2 }, t);
      const tiembla = (z, t, f = 16) => tl.fromTo("#" + z, { y: 0 }, { y: f, duration: 0.05, yoyo: true, repeat: 5, ease: "none", immediateRender: false }, t);
      const vibra = (sel, t, dur, f = 1.5) => tl.fromTo(sel, { rotation: -f }, { rotation: f, duration: 0.12, yoyo: true, repeat: Math.max(1, Math.round(dur / 0.12)), ease: "sine.inOut", immediateRender: false }, t);
      const traza = (sel, t, dur) => { const p = $(sel), L = p.getTotalLength(); gsap.set(p, { strokeDasharray: L, strokeDashoffset: L }); tl.to(p, { strokeDashoffset: 0, duration: dur, ease: "power1.inOut" }, t); };
      const abrePuertas = (t) => { tl.to("#hojaI", { x: -235, duration: 0.45, ease: "power2.inOut" }, t); tl.to("#hojaD", { x: 235, duration: 0.45, ease: "power2.inOut" }, t); };
      // cifra que cambia: una capa por valor (onUpdate no se ejecuta al buscar fotogramas sueltos)
      function contador(sel, valores, t0, dur) {
        const host = $(sel); host.style.display = "grid"; host.style.placeItems = "center";
        const paso = valores.length > 1 ? dur / (valores.length - 1) : 0;
        valores.forEach((v, i) => { const d = crea(v, 0, 0, "capa"); d.style.width = d.style.height = ""; host.appendChild(d);
          if (i === 0) gsap.set(d, { opacity: 1 }); else tl.set(d, { opacity: 1 }, t0 + i * paso); if (i < valores.length - 1) tl.set(d, { opacity: 0 }, t0 + (i + 1) * paso); });
      }
      function monedas(host, n, x, y, t) {   // pila en pantalla; devuelve los elementos para repartirlos
        return Array.from({ length: n }, (_, i) => { const m = crea("", 130, 42, "moneda"); m.style.left = x - 65 + (i % 3) * 8 + "px"; m.style.top = y - i * 20 + "px"; $(host).appendChild(m);
          tl.fromTo(m, { y: -500, opacity: 0 }, { y: 0, opacity: 1, duration: 0.3, ease: "bounce.out" }, t + i * 0.04); return m; });
      }
"""


def escena(zonas, js, pantalla="", css=""):
    """zonas = [Zona, …] (la primera NO se enseña sola: usa abre() o entra()). pantalla = HTML fuera del mundo 3D."""
    ids = [z.id for z in zonas]
    if len(ids) != len(set(ids)):
        sys.exit(f"escena: zonas repetidas {ids}")
    return dict(html="".join(z.html() for z in zonas) + '\n    <div class="velo"></div>\n    ' + pantalla + '\n    <div id="estela"></div><div id="destello"></div>',
                js="".join(z.js() for z in zonas) + js, css=css)


def _comprueba(sid, a, b, js):
    dichas = [(_limpia(w["text"]), w["start"]) for w in PAL if a - 0.05 <= w["start"] < b]
    for p, n in re.findall(r'\bat\("([^"]+)"(?:,\s*(\d+))?\)', js):
        if sum(1 for t, _ in dichas if t == _limpia(p)) < int(n or 1):
            sys.exit(f'{sid}: at("{p}", {n or 1}) no se dice en esta escena ({a}-{b} s). Se dice: ' + " ".join(t for t, _ in dichas))


def construir(cuerpos, escenas, sfx, marca=""):
    """Escribe compositions/e*.html y mete escenas, efectos y marca de agua en index.html."""
    comp = RAIZ / "compositions"
    for f in comp.glob("e*.html"):
        f.unlink()
    datos = json.dumps([[w["text"], w["start"]] for w in PAL], ensure_ascii=False)
    hosts = []
    for sid, a, b in escenas:
        c, dur = cuerpos[sid], round(b - a, 2)
        _comprueba(sid, a, b, c["js"])
        (comp / f"{sid}.html").write_text(
            f'<template>\n  <style>{CSS}{c["css"]}\n  </style>\n  <div id="root" data-composition-id="{sid}" data-width="1080" data-height="1920" data-layout-allow-overflow data-layout-allow-overlap>'
            f'{c["html"]}\n  </div>\n  <script>\n    (function () {{\n      const OFF = {a}, DUR = {dur}, PAL = {datos};{JS}\n{c["js"]}\n      window.__timelines["{sid}"] = tl;\n    }})();\n  </script>\n</template>\n', encoding="utf-8")
        hosts.append(f'      <div id="h-{sid}" data-composition-id="{sid}" data-composition-src="compositions/{sid}.html" data-start="{a}" data-duration="{dur}"\n'
                     f'        data-track-index="1" data-track-kind="graphics" data-width="1080" data-height="1920" style="z-index: 1"></div>')
    largo = {"whoosh": 0.57, "whoosh-short": 0.57, "pop": 0.72, "click-soft": 0.36, "impact-bass-1": 1.2, "chime": 1.5}
    audios = [f'      <audio id="sfx{i}" class="clip" src="assets/sfx/{n}.mp3" data-start="{s}" data-duration="{round(min(largo[n], FIN - s), 2)}" data-track-index="{11 + i % 2}" data-volume="{v}"></audio>'
              for i, (n, s, v) in enumerate(sfx) if s < FIN - 0.1 and (RAIZ / f"assets/sfx/{n}.mp3").exists()]
    idx = RAIZ / "index.html"
    src = idx.read_text(encoding="utf-8")
    for k, filas in (("ESCENAS", hosts), ("SFX", audios), ("MARCA", [f'      <div id="marca-agua">{marca}</div>'] if marca else [])):
        src = re.sub(rf"<!--{k}-->.*?<!--/{k}-->", lambda _: f"<!--{k}-->\n" + "\n".join(filas) + f"\n      <!--/{k}-->", src, flags=re.S)
    # sin assets/voz.mp3 la pista de voz queda comentada, para poder montar en silencio
    voz = (RAIZ / "assets/voz.mp3").exists()
    src = re.sub(r'(?:<!--SIN-VOZ )?(<audio id="voz".*?</audio>)(?: -->)?', lambda m: m[1] if voz else f"<!--SIN-VOZ {m[1]} -->", src, flags=re.S)
    idx.write_text(src, encoding="utf-8")
    print("escenas:", ", ".join(f"{s} {a}-{b}" for s, a, b in escenas), "| fin", FIN, "| efectos", len(audios))
