# SATT registros — guía para trabajar en este repo

App de parte de trabajo diario de Javier Rocamora. Un mecánico ficha tramos cortos
(taller, desplazamientos, visitas, llamadas, pausas) y al final del día imprime la hoja
en A5 para entregarla.

## Lo esencial

- **Un solo archivo**: `index.html`. Sin dependencias, sin build, sin backend, sin npm.
- **URL de producción**: https://jrcsat2016.github.io/satt-registros/ (GitHub Pages, rama `main`, carpeta raíz).
- **Datos**: `localStorage`, clave `parteTrabajo_v1`. Viven en el navegador del usuario.
  Nunca suben al servidor. Están atados al origen: **cambiar de dominio = perder el histórico**.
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
por separado con `node --check`.

## Publicar

```
git add -A && git commit -m "..." && git push
```

Pages tarda alrededor de un minuto. Después hay que decirle al usuario que recargue
con `?r=1` y que confirme el número de versión en el panel Siri.

## Pendiente

- Montar los atajos de Siri en el iPhone (las URLs las genera el propio panel Siri).
- Kilómetros por desplazamiento.
- Exportar / importar el histórico completo, como respaldo y por si cambia de dominio.
- Valorar una tecla «Abrir parte» en el widget de tamaño mediano.
