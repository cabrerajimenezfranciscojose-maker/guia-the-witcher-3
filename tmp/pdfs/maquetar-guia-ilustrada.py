import argparse
import json
import re
import sys
import unicodedata
from collections import defaultdict
from functools import lru_cache
from io import BytesIO
from pathlib import Path
from tempfile import TemporaryDirectory
from xml.sax.saxutils import escape

from PIL import Image, ImageOps
from fontTools.ttLib import TTFont as VariableFont
from fontTools.varLib.instancer import instantiateVariableFont
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.enums import TA_CENTER, TA_RIGHT
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.utils import ImageReader
from reportlab.platypus import KeepTogether, PageBreak, Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

parser = argparse.ArgumentParser(description="Maqueta la guía con el texto y las ilustraciones de la edición blanca.")
parser.add_argument("--raiz", type=Path, default=Path(__file__).resolve().parents[2])
parser.add_argument("--salida", type=Path)
args = parser.parse_args()
root = args.raiz.resolve()
edition = root / "edicion-blanca"
output = args.salida or root / "output/pdf/guia-the-witcher-3-ilustrada-reescrita.pdf"

def read(name):
    return json.loads((edition / name).read_text(encoding="utf-8"))

texts = {item["origen"]: item["texto"] for item in read("contenido-maquetado.json")}
order = read("paginacion.json")
parts = read("estructura-editorial.json")
part_entries = []
chapter_entries = []
for number, part in enumerate(parts, 1):
    part_entries.append((part["clave"], f"{number} · {part['titulo']}"))
    for chapter_number, chapter in enumerate(part["capitulos"], 1):
        chapter_entries.append((chapter["clave"], f"{number}.{chapter_number} · {chapter['titulo']}"))
editorial_entries = {
    key: (label, level)
    for level, entries in enumerate((part_entries, chapter_entries))
    for key, label in entries
}
if len(part_entries) != 9 or len(chapter_entries) != 72 or len(editorial_entries) != 81:
    raise ValueError("La estructura editorial requiere 9 partes y 72 capítulos con destinos únicos.")
decisions = read("recuadros-decisiones.json")
illustrations = {int(key): edition / path for key, path in read("ilustraciones.json").items()}
illustrations.update({item["origen"]: root / item["ilustracion"] for item in read("principales-fondos-completos.json")})
cover_specs = read("portada-especificaciones.json")
cover = root / cover_specs["ilustracion"]
cover_logo = root / cover_specs["logotipo"]
portrait_entry = read("retrato-validado.json")
portrait = root / portrait_entry["imagen"]
glossary_art = {
    key: edition / path for key, path in read("ilustraciones-glosario.json").items()
}

def spanish_sort(name):
    text = unicodedata.normalize("NFD", name.casefold().replace("ñ", "n~"))
    return "".join(letter for letter in text if not unicodedata.combining(letter))


def profile_blocks(text):
    for block in re.split(r"\n\s*\n", text.strip()):
        if not block:
            continue
        name, separator, details = block.partition(". ")
        if not separator or not details:
            raise ValueError(f"Ficha del glosario sin nombre o descripción: {block}")
        yield name, details


def section_background(origin):
    return glossary_art.get(f"seccion:{origin}") or illustrations.get(origin)


def is_atlas(origin):
    return 814 <= origin <= 824

def unillustrated_origins():
    result = set()
    in_systems = False
    has_parts = any(re.match(r"^PARTE\s+[IVXLCDM]+\b", e["titulo"].strip(), re.I) for e in order)
    for entry in order:
        label = entry["titulo"].strip()
        section_boundary = re.match(r"^PARTE\s+[IVXLCDM]+\b" if has_parts else r"^\d+ · ", label, re.I)
        if section_boundary:
            in_systems = bool(re.search(r"sistemas y mec[aá]nicas", label, re.I))
        if in_systems or (isinstance(entry["origen"], int) and is_atlas(entry["origen"])):
            result.add(entry["origen"])
    return result

no_background = unillustrated_origins()
background_folios = defaultdict(list)


@lru_cache(maxsize=42)
def background_image(path):
    with Image.open(path) as source:
        native_jpeg = (
            source.format == "JPEG"
            and source.mode == "RGB"
            and source.getexif().get(274, 1) == 1
        )
        raster = source if native_jpeg else ImageOps.exif_transpose(source).convert("RGB")
        width, height = raster.size
        page_width, page_height = A4
        scale = max(page_width / width, page_height / height)
        if min(width, height) < 720 or max(width, height) < 1280:
            folios = ", ".join(map(str, background_folios[path]))
            print(f"Ilustración por debajo de HD: {path.relative_to(root)} ({width} × {height})"
                  f" · folios {folios}", file=sys.stderr)
        if native_jpeg:
            # ReportLab incrusta el flujo JPEG original sin volver a comprimirlo.
            return ImageReader(str(path)), width * scale, height * scale
        jpeg = BytesIO()
        raster.save(jpeg, format="JPEG", quality=95)
    jpeg.seek(0)
    return ImageReader(jpeg), width * scale, height * scale


class GuideDocument(SimpleDocTemplate):
    section_background = None
    page_backgrounds = None
    bookmark_pages = None

    def afterPage(self):
        if self.page_backgrounds is not None:
            self.page_backgrounds.append(self.section_background)

    def afterFlowable(self, flowable):
        if hasattr(flowable, "guide_background"):
            self.section_background = flowable.guide_background
        bookmark = getattr(flowable, "guide_bookmark", None)
        if bookmark is not None:
            title, key, level = bookmark
            if self.bookmark_pages is not None:
                self.bookmark_pages[key] = self.page
            self.canv.bookmarkPage(key)
            self.canv.addOutlineEntry(title, key, level=level, closed=level == 0)


output.parent.mkdir(parents=True, exist_ok=True)
def document(destination):
    return GuideDocument(
        destination, pagesize=A4,
        leftMargin=54, rightMargin=54, topMargin=61, bottomMargin=54,
        title="The Witcher 3 · El diario de Geralt", pageCompression=1,
    )


illustrated_origins = {
    entry["origen"] for entry in order
    if entry["origen"] in texts and entry["origen"] != 1 and entry["origen"] not in no_background
}
unmapped = sorted(origin for origin in illustrated_origins if section_background(origin) is None)
if unmapped:
    parser.exit(1, "Faltan fondos asociados a las entradas: " + ", ".join(map(str, unmapped)) + "\n")
required = (
    {cover, cover_logo, portrait}
    | {section_background(origin) for origin in illustrated_origins}
    | set(glossary_art.values())
)
missing = sorted(path for path in required if not path.is_file())
if missing:
    parser.exit(1, "Faltan ilustraciones registradas en GitHub:\n" + "\n".join(str(path) for path in missing) + "\n")

# Criterios editoriales vigentes: utilizar las fuentes originales incluidas
# en el repositorio, sin sustituirlas por fuentes del sistema.
resources = edition / "maquetacion"
typography = read("tipografia-unificada.json")
sizes = typography["tamanos_pt"]
FONT_SPECS = (
    ("Cinzel", "Cinzel-variable.ttf", 700),
    ("LibreBaskerville", "LibreBaskerville-variable.ttf", 400),
    ("LibreBaskerville-Bold", "LibreBaskerville-variable.ttf", 700),
    ("LibreBaskerville-Italic", "LibreBaskerville-Italic-variable.ttf", 400),
    ("LibreBaskerville-BoldItalic", "LibreBaskerville-Italic-variable.ttf", 700),
)

def register_fonts():
    # ReportLab incrusta instancias estáticas TTF; los originales OFL se
    # conservan intactos en el repositorio junto con sus licencias.
    with TemporaryDirectory(prefix="diario-fuentes-") as directory:
        for name, filename, weight in FONT_SPECS:
            source = resources / filename
            with VariableFont(source) as variable:
                static = instantiateVariableFont(variable, {"wght": weight}, updateFontNames=True)
                target = Path(directory) / (name + ".ttf")
                static.save(target)
                static.close()
                pdfmetrics.registerFont(TTFont(name, str(target)))
    pdfmetrics.registerFontFamily(
        "LibreBaskerville", normal="LibreBaskerville", bold="LibreBaskerville-Bold",
        italic="LibreBaskerville-Italic", boldItalic="LibreBaskerville-BoldItalic",
    )
    pdfmetrics.registerFontFamily("Cinzel", normal="Cinzel", bold="Cinzel",
                                  italic="Cinzel", boldItalic="Cinzel")

register_fonts()

red = colors.HexColor(typography["relleno"])
white = colors.HexColor(typography["contorno"])
title = ParagraphStyle("Título", fontName="Cinzel", fontSize=sizes["titulo_principal"], leading=29,
                       textColor=red, alignment=TA_CENTER, spaceAfter=12, keepWithNext=True)
heading = ParagraphStyle("Misión", parent=title, fontSize=sizes["mision"], leading=23, spaceBefore=5)
subtitle = ParagraphStyle("Subtítulo", parent=title, fontSize=sizes["subtitulo"], leading=19, spaceBefore=5)
body = ParagraphStyle("Texto", fontName="LibreBaskerville", fontSize=sizes["cuerpo"], leading=17,
                      spaceAfter=9, textColor=red)
index_folio = ParagraphStyle("Folio del índice", parent=body, fontName="Cinzel",
                             fontSize=sizes["folio"], alignment=TA_RIGHT)
choice = ParagraphStyle("Nota y decisión", parent=body, fontSize=sizes["notas"], leading=15, spaceAfter=5)
illustrated_profile = ParagraphStyle("Ficha ilustrada", parent=body, rightIndent=185)

class OutlinedParagraph(Paragraph):
    """Texto rojo vivo, con un contorno blanco que no tape el relleno."""
    def beginText(self, x, y):
        self.canv.setStrokeColor(white)
        self.canv.setLineJoin(1)
        self.canv.setLineWidth(0.30 if self.style.fontSize <= 14 else 0.45)
        text = super().beginText(x, y)
        text.setTextRenderMode(2)  # Relleno rojo y trazo blanco
        return text

# Se usa el gráfico EXACTO aprobado por el autor, no un lobo esquemático
# ni espadas dibujadas. El PNG conserva el detalle y la transparencia.
ornament_path = edition / typography["ornamento"]["archivo"]
with Image.open(ornament_path) as source:
    ornament = source.convert("RGBA")
ORN_W, ORN_H = ornament.size
# Cortes sobre los segmentos horizontales lisos; medallón y adornos
# próximos al círculo conservan siempre sus proporciones.
cut_left, cut_right = round(ORN_W * 0.24), round(ORN_W * 0.76)
ORNAMENT_SLICES = tuple(
    ImageReader(ornament.crop((a, 0, b, ORN_H)))
    for a, b in ((0, cut_left), (cut_left, cut_right), (cut_right, ORN_W))
)

class OrnamentalHeading(OutlinedParagraph):
    """Centra título y medallón, extiende los extremos al ancho real del título."""
    def wrap(self, availWidth, availHeight):
        width, text_height = super().wrap(availWidth, availHeight)
        # ReportLab sabe el ancho exacto de cada línea tras ajustarla.
        lines = self.blPara.lines
        if self.blPara.kind == 0:
            line_widths = [self._wrapWidths[min(i, len(self._wrapWidths)-1)] - line[0]
                           for i, line in enumerate(lines)]
        else:
            line_widths = [self._wrapWidths[min(i, len(self._wrapWidths)-1)] - line.extraSpace
                           for i, line in enumerate(lines)]
        self.orn_width = min(width, max(line_widths, default=0))
        # Reducción del medallón al 60 % del tamaño original proporcional;
        # los dos extremos se extienden sin deformar la pieza circular.
        self.orn_scale = typography["ornamento"]["escala_medallon"] * self.orn_width / ORN_W
        self.orn_height = ORN_H * self.orn_scale
        self.text_height = text_height
        self.orn_gap = 3
        self.height = text_height + self.orn_height + self.orn_gap
        return width, self.height

    def split(self, availWidth, availHeight):
        # El título y su adorno nunca pasan separados a otra página.
        return []

    def draw(self):
        canvas = self.canv
        full_height = self.height
        canvas.saveState()
        try:
            self.height = self.text_height
            canvas.translate(0, self.orn_height + self.orn_gap)
            super().draw()
        finally:
            self.height = full_height
            canvas.restoreState()
        center_width = (cut_right - cut_left) * self.orn_scale
        wing_width = (self.orn_width - center_width) / 2
        x = (self.width - self.orn_width) / 2
        # Cada lado ocupa la mitad del espacio restante; el medallón se
        # mantiene centrado y los extremos coinciden con el título.
        for image, draw_width in zip(ORNAMENT_SLICES, (wing_width, center_width, wing_width)):
            if draw_width > 0:
                canvas.drawImage(image, x, 0, width=draw_width, height=self.orn_height, mask="auto")
            x += draw_width



def editorial_bookmark(key, label, level):
    label, level = editorial_entries.get(key, (label, level))
    return label, key, level


def append_glossary_page(story, label, key, level, content="", fallback=None):
    story.append(PageBreak())
    background = glossary_art.get(key, fallback)
    if level == 2 and key not in glossary_art:
        parser.exit(1, f"Falta la ilustración individual de la ficha: {key}\n")
    if key.startswith("personaje:"):
        story.append(Spacer(1, 250))
    section_heading = OrnamentalHeading(escape(label), title if level == 0 else subtitle)
    section_heading.guide_background = background
    section_heading.guide_bookmark = editorial_bookmark(key, label, level)
    story.append(section_heading)
    if content:
        style = illustrated_profile if level == 2 else body
        story.append(OutlinedParagraph(escape(content).replace("\n", "<br/>"), style))


def index_table(pdf, entries, index_pages):
    rows = []
    for key, label in entries:
        folio = index_pages[key] if index_pages is not None else "0"
        rows.append([
            OutlinedParagraph(f'<link href="#{key}">{escape(label)}</link>', body),
            OutlinedParagraph(f'<link href="#{key}">{folio}</link>', index_folio),
        ])
    return Table(rows, colWidths=[pdf.width - 44, 32], hAlign="CENTER",
                 style=TableStyle([
                     ("LEFTPADDING", (0, 0), (-1, -1), 0),
                     ("RIGHTPADDING", (0, 0), (-1, -1), 0),
                     ("VALIGN", (0, 0), (-1, -1), "TOP"),
                 ]))


def build_story(pdf, index_pages=None):
    cover_page = Spacer(1, 1)
    cover_page.guide_background = cover
    portrait_page = Spacer(1, 1)
    portrait_page.guide_background = portrait
    story = [cover_page, PageBreak(), portrait_page]
    for entry in order:
        origin = entry["origen"]
        if origin not in texts or origin == 1:
            continue
        label = entry["titulo"]
        content = texts[origin].strip()
        if origin == 470:
            introduction, _, characters = content.partition("\n\nPersonajes\n\n")
            append_glossary_page(story, editorial_entries["seccion-470"][0], "seccion-470", 0,
                                 introduction, illustrations[origin])
            if characters:
                character_background = glossary_art.get("personajes", illustrations[origin])
                append_glossary_page(story, "Fichas de personajes", "personajes", 1, fallback=character_background)
                for name, details in sorted(profile_blocks(characters), key=lambda profile: spanish_sort(profile[0])):
                    append_glossary_page(story, name, f"personaje:{name}", 2, details)
            continue
        if 471 <= origin <= 518:
            if origin == 471:
                append_glossary_page(story, editorial_entries["bestiario"][0], "bestiario", 0,
                                     fallback=illustrations[470])
            if re.match(r"^4\.\d+ · ", label):
                family = label.partition(" · ")[2]
                family_background = glossary_art.get(f"familia:{family}", illustrations[origin])
                family_label = editorial_entries[f"seccion-{origin}"][0]
                append_glossary_page(story, family_label, f"seccion-{origin}", 1, fallback=family_background)
            for name, details in profile_blocks(content):
                append_glossary_page(story, name, f"criatura:{origin}:{name}", 2, details)
            continue
        boxes = decisions.get(str(origin), [])
        mission = 17 <= origin <= 457 or 712 <= origin <= 771
        key = f"seccion-{origin}"
        editorial_entry = editorial_entries.get(key)
        part_opening = editorial_entry is not None and editorial_entry[1] == 0
        if part_opening or (editorial_entry and re.match(r"^\d+\.\d+ · ", label)):
            label = editorial_entry[0]
        elif re.match(r"^[567]\.\d", label):
            number, dot, rest = label.partition(".")
            label = f"{int(number) + 1}{dot}{rest}"
        illustration = section_background(origin)
        use_background = origin not in no_background and illustration is not None
        if not content and not boxes and not editorial_entry and illustration is None:
            continue
        if use_background or mission or part_opening or origin in {2, 117, 142, 470}:
            story.append(PageBreak())
        region_heading = bool(re.match(r"^\d+\.\d+ · ", label))
        section_style = title if part_opening or origin == 3 else subtitle if region_heading or not mission else heading
        # La página del relato inicial no lleva título.
        section_heading = (Spacer(1, 1) if origin == 2
                           else OrnamentalHeading(escape(label), section_style))
        section_heading.guide_background = illustration if use_background else None
        if editorial_entry or origin == 2:
            section_heading.guide_bookmark = editorial_bookmark(key, label, 0)
        story.append(section_heading)
        if origin == 3:
            entries = part_entries + [("indice-capitulos", "Índice de capítulos")]
            story.append(index_table(pdf, entries, index_pages))
            continue
        for block in re.split(r"\n\s*\n", content):
            if block.strip():
                story.append(OutlinedParagraph(escape(block).replace("\n", "<br/>"), body))
        for group in boxes:
            elements = [OutlinedParagraph("<b>" + escape(group["tema"]) + "</b>", choice)]
            for option in group["opciones"]:
                elements.append(OutlinedParagraph("<b>" + escape(option["respuesta"]) + "</b><br/>" + escape(option["consecuencia"]), choice))
            table = Table([[element] for element in elements], colWidths=[pdf.width], splitByRow=1)
            table.setStyle(TableStyle([
                ("LEFTPADDING", (0, 0), (-1, -1), 11),
                ("RIGHTPADDING", (0, 0), (-1, -1), 11),
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
            ]))
            story.append(KeepTogether([table, Spacer(1, 9)]))
    systems = parts[-1]
    append_glossary_page(story, editorial_entries[systems["clave"]][0], systems["clave"], 0)
    for chapter in systems["capitulos"]:
        key = chapter["clave"]
        append_glossary_page(story, editorial_entries[key][0], key, 1, chapter["texto"])

    append_glossary_page(story, "Índice de capítulos", "indice-capitulos", 0,
                         fallback=section_background(3))
    for part, entry in zip(parts, part_entries):
        entries = [entry]
        for chapter in part["capitulos"]:
            key = chapter["clave"]
            entries.append((key, editorial_entries[key][0]))
        story.append(index_table(pdf, entries, index_pages))
        story.append(Spacer(1, 9))
    return story


running_header = ""  # Modelo de página 9: sin encabezado


# Retirar el nombre de la lista cuando se apruebe la ilustración.
ilustraciones_en_revision = {
    "revision-646.png",
    "revision-647.png",
    "revision-648.png",
    "revision-649.png",
    "revision-650.png",
    "revision-651.png",
    "revision-653.png",
    "revision-705.png",
    "revision-753.png",
    "revision-754.png",
    "revision-808.png",
    "revision-947.png",
    "revision-960.png",
}


def furniture(canvas, document):
    width, height = A4
    folio = str(document.page)
    fondo = page_backgrounds[document.page - 1]
    if fondo and fondo.name in ilustraciones_en_revision:
        etiqueta = "Ilustración pendiente de revisión"
        canvas.saveState()
        canvas.setFont("Cinzel", 10)
        canvas.setFillColor(colors.HexColor("#671B20"))
        canvas.roundRect(document.leftMargin, 23,
                         canvas.stringWidth(etiqueta, "Cinzel", 10) + 22, 23, 3,
                         fill=1, stroke=0)
        canvas.setFillColor(white)
        canvas.drawString(document.leftMargin + 11, 31, etiqueta)
        canvas.restoreState()
    canvas.saveState()
    canvas.setFillColor(red)
    canvas.setStrokeColor(white)
    canvas.setLineJoin(1)
    canvas.setLineWidth(0.28)
    text = canvas.beginText(width - document.rightMargin - canvas.stringWidth(folio, "Cinzel", sizes["folio"]), 31)
    text.setFont("Cinzel", sizes["folio"])
    text.setTextRenderMode(2)
    text.textOut(folio)
    canvas.drawText(text)
    canvas.restoreState()

# Lay out the text first so the section selected for each actual page can
# be painted before any text or folio is drawn in the final PDF.
page_backgrounds = []
layout = document(BytesIO())
layout.page_backgrounds = page_backgrounds
layout.bookmark_pages = {}
layout.build(build_story(layout))
expected_destinations = [
    key
    for part in parts
    for key in [part["clave"], *(chapter["clave"] for chapter in part["capitulos"])]
]
missing_destinations = set(expected_destinations) - layout.bookmark_pages.keys()
if missing_destinations:
    raise ValueError(f"Faltan destinos del índice: {', '.join(sorted(missing_destinations))}")
editorial_folios = [layout.bookmark_pages[key] for key in expected_destinations]
if editorial_folios != sorted(editorial_folios):
    raise ValueError("El orden de destinos del índice difiere del orden del PDF.")
# Ocultar únicamente el fondo provisional en su folio, incluso si se reutiliza
# en otra ficha. Al asignar un archivo nuevo se muestra automáticamente.
fondos_pendientes = {
    2: "edicion-blanca/color/retrato-brujos-aliados-kaer-morhen.jpg",
    498: "edicion-blanca/color/glosario-personaje-cirilla-ciri.jpg",
    514: "edicion-blanca/color/glosario-personaje-eredin-breacc-glas.jpg",
    518: "edicion-blanca/color/glosario-personaje-eveline-gallo.jpg",
    530: "edicion-blanca/color/glosario-personaje-geralt-de-rivia.jpg",
    544: "edicion-blanca/color/glosario-personaje-hubert-rejk.jpg",
    581: "edicion-blanca/color/glosario-personaje-profesor-moreau.jpg",
    862: "edicion-blanca/color/glosario-personaje-eredin-breacc-glas.jpg",
    863: "edicion-blanca/color/glosario-personaje-eredin-breacc-glas.jpg",
    864: "edicion-blanca/color/glosario-personaje-eredin-breacc-glas.jpg",
    865: "edicion-blanca/color/glosario-personaje-eredin-breacc-glas.jpg",
    866: "edicion-blanca/color/glosario-personaje-eredin-breacc-glas.jpg",
    933: "edicion-blanca/color/glosario-personaje-geralt-de-rivia.jpg",
    934: "edicion-blanca/color/glosario-personaje-cirilla-ciri.jpg",
    957: "edicion-blanca/color/vibora-camara-subasta-hd.png",
    961: "edicion-blanca/color/pagina-777.jpg",
    969: "edicion-blanca/color/pagina-785.jpg",
    977: "edicion-blanca/color/pagina-793.jpg",
    985: "edicion-blanca/color/pagina-801.jpg",
    994: "edicion-blanca/color/manticora-camino-peregrinacion-hd.png",
    998: "edicion-blanca/color/glosario-seccion-825.jpg",
}
for folio, provisional in fondos_pendientes.items():
    if folio <= len(page_backgrounds) and page_backgrounds[folio - 1] == root / provisional:
        page_backgrounds[folio - 1] = None

for folio, background in enumerate(page_backgrounds, start=1):
    if background is not None:
        background_folios[background].append(folio)

def paint_page(canvas, doc):
    path = page_backgrounds[doc.page - 1]
    if path is not None:
        width, height = A4
        image, image_width, image_height = background_image(path)
        canvas.saveState()
        x = (width - image_width) / 2
        y = (height - image_height) / 2
        crop = None
        if doc.page == 2 and portrait_entry["imagen"] == portrait_entry.get("imagen_provisional"):
            crop = portrait_entry.get("recorte_composicion")
        if crop:
            canvas.setFillColor(colors.HexColor(crop["color_fondo"]))
        # Solo el fondo recibe opacidad; el texto y el logotipo se dibujan después.
        canvas.setFillAlpha(0.80)
        if crop:
            lower_band = y + image_height * (1 - crop["franja_inferior"] / crop["alto"])
            left, right = [
                x + image_width * edge / crop["ancho"]
                for edge in crop["limites_retrato_central"]
            ]
            # La fila inferior del montaje contiene dos retratos ajenos a la lista.
            # Pintar solo los laterales evita superponer dos capas al 80 %.
            canvas.rect(0, 0, left, lower_band, fill=1, stroke=0)
            canvas.rect(right, 0, width - right, lower_band, fill=1, stroke=0)
            clip = canvas.beginPath()
            clip.rect(0, lower_band, width, height - lower_band)
            clip.rect(left, 0, right - left, lower_band)
            canvas.clipPath(clip, stroke=0)
        canvas.drawImage(image, x, y, width=image_width, height=image_height)
        canvas.restoreState()
    if doc.page == 1:
        width, height = A4
        logo = ImageReader(str(cover_logo))
        logo_width, logo_height = logo.getSize()
        draw_width = width * 0.68
        draw_height = draw_width * logo_height / logo_width
        canvas.drawImage(logo, (width - draw_width) / 2, height * 0.96 - draw_height,
                         width=draw_width, height=draw_height, mask="auto")
        # El título de la guía completa la portada, sin alterar el logotipo original.
        cover_subtitle = cover_specs["titulo_inferior"]
        canvas.saveState()
        canvas.setFillColor(red)
        canvas.setStrokeColor(white)
        canvas.setLineJoin(1)
        canvas.setLineWidth(0.45)
        size = sizes["titulo_principal"]
        subtitle_y = height * 0.96 - draw_height - 25
        subtitle_x = (width - canvas.stringWidth(cover_subtitle, "Cinzel", size)) / 2
        text = canvas.beginText(subtitle_x, subtitle_y)
        text.setFont("Cinzel", size)
        text.setTextRenderMode(2)
        text.textOut(cover_subtitle)
        canvas.drawText(text)
        canvas.restoreState()
    furniture(canvas, doc)

pdf = document(str(output))
pdf.build(build_story(pdf, layout.bookmark_pages), onFirstPage=paint_page, onLaterPages=paint_page)
print(output)
