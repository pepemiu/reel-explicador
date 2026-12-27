# Del guion a las imágenes

Lienzo de 1080×1920. El listón: color, mucha animación y giros de cámara de cine. Un vídeo con iconos planos o decorados quietos no vale.

## 1 · Elegir el mundo

El mundo es **el lugar donde ocurre lo que se explica**. Pregúntate: si llevara al espectador de visita para enseñárselo, ¿a dónde iríamos y por qué puertas pasaríamos?

| Tipo de tema | De dónde sale el mundo | Ejemplo |
| --- | --- | --- |
| Pasa en un sitio | Ese sitio y sus trastiendas | Un banco: calle → mostrador → cámara acorazada → sala de servidores |
| Pasa dentro de algo | El interior, a escala gigante | El corazón: vena → aurícula → válvula → arteria |
| Es un recorrido | El camino y sus paradas | El café: finca → barco → tostadero → taza |
| Es histórico | El lugar en dos épocas | El teclado: oficina de 1880 → escritorio de hoy |
| Es abstracto | Una metáfora física **que aguante todo el vídeo** | La inflación: una subasta donde entra cada vez más dinero |

Reglas:
- Un solo mundo con **3 a 5 zonas** que se distingan por color y luz. Cada zona se define una vez y se reutiliza: el decorado no cambia entre escenas.
- En el fotograma 0, sin sonido, se reconoce el tema.
- La metáfora no se mezcla con otra. Si el dinero es agua en la escena 2, sigue siéndolo en la 7.
- No heredes el mundo del último vídeo. Si el tema es de tiendas, tampoco es obligatorio un pasillo.

## 2 · La apertura (0–5 s)

Un plano continuo que lleva al espectador **de fuera a dentro o de lejos a cerca**, con algo en marcha desde el fotograma 0 y un acontecimiento que coincide con la palabra fuerte del gancho. Inventa uno para cada tema:

- Un vehículo despega y la cámara sube con él.
- Llega el protagonista, se abre una puerta y entramos detrás.
- La cámara cae desde el cielo hasta un tejado y lo atraviesa.
- Se atraviesa la superficie de un objeto cotidiano y aparece su interior.
- Algo se rompe, se enciende o se vacía, y seguimos a uno de los trozos.

La primera pose de cámara es también la última del vídeo (`bucle`).

## 3 · Cada idea, un objeto que hace algo

Rellena esta tabla para **todas** las frases antes de programar:

| Palabra | Objeto del mundo | Qué hace en ese instante |
| --- | --- | --- |
| «el aire es espeso» | Miles de bolas de aire | Vienen de frente y chocan con el morro |
| «menos de un tercio» | Dos tarros con aire | Uno está lleno, el otro casi vacío |
| «menos combustible» | Indicador de la cabina | La aguja cae de rojo a verde |

- El verbo manda. No basta con que el objeto aparezca: se llena, se parte, cae, frena, se da la vuelta.
- Para comparar, dos objetos iguales uno al lado del otro. Para una cantidad, objetos contables. Para un proceso, el mismo objeto cambiando. Para una causa, uno que empuja a otro.
- Las cifras van **sobre un objeto** (cartel, pantalla, etiqueta, contador). La píldora queda para cuando no cabe.
- Sin texto que repita lo que dice la voz: ya están los subtítulos.
- Dibuja con volumen: tres tonos por objeto (luz, base, sombra), un brillo y silueta reconocible en negro. SVG propio de 10–25 formas, no emojis ni iconos de línea.
- Protagonista grande: entre el 50 y el 90 % del ancho. Un segundo plano y un decorado con profundidad por detrás.

### Dos protagonistas

- **Los dos en el mismo plano y en el mismo sitio**, sin partir la pantalla. Hacen lo mismo a la vez, casi en espejo; así la única diferencia salta a la vista. Los primeros planos de uno solo duran una frase.
- Cada uno tiene un color fijo (ropa, cartel, columna, cifra) y siempre está en el mismo lado. Uno se distingue del otro también por la silueta.
- Sus nombres salen una vez, grandes, al presentarlos, y vuelven junto a las cifras.
- La simetría se rompe en la respuesta: hasta ahí, misma altura y mismo tamaño.

### Cifras que se revelan

- Una cifra no se ve antes de decirse. Su hueco sale con «¿?» y se destapa en la palabra. Al pasar a otra comparación, las dos vuelven a «¿?».
- Si la diferencia se dibuja (columnas, balanza, escalera), va **a escala**. Si no puede ir a escala, no uses alturas.
- Con ellas, un rótulo pequeño y fijo: unidad, condiciones, año y lo que no incluye.
- Quien está encima de algo se mueve con ello: si el podio se va, la persona baja con él.

## 4 · Plan de cámara

Un movimiento por frase, con motivo:

| La frase… | Movimiento | En el motor |
| --- | --- | --- |
| presenta un lugar | Travelling de avance | `cam` con más `z` |
| señala un detalle | Acercamiento | `mira` con `ancho` 0,8–1,4 |
| compara o da la vuelta a algo | Órbita | `mira` cambiando `ry` de + a − |
| muestra escala o cantidad | Grúa y picado | `mira` con `rx` negativo |
| habla de algo que domina o crece | Contrapicado | `mira` con `rx` positivo |
| sigue un recorrido | Seguimiento | `vuela` y `cam` a la vez |
| da un golpe | Parada seca y sacudida | `tiembla` |
| desequilibra | Horizonte ladeado | `rz` |

Entre zonas: `cambia` o `entra` con `barrido`, `barridoIzq`, `cae`, `sube`, `atraviesa`, `retrocede` o `gira`. Elige el que tenga sentido (subir a la altura = `sube`; entrar en un objeto = `atraviesa`) y no repitas dos seguidos.

Mezcla ritmos: tras dos movimientos rápidos, uno lento. Entre un movimiento y otro deja una deriva suave; quieto del todo, nunca más de 1,5 s.

## 5 · Color

Paleta por zona: un dominante, un contraste y un acento. Que el paso de una zona a otra se note en el color (atardecer → azul claro → azul noche). Colores con función, iguales en todo el vídeo: verde `#3DDC84` para lo que ayuda, rojo `#E5383B` para lo que cuesta o frena, amarillo `#FFD23F` para el dato. Un objeto nunca del color de su fondo.

## 6 · Zonas de la pantalla

- **y 330–540: subtítulos.** Nada importante detrás, ni partículas por delante.
- **y 560–1500: la acción.** Las cifras, por debajo del protagonista sin taparlo.
- **y > 1530 y el margen derecho (150 px)**: los tapa la interfaz de Instagram y TikTok. Solo decorado.

Subtítulos (ya hechos en `compositions/subtitulos.html`, no se tocan): Outfit 62 px, grupos de 3–7 palabras que aparecen una a una, la que suena en blanco y las dichas al 48 %. La clave, en una caja de selección `#1D7EFF` con dos tiradores.

## 7 · Portada

Un fotograma del gancho con el mundo y el protagonista reconocibles. Encima, la pregunta en Outfit 800 a 96 px, centrada hacia el 22 % de la altura, con la palabra clave en su caja azul. La portada pregunta, nunca contesta: sin cifras que resuelvan la duda.
