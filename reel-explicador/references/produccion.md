# Producción

Probado el 2026-12-21 con HyperFrames 0.9.29, faster-whisper (modelo medium) y edge-tts. Antes de montar, carga la skill `hyperframes`: manda en lo técnico.

## 1 · Proyecto

```powershell
Copy-Item -Recurse "<carpeta de esta skill>/plantilla" "<tu carpeta de vídeos>/<AAAA-MM-DD>-<tema>"
```

Dentro: `guion.txt`, `tools/` (motor, escenas, tiempos, revisión), `compositions/subtitulos.html` e `index.html`. Los dos últimos los rellenan los scripts. Lo único que se escribe por vídeo es `guion.txt`, `fuentes.md`, `storyboard.md` y `tools/construir_escenas.py`.

## 2 · Voz y tiempos

La voz la genera el usuario en la web de ElevenLabs. No generes ninguna, tampoco provisional, salvo que la pida (entonces, `tools/voz-edge.py`). Dale el texto ya limpio, en el chat y en un archivo:

```powershell
python -c "import sys; sys.path.insert(0,'tools'); from pathlib import Path; from guion_lib import texto_hablado; Path('voz-elevenlabs.txt').write_text(texto_hablado(Path('guion.txt')), encoding='utf-8')"
```

**Mientras llega**, monta en silencio con tiempos estimados por la longitud de las palabras. Mientras no exista `assets/voz.mp3`, el vídeo sale solo con efectos y subtítulos:

```powershell
python tools/tiempos-sin-voz.py 59
python tools/construir_escenas.py
```

**Al recibir el MP3** (voces ya usadas: Marco, Cristina y Javier Rojas), transcríbelo y comprueba que dice este guion. Después:

```powershell
python tools/recortar-pausas.py "<archivo>.mp3" assets/voz-corta.mp3 0.25
python tools/palabras.py assets/voz-corta.mp3 1.03 0.6
python tools/construir_escenas.py
```

Si se pasa de 60 s, primero pausas más cortas (hasta 0.18) y después velocidad (hasta 1.1).

`palabras.py [audio] [velocidad] [silencio inicial]`: el silencio de 0,6 s deja respirar la apertura. Se aplica **una vez**; para volver a alinear, `python tools/palabras.py` sin argumentos. Si ni así baja de 60 s, recorta el guion.

El guion manda sobre lo que oye Whisper, así que marcas y nombres salen bien escritos. Si avisa de palabras con tiempo estimado (pasa con cifras y siglas: «dos por uno» → «2x1»), corrígelas con las pausas reales del audio. `construir_escenas.py` también se para si una palabra ha caído en la escena de al lado, y se arregla igual:

```powershell
python tools/corregir-tiempos.py ver 26 30
python tools/corregir-tiempos.py 104=27.70-28.00 105=28.15-28.28
python tools/construir_escenas.py
```

`ver` enseña las palabras de ese tramo con su número y los silencios. La corrección rehace también los subtítulos y se pierde al volver a ejecutar `palabras.py`.

Con la voz nueva los tiempos se recolocan solos, porque las escenas van ancladas a palabras y no a segundos.

## 3 · Sonido

Sin música, salvo que el usuario la pida: es lo que hacen las referencias. Efectos de `assets/sfx/` (los aportas tú, ver LEEME.md) solo en acciones visibles, uno cada 1,5 s como mucho: `whoosh` en los movimientos grandes (0,3), `pop` al entrar una cifra (0,4), `click-soft` en cosas pequeñas (0,25), `impact-bass-1` en el golpe del giro (0,4–0,5), `chime` en lo bueno (0,35).

## 4 · Comprobar, renderizar y mirar

```powershell
npx --yes hyperframes@0.9.29 check --json
npx --yes hyperframes@0.9.29 render --output renders/borrador.mp4
python tools/revisar.py renders/borrador.mp4
```

El render tarda unos 2 s por segundo de vídeo, así que se renderiza entero y se mira el resultado real. `check` y `render` se pueden lanzar a la vez. En `check` no se aceptan errores de `runtime` ni de `lint`, ni textos tapados o sin contraste en subtítulos y cifras. Sí se acepta `text_occluded` en la cara trasera de un cartel que gira o en un objeto que aún está bajo el suelo, después de mirar ese fotograma. Dilo al entregar.

`revisar.py` escribe `renders/revision-N.png` (un fotograma cada 0,5 s con la palabra que suena) y mide tramos quietos, salto del bucle y volumen. **Abre todas las hojas y míralas**, también las del vídeo con la voz definitiva: al cambiar los tiempos salen saltos nuevos. Donde haya un movimiento rápido, saca fotogramas sueltos.

## 5 · Control de calidad

Imagen
- [ ] Tapando los subtítulos, se sigue la explicación y se reconoce el tema en el primer fotograma.
- [ ] Cada palabra clave coincide con algo que ocurre, no solo con algo que está.
- [ ] El protagonista es grande, no se corta sin querer y nada tapa cifras ni subtítulos.
- [ ] Hay al menos cinco movimientos de cámara distintos y las zonas se distinguen por color.
- [ ] Con dos protagonistas: se ven los dos, ninguno tapa al otro y cada uno sigue en su lado y con su color.
- [ ] Nada desaparece de golpe ni deja a alguien flotando.
- [ ] No hay cortes secos, fondos vacíos ni tramos quietos.
- [ ] El final enlaza con el principio en imagen y en voz.

Contenido
- [ ] Se entiende el porqué. Gancho en 3–5 s, 50–60 s en total.
- [ ] Cada cifra dicha se ve a la vez, nunca antes, con su unidad, y está en `fuentes.md`.
- [ ] Si la respuesta se aplaza, ni la imagen ni la portada la adelantan.
- [ ] No hay logotipos reales, ventas en la voz ni material copiado.

Si algo falla se corrige antes de enseñarlo. Al entregar el borrador, di también qué no has podido comprobar (por ejemplo, el vídeo en movimiento, si solo has visto fotogramas).

## 6 · Entrega

`renders/<tema>.mp4`, `renders/portada.jpg`, `fuentes.md` y `post.md` (la pregunta, 2–3 líneas con la respuesta corta y 5–8 hashtags del tema; si hay cifras, también condiciones, año y fuentes; la marca del usuario solo se nombra si viene a cuento). Guarda una memoria del vídeo: qué es, dónde está, si se ha publicado y si caduca.
