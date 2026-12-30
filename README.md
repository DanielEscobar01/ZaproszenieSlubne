# Invitación de boda

Página estática de invitación en español y polaco. No necesita instalar dependencias ni tiene servidor o base de datos.

## Abrir la página

Abre `index.html` en un navegador. Para publicarla más adelante se puede usar GitHub Pages; los archivos funcionan también desde la carpeta de un repositorio.

La página solicita tres familias tipográficas a Google Fonts: Mea Culpa (nombres caligráficos), Bodoni Moda (títulos, fechas y textos grabados) y Plus Jakarta Sans (lectura), además de Cormorant Garamond como apoyo. El navegador se conecta a Google al cargarlas. Si no están disponibles, se usan fuentes alternativas del dispositivo y la invitación sigue funcionando.

La paleta es metálica, de plata y gris acero cálido: marfil grisáceo, tinta oscura, gris metal (`--accent`), plata y degradados metálicos (`--silver-metal`, `--plate`). Se definen como variables al comienzo de `styles.css`. No hay tonos dorados ni azules.

La presentación combina la entrada negra de [Weddingly-Free](https://github.com/kerenkok10/Weddingly-Free) y una composición editorial inspirada en los reels de referencia: una portada con una máquina de fotos de bronce a pantalla completa, fotos inclinadas y un sello de fecha original. No se copian los fotogramas, fotos, textos, adornos ni la composición exacta de los reels. El código es HTML, CSS y JavaScript propios, sin dependencias de Next.js.

La entrada ocupa toda la pantalla en negro y dura unos 8 segundos: aparece, letra a letra y despacio, solo «Nos casamos» / «Bierzemy ślub», sin nombres ni fecha. No se puede saltar. Los botones («Continuar» y «Abrir invitación») imitan el pulsador de una máquina antigua: cápsula de plata con aro, profundidad y recorrido al pulsarlos (se hunden 6 px). «Continuar» aparece a los 7,4 s y recibe el foco. La portada empieza después de pulsarlo: también dice solo «Nos casamos» y no muestra los nombres (la fecha sí aparece grabada en la máquina); los nombres se descubren al pasar a la siguiente pantalla con «Abrir invitación». La máquina es de plata con placa metálica, ranura con tornillos y bandeja con relieve; la tira de cuatro fotos sale a tirones durante 3,6 s (dos fotos en pantallas bajas). El selector ES/PL está disponible en la entrada. El texto completo es accesible sin anunciar cada letra. Con movimiento reducido no se muestra la entrada.

«Abrir invitación» desvanece la portada durante 0,9 segundos y, bajo ella, el collage va apareciendo por etapas: tarjeta, fotos, sello y tres accesos («Nuestra historia», «Detalles de la boda» y «Confirma aquí») que abren pantallas aparte. Con JavaScript, la invitación se organiza en pantallas: inicio, historia (pareja, fotos y relato), el día (programa, clima, viaje, iglesia y mensaje para Colombia), RSVP y regalos. Cada pantalla secundaria tiene «Volver», la barra inferior cambia de pantalla y el botón Atrás del navegador funciona porque se usa el fragmento de la URL (`#pareja`, `#ceremonia`, `#confirmacion`, `#regalos`). Sin JavaScript, todo aparece en una sola página. Al desplazarse, los capítulos aparecen suavemente. El contenido se muestra desde el clic: no espera un temporizador ni exige que termine la impresión. Tanto la portada como la entrada se retiran sin esperar temporizadores: la portada al terminar su animación CSS y la entrada al pulsar «Continuar». Con movimiento reducido, el periódico se muestra terminado, no aparece la entrada y la apertura es inmediata. Si JavaScript no está disponible, el contenido aparece directamente sin entrada ni portada interactiva. En escritorio (desde 1024 px), una foto fija ocupa la izquierda y la invitación se recorre en una columna a la derecha; en móvil se muestra una sola columna. La navegación inferior permite ir al inicio, pareja, fotos, el día, confirmación y regalos.

## Contenido de demostración

Los nombres, la fecha y la iglesia se conservan. La historia de 2022/2024/2027, los horarios de las 14:00 y las 17:00, el jardín de recepción y la vestimenta son inventados para completar la maqueta; están identificados como ejemplos en ambos idiomas. El contador mide los días de calendario hasta el 20 de mayo de 2028 en Poznań, no hasta una hora de ceremonia confirmada. El enlace a Google Calendar reserva únicamente la fecha, como evento de día completo.

## El gran día · Poznań

La sección «El gran día», inspirada en la organización de «The day» de [wsoule/wedding](https://github.com/wsoule/wedding), reúne programa, iglesia, celebración, calendario, clima, vestimenta y llegada a Poznań. Tiene acceso directo desde la cabecera interior y desde «El día» en la navegación. Conserva `#ceremonia` para no romper enlaces existentes. Está disponible en español y polaco, incluida la orientación para quienes viajan desde Colombia.

El clima es una referencia **histórica de mayo**, no un pronóstico para el 20 de mayo de 2028: máxima media aproximada de 20 °C y mínima media de 9 °C, según [Weather & Climate](https://weather-and-climate.com/poznan-May-averages). Se recomienda comprobar el pronóstico poco antes del viaje, llevar una capa extra para la noche, paraguas y calzado cómodo. No se solicita ninguna API meteorológica ni se presenta el tiempo actual como si fuera el de la boda.

La guía enlaza al [aeropuerto oficial de Poznań–Ławica (POZ)](https://poznanairport.pl/en/) y a una ruta de transporte público en Google Maps hacia la iglesia. No promete vuelos, hoteles ni traslados confirmados. En mayo, con las reglas actuales de horario de verano, Poznań (UTC+2) está siete horas por delante de Colombia (UTC−5); el programa se expresa siempre en hora local de Polonia. Los horarios de ejemplo y los detalles pendientes siguen identificados.

## Interacciones de ejemplo

El formulario de confirmación valida los campos y muestra una vista previa; **no envía ni guarda respuestas**, no contacta con WhatsApp ni tiene backend. La sección de regalos muestra una propuesta de ejemplo, sin cuentas ni pagos. Ambos deben reemplazarse o conectarse a un servicio real antes de usar la invitación para recoger confirmaciones.

«Ampliar foto» abre la foto principal del grupo actual en un diálogo. Se cierra con el botón o con Escape y devuelve el foco al control que lo abrió.

## Enlaces personalizados

Una vez publicada la página, añade el nombre del invitado al enlace con el parámetro `invitado`. Opcionalmente, `lang=pl` abre la invitación en polaco:

```text
https://ejemplo.github.io/invitacion-boda/?invitado=Ana%20Garc%C3%ADa
https://ejemplo.github.io/invitacion-boda/?invitado=Anna&lang=pl
```

Sin nombre, la página muestra una invitación genérica. Los nombres van en los enlaces: quien tenga uno podrá verlo y compartirlo. No se debe tratar el enlace como privado o protegido por contraseña. La lista de invitados no forma parte del proyecto.

La fecha de la ceremonia es el 20 de mayo de 2028. Los textos se pueden actualizar en `script.js`.

Los recortes de las cuatro tiras están en `assets/fotos/`. Se muestran en una máquina de metal cepillado: una placa de plata con ranura remachada, textos grabados a los lados («Reserva la fecha» y 20 · 05 · 28) y una bandeja inferior. La tira sale de la ranura a tirones, foto a foto, durante 3,6 segundos, con un destello plateado en la ranura; las fotos se muestran en blanco y negro. Cada tira tiene cuatro fotografías. Al llegar a las fotos, la página cambia de tira automáticamente cada ocho segundos. El cambio automático se detiene mientras la portada está visible, cuando las fotos no están visibles, la pestaña está en segundo plano o el dispositivo solicita movimiento reducido. Al publicar el proyecto, las fotos también serán públicas.

Las fotos actuales se usan como ejemplos provisionales. Para sustituirlas, conserva los nombres `foto-01-1.jpg` a `foto-04-4.jpg`: el primer número identifica uno de los cuatro grupos y el segundo la posición dentro del grupo. La portada usa `foto-04-1.jpg` a `foto-04-4.jpg`; el collage usa `podroz.jpg`, `foto-03-2.jpg` y `foto-04-3.jpg`. El panel de escritorio usa `foto-01-1.jpg`; los capítulos usan `foto-02-3.jpg` y `foto-04-3.jpg`.

El botón bajo las fotos permite pausar y reanudar los cambios automáticos. Se oculta si el dispositivo solicita movimiento reducido, ya que el cambio automático está detenido. El botón «Siguientes fotos» permite recorrer manualmente los cuatro grupos y sigue disponible con movimiento reducido, sin animación. Al seleccionar un idioma, se intenta actualizar `lang` en la URL sin eliminar `invitado` ni otros parámetros. Si el navegador impide actualizar la URL, el idioma se cambia igualmente y el error queda en la consola.

La sección para invitados de Colombia aparece solo al seleccionar español; el texto provisional está en `index.html`. Cambiar el idioma no protege ni oculta ese contenido de quien consulte los archivos de la página.

La sección de la ceremonia incluye un mapa de Google y un resumen histórico basado en la ficha oficial del Ayuntamiento de Poznań. Al cargar el mapa se contacta con Google; el enlace completo de la invitación no se envía como referencia.


Todas las fotos de `assets/fotos/` se muestran en blanco y negro mediante un filtro CSS (`img[src*="assets/fotos/"]` en `styles.css`); los archivos originales, de tono sepia cálido, no se modifican.

## La pedida y las tiras en vivo

`assets/fotos/podroz.jpg` es la foto de la pedida en Kumamoto (Japón, noviembre de 2026), reducida a 1600 px. Aparece en blanco y negro en dos sitios: como foto principal del collage de inicio (enlaza a «Nuestra historia») y en una tarjeta grande al final de la historia, con su pie de foto, y la historia incluye ya la pedida real con el año 2026. Alt y pie están en español y polaco.

`assets/videos/video-1.mp4` a `video-4.mp4` son cuatro tiras de fotomatón animadas (H.264, 364×1080, unos 10 s, sin audio) con su imagen de portada `poster-1.jpg` a `poster-4.jpg`. Están en la pantalla de fotos, bajo la máquina, en un carrusel horizontal con desplazamiento por imanes y se muestran en blanco y negro. Se reproducen en bucle y sin sonido solo mientras son visibles y la pestaña está activa. El botón «Pausar videos» / «Reproducir videos» las detiene (es obligatorio por accesibilidad). Con movimiento reducido empiezan detenidas, mostrando su portada, y se reproducen solo si la persona lo pide. No se descargan hasta que aparecen en pantalla (`preload="none"`).
