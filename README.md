# Invitación de boda

Página estática de invitación en español y polaco. No necesita instalar dependencias ni tiene servidor o base de datos.

## Abrir la página

Abre `index.html` en un navegador. Para publicarla más adelante se puede usar GitHub Pages; los archivos funcionan también desde la carpeta de un repositorio.

## Enlaces personalizados

Una vez publicada la página, añade el nombre del invitado al enlace con el parámetro `invitado`. Opcionalmente, `lang=pl` abre la invitación en polaco:

```text
https://ejemplo.github.io/invitacion-boda/?invitado=Ana%20Garc%C3%ADa
https://ejemplo.github.io/invitacion-boda/?invitado=Anna&lang=pl
```

Sin nombre, la página muestra una invitación genérica. Los nombres van en los enlaces: quien tenga uno podrá verlo y compartirlo. No se debe tratar el enlace como privado o protegido por contraseña. La lista de invitados no forma parte del proyecto.

La fecha de la ceremonia es el 20 de mayo de 2028. Los textos se pueden actualizar en `script.js`.

Los recortes de las cuatro tiras están en `assets/fotos/`. Al llegar a las fotos, la página cambia de tira automáticamente cada ocho segundos. El cambio automático se detiene cuando las fotos no están visibles, la pestaña está en segundo plano o el dispositivo solicita movimiento reducido. Al publicar el proyecto, las fotos también serán públicas.

La sección para invitados de Colombia aparece solo al seleccionar español; el texto provisional está en `index.html`. Cambiar el idioma no protege ni oculta ese contenido de quien consulte los archivos de la página.

La sección de la ceremonia incluye un mapa de Google y un resumen histórico basado en la ficha oficial del Ayuntamiento de Poznań. Al cargar el mapa se contacta con Google; el enlace completo de la invitación no se envía como referencia.
