---
name: reel-explicador
description: Convierte CUALQUIER tema en un vídeo vertical explicativo de 50–60 s. Investiga el tema con fuentes públicas, escribe un guion elaborado (explica un porqué, o compara a dos y guarda la respuesta para el final), diseña un mundo 3D ilustrado propio de ese tema y lo anima con cambios de cámara, voz en off y subtítulos karaoke. Úsala cuando el usuario pida «hazme un vídeo», «un reel», «un vídeo explicativo» o «explica por qué/cómo/cuánto…» o «¿quién/qué … más, A o B?» sobre lo que sea (economía, ciencia, historia, tecnología, consumo, supermercados…). No la uses si pide una plantilla que ya existe (ofertas de la semana, bajadas, duelos de precios, tickets).
---

# Reel explicador: de un tema a un vídeo

Entrada: un tema o una pregunta. Salida: un MP4 de 1080×1920 y 50–60 s que lo explica bien, con detalle, movimiento y una historia.

**Nada del vídeo viene dado por la skill**: ni el lugar, ni los objetos, ni la apertura, ni la estructura. Todo sale del tema. Los ejemplos de estas páginas (aviones, Mercadona…) muestran el nivel que se espera; no se reciclan. Si el vídeo nuevo se parece al anterior con otros textos, está mal hecho.

| Archivo | Cuándo leerlo |
| --- | --- |
| `references/guion.md` | Pasos 1 y 2: investigar, elegir ángulo y escribir |
| `references/estilo-visual.md` | Paso 3: elegir el mundo, los objetos y la cámara |
| `references/motor.md` | Paso 5: funciones para construir las escenas |
| `references/produccion.md` | Pasos 4–7: voz, montaje, revisión y entrega |
| `references/analisis-referencias.md` | Solo si dudas del formato: desglose de los 5 reels de los que salió |

## Flujo

1. **Investiga.** Busca en la web hasta poder explicar el mecanismo con tus palabras. Guarda en `fuentes.md` cada dato con enlace y fecha. Si el usuario no da tema, propón 3 y que elija.
2. **Escribe el guion** (175–195 palabras) con tres ganchos alternativos. Antes elige qué mantiene mirando: *entender* un porqué o *saber quién gana*. En el segundo caso, la respuesta va al final (`references/guion.md` § 4). Plantilla: `templates/guion.md`.
3. **Diseña el storyboard**: el mundo del tema, sus zonas, qué objeto representa cada idea y qué hace la cámara en cada frase. Plantilla: `templates/storyboard.md`.
   **PARADA 1**: enseña guion y storyboard juntos y espera su aprobación. Si pide solo el guion, para ahí. Si cambia un nombre o un dato, cámbialo en todos los archivos antes de seguir.
4. **Voz.** La genera el usuario en la web de ElevenLabs: dale el texto limpio en el chat y en `voz-elevenlabs.txt`. **No generes ninguna voz**, tampoco provisional, salvo que la pida. Mientras llega, monta en silencio con tiempos estimados.
5. **Construye las escenas** en `tools/construir_escenas.py` con el motor. Los dibujos se hacen para este tema.
6. **Renderiza el borrador y míralo**: `tools/revisar.py` saca un fotograma cada 0,5 s. Corrige lo que falle y repite. **PARADA 2**: enséñale el MP4. Cuando llegue la voz, vuelve a alinear, renderizar y mirar.
7. **Entrega** final: MP4, portada, texto del post, fuentes y memoria del vídeo.

## Reglas del formato (valen para cualquier tema)

**Contenido**
- El gancho es una pregunta, se dice en 3–5 s y no lleva saludo.
- El porqué se investiga con fuentes públicas. Los datos propios de la marca del usuario solo sirven para comparar precios, nunca para explicar causas. Lo que no tiene fuente, no entra.
- El guion explica un **mecanismo** (qué provoca qué) o cuenta un **duelo** (dos en paralelo, la respuesta al final), no una lista de curiosidades. Lleva un giro y un veredicto.
- Si compara, compara lo mismo: igual periodo, unidad, condiciones y año. Lo que queda fuera se dice en pantalla.
- Hay personas siempre que el tema las tenga: con nombre, haciendo algo que el espectador reconoce.
- La última frase queda abierta y enlaza con la primera.
- Tono de alguien que lo cuenta, no de anuncio. La voz no nombra la marca del usuario ni pide descargar nada.

**Imagen**
- **Un mundo coherente sacado del tema**, con varias zonas. El espectador sabe en el primer segundo de qué va el vídeo sin sonido. Nada de iconos sueltos sobre un fondo abstracto.
- La apertura es un plano de cine que mete al espectador en ese mundo, con algo ya en marcha en el fotograma 0.
- **Cada idea importante se ve como un objeto que HACE algo** en el instante en que se nombra. Cada cifra dicha aparece en pantalla.
- La cámara cambia en cada escena y casi en cada frase, con al menos cinco movimientos distintos en el vídeo. Ningún plano se queda quieto más de 1,5 s.
- Color vivo y una paleta por zona. El último plano es el primero.
- Las marcas se nombran, pero no se dibujan sus logotipos. No se copia contenido de los creadores de referencia.
