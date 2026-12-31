# Invitación de boda

Página estática de invitación en español y polaco. No necesita instalar dependencias ni tiene servidor o base de datos.

## Abrir la página

Abre `index.html` en un navegador. Para publicarla más adelante se puede usar GitHub Pages; los archivos funcionan también desde la carpeta de un repositorio.

La página solicita tres familias tipográficas a Google Fonts, y solo esas, en todas las pantallas: Mea Culpa (nombres y títulos caligráficos), Bodoni Moda (títulos, fechas y horas; pesos 500 y 700) y Plus Jakarta Sans (etiquetas, botones, lectura y las cifras del reloj). Tamaños fijos: etiquetas en mayúsculas 11 px, notas 12 px, botones 14 px, texto 15 px. El navegador se conecta a Google al cargarlas. Si no están disponibles, se usan fuentes alternativas del dispositivo y la invitación sigue funcionando.

La paleta es metálica, de plata y grafito neutros: marfil grisáceo, tinta oscura, gris metal (`--accent`) y plata (`--silver`). Se definen como variables al comienzo de `style.css`. El metal sale de las texturas de `assets/metal/`, siempre en gris neutro: no hay tonos dorados, bronce ni azules. `plyta.webp` y las piezas de la máquina de fotos son marrones en el archivo y solo se ven grises con `background-blend-mode: luminosity` o `filter: grayscale(1)`. `przycisk-wypukly.webp`, `przycisk.webp` y `listwa.webp` son de bronce y no se usan.

La presentación combina la entrada negra de [Weddingly-Free](https://github.com/kerenkok10/Weddingly-Free) y una composición editorial inspirada en los reels de referencia: una portada con una máquina de fotos plateada a pantalla completa, fotos inclinadas y un sello de fecha original. No se copian los fotogramas, fotos, textos, adornos ni la composición exacta de los reels. El código es HTML, CSS y JavaScript propios, sin dependencias de Next.js.

La entrada ocupa toda la pantalla en negro y dura unos 6 segundos: aparece, letra a letra y despacio, solo «Nos casamos» / «Bierzemy ślub», sin nombres ni fecha. No se puede saltar. Los botones («Continuar» y «Abrir invitación») son un pulsador redondo de metal cepillado, con aro hundido, flecha grabada y la etiqueta debajo; al pulsarlos se hunden 6 px y la sombra se aplasta. «Continuar» aparece a los 5,6 s y recibe el foco. La portada empieza después de pulsarlo: también dice solo «Nos casamos» y no muestra los nombres (la fecha sí aparece grabada en la máquina); los nombres se descubren al pasar a la siguiente pantalla con «Abrir invitación». La máquina es de plata con placa metálica, ranura con tornillos y bandeja con relieve; la tira de cuatro fotos sale a tirones durante 3,6 s (dos fotos en pantallas bajas). El selector ES/PL está disponible en la entrada. El texto completo es accesible sin anunciar cada letra. Con movimiento reducido no se muestra la entrada.

«Abrir invitación» desvanece la portada durante 0,9 segundos y, bajo ella, el collage va apareciendo por etapas: el texto de la invitación, las fotos y el sello. Las tres Polaroid llevan su acceso escrito a mano en el pie: «La propuesta» abre las fotos, y «Detalles del matrimonio» y «Ver el plan del día» abren el día. Con JavaScript, la invitación se organiza en pantallas: inicio, fotos (máquina, tiras en vivo y la propuesta), el día (itinerario, clima, viaje, iglesia y mensaje para Colombia), RSVP y regalos. Cada pantalla secundaria tiene «Volver», la barra inferior cambia de pantalla y el botón Atrás del navegador funciona porque se usa el fragmento de la URL (`#fotos`, `#ceremonia`, `#confirmacion`, `#regalos`). Sin JavaScript, todo aparece en una sola página. Al desplazarse, los capítulos aparecen suavemente, y al cambiar de pantalla el contenido entra con un fundido corto. El contenido se muestra desde el clic: no espera un temporizador ni exige que termine la impresión. Tanto la portada como la entrada se retiran sin esperar temporizadores: la portada al terminar su animación CSS y la entrada al pulsar «Continuar». Con movimiento reducido, el periódico se muestra terminado, no aparece la entrada y la apertura es inmediata. Si JavaScript no está disponible, el contenido aparece directamente sin entrada ni portada interactiva. En escritorio (desde 1024 px), una foto fija ocupa la izquierda y la invitación se recorre en una columna a la derecha; en móvil se muestra una sola columna. La navegación inferior permite ir al inicio, pareja, fotos, el día, confirmación y regalos.

## Contenido de demostración

Los nombres, la fecha y la iglesia se conservan. Los horarios son de ejemplo y están identificados así en ambos idiomas. El contador de «El gran día» cuenta en vivo días, horas, minutos y segundos hasta las 14:00 del 20 de mayo de 2028 en Poznań (UTC+2, horario de verano); esa hora es provisional y se cambia en `CEREMONY_TIME` de `skrypt.js`. Los anillos de horas, minutos y segundos se vacían con cada ciclo y el de los días muestra cuánto falta desde la propuesta (30 de noviembre de 2026). El enlace a Google Calendar reserva únicamente la fecha, como evento de día completo.

## El gran día · Poznań

La sección «El gran día», inspirada en la organización de «The day» de [wsoule/wedding](https://github.com/wsoule/wedding), reúne programa, iglesia y calendario en español y polaco. El clima y la orientación para quienes viajan desde Colombia aparecen solo en español. Tiene acceso directo desde la cabecera interior y desde «El día» en la navegación. Conserva `#ceremonia` para no romper enlaces existentes.

El clima es una referencia **histórica de mayo** («Clima habitual»), no un pronóstico para el 20 de mayo de 2028: máxima promedio aproximada de 20 °C y mínima promedio de 9 °C, según [Weather & Climate](https://weather-and-climate.com/poznan-May-averages). La página ya no muestra una nota aparte sobre el pronóstico. No se solicita ninguna API meteorológica ni se presenta el tiempo actual como si fuera el de la boda.

Dos relojes clásicos con números romanos y banderas muestran la hora y fecha actuales de Colombia a la izquierda y Polonia a la derecha, calculadas con las zonas `America/Bogota` y `Europe/Warsaw`; se actualizan automáticamente y tienen en cuenta el horario de verano. El segundero se oculta si se prefiere movimiento reducido. En mayo, Poznań está siete horas por delante de Colombia. El programa se expresa siempre en hora local de Polonia.

## Interacciones de ejemplo

Ya no hay formulario de confirmación (RSVP) ni sección de regalos: se quitaron por pedido de la pareja. La barra inferior tiene tres pestañas: Inicio, Fotos y El día. Los enlaces antiguos `#confirmacion` y `#regalos` llevan al inicio.

## Enlaces personalizados

Una vez publicada la página, añade el nombre del invitado al enlace con el parámetro `invitado`. Opcionalmente, `lang=pl` abre la invitación en polaco, y `acompanante=1` añade bajo el nombre «y acompañante» / «z osobą towarzyszącą» (con `acompanante=2` o más, «y acompañantes» / «z osobami towarzyszącymi»); se traduce al cambiar de idioma:

```text
https://ejemplo.github.io/invitacion-boda/?invitado=Ana%20Garc%C3%ADa
https://ejemplo.github.io/invitacion-boda/?invitado=Anna&lang=pl
https://ejemplo.github.io/invitacion-boda/?invitado=Anna&lang=pl&acompanante=1
```

Sin nombre, la página muestra una invitación genérica. Los nombres van en los enlaces: quien tenga uno podrá verlo y compartirlo. No se debe tratar el enlace como privado o protegido por contraseña. La lista de invitados no forma parte del proyecto: los enlaces de cada invitado se generan fuera del repositorio, en la carpeta privada junto con la clave de la fiesta (`k`).

La fecha de la ceremonia es el 20 de mayo de 2028. Los textos se pueden actualizar en `skrypt.js`.

Los recortes de la tira están en `assets/fotos/`. La máquina de la portada muestra cuatro fotos a la vez y alterna las ocho fotos conservadas. La tira sale de la ranura a tirones, foto a foto, durante 3,6 segundos, con un destello plateado en la ranura; las fotos se muestran en blanco y negro. La pantalla de fotos ya no repite la máquina. Al publicar el proyecto, las fotos también serán públicas.

Las fotos de la tira se llaman `pasek-zdjec-01.jpg` a `pasek-zdjec-08.jpg`. Para cambiarlas, edita la lista `coverPhotos` en `skrypt.js` y las cuatro imágenes iniciales de la tira en `index.html`. El collage del inicio muestra sus tres fotos como Polaroid a color: marco blanco con el borde inferior más ancho, ligera inclinación y sombra de papel. Encima, «Una invitación muy especial», los nombres y la fecha van directo sobre el papel, sin tarjeta, igual que «Una invitación para» y el nombre del invitado. La grande es `podroz.jpg`, con el pie manuscrito «La propuesta» / «Oświadczyny» que lleva a las fotos; debajo van, lado a lado y algo más grandes, `podroz-para.jpg` con el pie «Detalles del matrimonio» / «Szczegóły ślubu» y `podroz-kioto.jpg` con «Ver el plan del día» / «Zobacz plan dnia»; las dos llevan al día. La de la derecha solo pisa el marco blanco de la otra: ninguna tapa la foto ni el pie de la otra, y ninguna se sale de la página. Toda la Polaroid es el enlace de su pie. El panel de escritorio usa `pasek-zdjec-06.jpg` y el plan del día usa `pasek-zdjec-08.jpg`.

Al seleccionar un idioma, se intenta actualizar `lang` en la URL sin eliminar `invitado` ni otros parámetros. Si el navegador impide actualizar la URL, el idioma se cambia igualmente y el error queda en la consola.

El español está escrito como se habla en Colombia («matrimonio», «la propuesta», «separa la fecha», «agendar», «hacer parte»). En español, las horas del itinerario y de los relojes se muestran en formato de 12 horas («2:00 p. m.»); en polaco, en formato de 24 horas («14:00»). En `index.html` y en el contenido cifrado de la fiesta las horas se escriben siempre como «14:00»: `formatScheduleTime` en `skrypt.js` las convierte al cambiar de idioma.

La sección para invitados de Colombia aparece solo al seleccionar español; el texto provisional está en `index.html`. Cambiar el idioma no protege ni oculta ese contenido de quien consulte los archivos de la página.

La sección de la ceremonia incluye un mapa de Google y un resumen histórico basado en la ficha oficial del Ayuntamiento de Poznań. Al cargar el mapa se contacta con Google; el enlace completo de la invitación no se envía como referencia.


Las fotos de `assets/fotos/` se muestran en blanco y negro mediante un filtro en `style.css`, salvo las que se llaman `podroz*.jpg`, `kolor-*.jpg` o usan el prefijo anterior `color-`, que conservan su color original; los archivos originales no se modifican.

## Fotos de Japón

`assets/fotos/podroz.jpg` es la foto de la propuesta en Kumamoto (Japón, 30 de noviembre de 2026), reducida a 1600 px. `podroz-kioto.jpg` (puertas torii de Kioto, noviembre de 2026, 1200×1600) va a color en el collage de inicio (con el pie «Ver el plan del día») y en una Polaroid de la pantalla de fotos, con descripción (alt) en ambos idiomas y el borde de abajo en blanco. `podroz-tokio.jpg` (Shibuya, Tokio, 1600×1200) es otra Polaroid a color en la pantalla de fotos. Para que una foto nueva salga a color, ponle `kolor-` al principio del nombre. Se quitaron los vídeos de las tiras animadas por su consumo de datos; la pantalla de fotos solo tiene fotos. La de Kumamoto aparece a color en dos sitios: como foto principal del collage de inicio (enlaza a «La propuesta») y en una Polaroid de la pantalla de fotos, con un encabezado con la fecha y su pie escrito a mano. Textos y alt, en español y polaco. Ya no hay sección «Pareja» ni la historia inventada: la propuesta es lo único que queda de la historia.

`assets/fotos/uroczystosc-2026-08-28.jpg` (1024×683) es la única foto de este grupo en blanco y negro de origen, aunque el filtro global también la afectaría; es una Polaroid al final del inicio, con «Gracias por hacer parte» / «Dziękujemy, że jesteś» escrito a mano en el pie, sobre el mensaje de agradecimiento.

Solo la Polaroid de la propuesta (Kumamoto, 30 de noviembre de 2026) lleva fecha y lugar, y es el único sitio que menciona un lugar; las descripciones (alt) del resto de fotos tampoco los nombran. Las demás Polaroid de la pantalla de fotos y la de «El día» dejan el borde de abajo en blanco; la del agradecimiento lleva su título. El foco de teclado de los pulsadores es un aro redondo alrededor del botón, no un rectángulo.

En español, «Mayo» se escribe con mayúscula inicial en todos los textos de la página, por preferencia de la pareja. En polaco los meses van en minúscula («maja», «maju»), como pide la ortografía.

## Idioma, marca y adornos

El selector de idioma usa banderas redondas: Colombia para español y Polonia para polaco. Son círculos de CSS (`.flag-co`, `.flag-pl`), y cada botón tiene `aria-label` («Español», «Polski») y `aria-pressed`. La marca de la cabecera dice «Aleksandra & Daniel» en pequeño: la mujer va siempre primero. En el inicio el nombre aparece solo en la cabecera y en la tarjeta principal; no se repite en el pie de las fotos ni en el cierre.

Los adornos de fondo son `assets/botanical-silver.svg` (rama con hojas plateadas, bayas y una anémona en línea grafito, a juego con la máquina), colocada a ambos lados del título y en el collage, y una capa de destellos de cuatro puntas (`.page-sparkles` y `.editorial-sparkle`). Las ramas se balancean despacio y los destellos titilan; con `prefers-reduced-motion` todo queda quieto. Sin invitado concreto (`?invitado=`), la línea «Una invitación muy especial» bajo el collage se oculta para no repetir la de la tarjeta.

## Contenido solo para quienes van a la fiesta

La información de la fiesta (hora, lugar y cualquier mención) **no está en el código**: viaja cifrada con AES-256-GCM en `assets/przyjecie-szyfrowane.js`. Solo se abre con la clave que lleva el enlace personal de quienes van a misa y fiesta (`?k=...`). Quien recibe un enlace sin clave, o con clave incorrecta, ve únicamente la ceremonia; no hay nada que leer en el código fuente.

Los textos y la clave viven **fuera del repositorio**, en una carpeta privada (`fiesta.json` y `clave.txt`). Para cambiar los datos de la fiesta: editar `fiesta.json` y ejecutar `node tools/szyfruj-przyjecie.mjs <fiesta.json> <clave.txt>`; eso regenera `assets/przyjecie-szyfrowane.js`, que sí se sube. La clave es la misma para todos los invitados a la fiesta: si alguien reenvía su enlace, el destinatario también la verá. Es discreción frente a miradas casuales, no un sistema de seguridad bancario.

## Música, reloj, sello y clima

La música de fondo es «Married Life» (de *Up*, Michael Giacchino), en versión de piano de Jacob's Piano, proporcionada por la pareja, en `assets/audio/muzyka.mp3` (recortada al primer sonido y con fundido final para el bucle). Para cambiarla basta sustituir ese archivo y actualizar este crédito; la página no muestra el crédito. Intenta sonar desde el primer instante. Si el navegador no lo permite (Safari/iPhone exige un gesto), arranca con el primer toque en cualquier parte, sin pantallas ni mensajes extra; en la entrada negra basta tocar «Continuar». Se puede silenciar con el icono de la cabecera.

El contador de «El gran día» es un único reloj de solapas con cuatro tarjetas (días, horas, minutos, segundos) sobre un soporte cromado (`assets/metal/zegar.webp`). Cada cifra gira al cambiar (la solapa cae con aceleración, rebota dos veces contra el tope y las sombras cambian durante el giro; cada tarjeta lleva un pequeño desfase aleatorio) y se actualiza en cada cambio de segundo. La hora de la ceremonia (14:00, provisional) está en `CEREMONY_TIME` de `skrypt.js`.

El sello del inicio (`assets/metal/pieczec-data.webp`) lleva la fecha estampada en lámina plateada, al estilo de un sello de botella de whisky; en la página se muestra en escala de grises. El «20» queda algo por encima del centro y «05 · 2028» sigue el aro inferior.

Los botones «Volver» y «Ver en Google Maps» son el mismo pulsador redondo de «Abrir invitación» (la misma imagen, `assets/metal/przycisk-czarny.webp`), algo más pequeño (70 px en vez de 88 px), con la flecha clara grabada encima (← y ↗) y el texto debajo, en grafito sobre el papel. Comparten las reglas CSS del de la portada: al pasar el puntero se aclaran y al pulsarlos se hunden 4 px. La navegación inferior es la barra crema original (`--surface` con borde `--line`): la pestaña activa lleva el mismo pulsador redondo, un poco más pequeño para caber en la barra, con el icono grabado en el centro y el nombre al lado; al cambiar de pestaña, el pulsador de la nueva sube como al soltarlo. Las demás pestañas muestran solo el icono en `--muted`.

El clima usa dos medallones: un sol para la máxima y un copo de nieve para la mínima.

La invitación siempre se abre en «Początek» (inicio), aunque la dirección traiga un `#ceremonia` de una visita anterior.

GitHub Pages guarda los archivos 10 minutos en el navegador. Para que nadie vea una versión vieja, `index.html` compara su `BUILD` con `version.json` y se recarga una sola vez si difieren. Se conserva ese nombre para que las versiones anteriores sigan detectando actualizaciones. En cada despliegue hay que cambiar a la vez `BUILD` y los `?v=` de `index.html` y el valor de `version.json`.

Las texturas metálicas de `assets/metal/` se generan con `python3 tools/generuj-tekstury.py` (requiere numpy y Pillow; el sello usa Bodoni 72 del sistema, o DejaVu Serif Bold como alternativa); el sitio solo carga los `.webp` resultantes.

## Un solo fondo

Toda la invitación comparte el mismo papel (`--card` sobre `--paper`, también en la cabecera). Las secciones se separan con una línea fina y los títulos usan gris acero. Todas las fotos de la invitación son Polaroid (`.polaroid`): marco blanco, foto cuadrada, borde de abajo ancho con el pie escrito a mano (o en blanco) y una ligera inclinación; fuera del collage miden lo mismo que «La propuesta» (`--polaroid-w`). La tira de la máquina de fotos y la foto fija del panel de escritorio no son Polaroid. Las tarjetas que quedan usan el crema `--surface`; los botones y la pestaña activa de la navegación son el mismo pulsador redondo de la entrada. Al abrir la invitación, las Polaroid «se revelan» (empiezan lavadas y ganan contraste) y el sello cae y se asienta sobre el papel. El segundero de los relojes de Colombia y Polonia avanza con un pequeño rebote, como un reloj mecánico.
