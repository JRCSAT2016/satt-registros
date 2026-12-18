# SATT registros — guía para trabajar en este repo

App de parte de trabajo diario de Javier Rocamora. Un mecánico ficha tramos cortos
(taller, desplazamientos, visitas, llamadas, pausas) y al final del día imprime la hoja
en A5 para entregarla.

## Lo esencial

- **Un solo archivo**: `index.html`. Sin dependencias, sin build, sin backend, sin npm.
- **URL de producción**: https://jrcsat2016.github.io/satt-registros/ (GitHub Pages, rama `main`, carpeta raíz).
- **Datos**: `localStorage`, clave `parteTrabajo_v1`. Viven en el navegador del usuario.
  Nunca suben al servidor. Están atados al origen: **cambiar de dominio = perder el histórico**.
  Safari borra el almacenamiento de una web tras 7 días de uso de Safari sin abrirla: por eso
  existe la copia del histórico (ver abajo) y el aviso amarillo bajo los acumulados.
- **Preproducción**: `prueba.html` es el mismo archivo que `index.html`. Si la ruta termina en
  `/prueba.html`, usa la clave `parteTrabajo_prueba`: la primera vez **copia** el parte real para
  probar con él y nunca escribe en `parteTrabajo_v1`. La cabecera dice «PRUEBA». Para publicar:
  se prueba en `prueba.html` y, con el visto bueno, se copia el mismo archivo a `index.html`.
- **Versión**: hay un marcador al final del panel Siri (`versión N · DD-MM-AA`).
  Súbelo en cada cambio publicado; es la única forma que tiene el usuario de saber
  si Safari le está sirviendo caché.

## Estructura de `index.html`

Un `<style>` y tres bloques `<script>` que se cargan en orden y comparten ámbito global:

1. **Núcleo** — estado, persistencia, tramos, render, editor, totales, texto plano.
2. **Siri / URL** — intérprete de lenguaje natural (`interpretarOrden`), lectura de
   parámetros de URL (`procesarURL`), panel de configuración de atajos.
3. **Calendario / impresión** — calendario mensual, acumulados día/semana/mes/año,
   impresión A5, descarga CSV. Envuelve `render` para añadir `pintarResumen`.

El bloque 3 reasigna `window.render`; las llamadas internas del bloque 1 lo respetan
porque son scripts clásicos y resuelven por el objeto global.

## Modelo de datos

```js
S = {
  mecanico: "Javier Rocamora",
  tema: "dark" | "light",
  frec: { "Nombre cliente": vecesUsado },          // sugerencias
  ultimaCopia: "" | "2026-12-18T19:00:00.000Z",   // última copia del histórico
  dias: {
    "2026-12-03": { segs: [ {
      id, tipo, nombre, dir, rep,
      ini: "HH:MM" | null,
      fin: "HH:MM" | null,
      precio: "" | "35",      // €/h, calcula importe
      importe: "" | "8.5"
    } ] }
  }
}
```

Tipos: `taller`, `despl`, `visita`, `llamada`, `oficina`, `pausa`, `gasto`.

- `esTrabajo(s)` → todo menos `gasto` y `pausa`. **Las pausas no suman horas.**
- `gasto` no tiene horas, solo importe.
- Los tramos se encadenan: el fin de uno es el inicio del siguiente.
- **Orden**: `ordenar(a)` pone los tramos por hora de inicio y los gastos al final. Se llama en
  `render()`, al exportar (CSV, texto) y al imprimir. Nunca desde un campo (ver la rueda de iOS).
- **Fin antes que inicio**: `horasMal(s)` es cierto si al pasar la medianoche saldrían más de
  12 h (`MAX_CRUCE`). Ese tramo no suma y muestra «revisar». Un cruce real (23:00 → 01:00) sí suma.
- **Tramo abierto de un día anterior**: `abiertoAnterior()` lo encuentra. No se cierra solo:
  se avisa en la tarjeta de hoy («Ir a ese día») y en la franja de Siri («Ojo: el … quedó abierto»).
- **Borrar** pide confirmación.

## Voz (`clasificarOrden` / `interpretarOrden`)

Si la frase empieza por un verbo de entrada (`entrada`, `entro`, `voy`, `me voy`, `estoy`…) o de
salida (`salida`, `salgo`, `termino`, `listo`…), solo cuenta lo que va justo detrás:
«me voy a comer» es pausa, «me voy a casa» y «terminado por hoy» son fin de jornada, y todo lo
demás es entrada o salida con ese nombre. Así «entrada a Bar Café Central», «entrada a Restaurante
La Parada», «voy a casa de Antonio» o «entrada a recoger material» no se toman por pausa, fin o
gasto. Sin verbo delante, se interpreta como en la versión 5 (las palabras clave en cualquier sitio).
Las frases de prueba están en `pruebas/probar.py`.

## Copia del histórico

Calendario → «Guardar copia» descarga (o comparte, en iPhone) un JSON
`{app:"satt-registros", formato:1, exportado, datos:S}`. «Recuperar copia» **suma** los tramos
que falten, por `id`; nunca pisa ni borra lo que ya hay, y no cambia el nombre ni el tema.
Bajo los acumulados sale un aviso amarillo si no hay copia o tiene 7 días o más.

## Parámetros de URL (los usan Siri y el widget)

| Parámetro | Efecto |
|---|---|
| `?a=in&t=<tipo>&n=<nombre>` | Cierra el tramo abierto y abre uno nuevo |
| `?a=sal` | Cierra el tramo y **arranca un desplazamiento** |
| `?a=out` | Fin de jornada: cierra y no abre nada |
| `?a=gasto&n=<concepto>&e=<importe>` | Añade una línea de gasto |
| `?v=<texto dictado>` | Lo interpreta `interpretarOrden` |
| `&h=HH:MM` | Fuerza la hora en vez de usar la actual |
| `&d=YYYY-MM-DD` | Fuerza el día |

Tras procesar, limpia la query con `history.replaceState` y muestra una franja de
confirmación. **No cambies estos nombres**: hay atajos de iPhone y un widget que
apuntan a ellos y se romperían en silencio.

## Trampas conocidas (no las reintroduzcas)

**iOS cierra la rueda de hora ante cualquier cambio del DOM.** Costó tres intentos.
Las reglas que lo arreglan:

- Los campos `ini`, `fin` y `tipo` **solo guardan el dato** en `oninput`/`onchange`.
  No tocan la pantalla. La fila y los totales se refrescan en `onblur`, con `refrescarFila(id)`.
- El `setInterval` sale inmediatamente si `editando()` es cierto, **antes incluso**
  de actualizar el reloj de la cabecera.
- `refrescarFila(id)` actualiza una fila en sitio. No llames a `render()` desde un campo.
- El repintado completo solo ocurre al cerrar el editor, que es cuando toca
  recolocar huecos y orden.

**Otras:**

- Nunca sugieras borrar datos de Safari: se lleva por delante todos los partes.
- No conviertas la página en PWA de pantalla de inicio: iOS le da almacenamiento
  propio y dejaría de ver lo que fichan los atajos, que abren Safari.
- GitHub Pages cachea. Para forzar recarga sin perder datos: añade `?r=1`.
- La impresión es A4 **apaisado** con dos A5 idénticos. Márgenes de 5 mm: los
  márgenes a 0 se cortan en impresoras reales.

## Cómo probar

Hay Chrome y Playwright disponibles. El patrón que ha funcionado:

```python
pg.add_init_script("localStorage.setItem('parteTrabajo_v1', <json>)")
pg.goto("file:///ruta/index.html")
pg.evaluate("...")   # las funciones internas son globales: segs(), totales(), render()...
```

Para simular una jornada se puede sustituir `window.ahora` por un reloj falso y
llamar a `interpretarOrden` con las frases de voz.

Para la impresión: `pg.pdf(format="A4", landscape=True, margin=0)` y revisar el PDF.

Antes de publicar, comprueba siempre la sintaxis de los tres bloques `<script>`
por separado con `node --check`, y pasa `python3 pruebas/probar.py` (voz, horas, orden, CSV,
borrar, copia y `prueba.html`).

## Publicar

1. Sube el archivo nuevo como `prueba.html` y que el usuario lo pruebe en
   `…/satt-registros/prueba.html?r=1` (sus datos reales no se tocan).
2. Con su visto bueno, el mismo archivo pasa a `index.html` por una PR que une él.

Pages tarda alrededor de un minuto. Después hay que decirle al usuario que recargue
con `?r=1` y que confirme el número de versión en el panel Siri.

## Pendiente

- Montar los atajos de Siri en el iPhone (las URLs las genera el propio panel Siri).
- Kilómetros por desplazamiento.
- Valorar una tecla «Abrir parte» en el widget de tamaño mediano.
- «Euros» suma a la vez gastos e importes de tramos; separarlos cuando se usen las bonificaciones.
