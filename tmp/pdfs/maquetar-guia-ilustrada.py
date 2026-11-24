import argparse
import json
import re
import sys
import unicodedata
from functools import lru_cache
from io import BytesIO
from math import ceil
from pathlib import Path
from xml.sax.saxutils import escape

from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageOps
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


def section_background(origin):
    return glossary_art.get(f"seccion:{origin}") or illustrations.get(origin)


def is_atlas(origin):
    return 814 <= origin <= 824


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
    text_top = None
    text_bottom = None
    text_width = 0

    def afterPage(self):
        if self.page_backgrounds is not None:
            self.page_backgrounds.append((self.section_background, self.text_top, self.text_bottom, self.text_width))
        self.text_top = None
        self.text_bottom = None
        self.text_width = 0

    def afterFlowable(self, flowable):
        if self.page_backgrounds is not None and isinstance(flowable, (Paragraph, Table)):
            # El marco de ReportLab ya ha avanzado hasta el borde inferior del bloque.
            self.text_bottom = self.frame._y
            width = self.width
            if isinstance(flowable, Paragraph):
                if self.text_top is None:
                    self.text_top = self.text_bottom + flowable.height
                width = max(flowable.getActualLineWidths0(), default=0)
            self.text_width = max(self.text_width, width)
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


illustrated_origins = {
    entry["origen"] for entry in order
    if entry["origen"] in texts and entry["origen"] != 1 and not is_atlas(entry["origen"])
}
unmapped = sorted(origin for origin in illustrated_origins if section_background(origin) is None)
if unmapped:
    parser.exit(1, "Faltan fondos asociados a las entradas: " + ", ".join(map(str, unmapped)) + "\n")
required = (
    {cover, portrait}
    | {section_background(origin) for origin in illustrated_origins}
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
illustrated_profile = ParagraphStyle("Ficha ilustrada", parent=body, rightIndent=185)


def append_glossary_page(story, label, key, level, content="", fallback=None):
    story.append(PageBreak())
    background = glossary_art.get(key, fallback)
    if key.startswith("personaje:") and key in glossary_art:
        story.append(Spacer(1, 250))
    section_heading = Paragraph(escape(label), title)
    section_heading.guide_background = background
    section_heading.guide_bookmark = (label, key, level)
    story.append(section_heading)
    if content:
        style = illustrated_profile if level == 2 and key in glossary_art else body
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
                character_background = glossary_art.get("personajes", illustrations[origin])
                append_glossary_page(story, "Personajes", "personajes", 1, fallback=character_background)
                for name, details in sorted(profile_blocks(characters), key=lambda profile: spanish_sort(profile[0])):
                    append_glossary_page(story, name, f"personaje:{name}", 2, details, fallback=character_background)
            continue
        if 471 <= origin <= 518:
            if re.match(r"^4\.\d+ · ", label):
                family = label.partition(" · ")[2]
                family_key = f"familia:{family}"
                family_background = glossary_art.get(family_key, illustrations[origin])
                append_glossary_page(story, family, family_key, 1, fallback=family_background)
            for name, details in profile_blocks(content):
                append_glossary_page(story, name, f"criatura:{origin}:{name}", 2, details, fallback=family_background)
            continue
        boxes = decisions.get(str(origin), [])
        mission = 17 <= origin <= 457 or 712 <= origin <= 771
        chapter = bool(re.match(r"^\d+ · ", label))
        illustration = section_background(origin)
        use_background = not is_atlas(origin) and illustration is not None
        if not content and not boxes and not chapter and illustration is None:
            continue
        if use_background or mission or chapter or origin in {2, 117, 142, 470}:
            story.append(PageBreak())
        section_style = title if chapter else heading
        section_heading = Paragraph(escape(label), section_style)
        section_heading.guide_background = illustration if use_background else None
        if chapter or origin == 2:
            section_heading.guide_bookmark = (label, f"seccion-{origin}", 0)
        elif re.match(r"^\d+\.\d+ · ", label) or origin in {117, 142}:
            section_heading.guide_bookmark = (label, f"seccion-{origin}", 1)
        story.append(section_heading)
        for block in re.split(r"\n\s*\n", content):
            if block.strip():
                story.append(Paragraph(escape(block).replace("\n", "<br/>"), body))
        for group in boxes:
            elements = [Paragraph("<b>" + escape(group["tema"]) + "</b>", choice)]
            for option in group["opciones"]:
                elements.append(Paragraph("<b>" + escape(option["respuesta"]) + "</b><br/>" + escape(option["consecuencia"]), choice))
            table = Table([[element] for element in elements], colWidths=[pdf.width], splitByRow=1)
            table.setStyle(TableStyle([
                ("LEFTPADDING", (0, 0), (-1, -1), 11),
                ("RIGHTPADDING", (0, 0), (-1, -1), 11),
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
            ]))
            story.append(KeepTogether([table, Spacer(1, 9)]))
    return story


running_header = "THE WITCHER 3   /   EL DIARIO DE GERALT"


def furniture(canvas, document):
    width, height = A4
    canvas.setFont("Times-Roman", 9)
    folio = str(document.page)
    canvas.setFillColor(stone)
    if document.page > 1:
        canvas.drawString(document.leftMargin, height - 37, running_header)
    canvas.drawRightString(width - document.rightMargin, 31, folio)

# Lay out the text first so the section selected for each actual page can
# be painted before any text or folio is drawn in the final PDF.
page_backgrounds = []
layout = document(BytesIO())
layout.page_backgrounds = page_backgrounds
layout.build(build_story(layout))

@lru_cache(maxsize=32)
def text_backdrop(width, height):
    mask = Image.new("L", (width + 32, height + 32))
    ImageDraw.Draw(mask).rectangle((16, 16, width + 15, height + 15), fill=226)
    backdrop = Image.new("RGBA", mask.size, (255, 250, 240))
    backdrop.putalpha(mask.filter(ImageFilter.GaussianBlur(5)))
    return ImageReader(backdrop)


def paint_backdrop(canvas, x, y, width, height):
    raster_width, raster_height = ceil(width), ceil(height)
    canvas.drawImage(text_backdrop(raster_width, raster_height), x - 16, y - 16,
                     width=raster_width + 32, height=raster_height + 32, mask="auto")


def paint_page(canvas, doc):
    path, text_top, text_bottom, text_width = page_backgrounds[doc.page - 1]
    if path is not None:
        width, height = A4
        image, image_width, image_height = background_image(path)
        canvas.saveState()
        canvas.drawImage(image, (width - image_width) / 2, (height - image_height) / 2,
                         width=image_width, height=image_height)
        canvas.restoreState()
        header_width = canvas.stringWidth(running_header, "Times-Roman", 9)
        if text_top is not None and text_top > height - 120:
            bottom = text_bottom - 10
            paint_backdrop(canvas, doc.leftMargin - 10, bottom, max(text_width, header_width) + 26,
                           height - 25 - bottom)
        else:
            paint_backdrop(canvas, doc.leftMargin - 10, height - 47, header_width + 20, 28)
            if text_bottom is not None:
                bottom = text_bottom - 10
                top = text_top or height - doc.topMargin
                paint_backdrop(canvas, doc.leftMargin - 10, bottom, text_width + 26, top + 10 - bottom)
        paint_backdrop(canvas, width - doc.rightMargin - 36, 21, 46, 26)
    furniture(canvas, doc)

pdf = document(str(output))
pdf.build(build_story(pdf), onFirstPage=paint_page, onLaterPages=paint_page)
print(output)
