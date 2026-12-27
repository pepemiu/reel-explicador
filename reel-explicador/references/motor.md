# El motor (`tools/motor.py`)

Da zonas 3D, cámara y piezas neutras. No sabe de ningún tema: los dibujos y los decorados se escriben en `tools/construir_escenas.py`. La demo que trae la plantilla (aviones, 5 escenas) usa casi todo: léela y luego bórrala.

No edites `motor.py` para un vídeo concreto. Si una función nueva sirve para cualquier tema, añádela también a la plantilla.

## Coordenadas

Píxeles de pantalla en z = 0. Centro x = 540, horizonte y = 806, suelo y = 1456. z negativo se aleja. Un objeto de ancho w a profundidad z (con la cámara en 0) mide `w · 800 / (800 − z)`.

## Python: definir el mundo

```python
CALLE = Zona("calle", abierta=True, cielo="linear-gradient(...)", suelo="...", niebla="#ffd",
             laterales=(CASA, FAROLA), cada=600, lado=700)          # exterior
SALA  = Zona("sala", ancho=1000, alto=1200, pared="#eee", techo="#ccc", suelo="...",
             filas=(0.35, 0.7), piezas=(CUADRO, ARCHIVADOR), balda="#964")   # interior
E2 = escena([SALA.con(svg("caja", 500, 400, "<path .../>"))], r""" ...js... """, pantalla=pildora("p", "30 %"))
```

- `Pieza(html, w, h)`: dibujo para llenar paredes (`piezas`, apoyadas en `filas`) o los lados (`laterales`, de pie).
- `Zona`: `suelo=""` deja un mundo flotante (cielo, espacio, mar). `fondo` es el HTML del final del pasillo o del horizonte. `frente` va pegado a la cámara (volante, ventanilla). El reparto depende del `id`, así que **la misma zona sale igual en todas las escenas**.
- Objetos: `svg(id, w, h, contenido)` es el principal. También `cartel(id, texto, atras=…)`, `rotulo`, `pantalla3(id, html)`, `caja3d(id, ancho, alto, fondo)` con seis caras y `fachada(rotulo)` con puertas para abrir.
- Fuera del mundo: `pildora(id, num, etiqueta, arriba=…)` y `sello(id, texto)`.
- `calcular_escenas({"e1": 0, "e2": 3})`: escena → número de **línea** del guion (desde 0, sin contar comentarios) en la que empieza.
- `t_palabra("palabra", n)`: segundo global, para los efectos de sonido.
- `construir(cuerpos, escenas, sfx, marca="")`: `marca=""` la quita.

## JS: dentro de cada escena

`at("palabra", n)` da el segundo **de la escena** en que se dice la palabra; n cuenta **dentro de esa escena**. `DUR` es lo que dura. Si la palabra no está, `construir_escenas.py` se para y dice cuáles hay. Sin tildes ni mayúsculas.

| Función | Qué hace |
| --- | --- |
| `pon(sel, x, y, z)` | Coloca un objeto: x = centro, y = borde superior o `"suelo"`. **Obligatorio antes de `mira` o `vuela`** |
| `vuela(sel, t, dur, {x, y, z, rotation…})` | Lo lleva a otro punto |
| `nube(zona, n, html, w, h, {x0,x1,y0,y1,z0,z1})` | n copias repartidas (aire, gente, billetes). Devuelve el grupo para moverlo entero |
| `abre(zona, pose)` | Primera escena: pose del fotograma 0 |
| `entra(zona, modo, pose, t=0)` | La cámara llega a la zona con ese movimiento |
| `cambia(a, b, t, modo, pose)` | Pasa de una zona a otra dentro de la escena |
| `bucle(zonaActual, zonaInicial, t, pose0, desde)` | Última escena: vuelve al fotograma 0 justo al acabar |
| `cam(zona, t, dur, {x,y,z,rx,ry,rz})` | Mueve la cámara. x derecha, y abajo, z avance; ry mira a la derecha, rx mira arriba. Lo que no pones se conserva |
| `mira(zona, t, dur, sel, {ancho, y, ry, rx, rz, dx})` | Encuadra un objeto: qué parte del cuadro ocupa, a qué altura queda y desde qué ángulo |
| `encuadre(sel, {...})` | La misma pose, para dársela a `entra` |
| `pop`, `cuelga`, `estampa`, `quita` | Entradas y salida |
| `voltea(sel, t)` | Da la vuelta a un cartel con `atras` |
| `vibra(sel, t, dur, grados)`, `tiembla(zona, t)` | Temblor de un objeto o de la cámara |
| `traza(sel, t, dur)` | Dibuja un `<path>` (gráficas, rutas) |
| `contador(sel, ["1", "2"…], t, dur)` | Cifra que cambia dentro de un elemento vacío: `rotulo("precio", "", "PRECIO")` y `contador("#precio b", …)` |
| `monedas(host, n, x, y, t)` | Pila de monedas en pantalla |
| `abrePuertas(t)` | Puertas de `fachada` |

Para lo demás, `tl` es la línea de tiempo de GSAP: `tl.to("#aguja", {...}, at("menos"))`.

## Fallos que ya conocemos

- Dos `cam`/`mira` de la misma zona no se pueden solapar: acaba uno y empieza otro. Escríbelos en orden de tiempo, porque cada uno parte de la pose anterior.
- No animes `scale` o `rotation` de un objeto con dos funciones a la vez (`pop` y `vibra` sí se pueden encadenar).
- Dos `fromTo` sobre lo mismo: el segundo lleva `immediateRender: false`.
- Una rotación dentro de un SVG usa `svgOrigin: "x y"`, no `transformOrigin`.
- Sin `onUpdate`, `Math.random`, temporizadores ni `repeat: -1`: el render salta de fotograma en fotograma. Para el azar, `rnd()`.
- Órbitas de más de 40° enseñan el canto de los dibujos planos. Con `caja3d` se puede girar más.
- Lo que pase a menos de 300 px de la cámara se hace enorme y sube hasta los subtítulos: baja su `y0`.
- El bucle solo cuadra si la primera escena y la última usan la misma zona, con los mismos objetos en el mismo sitio. Ponlos en una función compartida, como `pista()` en la demo.
