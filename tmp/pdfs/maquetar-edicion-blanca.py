from pathlib import Path
import json
import re
import math
from xml.sax.saxutils import escape

from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import BaseDocTemplate, Frame, PageTemplate, Paragraph, Spacer, PageBreak, Image, Flowable
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from reportlab.lib.utils import ImageReader
from reportlab.pdfgen.canvas import Canvas

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / 'edicion-blanca'
W, H = 595.275590551, 841.88976378
MARGIN = 43
WIDTH = W - MARGIN * 2
pdfmetrics.registerFont(TTFont('Pristina', 'C:/Windows/Fonts/PRISTINA.TTF'))



def soften_artwork(canvas, x0, y0, x1, y1, strength=.60, feather=55):
    canvas.saveState()
    canvas.setFillColorRGB(1,.985,.95)
    layers=28
    weights=[math.sin((i+1)/(layers+1)*math.pi/2)**2 for i in range(layers)]
    factor=-math.log(1-strength)/sum(weights)
    for i,weight in enumerate(weights):
        spread=feather*(1-i/(layers-1))
        canvas.setFillAlpha(1-math.exp(-factor*weight))
        canvas.roundRect(x0-spread,y0-spread,x1-x0+2*spread,y1-y0+2*spread,max(5,spread+5),stroke=0,fill=1)
    canvas.restoreState()


def note_text_zone(canvas, x0, y0, x1, y1):
    if getattr(canvas,'_main_art',None):
        if not hasattr(canvas,'_main_text_zones'):canvas._main_text_zones=[]
        canvas._main_text_zones.append((x0-4,y0-3,x1+4,y1+3))


class ReadableParagraph(Paragraph):
    def drawOn(self,canvas,x,y,_sW=0):
        measured=pdfmetrics.stringWidth(self.getPlainText(),self.style.fontName,self.style.fontSize)
        width=min(self.width,measured)
        left=x+(self.width-width)/2 if self.style.alignment==TA_CENTER else x
        descent=min(0,self.style.leading-self.style.fontSize+pdfmetrics.getDescent(self.style.fontName,self.style.fontSize))
        note_text_zone(canvas,left,y+descent,left+width,y+self.height)
        super().drawOn(canvas,x,y,_sW)


Paragraph=ReadableParagraph


class MainBackgroundMarker(Flowable):
    width=0
    height=0
    keepWithNext=True
    def __init__(self,document,filename):
        super().__init__()
        self.document=document
        self.filename=filename
    def drawOn(self,canvas,x,y,_sW=0):
        self.document.active_main_art=self.filename
        canvas._main_art=self.filename


class DiaryCanvas(Canvas):
    def beginText(self, x=0, y=0, direction=None):
        self.setStrokeColor(self._fillColorObj)
        text = super().beginText(x, y, direction)
        original = text.setFont

        def set_font(name, size, leading=None):
            original(name, size, leading)
            text.setTextRenderMode(2 if name == 'Pristina' else 0)
        text.setFont = set_font
        original_color = text.setFillColor
        def set_text_color(*args, **kwargs):
            original_color(*args, **kwargs)
            text.setStrokeColor(*args, **kwargs)
        text.setFillColor = set_text_color
        return text


    def showPage(self):
        original=self._code
        self._code=[]
        artwork=getattr(self,'_main_art',None)
        if self._pageNumber>=3 or artwork:
            self.saveState()
            self.setFillColorRGB(0.953,0.898,0.784)
            self.rect(0,0,W,H,stroke=0,fill=1)
            if artwork:
                self._code.append('% MAIN_FULL_PAGE_ART')
                reader=ImageReader(artwork)
                reader.jpeg_fh=lambda: None
                iw,ih=reader.getSize()
                full_bleed=Path(artwork).name=='prologo-kaer-morhen-nuevo.png' or Path(artwork).name.startswith('renovada-mision-') or Path(artwork).name.startswith('renovada-mision-') or Path(artwork).name.startswith('renovada-mision-') or Path(artwork).name.startswith('renovada-mision-') or Path(artwork).name.startswith('renovada-mision-') or Path(artwork).name.startswith('renovada-mision-')
                scale=max(W/iw,H/ih)*(1 if full_bleed else 1.27)
                width,height=iw*scale,ih*scale
                self.drawImage(reader,(W-width)/2,(H-height)/2,width,height,mask=None if full_bleed else [232,255,232,255,232,255])
                zones=getattr(self,'_main_text_zones',[])
                if zones:
                    union=(min(z[0] for z in zones),min(z[1] for z in zones),max(z[2] for z in zones),max(z[3] for z in zones))
                    soften_artwork(self,*union,strength=.60,feather=55)
            self.restoreState()
        self._code=self._code+original
        if self._pageNumber>2 and self._pageNumber!=5:
            draw_folio(self,self._pageNumber,on_image=bool(artwork))
        super().showPage()



class Art(Flowable):
    def __init__(self, filename, width, height):
        Flowable.__init__(self)
        self.filename = str(filename)
        self.width = width
        self.height = height

    def wrap(self, available_width, available_height):
        if available_height >= 150:
            self.height = min(self.height, available_height - 2)
        return self.width, self.height

    def draw(self):
        self.canv.drawImage(self.filename, 0, 0, self.width, self.height, preserveAspectRatio=True, anchor='c', mask='auto')


class Portrait(Flowable):
    width = WIDTH
    height = H - 86

    def drawOn(self, canvas, x, y, _sW=0):
        canvas.drawImage(str(OUT/'color/retrato-encuadre-completo.png'),0,0,W,H)


class Cover(Flowable):
    width = WIDTH
    height = H - 86

    def drawOn(self, canvas, x, y, _sW=0):
        canvas.saveState()
        canvas.drawImage(str(OUT/'color/portada-escritorio-vela-apagada.png'),0,0,W,H)
        logo=ImageReader(str(OUT/'color/logotipo-remastered-oficial.png'))
        logo_width,logo_height=logo.getSize()
        rendered_width=400
        rendered_height=rendered_width*logo_height/logo_width
        canvas.drawImage(logo,(W-rendered_width)/2,H-34-rendered_height,rendered_width,rendered_height,mask='auto')
        canvas.setFillColorRGB(0.8,0,0)
        canvas.setStrokeColorRGB(0.8,0,0)
        canvas.setLineWidth(.75)
        canvas.setLineWidth(.5)
        canvas.setFont('Pristina',32)
        canvas.restoreState()


def draw_folio(canvas, page_number, on_image=False):
    canvas.saveState()
    canvas.setLineWidth(.3)
    canvas.setFont('Pristina',18)
    label=str(page_number)
    label_width=pdfmetrics.stringWidth(label,'Pristina',18)
    if on_image:
        soften_artwork(canvas,W-MARGIN-label_width-2,13,W-MARGIN+2,38,strength=.60,feather=20)
    canvas.setFillColorRGB(1,0,0)
    canvas.setStrokeColorRGB(1,0,0)
    canvas.drawRightString(W-MARGIN,22,label)
    canvas.restoreState()


class MainChapterOpening(Flowable):
    width = WIDTH
    height = H - 86

    def drawOn(self, canvas, x, y, _sW=0):
        canvas.saveState()
        canvas._code.append('% MAIN_FULL_PAGE_ART')
        canvas.drawImage(str(OUT/'color/apertura-misiones-principales-completa.png'),0,0,W,H)
        canvas.setFillColorRGB(0,0,0)
        canvas.setStrokeColorRGB(0,0,0)
        canvas.setLineWidth(.25)
        caption = heading('1 · Misiones principales')
        _,caption_height = caption.wrap(WIDTH,150)
        soften_artwork(canvas,MARGIN,H-40-caption_height-35,W-MARGIN,H-30,strength=.30,feather=45)
        caption.drawOn(canvas,MARGIN,H-40-caption_height)
        draw_folio(canvas,5,on_image=True)
        canvas.restoreState()


class Marker(Flowable):
    width = 0
    height = 0

    def draw(self):
        pass


body = ParagraphStyle('Cuerpo', fontName='Pristina', fontSize=18, leading=24, spaceAfter=12, textColor='#000000', allowWidows=0, allowOrphans=0)
subtitle = ParagraphStyle('Subtitulo', fontName='Pristina', alignment=TA_CENTER, fontSize=28, leading=36, spaceBefore=14, spaceAfter=24, keepWithNext=True, allowWidows=0, allowOrphans=0, textColor='#FF0000')
subindex = ParagraphStyle('Subindice', parent=subtitle, fontSize=32, leading=38, spaceBefore=13, spaceAfter=10, keepWithNext=False, alignment=TA_LEFT, textColor='#FF0000')
title = ParagraphStyle('Titulo', fontName='Pristina', alignment=TA_CENTER, fontSize=44, leading=54, spaceAfter=34, keepWithNext=True, allowWidows=0, allowOrphans=0, textColor='#FF0000')
number = ParagraphStyle('Numeracion', fontName='Pristina', fontSize=16, leading=21, spaceAfter=12, keepWithNext=True)
index_style = ParagraphStyle('EntradaIndice', fontName='Pristina', fontSize=16, leading=22, spaceAfter=9, textColor='#FF0000')
index_title = ParagraphStyle('TituloIndice', parent=title, alignment=TA_CENTER)


class Edition(BaseDocTemplate):
    def __init__(self, filename):
        super().__init__(str(filename), pagesize=(W,H), leftMargin=MARGIN, rightMargin=MARGIN, topMargin=40, bottomMargin=45, title='El diario de Geralt de Rivia', author='Guía ilustrada original')
        self.records = []
        self.active_main_art=None
        self.addPageTemplates(PageTemplate(id='blanco', frames=[Frame(MARGIN,45,WIDTH,H-85,id='texto',leftPadding=0,rightPadding=0,topPadding=0,bottomPadding=0)], onPage=self.footer))

    def footer(self, canvas, doc):
        canvas._main_art=self.active_main_art
        canvas._main_text_zones=[]
        canvas.setFillColorRGB(0,0,0)
        canvas.setStrokeColorRGB(0,0,0)
        canvas.setLineWidth(.25)


    def afterFlowable(self, flowable):
        if hasattr(flowable, 'source_id'):
            key = 'entrada-' + str(flowable.source_id)
            self.canv.bookmarkPage(key)
            self.canv.addOutlineEntry(flowable.bookmark_title, key, level=flowable.bookmark_level, closed=True)
            self.records.append({'origen':flowable.source_id,'pagina':self.page,'titulo':flowable.bookmark_title})


def markup(text):
    return escape(text).replace('\n','<br/>')


def acanthus_leaf(canvas, x, y, angle, size):
    canvas.saveState()
    canvas.translate(x,y)
    canvas.rotate(angle)
    canvas.scale(size/16,size/16)
    p=canvas.beginPath()
    p.moveTo(0,0)
    p.curveTo(-1,2,-5,3,-4,6)
    p.lineTo(-2,5)
    p.curveTo(-5,8,-5,11,-2,11)
    p.lineTo(-1,9)
    p.curveTo(-2,12,-1,14,0,16)
    p.curveTo(1,14,2,12,1,9)
    p.lineTo(2,11)
    p.curveTo(5,11,5,8,2,5)
    p.lineTo(4,6)
    p.curveTo(5,3,1,2,0,0)
    canvas.drawPath(p,stroke=0,fill=1)
    canvas.setStrokeColorRGB(0.953,0.898,0.784)
    canvas.setLineWidth(.45)
    p=canvas.beginPath()
    p.moveTo(0,1)
    p.curveTo(-.4,6,.4,11,0,14)
    canvas.drawPath(p,stroke=1,fill=0)
    canvas.restoreState()


def wolf_sword_ornament(canvas, middle, base, width):
    canvas.saveState()
    canvas.translate(middle,base)
    canvas.setStrokeColorRGB(1,0,0)
    canvas.setFillColorRGB(1,0,0)
    canvas.setLineWidth(.5)
    blade_length=width/2-6
    for sign in (-1,1):
        canvas.saveState()
        canvas.scale(sign,1)
        canvas.rotate(2)
        p=canvas.beginPath()
        p.moveTo(25,-1.7)
        p.lineTo(blade_length-9,-1.2)
        p.lineTo(blade_length,0)
        p.lineTo(blade_length-9,1.2)
        p.lineTo(25,1.7)
        p.lineTo(27,0)
        p.close()
        canvas.drawPath(p,stroke=1,fill=1)
        canvas.setStrokeColorRGB(0.953,0.898,0.784)
        canvas.setLineWidth(.35)
        canvas.line(30,0,blade_length-9,0)
        canvas.setStrokeColorRGB(1,0,0)
        canvas.setLineWidth(.8)
        p=canvas.beginPath()
        p.moveTo(23,-4.5)
        p.curveTo(22,-3,22.5,-1.5,23,0)
        p.curveTo(22.5,1.5,22,3,23,4.5)
        canvas.drawPath(p,stroke=1,fill=0)
        canvas.setLineWidth(2)
        canvas.line(12,0,21,0)
        canvas.setStrokeColorRGB(0.953,0.898,0.784)
        canvas.setLineWidth(.4)
        for xx in (14,16,18,20):canvas.line(xx-.5,-.8,xx+.5,.8)
        canvas.setFillColorRGB(1,0,0)
        pommel=canvas.beginPath()
        for i,(xx,yy) in enumerate([(9,0),(11,-2),(13,0),(11,2)]):
            if i==0:pommel.moveTo(xx,yy)
            else:pommel.lineTo(xx,yy)
        pommel.close()
        canvas.drawPath(pommel,stroke=0,fill=1)
        canvas.restoreState()
    wolf=[(-10,11),(-4,7),(0,8),(4,7),(10,11),(9,3),(12,1),(9,-1),(10,-4),(6,-3),(7,-7),(3,-6),(0,-11),(-3,-6),(-7,-7),(-6,-3),(-10,-4),(-9,-1),(-12,1),(-9,3)]
    p=canvas.beginPath()
    for i,(xx,yy) in enumerate(wolf):
        if i==0:p.moveTo(xx,yy)
        else:p.lineTo(xx,yy)
    p.close()
    canvas.drawPath(p,stroke=0,fill=1)
    canvas.setFillColorRGB(0.953,0.898,0.784)
    for points in [[(-8,8),(-5,6),(-8,4)],[(8,8),(5,6),(8,4)],[(-7,2),(-2,0),(-4,-1)],[(7,2),(2,0),(4,-1)],[(-3,-3),(0,-2),(3,-3),(0,-6)],[(-2,-6),(0,-8),(2,-6),(0,-9)]]:
        p=canvas.beginPath()
        for i,(xx,yy) in enumerate(points):
            if i==0:p.moveTo(xx,yy)
            else:p.lineTo(xx,yy)
        p.close()
        canvas.drawPath(p,stroke=0,fill=1)
    canvas.setStrokeColorRGB(0.953,0.898,0.784)
    canvas.setLineWidth(.45)
    for sign in (-1,1):
        p=canvas.beginPath()
        p.moveTo(sign*2,5)
        p.lineTo(sign*4,2)
        p.lineTo(sign*2,-2)
        p.moveTo(sign*8,-1)
        p.lineTo(sign*5,-4)
        canvas.drawPath(p,stroke=1,fill=0)
    canvas.restoreState()


class OrnamentalHeading(Paragraph):
    def drawOn(self, canvas, x, y, _sW=0):
        canvas.saveState()
        canvas.setStrokeColor(self.style.textColor)
        super().drawOn(canvas,x,y,_sW)
        canvas.restoreState()
        measured=pdfmetrics.stringWidth(self.getPlainText(),self.style.fontName,self.style.fontSize)
        if self.style is subindex:
            width=min(self.width,max(170,measured+70))
            scale=min(.7,max(.25,(self.style.spaceAfter-2)/22))
            base=y-1-11*scale
        else:
            width=min(self.width,max(140,min(300,measured+28)))
            scale=.62 if self.style.fontSize>=40 else .42
            descent=pdfmetrics.getDescent(self.style.fontName,self.style.fontSize)
            lowest=self.style.leading-self.style.fontSize+descent
            base=y+min(-3,lowest-4)-11*scale
        left=x+(self.width-width)/2 if self.style.alignment==TA_CENTER else x
        canvas.saveState()
        canvas.translate(left+width/2,base)
        canvas.scale(scale,scale)
        wolf_sword_ornament(canvas,0,0,width/scale)
        canvas.restoreState()
        note_text_zone(canvas,left,base-11*scale,left+width,base+11*scale)



def heading(text, style=title):
    return OrnamentalHeading(markup(text),style)


def blocks(text):
    result = []
    index_line = re.compile(r'^\s*\d+(?:\.\d+)*(?:\s*[·—–-]\s*|\.\s+).+')
    for block in re.split(r'\n\s*\n', text.strip()):
        if not block.strip():
            continue
        lines = block.splitlines()
        if any(index_line.match(line) for line in lines):
            pending = []
            for line in lines:
                if index_line.match(line):
                    if pending:
                        if len(pending)==1 and len(pending[0])<90 and not pending[0].endswith(('.',':',';','?','!')):
                            result.append(heading(pending[0],subtitle))
                        else:
                            result.append(Paragraph(markup('\n'.join(pending)),body))
                        pending=[]
                    result.append(heading(line,subindex))
                else:
                    pending.append(line)
            if pending:
                result.append(Paragraph(markup('\n'.join(pending)),body))
            continue
        if len(lines)>1 and len(lines[0])<90 and not lines[0].endswith(('.',':',';','?','!')):
            result.append(heading(lines[0],subtitle))
            remainder = '\n'.join(lines[1:])
            if remainder.strip():
                result.append(Paragraph(markup(remainder),body))
        else:
            result.append(Paragraph(markup(block),body))
    return result


def get_region(p, regions):
    if p.get('nivel') != 2 or p.get('categoria') not in ('Principales','Secundarias','Contratos de brujo','Contratos'):
        return ''
    if 'Prólogo' in p.get('prefijo',''):
        return 'Kaer Morhen'
    parent = '.'.join(p.get('prefijo','').split('.')[:2])
    return regions.get(parent,'')


DECISIONS=json.loads((OUT/'recuadros-decisiones.json').read_text(encoding='utf8'))

class DecisionCard(Flowable):
    def __init__(self, answer, consequence):
        super().__init__()
        self.width=WIDTH
        self.paragraph=Paragraph(
            '<font color="#FF0000">Respuesta / acción</font><br/>'+markup(answer)+
            '<br/><font color="#FF0000">Consecuencia</font><br/>'+markup(consequence),body)
    def wrap(self,aw,ah):
        self.width=min(WIDTH,aw)
        _,h=self.paragraph.wrap(self.width-28,10000)
        self.height=h+26
        return self.width,self.height
    def draw(self):
        canvas=self.canv
        canvas.saveState()
        canvas.setFillColorRGB(1,.985,.95)
        canvas.setFillAlpha(.10)
        canvas.roundRect(0,0,self.width,self.height,7,fill=1,stroke=0)
        canvas.setStrokeAlpha(1)
        canvas.setStrokeColorRGB(1,0,0)
        canvas.setLineWidth(.7)
        canvas.roundRect(0,0,self.width,self.height,7,fill=0,stroke=1)
        canvas.restoreState()
        canvas.saveState()
        canvas.translate(14,13)
        self.paragraph.canv=canvas
        self.paragraph.draw()
        canvas.restoreState()
    def drawOn(self,canvas,x,y,_sW=0):
        note_text_zone(canvas,x,y,x+self.width,y+self.height)
        super().drawOn(canvas,x,y,_sW)


def decision_boxes(source_id):
    groups=DECISIONS.get(str(source_id),[])
    result=[]
    for group in groups:
        result.append(heading('Decisiones y consecuencias · '+group['tema'],subtitle))
        if group.get('condicion'):
            condition_style=ParagraphStyle('CondicionDecision',parent=body,keepWithNext=True)
            result.append(Paragraph(markup(group['condicion']),condition_style))
        for option in group['opciones']:
            result.append(DecisionCard(option['respuesta'],option['consecuencia']))
            result.append(Spacer(1,10))
    return result


def build(sample=False, proof=False):
    pages = json.loads((ROOT/'edicion-diario/textos-revisados.json').read_text(encoding='utf8'))
    manifest = json.loads((ROOT/'manifiesto-edicion-pluma.json').read_text(encoding='utf8'))
    current = {p['pagina']:p for p in manifest['paginas']}
    for p in pages:
        m = current.get(p['pagina'],{})
        if 'texto_actual' in m:
            p['texto_diario'] = m['texto_actual']
        if m.get('titulo'):
            p['titulo'] = m['titulo']
    pages[517]['texto_diario'] = pages[517]['texto_diario'].replace(
        'las misiones principales de Blood and Wine y el capítulo de decisiones',
        'La noche de los colmillos largos y Tesham Mutna')
    pages[1]['titulo'] = ''
    pages[469]['titulo'] = 'Glosario'
    # Las busquedas de tesoro se integran como secundarias por region.
    destination_regions = {'19.1':'14.1','19.2':'14.2','19.3':'14.3','19.4':'14.4','19.5':'14.7','19.6':'14.8'}
    region_names = {'14.1':'Huerto Blanco','14.2':'Velen','14.3':'Novigrado y Oxenfurt','14.4':'Skellige','14.7':'Novigrado y Oxenfurt — Hearts of Stone','14.8':'Toussaint — Blood and Wine'}
    treasure_groups = {key:[] for key in destination_regions.values()}
    treasure_references = {}
    treasure_audit = []
    for old_region,destination in destination_regions.items():
        existing = [int(p['prefijo'].split('.')[2]) for p in pages if p.get('prefijo','').startswith(destination+'.')]
        next_number = max(existing,default=0)
        selected = [p for p in pages if p.get('prefijo','').startswith(old_region+'.') and p.get('nivel')==2]
        for item in selected:
            next_number += 1
            old_prefix = item['prefijo']
            name = item['titulo']
            new_prefix = destination+'.'+str(next_number)
            treasure_references[old_prefix] = new_prefix
            item['prefijo'] = new_prefix
            item['titulo'] = name+' — Búsqueda del tesoro'
            item['categoria'] = 'Secundarias'
            item['tipo_mision'] = 'Búsqueda del tesoro'
            item['region'] = region_names[destination]
            treasure_groups[destination].append(item)
            treasure_audit.append({'origen':item['pagina'],'mision':name,'tipo':'Búsqueda del tesoro','region':region_names[destination],'prefijo_original':old_prefix,'prefijo_secundarias_original':new_prefix,'encabezado':name+' — Búsqueda del tesoro — '+region_names[destination]})
    assert len(treasure_audit)==55
    reordered = []
    inserted = set()
    for position,item in enumerate(pages):
        prefix = item.get('prefijo','')
        if item['pagina'] in {entry['origen'] for entry in treasure_audit} or prefix=='19' or prefix.startswith('19.'):
            continue
        if prefix=='14':
            item['texto_diario'] += '\n\nIncluyo también las búsquedas de tesoro entre mis trabajos secundarios. Cada carta, nota o llave puede iniciar una misión; anoto su nombre, la región y el lugar donde seguir la pista.'
        if prefix=='14.3':
            item['titulo'] = 'Novigrado y Oxenfurt'
        if prefix in treasure_groups:
            item['texto_diario'] += '\n\nEn esta región reúno también mis búsquedas de tesoro, identificadas por el nombre de cada misión y el lugar donde comienza la pista.'
        reordered.append(item)
        if item.get('categoria')=='Secundarias':
            region = '.'.join(prefix.split('.')[:2])
            if region in treasure_groups:
                following = pages[position+1].get('prefijo','') if position+1<len(pages) else ''
                if following!=region and not following.startswith(region+'.'):
                    reordered.extend(treasure_groups[region])
                    inserted.add(region)
    assert inserted==set(treasure_groups)
    pages = [p for p in reordered if p.get('prefijo','').split('.')[0] not in {str(i) for i in range(1,13)}]
    pages = [p for p in pages if not 458 <= p['pagina'] <= 469]
    def renumber_reference(reference):
        if reference in treasure_references:
            reference = treasure_references[reference]
        parsed = re.match(r'^(\d+(?:\.\d+)*)(.*)$',reference)
        numeric,tail = parsed.groups()
        parts = numeric.split('.')
        chapter = int(parts[0])
        if chapter==19:
            if len(parts)>1 and '19.'+parts[1] in destination_regions:
                destination = destination_regions['19.'+parts[1]].split('.')
                parts = [str(int(destination[0])-12),destination[1]]+parts[2:]
                return '.'.join(parts)+tail
            return '2'+tail
        if chapter == 16:
            return 'las misiones correspondientes'+tail
        parts[0] = str(chapter-14 if chapter>=20 else chapter-13 if chapter>=17 else chapter-12)
        return '.'.join(parts)+tail
    for item in pages:
        prefix = re.match(r'^(\d+)(.*)$',item.get('prefijo',''))
        if prefix:
            old_prefix = prefix.group(0)
            item['prefijo'] = renumber_reference(old_prefix)
            original_text = item.get('texto_diario','')
            if original_text.startswith(old_prefix+'\n'):
                item['texto_diario'] = item['prefijo']+original_text[len(old_prefix):]
        item['texto_diario'] = re.sub(
            r'(\b(?:en|capítulo|capitulo|apartado|sección|seccion)\s+)(\d+(?:\.\d+)*)',
            lambda match: match.group(1)+renumber_reference(match.group(2)) if int(match.group(2).split('.')[0])>=13 else match.group(0),
            item.get('texto_diario',''),flags=re.I)
    for entry in treasure_audit:
        entry['prefijo_nuevo'] = renumber_reference(entry['prefijo_secundarias_original'])
    (OUT/'traslado-tesoros-secundarias.json').write_text(json.dumps(treasure_audit,ensure_ascii=False,indent=2),encoding='utf8')
    regions = {p.get('prefijo'):p['titulo'] for p in pages if p.get('nivel')==1}
    artmap = json.loads((OUT/'ilustraciones.json').read_text(encoding='utf8')) if (OUT/'ilustraciones.json').exists() else {}
    if not sample and not proof:
        required = {str(p['pagina']) for p in pages if p['pagina']==1 or (p['pagina']>=5 and p['archivo'].endswith('.png'))}
        missing = sorted(required-set(artmap),key=int)
        if missing:
            raise RuntimeError('Faltan ilustraciones a color para '+str(len(missing))+' entradas')
    selected = {1,2,5,6,17,20,21,521,815} if sample else None
    filename = OUT/'muestra-maquetacion.pdf' if sample else ROOT/'tmp/pdfs/prueba-blanca.pdf' if proof else ROOT/'output/pdf/guia-escritorio-vela-apagada.pdf'
    temporary = filename if sample or proof else OUT/'montaje-final.pdf'
    doc = Edition(temporary)
    story = []
    contents = []
    last_level = 0
    for p in pages:
        n = p['pagina']
        if n in (4, 19, 20, 24, 27, 44, 57, 65, 67, 73, 76, 78, 80, 82, 84, 88, 91, 98, 100, 110, 112, 114, 118, 138, 143, 145, 165, 169):
            continue
        if selected is not None and n not in selected:
            continue
        if story:
            story.append(PageBreak())
        label = p['titulo']
        region = get_region(p,regions)
        if region:
            label += (' — ' if p.get('tipo_mision') else ' · ') + region
        background=str(OUT/artmap[str(n)]) if 18<=n<183 else None
        story.append(MainBackgroundMarker(doc,background))
        if n == 1:
            cover=Cover()
            cover.source_id=1
            cover.bookmark_title='The Witcher 3 Remastered · El diario de Geralt'
            cover.bookmark_level=0
            story.append(cover)
            contents.append({'origen':1,'texto':''})
        elif n == 2:
            marker = Marker()
            marker.source_id = n
            marker.bookmark_title = 'Relato de Geralt'
            marker.bookmark_level = 0
            story.append(marker)
            relato_style=ParagraphStyle('RelatoCompacto',parent=body,spaceAfter=5)
            relato_blocks=blocks(p['texto_diario'])
            for paragraph in relato_blocks:
                if isinstance(paragraph,Paragraph):paragraph.style=relato_style
            story.extend(relato_blocks)
            story.append(Paragraph('Geralt de Rivia', relato_style))
            contents.append({'origen':n,'texto':p['texto_diario']})
        elif n == 17:
            opening = MainChapterOpening()
            opening.source_id = n
            opening.bookmark_title = '1 · Misiones principales'
            opening.bookmark_level = 0
            story.append(opening)
            contents.append({'origen':n,'texto':''})
        elif n == 3:
            h = heading('Índice',index_title)
            h.source_id = n
            h.bookmark_title = 'Índice' if n==3 else 'Índice · continuación'
            h.bookmark_level = 0
            story.append(h)
            last_level = 0
            starts = [x for x in pages if x.get('prefijo','').isdigit()]
            lookup_path = OUT/'paginacion.json'
            previous_records = json.loads(lookup_path.read_text(encoding='utf8')) if lookup_path.exists() else []
            removed_page = any(r['origen']==4 for r in previous_records)
            lookup = {r['origen']:r['pagina']-(1 if removed_page and r['pagina']>5 else 0) for r in previous_records}
            for entry in starts:
                destination = lookup.get(entry['pagina'],entry['pagina']+1)
                story.append(Paragraph(markup(entry['prefijo']+'. '+entry['titulo'])+' · '+str(destination),index_style))
        else:
            heading_text = label if 18<=n<183 else (p.get('prefijo','')+' · ' if p.get('prefijo') else '')+label
            if n == 18: heading_text = 'Prólogo · Kaer Morhen'
            h = heading(heading_text)
            h.source_id = n
            h.bookmark_title = heading_text
            if 18 <= n < 183:
                h.bookmark_level = 1 if n <= 117 or n == 142 else 2
            else:
                h.bookmark_level = min(p.get('nivel',0),last_level+1)
            last_level = h.bookmark_level
            story.append(h)
            text = p.get('texto_diario','')
            parts = text.split('\n\n')
            if region and len(parts[0])<120 and (region.lower() in parts[0].lower() or p['titulo'].lower() in parts[0].lower()):
                text = '\n\n'.join(parts[1:])
            elif parts and [s.strip() for s in parts[0].splitlines()] == [p.get('prefijo',''),p['titulo']]:
                text = '\n\n'.join(parts[1:])
            if n == 18: text = 'Antes de comenzar la búsqueda de Yennefer, regreso en sueños a Kaer Morhen. Allí me esperan Vesemir y Ciri, que todavía es una niña.\n\nBusco la llave del dormitorio con los sentidos de brujo. Está sobre un libro, cerca de la puerta. La recojo, abro y bajo las escaleras para hablar con Vesemir.\n\nDespués me reúno con Ciri. Puedo omitir la carrera por las murallas, pero acompañarla me permite practicar cómo subir escaleras, trepar y saltar. No importa quién llegue primero.\n\nEn el patio, Vesemir ofrece repasar el combate o pasar a la práctica libre. Si elijo las lecciones, ensayo ataques rápidos y fuertes, esquivas, volteretas, paradas y contraataques.\n\nPractico Quen, Igni, Aard, Axia e Yrden y completo el ejercicio de bombas. En la práctica libre puedo seguir entrenando hasta que decida terminar.\n\nAl despertar junto a Vesemir comienza «Lila y grosellas». La búsqueda de Yennefer me lleva hacia Huerto Blanco.'
            story.extend(blocks(text))
            integration_notes = {87: 'Cada respuesta de apoyo contribuye al desenlace de Ciri. Si vamos directamente a Montaña Calva, la decisión sobre el pago de Emhyr queda fuera de esta ruta.', 280: 'La decisión final se toma en el teatro de madame Irina, después de la muerte de Radovid.', 247: 'La evacuación lleva a los magos a Kovir. La persecución en Novigrado continúa y los no humanos siguen expuestos.', 166: 'Para preparar la reconciliación de las hermanas, leo todas las entradas del diario de la institutriz y pregunto a Syanna por su pasado, sus sentimientos y sus motivos. También necesito el lazo que la protege en Tesham Mutna.'}
            if n in integration_notes:
                story.append(Paragraph(markup(integration_notes[n]),body))
            story.extend(decision_boxes(n))
            contents.append({'origen':n,'texto':text})
            if str(n) in artmap and not 17<=n<183:
                story.append(Spacer(1,10))
                story.append(Art(OUT/artmap[str(n)],WIDTH,280))
        if n == 1:
            story.append(PageBreak())
            portrait = OUT/'color/retrato-brujos-trilogia.png'
            if portrait.exists():
                portrait_flowable = Portrait()
                portrait_flowable.source_id = 'retrato'
                portrait_flowable.bookmark_title = 'Retrato de los brujos de la trilogía en Kaer Morhen'
                portrait_flowable.bookmark_level = 0
                story.append(portrait_flowable)
    doc.build(story,canvasmaker=DiaryCanvas)
    if temporary != filename:
        temporary.replace(filename)
    (OUT/('muestra-paginacion.json' if sample else 'paginacion.json')).write_text(json.dumps(doc.records,ensure_ascii=False,indent=2),encoding='utf8')
    (OUT/('muestra-contenido.json' if sample else 'contenido-maquetado.json')).write_text(json.dumps(contents,ensure_ascii=False,indent=2),encoding='utf8')
    print(json.dumps({'pdf':str(filename),'paginas':doc.page,'entradas':len(doc.records)},ensure_ascii=False))


if __name__ == '__main__':
    import sys
    build('--muestra' in sys.argv,'--borrador' in sys.argv)
