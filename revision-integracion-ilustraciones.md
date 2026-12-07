# Comprobación de ilustraciones frente a main

Fecha de revisión: 2026-12-08.

- Base de revisión: commit de main `7227c46d904db81b065f79c261d3d6240b845f17`.
- Rama anterior: `ilustraciones/insectoides-y-malditos`, commit `424b7ba1d925c19ae230116bca10ab6add0343fc`.
- Copia de seguridad: `respaldo/ilustraciones-antes-de-resolver-pr2`.
- Se verificaron las 507 referencias de `edicion-blanca/ilustraciones-glosario.json` de main contra su árbol Git: **0 rutas ausentes**.
- Todos los archivos de imagen en `edicion-blanca/color/` de la rama anterior están presentes por ruta en main; existen diferencias de contenido, que no justifican sobrescribirlos sin validación visual.
- `criterio-ilustraciones-guia.md` en main ya establece saturación del **70 %**, aplicada una sola vez por el maquetador al renderizar el PDF.
- No se han sustituido imágenes ni se ha validado la generación del PDF. No dar por resuelto el PR 2 hasta revisar las diferencias de versiones y ejecutar la maquetación.

## Próximos controles

1. Comparar visualmente las imágenes que difieren con sus versiones en main.
2. Comprobar los mapeos de páginas y fondos principales, además del catálogo del glosario.
3. Ejecutar el maquetador y revisar el PDF, en particular páginas con imágenes renovadas.
4. Integrar únicamente las correcciones justificadas a main mediante revisión.

## Comprobación adicional de diferencias y rutas

- Comparación por SHA entre el árbol de main y el de la rama antigua: **326 imágenes con contenido distinto** (34 de glosario, 274 de páginas, 16 escenas renovadas y 2 imágenes adicionales). Las diferencias de tamaño o SHA no determinan por sí solas cuál versión es visualmente correcta.
- Comprobadas las **822** rutas de `edicion-blanca/ilustraciones.json`: 0 ausentes.
- Comprobadas las **139** rutas de `edicion-blanca/principales-fondos-completos.json`: 0 ausentes.
- Comprobada la ruta de `edicion-blanca/retrato-validado.json`: existe.
- Total de referencias comprobadas en estos catálogos y el glosario: **1.469**, todas con archivos existentes (no implica 1.469 archivos distintos).
- Inspección estática del maquetador: `ImageEnhance.Color(raster).enhance(0.70)` aplica saturación 70 % al renderizado; no equivale a ejecutar ni validar visualmente el PDF.
- **Decisión provisional:** conservar las imágenes actuales de main y no fusionar a ciegas la rama antigua.

## Criterios obligatorios para evaluar las 326 diferencias

Fuente normativa: [criterio-ilustraciones-guia.md](criterio-ilustraciones-guia.md) de `main`. **No validar ninguna ilustración por saturación o existencia del archivo solamente.** Para cada par de versiones se comprobará:

1. **Fidelidad documental al videojuego y al texto**: escena, misión, localización, personajes, criaturas, rasgos y objetos pertinentes. Contrastar con referencias del juego y la ficha de la guía.
2. **Fotorrealismo y definición**: iluminación, anatomía, materiales, vestuario y entorno naturales, sin acabado pictórico ni pixelación.
3. **Continuidad canónica**: aspecto y equipo constantes en todas las apariciones, salvo cambios narrativamente justificados. Geralt usa por defecto la armadura inicial de Kaer Morhen al llegar a Huerto Blanco.
4. **Armas y vainas**: modelos de acero y plata de Geralt conforme a las referencias del repositorio; dos espadas y vainas para cada brujo equipado; si una espada está desenvainada, su vaina queda vacía.
5. **Ciri**: una sola espada, sin medallón de brujo.
6. **Composición y exportación**: escena íntegra de borde a borde, sin textos incrustados ni zonas artificialmente reservadas; fondo A4 vertical a sangre y elementos relevantes dentro del encuadre.
7. **Color**: archivos fuente conservan color original; saturación del 70 % aplicada una sola vez en el PDF.

### Registro de evaluación por imagen

Para cada archivo diferente, anotar: ruta; versión `main` y versión antigua; página, misión o criatura; referencia canónica consultada; resultado por criterio (apto/no apto/no verificable); observaciones concretas; versión preferida y justificación; necesidad de regenerar o retocar; comprobación en PDF.

**Estado:** pendientes de comparación visual y contraste documental las 326 diferencias. La revisión de SHA, tamaños y rutas no demuestra fidelidad al juego. Mantener `main` intacta hasta contar con pruebas suficientes. No afirmar que el PDF está validado sin ejecutarlo e inspeccionarlo.
