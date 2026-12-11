# Revisión de las diez primeras páginas físicas — 9 de diciembre de 2026

Se revisó la salida ilustrada A4, incluida la portada, con los criterios vigentes: saturación del 100 %, opacidad del 80 % en todas las páginas ilustradas, fondo a página completa, detalle fotográfico del entorno y personajes, tipografía y ornamento originales. Se compararon las imágenes vigentes y las alternativas disponibles en el repositorio. La prueba PDF de este alcance no altera la paginación del resto de la guía.

| Página | Resultado y cambios |
| --- | --- |
| 1 — Portada | Añadido el subtítulo «El diario de Geralt» en el maquetador con los criterios tipográficos establecidos. Se mantiene la imagen original y su opacidad uniforme; la sustitución fotográfica sigue pendiente. |
| 2 — Retrato | La imagen actual es un montaje de retratos, no una fotografía de grupo. El criterio exige los 17 aliados previstos, cada uno con sus rasgos, atuendo y armas canónicos, posando juntos ante la cámara en Kaer Morhen; Ciri con una espada y sin medallón. Las versiones antiguas examinadas no satisfacen ese conjunto de condiciones. Se conserva provisionalmente la imagen existente, sin convalidarla. |
| 3 — Relato | Fondo sustituido por un pergamino marrón con textura fotográfica uniforme, sin título ni decoración que obstaculice el texto. |
| 4 — Índice | Se conserva su fondo detallado y los destinos reales del índice. La versión maquetada contiene siete secciones; la estructura editorial de nueve secciones y 72 capítulos no está completa en el PDF actual y requiere una revisión global independiente. |
| 5 — Apertura de misiones principales | Sustitución del fondo por una fotografía de una mesa de mapas en una estancia de piedra, detallada de borde a borde, sin huecos reservados. |
| 6 — Kaer Morhen | Ampliado el relato en primera persona y los pasos del prólogo. Pendiente corregir la ilustración del entrenamiento y sus accesorios. |
| 7 — Lila y grosellas | Ampliado el recorrido, los diálogos y las decisiones; pendiente mejorar la composición fotográfica del entorno, que deja demasiado cielo. |
| 8 — La bestia de Huerto Blanco | Ampliados rastreo, preparación, señuelo de oveja, ballesta, combate y trofeo. Pendiente corregir visualmente el señuelo y el acabado fotográfico. |
| 9 — El incidente de Huerto Blanco | Precisado el enfrentamiento en la taberna y la separación de Vesemir antes del viaje a Wyzima. Pendiente sustitución fotográfica de la escena. |
| 10 — Audiencia imperial | Precisada la simulación de decisiones, el saludo, la conversación con el emperador y la búsqueda de Ciri. Se conserva el fondo existente de la audiencia. |

## Imágenes pendientes de sustitución

El generador integrado rechazó las propuestas de las páginas 1, 2, 6, 7, 8 y 9. No se declaran validadas ni se rebaja el criterio para adaptarlo a las imágenes provisionales. Las páginas 3 y 5 sí cuentan con fondos nuevos. 

## Comprobaciones

- Compilación de las diez páginas físicas con los fondos reales, incluidos los dos nuevos.
- Conservación del formato A4, de la saturación y opacidad uniformes, las familias Cinzel y Libre Baskerville, el subrayado ornamental original y la numeración de pie.
- Revisión de las instrucciones de las primeras misiones y de las condiciones de la simulación de decisiones. No se inventan capítulos o destinos que aún no estén incorporados a la edición.

Fuentes de contraste: [Kaer Morhen](https://witcher.tools/witcher-3/quests/kaer-morhen), [guía de The Witcher 3 en Gamepressure](https://www.gamepressure.com/thewitcher3/), [guía de The Witcher 3 en Gamer Guides](https://www.gamerguides.com/the-witcher-3-wild-hunt).

## Plan de corrección y criterios de aceptación (revisión activa)

La revisión documental no equivale a aprobar las imágenes ni a dar por corregido el PDF. Aplicar los cambios sobre los archivos fuente y recompilar para comprobar cada página física, incluida la portada.

1. **Página 1:** conservar logotipo y composición; reemplazar solo cuando exista una portada de realismo fotográfico estricto, sin cambiar el subtítulo «El diario de Geralt» ni el tratamiento uniforme de fondo.
2. **Página 2:** reemplazar la cuadrícula de retratos por **una sola escena fotográfica colectiva** de los 17 personajes registrados en `retrato-validado.json`, posando juntos y mirando a cámara en una zona reconocible de Kaer Morhen. Verificar uno a uno rostro, atuendo, armas, vainas y accesorios; Ciri con una espada y sin medallón. No ocultar personajes ni añadir rótulos.
3. **Página 3:** conservar el pergamino fotográfico marrón y el relato sin título; comprobar legibilidad y bordes completos.
4. **Página 4:** contrastar el índice impreso con el índice editorial de nueve partes y 72 capítulos. No inventar destinos ni alterar solo los rótulos: la corrección exige ajustar estructura y paginación real del documento completo.
5. **Página 5:** comprobar que la mesa cartográfica de piedra ocupa todo el A4 sin franjas ni áreas artificialmente vacías.
6. **Página 6:** sustituir la imagen del entrenamiento por una escena fiel a Kaer Morhen, con equipo y accesorios correctos; mantener el relato en primera persona.
7. **Página 7:** sustituir la composición con exceso de cielo por una escena fotográfica equilibrada y geográficamente coherente con el trayecto de «Lila y grosellas».
8. **Página 8:** corregir el señuelo de oveja y el resto de elementos del encuentro con el grifo, respetando el orden narrativo y el equipo del juego.
9. **Página 9:** sustituir la escena de la taberna solo por una versión fotográfica canónica; conservar el folio «9» como único elemento del pie, sin línea ni leyenda.
10. **Página 10:** conservar la escena de audiencia mientras supere la inspección de fidelidad y legibilidad; verificar decisiones y continuidad narrativa.

**Validación obligatoria antes de cerrar:** A4 vertical a sangre, saturación 100 %, opacidad uniforme de fondos 80 % (portada incluida), Cinzel y Libre Baskerville con tamaños configurados, rojo #FF0000 y contorno blanco, ornamento original reducido al 60 % y líneas hasta los extremos del título, pie solo con folio; examen visual del PDF compilado y contraste del contenido de las misiones. Registrar expresamente cualquier imagen provisional como **pendiente**, nunca como aprobada.

## Segunda revisión — compilación 201 (680128f)

Se inspeccionaron las diez páginas físicas de la salida real de GitHub Actions, confirmando el orden de páginas y la presencia de los fondos. Cambios del código fuente:

| Página | Corrección o estado |
| --- | --- |
| 1 | Se unificaron los metadatos de portada y el subtítulo real de la maqueta; el maquetador lee el título inferior directamente de la especificación. Se conserva la portada original. Pendiente acabado fotográfico estricto. |
| 2 | Montaje provisional conservado por acuerdo, pendiente de montaje manual. Se corrigió su título en el registro y se aisló el recorte de emergencia para que no se aplique a una futura fotografía colectiva. |
| 3 | Pergamino marrón a sangre y relato sin título; se conserva. |
| 4 | Índice actual de siete secciones: no equivale al índice editorial aprobado de nueve partes y 72 capítulos. Pendiente reestructuración global, fuera del alcance de estas diez páginas. |
| 5 | Fondo cartográfico ya sustituido; inspección confirma composición llena de borde a borde. Se conserva. |
| 6 | Tutorial ampliado: técnicas, cinco señales, bombas y fijación de objetivo. La ilustración del péndulo sigue provisional. |
| 7 | Nuevo fondo de paisaje detallado, con cielo reducido y camino, huertos y aldea protagonistas. Imagen provisional mejorada; pendiente contrastar el equipo de ambos jinetes. Se precisan las interacciones con Bram y los viajeros. |
| 8 | Se precisan las consecuencias de aceptar o rechazar el pago; la fotografía del señuelo de oveja sigue pendiente. |
| 9 | Advertencia de encargos perdibles antes de partir; se conserva la composición y el folio. Pendiente mejora fotográfica de la escena. |
| 10 | Se amplía la simulación con los cinco temas de las preguntas y la preparación del saludo. Fondo conservado; pendiente contraste individual de equipo y entorno. |

Fuentes del contraste textual: [Prólogo](https://www.witcher.tools/quests/kaer-morhen), [Lila y grosellas](https://www.witcher.tools/quests/lilac-and-gooseberries), [La bestia de Huerto Blanco](https://www.gamerguides.com/the-witcher-3-wild-hunt/guide/walkthrough/white-orchard/the-beast-of-white-orchard/battling-the-beast), [En el lecho de muerte](https://www.witcher.tools/quests/on-deaths-bed), [Audiencia imperial](https://www.witcher.tools/quests/imperial-audience). Las fuentes discrepan en la cifra exacta de recompensa del capitán; no se agrega una cifra sin verificación en el juego.

La nueva compilación ha de comprobarse para confirmar que los textos caben y que los folios físicos se mantienen; las imágenes pendientes no se declaran validadas.

## Revisión de portada, prólogo y señuelo — 11 de diciembre de 2026

- **Página 1.** Se recupera la mesa alta con patas largas y se revisa el aspecto fotográfico de la madera, la piedra y la luz. El logotipo y el subtítulo se superponen en el maquetador.
- **Página 6.** El fondo del prólogo muestra un tronco suspendido y apoyos verticales de madera para el entrenamiento de equilibrio. Queda pendiente el contraste del equipo. [Referencia de la escena](https://www.youtube.com/watch?v=v_3OCNJS4S0)
- **Página 8.** El señuelo está representado como un armazón de madera cubierto de piel cosida y paja. Queda pendiente el contraste de la ballesta y el resto del equipo.
- **Página 2.** Sigue pendiente una fotografía colectiva que cumpla el listado de personajes y el equipo. La revisión de fidelidad de las ilustraciones restantes sigue abierta.

### Segunda revisión de la portada

Se rehízo la escena completa con acabado fotográfico y luz natural. Se mantiene la mesa alta con patas largas, el libro, el candelabro y las dos espadas, junto al arco y la figura de espaldas. Se conservan el logotipo y el subtítulo maquetados. La nueva interpretación simplifica el estandarte y altera detalles del vestuario y las guardas, que quedan pendientes de cotejo.

### Ajuste de Geralt en la portada

Se ajustó la figura de espaldas sobre el fondo fotográfico de la portada. La melena blanca larga y semirrecogida y las capas de cuero, malla y mangas claras se tomaron de la portada anterior de la guía. Se conservó la composición de mesa alta y el tratamiento del fondo.

### Montaje de las espadas en la portada

Se recuperaron las dos espadas de la portada anterior mediante recorte y montaje manual. Se ajustaron su inclinación y las sombras de contacto con la mesa y las losas. La espada de plata queda a la izquierda y la de acero a la derecha.

Se pulieron las uniones del montaje y se completó el recorte de las dos guardas. Los brazos de la guarda de plata se ajustaron simétricamente respecto al eje de la hoja.

Se revisó de nuevo el montaje de las espadas con las fotografías de las réplicas. Las guardas y empuñaduras proceden de las referencias archivadas de [plata](referencias/geralt-plata-oficial.png) y [acero](referencias/geralt-acero-oficial.png). Se ajustaron la perspectiva, la iluminación y las sombras para integrarlas en la escena.
