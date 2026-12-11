# The Witcher 3 · El diario de Geralt

Guía ilustrada en español para el juego base, *Hearts of Stone* y *Blood and Wine*. Las hojas de misión resumen los acontecimientos y presentan las decisiones con sus consecuencias. El glosario reúne 146 fichas de personajes y un bestiario de 131 fichas en 11 familias.

## Descargar la guía ilustrada

- [Compilaciones de la guía ilustrada](https://github.com/cabrerajimenezfranciscojose-maker/guia-the-witcher-3/actions/workflows/guia-ilustrada.yml). Abre la ejecución correcta más reciente y descarga `guia-the-witcher-3-ilustrada` en **Artifacts**. El ZIP contiene el PDF.

## Criterios editoriales y visuales vigentes

La especificación consolidada y prevalente está en [criterio-ilustraciones-guia.md](criterio-ilustraciones-guia.md), que también establece las reglas de texto, tipografías, ornamentación y página 9 aprobada. En caso de contradicción, prevalece ese documento. La narración debe ser en primera persona por Geralt y la guía se organiza en [9 partes y 72 capítulos](edicion-blanca/estructura-editorial.json). La página 4 enlaza las partes y el índice detallado al final, con los folios calculados al compilar. El [maquetador activo](tmp/pdfs/maquetar-guia-ilustrada.py) lee la [configuración tipográfica](edicion-blanca/tipografia-unificada.json): Cinzel (24/18/14/9 pt), Libre Baskerville (11,5/10 pt), texto rojo vivo con contorno blanco fino, títulos centrados y [ornamento original de cabeza de lobo](edicion-blanca/maquetacion/ornamento-cabecera.png), sin espadas. El pie contiene únicamente el folio.

## Criterio para las ilustraciones

- Cotejar cada ilustración de misión con una referencia visual de la escena correspondiente en The Witcher 3. Representar el momento descrito en la página, con el escenario, los personajes, el equipo y los objetos relevantes tal como aparecen en el juego. Incluir a Geralt de Rivia siempre que su presencia sea posible y coherente con el momento del juego. Si la página describe una acción de Geralt, mostrarlo realizándola junto a los objetos o las pistas relevantes. Incluir también a Ciri cuando participe en la escena.
- El entorno debe alcanzar el mismo realismo fotográfico y nivel de detalle que los personajes: arquitectura, paisaje, vegetación, objetos, materiales, iluminación y atmósfera fieles a la localización del videojuego, sin fondos genéricos ni pictóricos.
- Todas las páginas de la guía, salvo las del atlas y la parte de sistemas y mecánicas, deben llevar una ilustración fotorrealista en alta definición y fiel al contenido de la página.
- En todas las ilustraciones, las armaduras y armas de Geralt y de cualquier otro personaje deben ser canónicas del juego.
- Las armas deben conservar el tamaño y las proporciones que tienen en el juego, en relación con el personaje que las usa y con la escala y perspectiva de la escena. Las espadas deben representarse a su tamaño real, sin acortar sus hojas ni reducirlas a miniaturas.
- Mostrar la ilustración a toda página. Colocar el texto y el número de página directamente sobre la imagen. Mantener el color base de los títulos, encabezados, texto y folios, sin aclararlos según el fondo. La ilustración tampoco lleva difuminados, aclarados, velos (incluido el velo crema) ni recuadros detrás del texto. La legibilidad del texto superpuesto queda fuera de la evaluación de la ilustración.
- Conservar la saturación al 100 % y aplicar una opacidad uniforme del 80 % a todas las ilustraciones, incluida la portada y la página 9 aprobada. La portada se incluye en la revisión.
- Cuando la escena corresponda al punto de vista de Ciri, respetar su protagonismo. En las fichas individuales, la figura principal es el personaje o la criatura de la ficha.
- En las ilustraciones de las Escuelas del Brujo, Geralt debe aparecer de frente, con la armadura de mayor nivel disponible de la escuela que se describe en la página y las dos espadas características de esa escuela envainadas en la espalda. Si la escuela cuenta con ballesta, Geralt debe sostenerla en la mano derecha. Si la escuela carece de ballesta, Geralt debe aparecer con las manos vacías y únicamente las dos espadas como armas.
- En el glosario, cada personaje y cada criatura del bestiario tiene su propia página y debe aparecer de frente, con una pose libre y una apariencia fiel al juego. La ilustración debe ser fotorrealista y en alta definición.
- El retrato de la página 2 reúne a Geralt de Rivia, Ciri y todos los aliados de la batalla de Kaer Morhen, tanto los que participan siempre como los que se incorporan según las decisiones del jugador. Las armas y armaduras visibles deben ser canónicas. Ciri aparece como aprendiz, con una sola espada y sin medallón de ninguna Escuela del Brujo. Todos los personajes deben estar reunidos y posar juntos en Kaer Morhen como si les estuvieran tomando una fotografía de grupo real: mirando a la cámara, con posturas naturales, una composición conjunta coherente y sin personajes ocultos ni duplicados. El entorno de la fortaleza debe ser reconocible y alcanzar el mismo fotorrealismo y nivel de detalle que los personajes; no es necesario situarlos junto a las puertas. No utilizar un montaje de retratos individuales. Verificar individualmente a los 17 personajes con referencias de sus modelos en The Witcher 3: cada uno debe llevar su propio atuendo, armadura, armas y accesorios canónicos, correspondientes al momento de la defensa de Kaer Morhen. Respetar materiales, colores, diseños, número de armas, vainas, empuñaduras y proporciones; no intercambiar equipos, inventar piezas ni añadir armas a quienes no las portan en ese momento. Los brujos equipados llevan sus dos espadas de acero y plata y sus vainas; Ciri lleva una sola espada y ningún medallón de brujo.

## Revisión visual del glosario y el bestiario

Las 146 fichas de personajes y las 131 de criaturas tienen una página individual y un archivo de ilustración distinto. La revisión de la pose frontal y de la fidelidad al juego sigue en curso.

| Ficha revisada | Comprobación pendiente o corrección necesaria |
| --- | --- |
| Geralt de Rivia | Girar el rostro hacia el lector. El encuadre tampoco permite comprobar la longitud completa de las espadas. |
| Cirilla «Ciri» | La mirada va hacia el lector, pero el cuerpo está girado. Ajustar el encuadre frontal y revisar el equipo. |
| Katakan | Sustituir la vista lateral agachada por una vista frontal. Cotejar la silueta y los rasgos de murciélago con el diseño del juego. [Entrada del bestiario](https://witcher.fandom.com/wiki/Katakan) |
| Alghul | Sustituir el hocico y la silueta caninos por la anatomía humanoide del modelo del juego y conservar las espinas dorsales. El generador bloqueó la propuesta de sustitución. [Entrada del bestiario](https://orcz.com/Witcher_3%3A_Alghoul) |

## Propuestas pendientes de revisión por Soporte

El generador bloqueó las siguientes propuestas durante la revisión de la imagen. Se conserva la descripción para retomar la generación cuando se aclare el bloqueo. Los fondos provisionales siguen asignados en la guía.

| Entrada | Composición pendiente | Referencia del videojuego | ID de solicitud |
| --- | --- | --- | --- |
| 383 · Guerras del Vino | Geralt examina la carta del sabotaje junto a los plantones de arquespora en el almacén oculto. | [Secuencia de la misión](https://www.youtube.com/watch?v=_IpF6AaEe6c) | `b71557ea-6b16-402d-93cd-a767751851c9` |
| 397 · Ventajas de ser un recluso | Geralt, con camisa y pantalones de preso y sin armas, guarda el martillo y el cincel detrás del ladrillo suelto. | [Capturas de la misión](https://mmo4ever.com/witcher/blood-and-wine/the-perks-of-being-a-jailbird/) | `1d845742-3aac-4be2-ab3a-baddf74568d2` |
| 766 · El anfiteatro | Geralt enciende una de las velas del recorrido en el anfiteatro en ruinas, de cuerpo entero y con las espadas envainadas. | [Capturas de la misión](https://mmo4ever.com/witcher/blood-and-wine/but-other-than-that-how-did-you-enjoy-the-play/) | `b543af5f-d148-40af-99f6-9701944c56a3` |
| 767 · Un jardinero infiel | Geralt se agacha junto al cofre recién descubierto entre los barriles y la leña de la tonelería. | [Secuencia de la misión](https://www.youtube.com/watch?v=EUVY2EpctZE) | `15ca99bb-76cc-434b-bc39-818d776a7edb` |
| 768 · Escapismo aplicado | Geralt bucea hacia el cofre dentro de la cámara élfica sumergida, con el equipo del juego. | [Secuencia de la misión](https://www.youtube.com/watch?v=PZcabvSYjSo) | `80966b5a-d835-444a-a2af-867578c7916f` |
| 765 · Las cuitas del joven François | Geralt recupera las joyas enterradas al pie de la estatua en la finca Cutterin. | [Secuencia de la misión](https://www.rpguides.de/the-witcher-3/quests/die-leiden-des-jungen-francois-the-suffering-of-young-francois.htm) | `7a1f14a3-62c2-4005-917c-33fa9db68185` |
| 770 · Esperando a Goe y Doh | Geralt se sumerge en el Sansretour para recuperar el cofre junto a la embarcación partida. | [Capturas de la misión](https://mmo4ever.com/witcher/blood-and-wine/waiting-for-goe-and-doh/) | `efa1f13a-69fc-4ee2-93ca-27a493834ca8` |
| Bestiario · Katakan | Ejemplar frontal y de cuerpo entero, con orejas puntiagudas, hocico de murciélago, melena y garras alargadas. | [Modelo del bestiario](https://www.gamerguides.com/the-witcher-3-wild-hunt/database/enemy/vampires/katakans) | `4e314169-ba5d-4bcd-8105-3fe08cb9b433` |
| Bestiario · Alghul | Ejemplar frontal de cuerpo entero, agazapado sobre las cuatro extremidades, con cabeza humanoide y espinas dorsales conservadas. | [Captura del bestiario](https://orcz.com/Witcher_3%3A_Alghoul) | `a8f99023-7e2c-41c0-843b-9874adc5237f` |
| Gwynt · Balista | Balista de madera de los Reinos del Norte, completa y a toda página. El generador rechazó la solicitud. | [Carta del videojuego](https://br.millenium.gg/guias/13224.html?page=3) | `46579dab-ee6f-4721-8ee7-10ae332044da` |
| Gwynt · Fuerza de defensa bovina | Chort de cuerpo entero, con cornamenta y anatomía cotejadas con la carta. El generador bloqueó la imagen. | [Carta del videojuego](https://witcher.fandom.com/wiki/Bovine_Defense_Force) | `d2e47760-5f5b-4d60-be40-b7a30c4521a1` |
| Gwynt · Ingeniero de asedio | Ingeniero nilfgaardiano con capucha oscura y capas de cuero, junto a la estructura de madera del puesto de trabajo. | [Carta del videojuego](https://www.gamerguides.com/the-witcher-3-wild-hunt/database/gwent/unit-cards-2/siege-engineer) | `fa7387ac-23ff-4cda-bb01-f76f75211033` |


### Ilustraciones nuevas de Toussaint pendientes

Estas seis páginas conservan el fondo publicado mientras se prepara una escena nueva con Geralt realizando la acción que narra. Las propuestas desde cero tampoco produjeron archivos. El 10 de diciembre de 2026, Codex devolvió `moderation_blocked` durante la revisión de la imagen de salida en los dos intentos por escena.

| Entrada | Acción que debe mostrar la escena | Edición de prueba | Generación desde cero |
| --- | --- | --- | --- |
| 759 · Las últimas fechorías de la banda de Selina | Abrir con la llave el cofre del nicho nordeste en las catacumbas de Beauclair. | `cb9aafe9-ca7a-4ab2-91d4-c8f4d5234dc3` | `a897ae08-c0f7-4a17-b15c-026d519a37be` |
| 760 · What Was This About Again? | Abrir el cofre al final del pasadizo elevado de la cueva inundada. | `f6d2e535-0dd7-4182-8e38-ad21f03030ae` | `f692bd1b-22b9-4054-abc9-5711280dd1a9` |
| 762 · La vuelta al mundo en… ocho días | Recuperar el cofre sumergido detrás del carro encallado al este de Coronata. | `e4f23062-a44a-47f0-8606-46a48e31256b` | `a7bc398a-d3f5-4513-b4a1-809441114fa3` |
| 764 · El experimento de la prisión de Toussaint | Abrir el cofre entre cajas y escombros en el sector sudeste de Bastoy. | `13ea6be3-8895-465c-a2c4-a1d8ef4e3540` | `acd4e1f0-d8bc-4eaf-92f6-8c6084092916` |
| 765 · Las cuitas del joven François | Desenterrar las joyas al pie de la estatua de la finca Cutterin. | `3968558e-e513-456d-97b1-83d91310ffa1` | `9755953c-3875-45e6-9f1b-a819f52700e5` |
| 770 · Esperando a Goe y Doh | Abrir el cofre junto al barco partido bajo el agua. | `fa4186d5-1e98-48a4-8818-d49a1fe748e6` | `dbaab726-05d9-44b1-98a7-29ba4c26dcbb` |

## Archivos de la guía

- [Texto de las misiones y fichas](edicion-blanca/contenido-maquetado.json)
- [Decisiones y consecuencias](edicion-blanca/recuadros-decisiones.json)
- [Maquetador ilustrado](tmp/pdfs/maquetar-guia-ilustrada.py)

- [Revisión de las diez primeras páginas físicas (9 de diciembre de 2026)](edicion-blanca/revision-primeras-10-paginas.md)
