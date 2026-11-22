import argparse
import json
import re
from io import BytesIO
from pathlib import Path
from xml.sax.saxutils import escape

from PIL import Image, ImageEnhance, ImageOps
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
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

class BodyArtwork(PDFImage):
    def wrap(self, available_width, available_height):
        max_height = min(360, max(110, available_height - self.spaceBefore - self.spaceAfter))
        scale = min(available_width / self.imageWidth, max_height / self.imageHeight)
        self.drawWidth = self.imageWidth * scale
        self.drawHeight = self.imageHeight * scale
        return super().wrap(available_width, available_height)


def artwork(path, width, height, image_type=PDFImage):
    with Image.open(path) as source:
        raster = ImageOps.exif_transpose(source).convert("RGB")
        scale = min(width / raster.width, height / raster.height)
        image = BytesIO()
        ImageEnhance.Color(raster).enhance(0.70).save(
            image, format="JPEG", quality=92, optimize=True
        )
    image.seek(0)
    return image_type(image, width=raster.width * scale, height=raster.height * scale)

class GuideDocument(SimpleDocTemplate):
    def afterFlowable(self, flowable):
        bookmark = getattr(flowable, "guide_bookmark", None)
        if bookmark is not None:
            title, key, level = bookmark
            self.canv.bookmarkPage(key)
            self.canv.addOutlineEntry(title, key, level=level, closed=level == 0)


output.parent.mkdir(parents=True, exist_ok=True)
pdf = GuideDocument(
    str(output), pagesize=A4,
    leftMargin=54, rightMargin=54, topMargin=61, bottomMargin=54,
    title="The Witcher 3 · El diario de Geralt", pageCompression=1,
)
available = pdf.width - 12
required = {cover, portrait} | {illustrations[item["origen"]] for item in order if item["origen"] in illustrations and item["origen"] in texts and item["origen"] != 1}
missing = sorted(path for path in required if not path.is_file())
if missing:
    parser.exit(1, "Faltan ilustraciones registradas en GitHub:\n" + "\n".join(str(path) for path in missing) + "\n")

red = colors.HexColor("#7A2728")
stone = colors.HexColor("#63554F")
title = ParagraphStyle("Título", fontName="Times-Bold", fontSize=28, leading=32, textColor=red, spaceAfter=20)
heading = ParagraphStyle("Encabezado", fontName="Times-Bold", fontSize=19, leading=23, textColor=red, spaceBefore=9, spaceAfter=10, keepWithNext=True)
body = ParagraphStyle("Texto", fontName="Times-Roman", fontSize=12, leading=17, spaceAfter=9, textColor=colors.HexColor("#231C18"))
choice = ParagraphStyle("Decisión", parent=body, fontSize=11, leading=15, spaceAfter=5)
story = [artwork(cover, available, pdf.height - 14), PageBreak(), artwork(portrait, available, pdf.height - 14)]
for entry in order:
    origin = entry["origen"]
    if origin not in texts or origin == 1:
        continue
    label = entry["titulo"]
    content = texts[origin].strip()
    boxes = decisions.get(str(origin), [])
    mission = 17 <= origin <= 457 or 712 <= origin <= 771
    chapter = bool(re.match(r"^\d+ · ", label))
    bestiary_family = bool(re.match(r"^4\.\d+ · ", label))
    illustration = illustrations.get(origin)
    if not content and not boxes and not (chapter or bestiary_family) and illustration is None:
        continue
    if mission or chapter or origin in {2, 117, 142, 470}:
        story.append(PageBreak())
    section_heading = Paragraph(escape(label), title if chapter else heading)
    if chapter or origin == 2:
        section_heading.guide_bookmark = (label, f"seccion-{origin}", 0)
    elif re.match(r"^\d+\.\d+ · ", label) or origin in {117, 142}:
        section_heading.guide_bookmark = (label, f"seccion-{origin}", 1)
    story.append(section_heading)
    character_profiles = False
    for block in re.split(r"\n\s*\n", content):
        if not block.strip():
            continue
        if origin == 470 and block == "Personajes":
            profiles_heading = Paragraph("Personajes", heading)
            profiles_heading.guide_bookmark = ("Personajes", "personajes", 1)
            story.append(profiles_heading)
            character_profiles = True
            continue
        name, separator, details = block.partition(". ")
        is_profile = bool(separator) and (character_profiles or 471 <= origin <= 518)
        if is_profile:
            formatted = f"<b>{escape(name)}</b>{separator}{escape(details)}"
        else:
            formatted = escape(block)
        paragraph = Paragraph(formatted.replace("\n", "<br/>"), body)
        story.append(KeepTogether([paragraph]) if is_profile else paragraph)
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
    if illustration is not None:
        illustration_block = artwork(illustration, available, 360, BodyArtwork)
        illustration_block.spaceBefore = 9
        illustration_block.spaceAfter = 12
        story.append(illustration_block)

def furniture(canvas, document):
    width, height = A4
    canvas.setFont("Times-Roman", 9)
    canvas.setFillColor(stone)
    if document.page > 1:
        canvas.drawString(document.leftMargin, height - 37, "THE WITCHER 3   /   EL DIARIO DE GERALT")
        canvas.setStrokeColor(colors.HexColor("#D6C8C0"))
        canvas.line(document.leftMargin, height - 44, width - document.rightMargin, height - 44)
    canvas.drawRightString(width - document.rightMargin, 31, str(document.page))

pdf.build(story, onFirstPage=furniture, onLaterPages=furniture)
print(output)
