import argparse
import json
import re
import sys
import unicodedata
from functools import lru_cache
from io import BytesIO
from pathlib import Path
from xml.sax.saxutils import escape

from PIL import Image, ImageEnhance, ImageOps
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.utils import ImageReader
from reportlab.platypus import Image as PDFImage, KeepTogether, PageBreak, Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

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
decisions = read("recuadros-decisiones.json")
illustrations = {int(key): edition / path for key, path in read("ilustraciones.json").items()}
illustrations.update({item["origen"]: root / item["ilustracion"] for item in read("principales-fondos-completos.json")})
cover = edition / "portada-escritorio-vela-apagada-final.png"
portrait = root / read("retrato-validado.json")["imagen"]
glossary_art = {
    key: edition / path for key, path in read("ilustraciones-glosario.json").items()
}

def artwork(path, width, height):
    with Image.open(path) as source:
        raster = ImageOps.exif_transpose(source).convert("RGB")
        scale = min(width / raster.width, height / raster.height)
        image = BytesIO()
        ImageEnhance.Color(raster).enhance(0.70).save(
            image, format="JPEG", quality=92, optimize=True
        )
    image.seek(0)
    return PDFImage(image, width=raster.width * scale, height=raster.height * scale)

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


def background_sections(entries):
    in_scope = False
    sections = set()
    for entry in entries:
        origin = entry["origen"]
        if origin == 17:
            in_scope = True
        if origin == 519:
            break
        if in_scope and origin in texts:
            sections.add(origin)
    return sections


@lru_cache(maxsize=2)
def background_image(path):
    with Image.open(path) as source:
        raster = ImageOps.exif_transpose(source).convert("RGB")
        width, height = raster.size
        page_width, page_height = A4
        scale = max(page_width / width, page_height / height)
        if min(width, height) < 720 or max(width, height) < 1280:
            print(f"Ilustración por debajo de HD: {path.relative_to(root)} ({width} × {height})", file=sys.stderr)
        jpeg = BytesIO()
        ImageEnhance.Color(raster).enhance(0.70).save(jpeg, format="JPEG", quality=95)
    jpeg.seek(0)
    return ImageReader(jpeg), width * scale, height * scale


class GuideDocument(SimpleDocTemplate):
    section_background = None
    page_backgrounds = None

    def afterPage(self):
        if self.page_backgrounds is not None:
            self.page_backgrounds.append(self.section_background)

    def afterFlowable(self, flowable):
        if hasattr(flowable, "guide_background"):
            self.section_background = flowable.guide_background
        bookmark = getattr(flowable, "guide_bookmark", None)
        if bookmark is not None:
            title, key, level = bookmark
            self.canv.bookmarkPage(key)
            self.canv.addOutlineEntry(title, key, level=level, closed=level == 0)


output.parent.mkdir(parents=True, exist_ok=True)
def document(destination):
    return GuideDocument(
        destination, pagesize=A4,
        leftMargin=54, rightMargin=54, topMargin=61, bottomMargin=54,
        title="The Witcher 3 · El diario de Geralt", pageCompression=1,
    )


background_origins = background_sections(order)
unmapped = sorted(background_origins - illustrations.keys())
if unmapped:
    parser.exit(1, "Faltan fondos asociados a las entradas: " + ", ".join(map(str, unmapped)) + "\n")
required = (
    {cover, portrait}
    | {illustrations[origin] for origin in background_origins}
    | set(glossary_art.values())
)
missing = sorted(path for path in required if not path.is_file())
if missing:
    parser.exit(1, "Faltan ilustraciones registradas en GitHub:\n" + "\n".join(str(path) for path in missing) + "\n")

red = colors.HexColor("#7A2728")
stone = colors.HexColor("#63554F")
title = ParagraphStyle("Título", fontName="Times-Bold", fontSize=28, leading=32, textColor=red, spaceAfter=20)
heading = ParagraphStyle("Encabezado", fontName="Times-Bold", fontSize=19, leading=23, textColor=red, spaceBefore=9, spaceAfter=10, keepWithNext=True)
body = ParagraphStyle("Texto", fontName="Times-Roman", fontSize=12, leading=17, spaceAfter=9, textColor=colors.HexColor("#231C18"))
choice = ParagraphStyle("Decisión", parent=body, fontSize=11, leading=15, spaceAfter=5)
text_backing = colors.Color(0.97, 0.94, 0.90, alpha=0.9)
illustrated_title = ParagraphStyle("Título sobre ilustración", parent=title, backColor=text_backing, borderPadding=6)
illustrated_heading = ParagraphStyle("Encabezado sobre ilustración", parent=heading, backColor=text_backing, borderPadding=6)
illustrated_body = ParagraphStyle("Texto sobre ilustración", parent=body, backColor=text_backing, borderPadding=(3, 6, 3, 6))
illustrated_profile = ParagraphStyle("Ficha ilustrada", parent=illustrated_body, rightIndent=185)
registered_backgrounds = set(glossary_art.values())


def append_glossary_page(story, label, key, level, content="", fallback=None):
    story.append(PageBreak())
    background = glossary_art.get(key, fallback)
    has_backing = background in registered_backgrounds
    section_heading = Paragraph(escape(label), illustrated_title if has_backing else title)
    section_heading.guide_background = background
    section_heading.guide_bookmark = (label, key, level)
    story.append(section_heading)
    if content:
        style = body
        if has_backing:
            style = illustrated_profile if level == 2 else illustrated_body
        story.append(Paragraph(escape(content).replace("\n", "<br/>"), style))


def build_story(pdf):
    available = pdf.width - 12
    story = [artwork(cover, available, pdf.height - 14), PageBreak(), artwork(portrait, available, pdf.height - 14)]
    for entry in order:
        origin = entry["origen"]
        if origin not in texts or origin == 1:
            continue
        label = entry["titulo"]
        content = texts[origin].strip()
        if origin == 470:
            introduction, _, characters = content.partition("\n\nPersonajes\n\n")
            append_glossary_page(story, "Glosario", "seccion-470", 0, introduction, illustrations[origin])
            if characters:
                append_glossary_page(story, "Personajes", "personajes", 1)
                for name, details in sorted(profile_blocks(characters), key=lambda profile: spanish_sort(profile[0])):
                    append_glossary_page(story, name, f"personaje:{name}", 2, details)
            continue
        if 471 <= origin <= 518:
            if re.match(r"^4\.\d+ · ", label):
                family = label.partition(" · ")[2]
                append_glossary_page(story, family, f"familia:{family}", 1, fallback=illustrations[origin])
            for name, details in profile_blocks(content):
                append_glossary_page(story, name, f"criatura:{origin}:{name}", 2, details)
            continue
        boxes = decisions.get(str(origin), [])
        mission = 17 <= origin <= 457 or 712 <= origin <= 771
        chapter = bool(re.match(r"^\d+ · ", label))
        section_art = glossary_art.get(f"seccion:{origin}")
        illustration = section_art or illustrations.get(origin)
        if not content and not boxes and not chapter and illustration is None:
            continue
        if section_art or origin in background_origins or mission or chapter or origin in {2, 117, 142, 470}:
            story.append(PageBreak())
        if section_art:
            section_style = illustrated_title if chapter else illustrated_heading
        else:
            section_style = title if chapter else heading
        section_heading = Paragraph(escape(label), section_style)
        section_heading.guide_background = illustration if section_art or origin in background_origins else None
        if chapter or origin == 2:
            section_heading.guide_bookmark = (label, f"seccion-{origin}", 0)
        elif re.match(r"^\d+\.\d+ · ", label) or origin in {117, 142}:
            section_heading.guide_bookmark = (label, f"seccion-{origin}", 1)
        story.append(section_heading)
        for block in re.split(r"\n\s*\n", content):
            if block.strip():
                story.append(Paragraph(escape(block).replace("\n", "<br/>"), illustrated_body if section_art else body))
        for group in boxes:
            elements = [Paragraph("<b>" + escape(group["tema"]) + "</b>", choice)]
            for option in group["opciones"]:
                elements.append(Paragraph("<b>" + escape(option["respuesta"]) + "</b><br/>" + escape(option["consecuencia"]), choice))
            table = Table([[element] for element in elements], colWidths=[pdf.width], splitByRow=1)
            table.setStyle(TableStyle([
                ("BOX", (0, 0), (-1, -1), 0.65, red),
                ("BACKGROUND", (0, 0), (-1, -1), colors.HexColor("#F7EFEB")),
                ("LEFTPADDING", (0, 0), (-1, -1), 11),
                ("RIGHTPADDING", (0, 0), (-1, -1), 11),
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
            ]))
            story.append(KeepTogether([table, Spacer(1, 9)]))
    return story


def furniture(canvas, document, has_backing=False):
    width, height = A4
    canvas.setFont("Times-Roman", 9)
    folio = str(document.page)
    running_header = "THE WITCHER 3   /   EL DIARIO DE GERALT"
    if has_backing:
        canvas.setFillColor(text_backing)
        if document.page > 1:
            header_width = canvas.stringWidth(running_header)
            canvas.rect(document.leftMargin - 4, height - 40, header_width + 8, 13, stroke=0, fill=1)
        folio_width = canvas.stringWidth(folio)
        canvas.rect(width - document.rightMargin - folio_width - 4, 28, folio_width + 8, 13, stroke=0, fill=1)
    canvas.setFillColor(stone)
    if document.page > 1:
        canvas.drawString(document.leftMargin, height - 37, running_header)
        canvas.setStrokeColor(colors.HexColor("#D6C8C0"))
        canvas.line(document.leftMargin, height - 44, width - document.rightMargin, height - 44)
    canvas.drawRightString(width - document.rightMargin, 31, folio)

# Lay out the text first so the section selected for each actual page can
# be painted before any text or folio is drawn in the final PDF.
page_backgrounds = []
layout = document(BytesIO())
layout.page_backgrounds = page_backgrounds
layout.build(build_story(layout))

def paint_page(canvas, doc):
    path = page_backgrounds[doc.page - 1]
    if path is not None:
        width, height = A4
        image, image_width, image_height = background_image(path)
        canvas.saveState()
        canvas.drawImage(image, (width - image_width) / 2, (height - image_height) / 2,
                         width=image_width, height=image_height)
        canvas.restoreState()
    furniture(canvas, doc, has_backing=path in registered_backgrounds)

pdf = document(str(output))
pdf.build(build_story(pdf), onFirstPage=paint_page, onLaterPages=paint_page)
print(output)
