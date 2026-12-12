# Auditoría canónica integral de ilustraciones — inicio 2026-12-12

## Alcance y método
Revisar desde la portada hasta el último folio, contrastando cada imagen con referencias canónicas del juego base, Hearts of Stone y Blood and Wine; verificar escena, identidad, indumentaria, armas, anatomía, arquitectura y entorno, además de los criterios de maquetación de `criterio-ilustraciones-guia.md`. Una imagen atractiva no equivale a una imagen canónicamente válida.

Estados: **conservar** (aprobada tras cotejo), **recrear** (error documentado), **pendiente-revision** (propuesta no aprobada o no incorporable), **sin ilustración** (folio que no debe seguir mostrando la original errónea), **sin comprobar** (no afirmar validación).

No colocar propuestas en el PDF sin cotejo. Cuando no se pueda incorporar una recreación, conservarla en `edicion-blanca/pendiente-revision`, retirar la asignación de la ilustración anterior y permitir la compilación del folio sin fondo, preservando texto, tipografía y folio. La parte II carece de ilustraciones por criterio editorial.

## Primera pasada: portada y folios iniciales (auditoría documental, no aprobación visual)
| Folio | Evidencia de repositorio | Estado de auditoría | Acción |
|---|---|---|---|
| 1 | `portada-especificaciones.json` registra aprobación del usuario el 2026-11-07, aunque `revision-primeras-10-paginas.md` pide verificar acabado fotográfico. | Sin comprobar visualmente | Respetar aprobación previa; cotejar el PDF y detalles canónicos antes de cualquier sustitución. |
| 2 | `retrato-validado.json` declara `revision.estado=pendiente`; la revisión de compilación 201 describe una cuadrícula provisional, no una foto colectiva. | Recrear; no aprobada | Una única fotografía de los 17 personajes en Kaer Morhen, sin rótulos, rostros/equipos canónicos; Ciri con una espada y sin medallón. Si no es incorporable, folio sin ilustración y propuesta apartada. |
| 3 | Revisión registra pergamino marrón a sangre sin título. | Sin comprobar visualmente | Conservar provisionalmente hasta inspección del PDF. |
| 4 | Revisión registra índice impreso de siete secciones frente a estructura editorial de nueve partes y 72 capítulos. | Corrección estructural pendiente | Corregir paginación/destinos reales, no solo rótulos. |
| 5 | Revisión registra fondo de mesa cartográfica a sangre. | Sin comprobar visualmente | Cotejar el PDF antes de aprobar. |
| 6 | Revisión registra accesorios del entrenamiento todavía provisionales. | Recrear tras cotejo | Corregir escena y equipo canónicos. |
| 7 | Revisión registra mejora del paisaje, equipo de jinetes aún pendiente. | Sin comprobar equipo | Contrastar ambos jinetes y escena. |
| 8 | Revisión registra señuelo de oveja y accesorios pendientes. | Recrear tras cotejo | Corregir señuelo, ballesta y equipo según misión. |
| 9 | Revisión registra escena de taberna pendiente de mejora. | Recrear tras cotejo | Mantener pie únicamente con «9». |
| 10 | Revisión registra fondo conservado, equipo y entorno pendientes. | Sin comprobar | Contrastar audiencia imperial. |

## Casos ya segregados
`pendiente-revision/README.md` declara propuestas PNG no aprobadas; `folios.csv` enumera propuestas, referencias y usos compartidos; `cotejo.md` registra 67 folios en 27 grupos. El folio 705 (alghul) presenta una propuesta previa con ropa/accesorios impropios, según el README. Una nueva imagen generada en conversación aún no está incorporada al repositorio ni aprobada: no considerarla sustitución realizada.

## Bloqueo técnico identificado
`tmp/pdfs/maquetar-guia-ilustrada.py` construye `illustrated_origins` y termina con error si falta un fondo (`unmapped`); debe adaptarse para admitir exclusiones explícitas por folio y comprobar que nunca reaparezca la imagen original en la salida. Después, recompilar y examinar visualmente el PDF.

## Próximo lote
Inspeccionar físicamente los folios 1–10 del PDF más reciente; después avanzar por lotes consecutivos hasta el final. Registrar para cada imagen fuente oficial, defecto concreto, estado y archivo sustituto o exclusión. No declarar la guía completa ni corregida sin esta comprobación.


## Segunda pasada — inventario completo del repositorio (2026-12-12)
Se ha recorrido el árbol completo de `main` (2.639 entradas). Hay **2.337 archivos de imagen** PNG/JPG/JPEG directamente en `edicion-blanca/color/`; esta cifra es de archivos, **no** de folios ni de ilustraciones canónicamente aprobadas. `ilustraciones.json` contiene **822 asignaciones**; `ilustraciones-glosario.json` contiene **507 claves** y `paginacion.json` **769 entradas**. Estos inventarios usan unidades distintas y no deben sumarse ni interpretarse como páginas validadas.

`estructura-editorial.json` contiene nueve partes, pero su primera parte se titula «Misiones principales», mientras que el índice editorial aprobado por el usuario comienza con «Mapas y regiones». Por tanto, **tener nueve partes y 72 capítulos no garantiza que la estructura y el orden sean los aprobados**. Requiere cotejo y corrección estructural, además de revisar la paginación del PDF.

**Límite de esta pasada:** se ha comprobado la estructura de archivos y los registros, no la fidelidad visual de las 2.337 imágenes. No se han aprobado imágenes en bloque ni se ha modificado la maquetación; tampoco se han sustituido o excluido fondos sin localizar primero el uso exacto de cada uno.

**Regla operativa pendiente de implementar:** exclusión por folio/entrada de origen, no solo por ruta, porque algunos fondos se comparten entre fichas y cartas. Debe impedirse que una imagen incorrecta reaparezca por herencia de fondo de sección. La validación del PDF compilado es obligatoria antes de marcar un folio como «sin ilustración».


## Tercera pasada — trazabilidad efectiva de los folios 1–10
Se cruzaron `paginacion.json`, `ilustraciones.json`, `portada-especificaciones.json` y `retrato-validado.json`. Resultado:
- **Folio 1:** `ilustraciones.json` registra `color/portada-kaer-morhen-guardas-corregidas.png`, pero el maquetador usa la ruta específica de `portada-especificaciones.json`: `edicion-blanca/color/portada-fotografica-espadas-replicas.png`. Auditar la **segunda** como portada efectiva; no confundir el registro residual con la salida.
- **Folio 2:** se carga desde `retrato-validado.json` la referencia `edicion-blanca/pendiente-revision/referencias/retrato-brujos-aliados-kaer-morhen.jpg`, aunque el propio registro indica `revision.estado=pendiente` y composición de retratos provisional. Es una inconsistencia de producción concreta: una imagen expresamente pendiente sigue siendo la imagen configurada para el folio. Según la nueva regla editorial, debe retirarse del PDF si no hay sustituta canónica aprobada.
- **Folio 3:** `paginacion.json` asigna origen 2, sin clave directa en `ilustraciones.json`; el fondo debe verificarse en el tratamiento específico del relato, no declararse ausente por esa sola clave.
- **Folio 4:** origen 3 → `color/indice-diario-mesa-kaer-morhen.png`; discrepancia estructural del índice ya documentada.
- **Folios 5–10:** fondos asignados: 5 `color/apertura-misiones-fotografica-20261209.png`; 6 `color/prologo-kaer-morhen-pendulo.png`; 7 `color/mision-021-camino-paisaje-corregido-20261209.png`; 8 `color/renovada-mision-022-senuelo-folio.png`; 9 `color/renovada-mision-023-geralt-vesemir.png`; 10 `color/renovada-mision-025.png`.

Estas son **asignaciones de archivos verificadas**, no aprobaciones canónicas. Antes de editar, inspeccionar el PDF físico y el mecanismo de exclusión, y asegurar que retirar una imagen no produzca un fondo heredado de otro folio.


## Fuentes canónicas oficiales verificadas en Internet — 2026-12-12
1. Página oficial del videojuego y personajes: https://www.thewitcher.com/us/es/witcher3 (Geralt, Ciri, Yennefer, Triss y Eredin; armas y mundo; expansiones).
2. Centro de prensa de CD PROJEKT RED, proyecto Remastered: https://press.cdprojektred.com/en/160/848 (capturas de lanzamiento, logos, ilustraciones y material audiovisual). Fuente prioritaria para apariencia visual actualizada.
3. Soporte oficial, modo foto: https://support.cdprojektred.com/es/witcher-3/pc/gameplay/issue/2272/modo-foto (capturas directas del juego como fuente visual primaria cuando el material de prensa no cubra una escena).

**Criterio de evidencia:** contrastar primero con captura oficial de la versión pertinente, después con materiales oficiales adicionales, y usar guías comunitarias solo para precisar escenas, variantes y decisiones. Registrar URL concreta por folio, no una fuente genérica para aprobar todas las imágenes. Estas fuentes han sido localizadas, pero **no** constituyen cotejo visual individual ni aprobación de ilustraciones.


## Corrección de hallazgo técnico tras lectura íntegra del maquetador
**Rectificación:** el supuesto bloqueo general por ausencia de fondos no describe correctamente la lógica de exclusión existente. El script `tmp/pdfs/maquetar-guia-ilustrada.py`, en sus líneas 465–470, **sí carga** `pendiente-revision/fondos-excluidos.json` y cambia a `None` los fondos coincidentes **después de construir el listado de páginas y antes de pintarlas**. El chequeo `unmapped` (líneas 158–164) se ejecuta antes de esa exclusión, de modo que los fondos registrados siguen existiendo para validar las asignaciones. No hace falta modificar ese chequeo para excluir rutas ya incluidas en el JSON.

**Limitación real:** la exclusión se hace por **ruta de archivo**, no por folio. Si una imagen se reutiliza en varias páginas, se elimina en todas; para retirar un solo uso habría que añadir una exclusión selectiva o desdoblar la asignación. Además, `retrato-validado.json` apunta a `edicion-blanca/pendiente-revision/referencias/retrato-brujos-aliados-kaer-morhen.jpg`; es preciso verificar si **esa ruta exacta** está incluida en `fondos-excluidos.json`, y no asumirlo por estar en el directorio de referencias. No se declara ningún PDF recompilado en esta pasada.

La afirmación anterior del documento de que el maquetador no admite exclusiones debe considerarse **superada por esta comprobación del código**.


## Verificación puntual de exclusión canónica — retrato de página 2
Se ha leído el JSON efectivo `edicion-blanca/pendiente-revision/fondos-excluidos.json`: contiene **55 rutas** y **sí incluye exactamente** `edicion-blanca/pendiente-revision/referencias/retrato-brujos-aliados-kaer-morhen.jpg`, la imagen apuntada por `retrato-validado.json`. En `maquetar-guia-ilustrada.py` las rutas excluidas se transforman en `None` antes de pintar el PDF. **Conclusión comprobada a nivel de código:** la composición provisional de la página 2 está configurada para no imprimirse, a pesar de continuar registrada como ruta del retrato. No confundir este resultado con la comprobación física del PDF más reciente: aún debe recompilarse y examinarse.

**Estado canónico del retrato:** rechazado por composición (montaje de fichas, no fotografía colectiva), no aprobado como ilustración. El criterio de los 17 personajes y su equipo permanece vigente. No se ha generado ni insertado una sustitución nueva en esta pasada.


## Cuarta pasada — resolver prioridades reales de fondos principales
Al cruzar el registro prioritario `principales-fondos-completos.json` con `ilustraciones.json`, se detectó que **las imágenes efectivas de los folios 6 y 8 no son las indicadas por el mapa genérico**, porque el maquetador sobrescribe las claves con el registro de fondos principales:
- Folio **6** (origen 18): fondo efectivo `edicion-blanca/color/prologo-kaer-morhen-tronco-suspendido.png`, no `prologo-kaer-morhen-pendulo.png`. La ficha describe un tronco suspendido y soportes de madera separados; todavía pide cotejar equipo y escena.
- Folio **8** (origen 22): fondo efectivo `edicion-blanca/color/huerto-blanco-grifo-senuelo-artificial.png`, no `renovada-mision-022-senuelo-folio.png`. La ficha declara señuelo artificial de piel cosida, paja y patas de madera; todavía pide cotejar ballesta y equipo.
- Folio **9** (origen 23): `edicion-blanca/color/renovada-mision-023-geralt-vesemir.png`; escena de taberna aún provisional y pendiente de comprobación de atuendos y acabado fotográfico.
- Folio **7** (origen 21): `edicion-blanca/color/mision-021-camino-paisaje-corregido-20261209.png`; ficha documenta corrección de pelaje de Sardinilla y paisaje, sin aprobación del equipo.

**Corrección del registro anterior:** las rutas de 6 y 8 anotadas en la tercera pasada eran rutas genéricas sobrescritas, no los fondos efectivos. No se debe generar una propuesta basándose en una imagen que el PDF ya no usa. Tampoco se deben excluir los fondos efectivos 6 y 8 por defectos de versiones antiguas sin inspeccionar primero las revisiones nuevas.

Este paso identifica archivos reales y evita falsas sustituciones; no constituye validación visual canónica.


## Reintento de consulta en Internet: referencias contrastadas
Se ha recuperado el acceso a fuentes:
- Oficial CD PROJEKT RED: https://www.thewitcher.com/us/en/witcher3 — personajes, mundo y equipamiento; https://press.cdprojektred.com/en/160/848 — capturas oficiales de Remastered, incluidos Kaer Morhen, Geralt y Ciri.
- Entrenamiento en Kaer Morhen (fuente complementaria, no oficial): https://witcher.fandom.com/wiki/Kaer_Morhen_training_equipment — péndulo con pinchos, postes separados, entrenamiento de equilibrio y Ciri con los ojos vendados. **Folio 6:** verificar que la escena ilustra el aparato y no un tronco genérico; no aprobar sin inspección de la imagen efectiva.
- «La bestia de Huerto Blanco» (guía complementaria): https://www.gamerguides.com/the-witcher-3-wild-hunt/guide/walkthrough/white-orchard/the-beast-of-white-orchard/now-its-time-to-chec — señuelo de oveja preparado por Vesemir con espino cerval y ballesta entregada a Geralt antes de combatir al grifo. **Folio 8:** cotejar materiales del señuelo, ballesta y momento narrativo; no aprobar sin inspección de la imagen efectiva.

Estas comprobaciones confirman **requisitos de canon narrativo**, no una aprobación visual ni la existencia de nuevas ilustraciones generadas.


## Inspección visual REAL de archivos binarios — folios 6 y 8
Se ha descubierto y utilizado `fetch_file(encoding="base64")` para recuperar y visualizar los PNG del repositorio, no solo sus fichas de metadatos.

- **Folio 6** — `edicion-blanca/color/prologo-kaer-morhen-tronco-suspendido.png`: imagen inspeccionada. Ciri aparece vendada, con espada, apoyada en dos postes; Geralt está agachado y Vesemir detrás. A su derecha hay un tronco horizontal colgante de dos cuerdas. **Estado: inspeccionado, pendiente de validación canónica fina** (proporciones, atuendos, mecanismo exacto de entrenamiento y momento narrativo). No se afirma aprobación.
- **Folio 8** — `edicion-blanca/color/huerto-blanco-grifo-senuelo-artificial.png`: imagen inspeccionada. Geralt sostiene una ballesta; Vesemir aparece al otro lado del señuelo, oveja artificial de lana cosida y patas de madera; un grifo se abalanza sobre el señuelo. **Estado: inspeccionado, pendiente de validación canónica fina** (anatomía exacta del grifo, atuendos, ballesta y correspondencia con la secuencia). No se afirma aprobación.

Esta es la primera recuperación efectiva de los archivos de imagen y su inspección visual en esta fase. No hay sustituciones nuevas generadas ni PDF recompilado.
