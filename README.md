# The Witcher 3 · El diario de Geralt

Guía en español del juego base, *Hearts of Stone* y *Blood and Wine*. La edición actual usa una portada ilustrada completa de El diario de Geralt y, en las páginas interiores, pergamino a página completa al 80 % de opacidad, texto rojo con contorno blanco y el ornamento de lobo.

## Descargar el PDF

Abre la última [compilación correcta](https://github.com/cabrerajimenezfranciscojose-maker/guia-the-witcher-3/actions/workflows/guia-ilustrada.yml) y descarga el archivo `guia-the-witcher-3-ilustrada` en la sección **Artifacts**.

## Generar la guía

Desde la raíz del repositorio con Python 3.12 ejecuta

```sh
python -m pip install -r requirements.txt
python tmp/pdfs/maquetar-guia-ilustrada.py
```

El PDF se guarda en `output/pdf/`. Los textos, decisiones, estructura y paginación están en `edicion-blanca/`. El campo `salto_antes` de la paginación conserva el inicio de sección en página nueva.
