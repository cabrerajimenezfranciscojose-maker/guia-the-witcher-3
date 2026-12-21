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
cover_specs = read("portada-especificaciones.json")
cover_art = root / cover_specs["imagen_completa"]
portrait_specs = read("retrato-especificaciones.json")
portrait_art = root / portrait_specs["imagen_completa"]
index_specs = read("indice-especificaciones.json")
index_art = root / index_specs["fondo"]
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
            print(f"Ilustración por debajo de HD: {path.relative_to(root)} ({width} × {height})"
                  " · toda la guía", file=sys.stderr)
        if native_jpeg:
            # ReportLab incrusta el flujo JPEG original sin volver a comprimirlo.
            return ImageReader(str(path)), width * scale, height * scale
        jpeg = BytesIO()
        raster.save(jpeg, format="JPEG", quality=95)
    jpeg.seek(0)
    return ImageReader(jpeg), width * scale, height * scale


class GuideDocument(SimpleDocTemplate):
    bookmark_pages = None
    index_page_numbers = None

    def afterFlowable(self, flowable):
        if getattr(flowable, "guide_index_page", False) and self.index_page_numbers is not None:
            self.index_page_numbers.add(self.page)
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


typography = read("tipografia-unificada.json")
manuscript = root / typography["manuscrito_provisional"]
required = {manuscript, cover_art, portrait_art, index_art}
missing = sorted(path for path in required if not path.is_file())
if missing:
    parser.exit(1, "Faltan ilustraciones registradas en GitHub:\n" + "\n".join(str(path) for path in missing) + "\n")

# Criterios editoriales vigentes: utilizar las fuentes originales incluidas
# en el repositorio, sin sustituirlas por fuentes del sistema.
resources = edition / "maquetacion"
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
profile_body = ParagraphStyle("Ficha", parent=body, leftIndent=42, rightIndent=42)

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
    """Centra título y medallón, extiende los extremos hasta ambos bordes del papel."""
    def wrap(self, availWidth, availHeight):
        width, text_height = super().wrap(availWidth, availHeight)
        self.orn_width = A4[0]
        self.orn_height = typography["ornamento"]["alto_fijo_pt"]
        self.orn_scale = self.orn_height / ORN_H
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
        # mantiene centrado y los extremos alcanzan ambos bordes del papel.
        for image, draw_width in zip(ORNAMENT_SLICES, (wing_width, center_width, wing_width)):
            if draw_width > 0:
                canvas.drawImage(image, x, 0, width=draw_width, height=self.orn_height, mask="auto")
            x += draw_width



def editorial_bookmark(key, label, level):
    label, level = editorial_entries.get(key, (label, level))
    return label, key, level


def append_glossary_page(story, label, key, level, content=""):
    story.append(PageBreak())
    if level == 2:
        story.append(Spacer(1, 60))
    section_heading = OrnamentalHeading(escape(label), title if level == 0 else subtitle)
    section_heading.guide_bookmark = editorial_bookmark(key, label, level)
    story.append(section_heading)
    if content:
        style = profile_body if level == 2 else body
        story.append(OutlinedParagraph(escape(content).replace("\n", "<br/>"), style))


def index_table(pdf, entries, index_pages):
    rows = []
    for key, label in entries:
        folio = index_pages[key] if index_pages is not None else "0"
        rows.append([
            OutlinedParagraph(escape(label), body),
            OutlinedParagraph(str(folio), index_folio),
        ])
    return Table(rows, colWidths=[index_specs["ancho_tabla_pt"] - 40, 40], hAlign="CENTER",
                 style=TableStyle([
                     ("LEFTPADDING", (0, 0), (-1, -1), 0),
                     ("RIGHTPADDING", (0, 0), (-1, -1), 0),
                     ("VALIGN", (0, 0), (-1, -1), "TOP"),
                 ]))


def append_index_pages(story, pdf, entries, index_pages, label, bookmark_key=None):
    """Mantiene texto y folios en el área central, libre de los ornamentos."""
    pending = list(entries)
    first = True
    while pending:
        if not first:
            story.append(PageBreak())
        story.append(Spacer(1, index_specs["separacion_superior_pt"]))
        # El fondo aporta su propio ornamento: no superponer la cabecera a sangre.
        node = OutlinedParagraph(escape(label), title)
        node.guide_index_page = True
        if first and bookmark_key is not None:
            node.guide_bookmark = editorial_bookmark(bookmark_key, label, 0)
        story.append(node)
        count = 0
        for size in range(1, len(pending) + 1):
            candidate = index_table(pdf, pending[:size], index_pages)
            _, height = candidate.wrap(pdf.width - 12, pdf.height)
            if height > index_specs["alto_maximo_tabla_pt"]:
                break
            count = size
        if count == 0:
            raise ValueError("Una entrada del índice no cabe en la zona de lectura.")
        story.append(index_table(pdf, pending[:count], index_pages))
        pending = pending[count:]
        first = False


class DecisionTable(Table):
    """Marco de filetes y rombos dibujado dentro del espacio de la tabla."""
    def draw(self):
        super().draw()
        c = self.canv
        w, h = self._width, self._height
        c.saveState()
        try:
            c.setLineJoin(1)
            for color, thickness in ((white, 1.65), (red, .65)):
                c.setStrokeColor(color)
                c.setLineWidth(thickness)
                c.rect(0, 0, w, h)
                c.setLineWidth(thickness * .65)
                c.rect(2.4, 2.4, w - 4.8, h - 4.8)
                for y in self._rowpositions[1:-1]:
                    c.line(2.4, y, w - 2.4, y)
                if self._ncols == 2:
                    x = self._colpositions[1]
                    c.line(x, 2.4, x, h - 2.4)
            c.setStrokeColor(white)
            c.setFillColor(red)
            c.setLineWidth(.65)
            for y in (1.2, h - 1.2):
                for x, radius in ((1.2, 4), (w - 1.2, 4), (w / 2, 5),
                                  (w / 2 - 10, 2), (w / 2 + 10, 2)):
                    gem = c.beginPath()
                    gem.moveTo(x - radius * 1.5, y)
                    gem.lineTo(x, y + radius)
                    gem.lineTo(x + radius * 1.5, y)
                    gem.lineTo(x, y - radius)
                    gem.close()
                    c.drawPath(gem, fill=1, stroke=1)
                    if radius >= 4:
                        c.circle(x, y, 1, fill=0, stroke=1)
        finally:
            c.restoreState()


# Cada grupo reúne todas las rutas de un mismo grado, en su orden de lectura.
equipment_levels = {
    773: [("Espadas de Huerto Blanco", (774,)), ("Equipo venenoso", (775, 776))],
    777: [(778,), (779, 780), (781,), (782,), (783, 784)],
    785: [(786, 787), (788, 789), (790,), (791,), (792,)],
    793: [(794, 795), (796, 797), (798,), (799,), (800,)],
    801: [(802,), (803, 804), (805, 806), (807, 808), (809,)],
    810: [("Gran maestro", (811, 812, 813))],
    825: [("Equipo básico", (826,)), ("Equipo magistral", (827,)), ("Gran maestro", ())],
}
grades = ("Equipo básico", "Equipo mejorado", "Equipo superior", "Equipo magistral", "Gran maestro")
deck_notes = {
    520: "Al ganar una ronda con los Reinos del Norte, robo una carta adicional.",
    551: "Con Nilfgaard, un empate me basta para ganar la ronda.",
    586: "Las cartas de Scoia’tael incluyen unidades que puedo desplegar en dos filas distintas.",
    615: "Al preparar mi mazo de Monstruos, compruebo qué criaturas se despliegan juntas.",
    656: "Reúno las cartas de Skellige en Toussaint durante Blood and Wine.",
    686: "Las cartas neutras no forman una baraja independiente. Puedo combinarlas con distintas facciones.",
}
cover_style = ParagraphStyle("Portadilla", parent=title, keepWithNext=False, spaceAfter=0)
sheet_style = ParagraphStyle("Ficha de colección", parent=heading, spaceBefore=0)
field_style = ParagraphStyle("Campo de ficha", parent=body, fontName="LibreBaskerville-Bold",
                             spaceBefore=5, spaceAfter=3, keepWithNext=True)
route_style = ParagraphStyle("Ruta", parent=body, spaceAfter=4, leading=15)
labels = {e["origen"]: e["titulo"].partition(" · ")[2] for e in order}


def collection_cover(story, pdf, origin):
    key = f"seccion-{origin}"
    label, level = editorial_entries[key]
    name = label if not level else label.partition(" · ")[2]
    node = OrnamentalHeading(escape(name), cover_style)
    node.guide_bookmark = (label, key, level)
    _, height = node.wrap(pdf.width - 12, pdf.height)
    gap = (A4[1] - height) / 2 - pdf.topMargin - 6
    story.extend([PageBreak(), Spacer(1, gap), node])


def collection_sheet(story, name, key):
    caption = escape(name)
    if " · " in name:
        caption = caption.replace(" · ", "<br/>", 1)
    node = OrnamentalHeading(caption, sheet_style)
    node.guide_bookmark = (name, key, 2)
    story.extend([PageBreak(), node])


def card_sheet(story, origin):
    collection_sheet(story, labels[origin], f"carta-{origin}")
    for block in texts[origin].strip().split("\n\n"):
        field, _, value = block.partition("\n")
        if field in ("Facción", "Características", "Dónde obtener"):
            story.append(OutlinedParagraph("Dónde obtenerla" if field == "Dónde obtener" else field, field_style))
            block = value
        story.append(OutlinedParagraph(escape(block).replace("\n", "<br/>"), body))
    if origin - 1 in deck_notes:
        story.append(OutlinedParagraph("Nota de la baraja" if origin != 687 else "Nota de uso", field_style))
        story.append(OutlinedParagraph(escape(deck_notes[origin - 1]), body))


def school_sheets(story, school):
    for pos, group in enumerate(equipment_levels[school]):
        grade, routes = (grades[pos], group) if isinstance(group[0], int) else group
        name = f"{labels[school]} · {grade}"
        collection_sheet(story, name, f"equipo-{school}-{pos}")
        style = route_style if len(routes) > 1 else body
        if pos == 0:
            story.append(OutlinedParagraph(escape(texts[school].split("\n\n")[-1]), style))
        if not routes:
            story.append(OutlinedParagraph("Los diagramas de gran maestro se desbloquean junto con los de grado magistral al leer las notas de Osmund y Vesemir en Kaer Morhen.", body))
            story.append(OutlinedParagraph(escape(texts[827].rsplit(". ", 1)[-1]), body))
        for route in routes:
            content = texts[route]
            if route == 827:
                content = content.rsplit(". ", 1)[0] + "."
            if len(routes) > 1:
                route_name = labels[route].split(": ")[-1]
                story.append(OutlinedParagraph(escape(route_name.capitalize() if route_name in ("primera ruta", "segunda ruta", "la prisión de Jerome") else route_name), field_style))
                if route in (812, 813):
                    content = content.partition("\n\n")[2]
            for paragraph in content.split("\n\n"):
                story.append(OutlinedParagraph(escape(paragraph), style))


def build_story(pdf, index_pages=None):
    cover_page = Spacer(1, 1)
    portrait_page = Spacer(1, 1)
    story = [cover_page, PageBreak(), portrait_page]
    for entry in order:
        origin = entry["origen"]
        if origin not in texts or origin == 1:
            continue
        label = entry["titulo"]
        content = texts[origin].strip()
        if origin in (519, 772) or origin in deck_notes or origin in equipment_levels:
            collection_cover(story, pdf, origin)
            if origin in equipment_levels:
                school_sheets(story, origin)
            continue
        if 521 <= origin <= 709:
            card_sheet(story, origin)
            continue
        if 774 <= origin <= 813 or origin in (826, 827):
            continue
        if origin == 470:
            introduction, _, characters = content.partition("\n\nPersonajes\n\n")
            append_glossary_page(story, editorial_entries["seccion-470"][0], "seccion-470", 0,
                                 introduction)
            if characters:
                append_glossary_page(story, "Fichas de personajes", "personajes", 1)
                for name, details in sorted(profile_blocks(characters), key=lambda profile: spanish_sort(profile[0])):
                    append_glossary_page(story, name, f"personaje:{name}", 2, details)
            continue
        if 471 <= origin <= 518:
            if origin == 471:
                append_glossary_page(story, editorial_entries["bestiario"][0], "bestiario", 0)
            if re.match(r"^4\.\d+ · ", label):
                family_label = editorial_entries[f"seccion-{origin}"][0]
                append_glossary_page(story, family_label, f"seccion-{origin}", 1)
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
        if not content and not boxes and not editorial_entry and not entry.get("conservar_seccion"):
            continue
        if entry.get("salto_antes") or mission or part_opening or origin in {2, 117, 142, 470}:
            story.append(PageBreak())
        region_heading = bool(re.match(r"^\d+\.\d+ · ", label))
        section_style = title if part_opening or origin == 3 else subtitle if region_heading or not mission else heading
        if origin == 3:
            entries = part_entries + [("indice-capitulos", "Índice de capítulos")]
            append_index_pages(story, pdf, entries, index_pages, label)
            continue
        # La página del relato inicial no lleva título.
        section_heading = (Spacer(1, index_specs["relato"]["separacion_superior_pt"]) if origin == 2
                           else OrnamentalHeading(escape(label), section_style))
        if editorial_entry or origin == 2:
            section_heading.guide_bookmark = editorial_bookmark(key, label, 0)
        section_start = len(story)
        story.append(section_heading)
        section_body = body
        if origin == 2:
            # La página del relato comparte el fondo ornamental del índice.
            inset = (pdf.width - 12 - index_specs["ancho_tabla_pt"]) / 2
            section_body = ParagraphStyle("Relato ornamental", parent=body,
                                          leftIndent=inset, rightIndent=inset,
                                          leading=index_specs["relato"]["interlineado_pt"])
        for block in re.split(r"\n\s*\n", content):
            if block.strip():
                story.append(OutlinedParagraph(escape(block).replace("\n", "<br/>"), section_body))
        if 815 <= origin <= 824:
            # Mantener cada entrada del Atlas con su encabezado y sus referencias.
            story[section_start:] = [KeepTogether(story[section_start:])]
        if 17 <= origin <= 182 and boxes:
            for group in boxes:
                def cell(value, bold=False):
                    text = escape(value)
                    return OutlinedParagraph("<b>"+text+"</b>" if bold else text, choice)
                data = [[cell(group["tema"], True),cell("Consecuencias", True)]]
                data.extend([cell(option["respuesta"], True),cell(option["consecuencia"])] for option in group["opciones"])
                usable = pdf.width - 12
                table = DecisionTable(data, colWidths=[usable*.37,usable*.63], repeatRows=1, splitByRow=1)
                table.setStyle(TableStyle([
                    ("VALIGN",(0,0),(-1,-1),"TOP"),
                    ("LEFTPADDING",(0,0),(-1,-1),8),
                    ("RIGHTPADDING",(0,0),(-1,-1),8),
                    ("TOPPADDING",(0,0),(-1,-1),5),
                    ("BOTTOMPADDING",(0,0),(-1,-1),5)
                ]))
                story.append(KeepTogether([table,Spacer(1,8)]))
            continue
        for group in boxes:
            elements = [OutlinedParagraph("<b>" + escape(group["tema"]) + "</b>", choice)]
            for option in group["opciones"]:
                elements.append(OutlinedParagraph("<b>" + escape(option["respuesta"]) + "</b><br/>" + escape(option["consecuencia"]), choice))
            table = DecisionTable([[element] for element in elements], colWidths=[pdf.width - 12], repeatRows=1, splitByRow=1)
            table.setStyle(TableStyle([
                ("TOPPADDING", (0, 0), (-1, -1), 5),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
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

    story.append(PageBreak())
    entries = []
    for part, entry in zip(parts, part_entries):
        entries.append(entry)
        for chapter in part["capitulos"]:
            key = chapter["clave"]
            entries.append((key, editorial_entries[key][0]))
    append_index_pages(story, pdf, entries, index_pages, "Índice de capítulos", "indice-capitulos")
    return story


running_header = ""  # Modelo de página 9: sin encabezado


def furniture(canvas, document, center=False):
    width, height = A4
    folio = str(document.page)
    # Únicamente el folio, sin cabecera repetida, línea ni nombre de la guía.
    canvas.saveState()
    canvas.setFillColor(red)
    canvas.setStrokeColor(white)
    canvas.setLineJoin(1)
    canvas.setLineWidth(0.28)
    folio_width = canvas.stringWidth(folio, "Cinzel", sizes["folio"])
    x = (width - folio_width) / 2 if center else width - document.rightMargin - folio_width
    text = canvas.beginText(x, 31)
    text.setFont("Cinzel", sizes["folio"])
    text.setTextRenderMode(2)
    text.textOut(folio)
    canvas.drawText(text)
    canvas.restoreState()

# Primera pasada para calcular los folios de los destinos del índice.
layout = document(BytesIO())
layout.bookmark_pages = {}
layout.index_page_numbers = set()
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

def paint_page(canvas, doc):
    width, height = A4
    if doc.page == 1:
        # El marco ornamental delimita la página A4. Recortar únicamente
        # el pergamino exterior durante la maquetación, sin alterar el original.
        reader = ImageReader(str(cover_art))
        iw, ih = reader.getSize()
        left, top, right, bottom = cover_specs["recorte_marco_px"]
        if not (0 <= left < right <= iw and 0 <= top < bottom <= ih):
            raise ValueError("El recorte de la portada queda fuera de la imagen.")
        sx, sy = width / (right - left), height / (bottom - top)
        canvas.saveState()
        clip = canvas.beginPath()
        clip.rect(0, 0, width, height)
        canvas.clipPath(clip, stroke=0, fill=0)
        canvas.drawImage(reader, -left * sx, -(ih - bottom) * sy,
                         width=iw * sx, height=ih * sy)
        canvas.restoreState()
        return
    if doc.page == 2:
        # Retrato colectivo a página completa, sin recortes ni velo.
        canvas.drawImage(ImageReader(str(portrait_art)), 0, 0,
                         width=width, height=height)
        furniture(canvas, doc)
        return
    if doc.page == 3 or doc.page in layout.index_page_numbers:
        canvas.drawImage(ImageReader(str(index_art)), 0, 0,
                         width=width, height=height)
        furniture(canvas, doc, center=True)
        return
    # El mismo pergamino a sangre en las demás páginas.
    image, image_width, image_height = background_image(manuscript)
    canvas.saveState()
    canvas.setFillAlpha(0.80)
    canvas.drawImage(image, (width - image_width) / 2, (height - image_height) / 2,
                     width=image_width, height=image_height)
    canvas.restoreState()
    furniture(canvas, doc)

pdf = document(str(output))
pdf.index_page_numbers = set()
pdf.build(build_story(pdf, layout.bookmark_pages), onFirstPage=paint_page, onLaterPages=paint_page)
if pdf.index_page_numbers != layout.index_page_numbers:
    raise ValueError("La paginación del índice cambió entre las dos pasadas de maquetación.")
print(output)
