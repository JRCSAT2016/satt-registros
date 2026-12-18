# SATT registros — contexto del proyecto

Documento de traspaso. Súbelo como conocimiento del proyecto en Claude para que
cualquier conversación nueva arranque sabiendo dónde está todo y por qué se decidió así.

## Qué es

App web para los partes de trabajo diarios de Javier Rocamora como empleado.
Sustituye la hoja de papel «MECÁNICO / FECHA» con filas de NOMBRE, DIRECCIÓN y
REPARACIÓN, dos columnas de hora y columnas de H y €.

La jornada real tiene muchos tramos cortos encadenados: taller, desplazamientos,
visitas rápidas, llamadas, y pausas para almorzar y comer. El fin de un tramo es
el inicio del siguiente.

## Dónde está todo

| Qué | Dónde |
|---|---|
| App en producción | https://jrcsat2016.github.io/satt-registros/ |
| Repositorio | github.com/JRCSAT2016/satt-registros (público, rama `main`) |
| Hosting | GitHub Pages, carpeta raíz |
| Guía técnica | `CLAUDE.md` del repo |
| Widget de iPhone | Artefacto «SATT fichaje», hecho con el tipo Widgets |
| Copia en claude.ai | Artefacto «SATT registros» — mismo código, **otro origen, otros datos** |

El repo es público porque GitHub Pages gratuito lo exige. No hay problema de
privacidad: ahí solo vive el HTML, los partes nunca salen del teléfono.

## Cómo se usa

**Fichar.** Un botón por tipo de tramo. Al pulsar, cierra el tramo abierto a esa hora
y abre el nuevo. «Salida» cierra y arranca el desplazamiento. «Fin de jornada» cierra
y para. Las pausas se registran pero no suman horas.

**Por voz.** Entiende frases completas: «entrada a Cliente Ejemplo», «salida»,
«paro a almorzar», «me voy a comer», «gasto comida casa 8,5 euros», «fin de jornada».
Distingue gasto de pausa por si lleva importe. Desde la versión 6, si la frase empieza por
«entrada», «voy», «salida»… solo cuenta lo que va justo detrás, para que un cliente llamado
«Bar Café…» o «Casa de…» no se tome por almuerzo o fin de jornada.

**Copia.** Calendario → «Guardar copia» y «Recuperar copia». Recuperar suma lo que falte y no
pisa nada. Un aviso amarillo recuerda guardarla cada 7 días.

**Editar.** Se toca cualquier tramo y se despliega: tipo, nombre, dirección, reparación,
horas, precio por hora, importe, repetir y borrar. Marca los huecos sin registrar.

**Calendario.** Mes con las horas de cada día. Se puede abrir cualquier día, pasado o
futuro, tenga datos o no, y crearlo a mano.

**Acumulados.** Día, semana, mes y año.

**Imprimir.** A4 apaisado con el mismo A5 dos veces y línea de doblez, para doblar y
cortar. También exporta CSV y copia el parte como texto.

## Decisiones tomadas, y por qué

**Sesame descartado.** Él pidió conectar con su sesión de Sesame. La llave de la API
la tiene el administrador de la cuenta, no el empleado, y Sesame está pensado para
fichar entrada y salida, no para once tramos con cliente y euros. Se exporta y se pega.

**GitHub Pages en vez de artefacto.** Los artefactos de Claude se sirven en una URL que
lleva el número de versión dentro de la ruta. Cada publicación la cambiaba, y eso habría
roto todos los atajos y el widget. Se movió a Pages para tener dirección fija.

**No convertirla en app de pantalla de inicio.** iOS le daría almacenamiento propio,
separado del de Safari, y dejaría de ver lo que fichan los atajos. Para tener icono se
usa un atajo de «Abrir URL» añadido a la pantalla de inicio: ese abre Safari.

**El widget solo tiene teclas, no lleva cuentas.** Un widget de Claude corre aislado y no
puede leer los datos del app. Se eligió que cada tecla abra el app con sus parámetros,
de modo que haya un único registro, en vez de un widget que llevara su propia cuenta de
horas en paralelo. La cabecera muestra la fecha, que sí sabe, no las horas, que no puede saber.

**Las pausas se registran y no computan.** En el papel quedaban como huecos en blanco.
Ahora son tramos de tipo `pausa` que se imprimen a 0,00 H, con el total etiquetado
«TOTAL TRABAJADO» y las pausas aparte.

## Riesgos que conviene no olvidar

- **Los datos viven solo en el Safari de ese iPhone.** Borrar datos de navegación los
  elimina, y Safari también los borra si pasan 7 días de uso de Safari sin abrir la app
  (por ejemplo, en vacaciones). No hay copia en ningún servidor: guarda la copia del
  histórico al menos una vez por semana.
- **Están atados al dominio.** Un cambio de dirección deja atrás el histórico.
- **Safari cachea.** Para forzar recarga sin perder nada se abre con `?r=1`.
- **Los nombres de los parámetros de URL son contrato.** Hay atajos y un widget
  apuntando a ellos; cambiarlos los rompe sin avisar.

## Pendiente

1. Montar los atajos de Siri en el iPhone. Las URLs las genera el propio panel Siri del
   app, incluido un generador por cliente y una lista de los habituales.
2. Kilómetros por desplazamiento, para facturar trayectos.
3. Valorar una tecla «Abrir parte» en el widget mediano, hoy solo está en el grande.
4. Separar gastos e importes en «Euros» cuando se usen las bonificaciones.

## Cómo le gusta trabajar

Va rápido y por el móvil, a menudo justo antes de salir a trabajar. Pide que se le
cuestione lo que da por supuesto antes de darle la razón, que se marque el nivel de
certeza de cada afirmación y que lo incómodo vaya en la primera línea, no enterrado.
Prefiere que se discrepe con una alternativa concreta y el riesgo nombrado.
