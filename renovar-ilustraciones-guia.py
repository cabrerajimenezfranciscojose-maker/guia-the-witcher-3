from io import BytesIO
import gc
import json
from pathlib import Path
import shutil
import subprocess
import sys

from PIL import Image
from reportlab.pdfgen.canvas import Canvas
from pypdf import PdfReader, PdfWriter
from pypdf.generic import BooleanObject, ContentStream, FloatObject, NameObject

root = Path(__file__).resolve().parent
edition = root/'edicion-blanca'
out = (root/'revision/pdf').resolve()
out.mkdir(parents=True, exist_ok=True)
manifest_path = root/'manifiesto-edicion-blanca.json'
manifest = json.loads(manifest_path.read_text(encoding='utf8'))
records = json.loads((edition/'paginacion.json').read_text(encoding='utf8'))
assets_path = edition/'ilustraciones.json'
assets = json.loads(assets_path.read_text(encoding='utf8'))
changes = {int(k):Path(v) for k,v in json.loads(Path(sys.argv[1]).read_text(encoding='utf8')).items()}


def pdf_image(path):
    buffer = BytesIO()
    canvas = Canvas(buffer)
    canvas.drawImage(str(path),0,0,100,100)
    canvas.showPage()
    canvas.save()
    reader = PdfReader(buffer)
    ref = next(iter(reader.pages[0]['/Resources']['/XObject'].values()))
    ref.get_object()[NameObject('/Interpolate')]=BooleanObject(True)
    return ref


def replace_background(page,writer,asset):
    resources = page['/Resources']['/XObject']
    assert len(resources)==1
    resource = next(iter(resources))
    resources[resource] = asset.clone(writer)
    content=ContentStream(page.get_contents(),writer)
    for index,(operands,operator) in enumerate(content.operations):
        if operator==b'Do' and operands==[resource]:
            assert content.operations[index-1][1]==b'cm'
            width,height=float(page.mediabox.width),float(page.mediabox.height)
            image=asset.get_object()
            scale=max(width/image['/Width'],height/image['/Height'])
            w,h=image['/Width']*scale,image['/Height']*scale
            content.operations[index-1]=(list(map(FloatObject,[w,0,0,h,(width-w)/2,(height-h)/2])),b'cm')
            page.replace_contents(content)
            return
    raise ValueError('No se encontró la imagen de fondo')


positions={}
for index,record in enumerate(records):
    origin=record['origen']
    if origin in changes:
        assert 18 <= origin < 183
        positions[origin]=range(record['pagina'],records[index+1]['pagina'])
assert positions.keys()==changes.keys()
refs={origin:pdf_image(path) for origin,path in changes.items()}
chapter_start=manifest['misiones_principales_fondo_completo']['pagina_inicio']
outputs={}
for key,offset,name in [('pdf_vigente',1,'guia-the-witcher-3-ilustraciones-renovadas.pdf'),
                        ('pdf_misiones_principales',chapter_start,'misiones-principales-ilustraciones-renovadas.pdf')]:
    reader=PdfReader(root/manifest[key])
    writer=PdfWriter(clone_from=reader)
    for origin,numbers in positions.items():
        for page in numbers:
            replace_background(writer.pages[page-offset],writer,refs[origin])
    writer.write(out/name)
    verified=PdfReader(out/name)
    assert len(verified.pages)==len(reader.pages)
    for numbers in positions.values():
        for page in numbers:
            assert verified.pages[page-offset].extract_text()==reader.pages[page-offset].extract_text()
    outputs[key]=name
    print('PDF comprobado:',name,flush=True)
    del writer, reader, verified
    gc.collect()

for origin,numbers in positions.items():
    page=numbers.start
    subprocess.run(['pdftoppm','-f',str(page),'-l',str(page),'-singlefile','-r','105','-png',
        str(out/outputs['pdf_vigente']),str(out/f'ilustracion-renovada-pagina-{page}')],check=True)

if '--guardar' in sys.argv:
    for key,name in outputs.items():
        destination=root/'output/pdf'/name
        temporary=destination.with_suffix('.tmp.pdf')
        shutil.copy2(out/name,temporary)
        temporary.replace(destination)
        manifest[key]=destination.relative_to(root).as_posix()
    audit_path=edition/'principales-fondos-completos.json'
    audit=json.loads(audit_path.read_text(encoding='utf8'))
    for origin,path in changes.items():
        relative=f'color/renovada-mision-{origin:03d}.png'
        shutil.copy2(path,edition/relative)
        assets[str(origin)]=relative
        next(row for row in audit if row['origen']==origin)['ilustracion']='edicion-blanca/'+relative
        with Image.open(path) as image:
            resolution=list(image.size)
        manifest['edicion_hd']['ilustraciones_nuevas'][str(origin)]={
            'resolucion_nativa_px':resolution,'paginas':list(positions[origin])}
    if 22 in changes:
        manifest['criterio_visual_espadas']={
            'referencia':'edicion-blanca/color/portada-escritorio-vela-apagada.png',
            'plata':'Hoja clara grabada, empuñadura negra, pomo de lobo y guarda angulada.',
            'acero':'Hoja lisa con canal, empuñadura marrón, pomo facetado y guarda recta.',
            'continuidad':'Dos espadas y dos vainas en cada brujo equipado, salvo Ciri. Si una espada está en la mano, su vaina debe verse vacía.',
            'grifo_aprobado':list(positions[22]),
        }
    for path,data in [(assets_path,assets),(audit_path,audit),(manifest_path,manifest)]:
        path.write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf8')
    source=root/'tmp/pdfs/maquetar-edicion-blanca.py'
    code=source.read_text(encoding='utf8').replace(
        "full_bleed=Path(artwork).name=='prologo-kaer-morhen-nuevo.png'",
        "full_bleed=Path(artwork).name=='prologo-kaer-morhen-nuevo.png' or Path(artwork).name.startswith('renovada-mision-')")
    compile(code,str(source),'exec')
    source.write_text(code,encoding='utf8')
print({origin:list(pages) for origin,pages in positions.items()},flush=True)

