# Invitación de boda

Página estática de invitación en español y polaco. No necesita instalar dependencias ni tiene servidor o base de datos.

## Abrir la página

Abre `index.html` en un navegador. Para publicarla más adelante se puede usar GitHub Pages; los archivos funcionan también desde la carpeta de un repositorio.

La página solicita tres familias tipográficas a Google Fonts, y solo esas, en todas las pantallas: Mea Culpa (nombres y títulos caligráficos), Bodoni Moda (títulos, fechas y horas; pesos 500 y 700) y Plus Jakarta Sans (etiquetas, botones, lectura y las cifras del reloj). Tamaños fijos: etiquetas en mayúsculas 11 px, notas 12 px, botones 14 px, texto 15 px. El navegador se conecta a Google al cargarlas. Si no están disponibles, se usan fuentes alternativas del dispositivo y la invitación sigue funcionando.

La paleta es metálica, de plata y gris acero cálido: marfil grisáceo, tinta oscura, gris metal (`--accent`), plata y degradados metálicos (`--silver-metal`, `--plate`). Se definen como variables al comienzo de `styles.css`. No hay tonos dorados ni azules.

La presentación combina la entrada negra de [Weddingly-Free](https://github.com/kerenkok10/Weddingly-Free) y una composición editorial inspirada en los reels de referencia: una portada con una máquina de fotos de bronce a pantalla completa, fotos inclinadas y un sello de fecha original. No se copian los fotogramas, fotos, textos, adornos ni la composición exacta de los reels. El código es HTML, CSS y JavaScript propios, sin dependencias de Next.js.

La entrada ocupa toda la pantalla en negro y dura unos 6 segundos: aparece, letra a letra y despacio, solo «Nos casamos» / «Bierzemy ślub», sin nombres ni fecha. No se puede saltar. Los botones («Continuar» y «Abrir invitación») son un pulsador redondo de metal cepillado, con aro hundido, flecha grabada y la etiqueta debajo; al pulsarlos se hunden 6 px y la sombra se aplasta. «Continuar» aparece a los 5,6 s y recibe el foco. La portada empieza después de pulsarlo: también dice solo «Nos casamos» y no muestra los nombres (la fecha sí aparece grabada en la máquina); los nombres se descubren al pasar a la siguiente pantalla con «Abrir invitación». La máquina es de plata con placa metálica, ranura con tornillos y bandeja con relieve; la tira de cuatro fotos sale a tirones durante 3,6 s (dos fotos en pantallas bajas). El selector ES/PL está disponible en la entrada. El texto completo es accesible sin anunciar cada letra. Con movimiento reducido no se muestra la entrada.

«Abrir invitación» desvanece la portada durante 0,9 segundos y, bajo ella, el collage va apareciendo por etapas: tarjeta, fotos, sello y dos accesos («La pedida» y «Detalles de la boda») que abren pantallas aparte. Con JavaScript, la invitación se organiza en pantallas: inicio, fotos (máquina, tiras en vivo y la pedida), el día (programa, clima, viaje, iglesia y mensaje para Colombia), RSVP y regalos. Cada pantalla secundaria tiene «Volver», la barra inferior cambia de pantalla y el botón Atrás del navegador funciona porque se usa el fragmento de la URL (`#fotos`, `#ceremonia`, `#confirmacion`, `#regalos`). Sin JavaScript, todo aparece en una sola página. Al desplazarse, los capítulos aparecen suavemente. El contenido se muestra desde el clic: no espera un temporizador ni exige que termine la impresión. Tanto la portada como la entrada se retiran sin esperar temporizadores: la portada al terminar su animación CSS y la entrada al pulsar «Continuar». Con movimiento reducido, el periódico se muestra terminado, no aparece la entrada y la apertura es inmediata. Si JavaScript no está disponible, el contenido aparece directamente sin entrada ni portada interactiva. En escritorio (desde 1024 px), una foto fija ocupa la izquierda y la invitación se recorre en una columna a la derecha; en móvil se muestra una sola columna. La navegación inferior permite ir al inicio, pareja, fotos, el día, confirmación y regalos.

## Contenido de demostración

Los nombres, la fecha y la iglesia se conservan. Los horarios son de ejemplo y están identificados así en ambos idiomas. El contador de «El gran día» cuenta en vivo días, horas, minutos y segundos hasta las 14:00 del 20 de mayo de 2028 en Poznań (UTC+2, horario de verano); esa hora es provisional y se cambia en `CEREMONY_TIME` de `script.js`. Los anillos de horas, minutos y segundos se vacían con cada ciclo y el de los días muestra cuánto falta desde la pedida (30 de noviembre de 2026). El enlace a Google Calendar reserva únicamente la fecha, como evento de día completo.

## El gran día · Poznań

La sección «El gran día», inspirada en la organización de «The day» de [wsoule/wedding](https://github.com/wsoule/wedding), reúne programa, iglesia, calendario, clima y llegada a Poznań. Tiene acceso directo desde la cabecera interior y desde «El día» en la navegación. Conserva `#ceremonia` para no romper enlaces existentes. Está disponible en español y polaco, incluida la orientación para quienes viajan desde Colombia.

El clima es una referencia **histórica de mayo**, no un pronóstico para el 20 de mayo de 2028: máxima media aproximada de 20 °C y mínima media de 9 °C, según [Weather & Climate](https://weather-and-climate.com/poznan-May-averages). Se recomienda comprobar el pronóstico poco antes del viaje, llevar una capa extra para la noche, paraguas y calzado cómodo. No se solicita ninguna API meteorológica ni se presenta el tiempo actual como si fuera el de la boda.

La guía enlaza al [aeropuerto oficial de Poznań–Ławica (POZ)](https://poznanairport.pl/en/) y a una ruta de transporte público en Google Maps hacia la iglesia. No promete vuelos, hoteles ni traslados confirmados. En Mayo, con las reglas actuales de horario de verano, Poznań (UTC+2) está siete horas por delante de Colombia (UTC−5); el programa se expresa siempre en hora local de Polonia. Los horarios de ejemplo y los detalles pendientes siguen identificados.

## Interacciones de ejemplo

Ya no hay formulario de confirmación (RSVP) ni sección de regalos: se quitaron por pedido de la pareja. La barra inferior tiene tres pestañas: Inicio, Fotos y El día. Los enlaces antiguos `#confirmacion` y `#regalos` llevan al inicio.

## Enlaces personalizados

Una vez publicada la página, añade el nombre del invitado al enlace con el parámetro `invitado`. Opcionalmente, `lang=pl` abre la invitación en polaco:

```text
https://ejemplo.github.io/invitacion-boda/?invitado=Ana%20Garc%C3%ADa
https://ejemplo.github.io/invitacion-boda/?invitado=Anna&lang=pl
```

Sin nombre, la página muestra una invitación genérica. Los nombres van en los enlaces: quien tenga uno podrá verlo y compartirlo. No se debe tratar el enlace como privado o protegido por contraseña. La lista de invitados no forma parte del proyecto.

La fecha de la ceremonia es el 20 de mayo de 2028. Los textos se pueden actualizar en `script.js`.

Los recortes de las cuatro tiras están en `assets/fotos/`. Solo se usan en la máquina de la portada: una placa de plata con ranura remachada, textos grabados a los lados («Reserva la fecha» y 20 · 05 · 28) y una bandeja inferior. La tira sale de la ranura a tirones, foto a foto, durante 3,6 segundos, con un destello plateado en la ranura; las fotos se muestran en blanco y negro. La pantalla de fotos ya no repite la máquina. Al publicar el proyecto, las fotos también serán públicas.

Las fotos actuales se usan como ejemplos provisionales. Para sustituirlas, conserva los nombres `foto-01-1.jpg` a `foto-04-4.jpg`: el primer número identifica uno de los cuatro grupos y el segundo la posición dentro del grupo. La portada usa `foto-04-1.jpg` a `foto-04-4.jpg` (y el resto de grupos se conservan como archivo); el collage usa `podroz.jpg`, `podroz-pareja.jpg` (el cuadro «A & D») y `podroz-kioto.jpg` (cuadro sin pie). El panel de escritorio usa `foto-01-1.jpg`; los capítulos usan `foto-02-3.jpg` y `foto-04-3.jpg`.

Al seleccionar un idioma, se intenta actualizar `lang` en la URL sin eliminar `invitado` ni otros parámetros. Si el navegador impide actualizar la URL, el idioma se cambia igualmente y el error queda en la consola.

La sección para invitados de Colombia aparece solo al seleccionar español; el texto provisional está en `index.html`. Cambiar el idioma no protege ni oculta ese contenido de quien consulte los archivos de la página.

La sección de la ceremonia incluye un mapa de Google y un resumen histórico basado en la ficha oficial del Ayuntamiento de Poznań. Al cargar el mapa se contacta con Google; el enlace completo de la invitación no se envía como referencia.


Las fotos de `assets/fotos/` se muestran en blanco y negro mediante un filtro CSS (`img[src*="assets/fotos/"]:not([src*="podroz"]):not([src*="color-"])` en `styles.css`), salvo las que se llaman `podroz*.jpg` (Japón y Croacia) o `color-*.jpg`, que conservan su color original; por eso el nombre de cualquier foto a color debe contener «podroz»; los archivos originales, de tono sepia cálido, no se modifican.

## Fotos de Japón

`assets/fotos/podroz.jpg` es la foto de la pedida en Kumamoto (Japón, 30 de noviembre de 2026), reducida a 1600 px. `podroz-kioto.jpg` (puertas torii de Kioto, noviembre de 2026, 1200×1600) va a color en el collage de inicio y en una tarjeta de la pantalla de fotos, con descripción (alt) en ambos idiomas y sin pie de foto. `podroz-tokio.jpg` (Shibuya, Tokio, 1600×1200) es otra tarjeta a color en la pantalla de fotos. Para que una foto nueva salga a color, ponle `color-` al principio del nombre. Se quitaron los vídeos de las tiras animadas por su consumo de datos; la pantalla de fotos solo tiene fotos. La de Kumamoto aparece a color en dos sitios: como foto principal del collage de inicio (enlaza a «La pedida») y en una tarjeta grande en la pantalla de fotos, con un encabezado con la fecha y su pie de foto. Textos y alt, en español y polaco. Ya no hay sección «Pareja» ni la historia inventada: la pedida es lo único que queda de la historia.

`assets/fotos/celebracion-2026-08-28.jpg` (1024×683) es la única foto de este grupo en blanco y negro de origen, aunque el filtro global también la afectaría; aparece sobre el mensaje de agradecimiento al final del inicio.

Solo la tarjeta de la pedida (Kumamoto, 30 de noviembre de 2026) lleva fecha y lugar, y es el único sitio que menciona un lugar; las descripciones (alt) del resto de fotos tampoco los nombran. Las demás fotos de la pantalla de fotos y la del agradecimiento son decorativas y no llevan pie. El foco de teclado de los pulsadores es un aro redondo alrededor del botón, no un rectángulo.

En español, «Mayo» se escribe con mayúscula inicial en todos los textos de la página, por preferencia de la pareja. En polaco los meses van en minúscula («maja», «maju»), como pide la ortografía.

## Idioma, marca y adornos

El selector de idioma usa banderas redondas: Colombia para español y Polonia para polaco. Son círculos de CSS (`.flag-co`, `.flag-pl`), y cada botón tiene `aria-label` («Español», «Polski») y `aria-pressed`. La marca de la cabecera dice «Aleksandra & Daniel» en pequeño: la mujer va siempre primero. En el inicio el nombre aparece solo en la cabecera y en la tarjeta principal; no se repite en el pie de las fotos ni en el cierre.

Los adornos de fondo son `assets/botanical-silver.svg` (rama con hojas plateadas, bayas y una anémona en línea grafito, a juego con la máquina), colocada a ambos lados del título y en el collage, y una capa de destellos de cuatro puntas (`.page-sparkles` y `.editorial-sparkle`). Las ramas se balancean despacio y los destellos titilan; con `prefers-reduced-motion` todo queda quieto. Sin invitado concreto (`?invitado=`), la línea «Una invitación muy especial» bajo el collage se oculta para no repetir la de la tarjeta.

## Contenido solo para quienes van a la fiesta

La información de la fiesta (hora, lugar y cualquier mención) **no está en el código**: viaja cifrada con AES-256-GCM en `assets/fiesta.enc.js`. Solo se abre con la clave que lleva el enlace personal de quienes van a misa y fiesta (`?k=...`). Quien recibe un enlace sin clave, o con clave incorrecta, ve únicamente la ceremonia; no hay nada que leer en el código fuente.

Los textos y la clave viven **fuera del repositorio**, en una carpeta privada (`fiesta.json` y `clave.txt`). Para cambiar los datos de la fiesta: editar `fiesta.json` y ejecutar `node tools/cifrar-fiesta.mjs <fiesta.json> <clave.txt>`; eso regenera `assets/fiesta.enc.js`, que sí se sube. La clave es la misma para todos los invitados a la fiesta: si alguien reenvía su enlace, el destinatario también la verá. Es discreción frente a miradas casuales, no un sistema de seguridad bancario.

## Música, reloj, sello y clima

La música de fondo es «Married Life» (de *Up*, Michael Giacchino), en versión de piano de Jacob's Piano, proporcionada por la pareja, en `assets/audio/musica.mp3` (recortada al primer sonido y con fundido final para el bucle). Para cambiarla basta sustituir ese archivo y el crédito del pie (`.music-credit` en `index.html`). Intenta sonar desde el primer instante. Si el navegador no lo permite (Safari/iPhone exige un gesto), arranca con el primer toque en cualquier parte, sin pantallas ni mensajes extra; en la entrada negra basta tocar «Continuar». Se puede silenciar con el icono de la cabecera.

El contador de «El gran día» es un único reloj de solapas con cuatro tarjetas (días, horas, minutos, segundos) sobre un soporte cromado (`assets/metal/reloj.webp`). Cada cifra gira al cambiar (la solapa cae con aceleración, rebota dos veces contra el tope y las sombras cambian durante el giro; cada tarjeta lleva un pequeño desfase aleatorio) y se actualiza en cada cambio de segundo. La hora de la ceremonia (14:00, provisional) está en `CEREMONY_TIME` de `script.js`.

El sello de cera del inicio (`assets/metal/sello-fecha.webp`) lleva la fecha estampada en lámina plateada dentro de la propia imagen, al estilo de un sello de botella de whisky: el «20» algo por encima del centro del disco (parámetro `lift`, para compensar el peso de la fecha) y «05 · 2028» curvado por abajo, siguiendo el aro. Está derecho (sin inclinación); nada puede salirse del sello.

Los botones («Zobacz plan dnia», «Szczegóły ślubu», enlaces del mapa y de la página del día) y la barra inferior tienen esquinas totalmente redondeadas, con el estilo crema/vino de siempre.

El clima usa dos medallones: un sol para la máxima y un copo de nieve para la mínima.

La invitación siempre se abre en «Początek» (inicio), aunque la dirección traiga un `#ceremonia` de una visita anterior.

GitHub Pages guarda los archivos 10 minutos en el navegador. Para que nadie vea una versión vieja, `index.html` compara su `BUILD` con `version.json` y se recarga una sola vez si difieren. En cada despliegue hay que cambiar a la vez `BUILD` y los `?v=` de `index.html` y el valor de `version.json`.

Las texturas metálicas de `assets/metal/` se generan con `python3 tools/generar-texturas.py` (requiere numpy y Pillow; el sello usa Bodoni 72 del sistema, o DejaVu Serif Bold como alternativa); el sitio solo carga los `.webp` resultantes.

## Un solo fondo

Toda la invitación comparte el mismo papel (`--card` sobre `--paper`, también en la cabecera): no hay paneles con otro color ni degradados de fondo, ni en el inicio, ni en las fotos, ni en el plan del día. Las secciones se separan con una línea fina (el mismo degradado de `.day-block`), y la iglesia y Colombia llevan su título en color vino. La barra inferior, las tarjetas de foto y los marcos usan el crema `--surface`. Si se añade una sección nueva, que use ese mismo papel.
