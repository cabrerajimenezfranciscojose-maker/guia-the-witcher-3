# The Witcher 3 · El diario de Geralt

Guía ilustrada en español para el juego base, *Hearts of Stone* y *Blood and Wine*. Las hojas de misión resumen los acontecimientos y presentan las decisiones con sus consecuencias. El glosario reúne 146 fichas de personajes y un bestiario de 131 fichas en 11 familias.

## Descargar la guía ilustrada

- [Compilaciones de la guía ilustrada](https://github.com/cabrerajimenezfranciscojose-maker/guia-the-witcher-3/actions/workflows/guia-ilustrada.yml). Abre la ejecución correcta más reciente y descarga `guia-the-witcher-3-ilustrada` en **Artifacts**. El ZIP contiene el PDF.

## Criterio para las ilustraciones

- Cotejar cada ilustración de misión con una referencia visual de la escena correspondiente en The Witcher 3. Representar el momento descrito en la página, con el escenario, los personajes, el equipo y los objetos relevantes tal como aparecen en el juego. Incluir a Geralt de Rivia siempre que su presencia sea posible y coherente con el momento del juego. Si la página describe una acción de Geralt, mostrarlo realizándola junto a los objetos o las pistas relevantes. Incluir también a Ciri cuando participe en la escena.
- Todas las páginas de la guía, salvo las del atlas, deben llevar una ilustración fotorrealista en alta definición y fiel al contenido de la página.
- En todas las ilustraciones, las armaduras y armas de Geralt y de cualquier otro personaje deben ser canónicas del juego.
- Las armas deben conservar el tamaño y las proporciones que tienen en el juego, en relación con el personaje que las usa y con la escala y perspectiva de la escena. Las espadas deben representarse a su tamaño real, sin acortar sus hojas ni reducirlas a miniaturas.
- Mostrar la ilustración a toda página. Colocar el texto y el número de página directamente sobre la imagen. Mantener el color base de los títulos, encabezados, texto y folios, sin aclararlos según el fondo. La ilustración tampoco lleva difuminados, aclarados, velos ni recuadros detrás del texto. La legibilidad del texto superpuesto queda fuera de la evaluación de la ilustración.
- Aplicar en el maquetador una saturación del 70 % respecto a la imagen original.
- Cuando la escena corresponda al punto de vista de Ciri, respetar su protagonismo. En las fichas individuales, la figura principal es el personaje o la criatura de la ficha.
- En las ilustraciones de las Escuelas del Brujo, Geralt debe aparecer de frente, con la armadura de mayor nivel disponible de la escuela que se describe en la página y las dos espadas características de esa escuela envainadas en la espalda. Si la escuela cuenta con ballesta, Geralt debe sostenerla en la mano derecha. Si la escuela carece de ballesta, Geralt debe aparecer con las manos vacías y únicamente las dos espadas como armas.
- En el glosario, cada personaje y cada criatura del bestiario tiene su propia página y debe aparecer de frente, con una pose libre y una apariencia fiel al juego. La ilustración debe ser fotorrealista y en alta definición.
- El retrato de la página 2 reúne a Geralt de Rivia, Ciri y todos los aliados de la batalla de Kaer Morhen, tanto los que participan siempre como los que se incorporan según las decisiones del jugador. Las armas y armaduras visibles deben ser canónicas. Ciri aparece como aprendiz, con una sola espada y sin medallón de ninguna Escuela del Brujo.

## Revisión visual del glosario y el bestiario

Las 146 fichas de personajes y las 131 de criaturas tienen una página individual y un archivo de ilustración distinto. La revisión de la pose frontal y de la fidelidad al juego sigue en curso.

| Ficha revisada | Comprobación pendiente o corrección necesaria |
| --- | --- |
| Geralt de Rivia | Girar el rostro hacia el lector. El encuadre tampoco permite comprobar la longitud completa de las espadas. |
| Cirilla «Ciri» | La mirada va hacia el lector, pero el cuerpo está girado. Ajustar el encuadre frontal y revisar el equipo. |
| Katakan | Sustituir la vista lateral agachada por una vista frontal. Cotejar la silueta y los rasgos de murciélago con el diseño del juego. [Entrada del bestiario](https://witcher.fandom.com/wiki/Katakan) |
| Basilisco | Orientar la cabeza hacia el lector y revisar el encuadre de las alas. Usar la entrada del basilisco de la tercera entrega como referencia para distinguirlo del gallotriz. [Entrada del bestiario](https://witcher-games.fandom.com/wiki/Basilisk_%28creature%29#In_The_Witcher_3:_Wild_Hunt) |

## Archivos de la guía

- [Texto de las misiones y fichas](edicion-blanca/contenido-maquetado.json)
- [Decisiones y consecuencias](edicion-blanca/recuadros-decisiones.json)
- [Maquetador ilustrado](tmp/pdfs/maquetar-guia-ilustrada.py)
