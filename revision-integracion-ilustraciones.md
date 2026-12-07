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
