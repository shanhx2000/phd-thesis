"""Build both December presentations from the local slides and paper figures.
Requires python-pptx 1.0.2, XlsxWriter and PyMuPDF. Run with --out to protect hand edits.
"""
from pathlib import Path
from copy import deepcopy
from io import BytesIO
import argparse
import pymupdf
from pptx import Presentation
from pptx.util import Inches as I, Pt
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR, MSO_AUTO_SIZE
from pptx.opc.packuri import PackURI
from pptx.oxml.ns import qn

ROOT = Path(__file__).resolve().parents[2]
def one(pattern):
    file, = ROOT.glob(pattern)
    return file

old = one('defense/prep/Haoxuan_261119*.pptx')
src = {k:Presentation(str(one('uploads/'+g))) for k,g in
       [('V','v2-vq.pptx'),('P','C7*.pptx'),('R','*ROG*.pptx')]}
src['O']=Presentation(str(old))
N='001A57'
B='00539B'
T='007C83'
D='162D46'
G='47617A'
L='D8E4EF'
W='FFFFFF'
rgb=RGBColor.from_string
TITLE='Hardware Accelerator Design for Efficient Inference of Quantized Deep Neural Networks'

def rect(s,x,y,w,h,c):
    a=s.shapes.add_shape(MSO_SHAPE.RECTANGLE,I(x),I(y),I(w),I(h))
    a.fill.solid()
    a.fill.fore_color.rgb=rgb(c)
    a.line.fill.background()
    a.shadow.inherit=False

def text(s,x,y,w,h,t,size=21,c=D,bold=False,align=PP_ALIGN.LEFT):
    a=s.shapes.add_textbox(I(x),I(y),I(w),I(h))
    f=a.text_frame
    f.clear()
    f.word_wrap=True
    f.auto_size=MSO_AUTO_SIZE.NONE
    f.vertical_anchor=MSO_ANCHOR.MIDDLE
    f.margin_left=f.margin_right=f.margin_bottom=f.margin_top=0
    f.text=t
    for para in f.paragraphs:
        para.alignment=align
        para.space_before=para.space_after=Pt(0)
        para.line_spacing=1.0
        for r in para.runs:
            r.font.name='Arial'
            r.font.size=Pt(min(24,max(20,size)))
            r.font.bold=bold
            r.font.color.rgb=rgb(c)
    return a

def page(title,tag,notes):
    s=p.slides.add_slide(p.slide_layouts[1])
    for shape in list(s.shapes):
        if shape!=s.shapes.title:
            shape._element.getparent().remove(shape._element)
    h=s.shapes.title
    h.text=title
    for r in h.text_frame.paragraphs[0].runs:
        r.font.size=Pt(36 if len(title)<=39 else 31 if len(title)<=49 else 27 if len(title)<=57 else 24)
        r.font.name='Arial'
        r.font.color.rgb=rgb(N)
    number=deepcopy(src['V'].slides[1].shapes[1]._element)
    number.xpath('.//a:t')[0].text=str(len(p.slides))
    s.shapes._spTree.insert_element_before(number,'p:extLst')
    s.notes_slide.notes_text_frame.text=notes
    return s

def cover(title,subtitle,note):
    s=p.slides.add_slide(p.slide_layouts[0])
    h=s.shapes.title
    h.text=title
    h.left,h.width=I(.48),I(12.37)
    h.top=I(4.19)
    h.height=I(1.76)
    for para in h.text_frame.paragraphs:
        para.alignment=PP_ALIGN.CENTER
        for r in para.runs:
            r.font.size=Pt(38 if len(title)>56 else 42)
            r.font.name='Arial'
    sub=s.placeholders[1]
    sub.text=subtitle
    sub.left,sub.width=I(.7),I(11.93)
    sub.top=I(6.05)
    sub.height=I(.8)
    for para in sub.text_frame.paragraphs:
        para.alignment=PP_ALIGN.CENTER
        for r in para.runs:r.font.size=Pt(23)
    s.notes_slide.notes_text_frame.text=note
    return s

prelim=Presentation(str(one('previous-writings/prelim-slides/prelim-exam-2025-07-22.pptx')))

def prelim_page(num,note,title=None):
    # SmartArt drawing IDs are referenced inside the diagram data parts.
    # Retain the original slide relationship ordering as well as the shape XML.
    source=prelim.slides[num-1]
    layout=next(l for l in p.slide_layouts if l.name==source.slide_layout.name)
    s=p.slides.add_slide(layout)
    s.notes_slide.notes_text_frame.text=note
    for rel in sorted(source.part.rels.values(),key=lambda r:int(r.rId[3:])):
        if 'diagram' in rel.reltype:
            rid=s.part.relate_to(rel.target_part,rel.reltype)
            assert rid==rel.rId
    for shape in list(s.shapes):
        shape._element.getparent().remove(shape._element)
    for sh in source.shapes:
        s.shapes._spTree.insert_element_before(deepcopy(sh._element),'p:extLst')
    for sh in s.shapes:
        if sh.name.startswith('Slide Number'):
            sh._element.xpath('.//a:t')[0].text=str(len(p.slides))
    if title:
        para=s.shapes.title.text_frame.paragraphs[0]
        lines=title.split('\n')
        para.runs[0].text=lines[0]
        for line in lines[1:]:
            para.add_line_break()
            run=para.add_run()
            run.text=line
            run.font.size=Pt(40)
    return s

def chapter(title,note):
    return prelim_page(8,note,title)

def middle(s,x,y,w,h,string,sz=18,c=N,b=False):
    return text(s,x,y,w,h,string,sz,c,b,PP_ALIGN.CENTER)

def box(s,x,y,w,h,string,fill='E7F0FA',sz=17,c=N,b=False):
    rect(s,x,y,w,h,fill)
    return middle(s,x+.02,y+.01,w-.04,h-.02,string,sz,c,b)

def arrow(s,x,y,w=.42,h=.68):
    middle(s,x,y,w,h,'→',23,N,True)

def picture(s,pattern,x,y,w,h):
    with pymupdf.open(one(pattern)) as doc:
        pg=doc[0]
        scale=min(w/pg.rect.width,h/pg.rect.height)
        ww,hh=pg.rect.width*scale,pg.rect.height*scale
        data=pg.get_pixmap(matrix=pymupdf.Matrix(3.5,3.5)).tobytes('png')
    s.shapes.add_picture(BytesIO(data),I(x+(w-ww)/2),I(y+(h-hh)/2),I(ww),I(hh))

def footer(s,msg):
    text(s,.75,6.04,11.04,.86,msg,17,N,True)

def steps(s,items,y=3.24,h=1.35):
    gap=.46
    width=(11.94-gap*(len(items)-1))/len(items)
    for j,(label,val) in enumerate(items):
        x=.7+j*(width+gap)
        box(s,x,y,width,.48,str(j+1)+'   '+label,N,15,W,True)
        box(s,x,y+.48,width,h-.48,val,'EAF1FB',16,N)
        if j: arrow(s,x-gap,y,gap,h)

def rows(title,tag,items,notes):
    s=page(title,tag,notes)
    step=5.05/len(items)
    for j,(a,b) in enumerate(items):
        y=1.68+j*step
        if j: rect(s,.69,y,11.92,.012,L)
        text(s,.7,y,.62,step,str(j+1).zfill(2),17,T,True)
        text(s,1.49,y,3.4,step,a,22,N,True)
        text(s,5.02,y,7.43,step,b,20,D)
    return s

def table(title,tag,heads,body,foot,note,widths):
    s=page(title,tag,note)
    tab=s.shapes.add_table(len(body)+1,len(heads),I(.75),I(1.84),I(11.82),I(3.7)).table
    for col,w in zip(tab.columns,widths): col.width=I(w)
    for i,row in enumerate([heads]+body):
        for j,v in enumerate(row):
            a=tab.cell(i,j)
            a.fill.solid()
            a.fill.fore_color.rgb=rgb(N if not i else ('DCF3F2' if i==len(body) else ('F0F5FA' if i%2 else W)))
            a.vertical_anchor=MSO_ANCHOR.MIDDLE
            a.margin_left=a.margin_right=I(.16)
            a.text=v
            para=a.text_frame.paragraphs[0]
            para.alignment=PP_ALIGN.RIGHT if j else PP_ALIGN.LEFT
            r=para.runs[0]
            r.font.name='Arial'
            r.font.size=Pt(20)
            r.font.color.rgb=rgb(W if not i else D)
            r.font.bold=i in (0,len(body))
    text(s,.78,5.81,11.8,1.0,foot,20,B,True)

def paperfig(file,title,tag,caption,note):
    s=page(title,tag,note)
    folder='dissertation/Dis*/Platinum/paper/figures/' if tag==tags['P'] else 'previous-writings/*FrameSkip*/figures/'
    with pymupdf.open(one(folder+file+'.pdf')) as doc:
        r=doc[0].rect
        w=min(11.65,4.35*r.width/r.height)
        h=w*r.height/r.width
        data=doc[0].get_pixmap(matrix=pymupdf.Matrix(3,3)).tobytes('png')
    s.shapes.add_picture(BytesIO(data),I((13.333-w)/2),I(1.58+(4.35-h)/2),I(w),I(h))
    text(s,.71,6.02,12,.87,caption,18,D,True)

tags={'P':'03   /   Platinum','V':'04   /   Vortex','R':'05   /   ROG','F':'06   /   FrameSkip'}
# Copy the original diagrams, charts and text. Rebind relationships within this package.
def take(key,num,title=None,body=None,note=None):
    origin=src[key].slides[num-1]
    topic=key if key!='O' else ('P' if 10<=num<=14 else ('R' if num<10 else 'F'))
    note=note or origin.notes_slide.notes_text_frame.text.strip()
    title=title or origin.shapes.title.text
    s=page(title,tags[topic],note)
    rels={}
    for sh in origin.shapes:
        if sh.name=='work chip' or sh.name.startswith(('Title ','Slide Number')): continue
        if body and sh.name.startswith('Content Placeholder'): continue
        el=deepcopy(sh._element)
        # Use the high-resolution PNG fallback supplied alongside each SVG.
        for ext in el.xpath('.//a:extLst'):
            if 'svgBlip' in str(ext.xml if hasattr(ext,'xml') else '') or any('svgBlip' in a.tag for a in ext.iter()):
                ext.getparent().remove(ext)
        for a in el.iter():
            for attr,rid in list(a.attrib.items()):
                if not attr.startswith('{http://schemas.openxmlformats.org/officeDocument/2006/relationships}'): continue
                if rid not in rels:
                    r=origin.part.rels[rid]
                    if r.reltype.endswith('/image'):
                        _,new=s.part.get_or_add_image_part(BytesIO(r.target_part.blob))
                    elif r.reltype.endswith('/chart'):
                        part=r.target_part
                        part.partname=PackURI('/ppt/charts/'+key+str(num)+'_'+rid+'.xml')
                        new=s.part.relate_to(part,r.reltype)
                    else: raise ValueError(r.reltype)
                    rels[rid]=new
                a.set(attr,rels[rid])
        s.shapes._spTree.insert_element_before(el,'p:extLst')
        if sh.is_placeholder:
            obj=s.shapes[-1]
            obj.left, obj.top, obj.width, obj.height=sh.left,sh.top,sh.width,sh.height
    if body:
        y,copy=body
        text(s,.82,y,11.74,6.92-y,copy,18,D)
    # Avoid header IDs colliding with source shapes. Keep source connector endpoints intact.
    for i,sh in enumerate(list(s.shapes)[:2]):
        sh._element.xpath('.//p:cNvPr')[0].set('id',str(50000+i))
    return s

def memory_plot(s):
    import csv, math
    from pptx.enum.shapes import MSO_CONNECTOR
    from pptx.enum.dml import MSO_LINE_DASH_STYLE
    with (ROOT/'agents/reports/figures/defense_weights.csv').open() as f:
        rows={}
        for r in csv.DictReader(f):
            rows.setdefault(r['model'],{})[r['format']]=int(r['bytes'])/1e9
    legend={'16':('FP16 / BF16',N,MSO_SHAPE.OVAL),'int8':('INT8 (Q8_0)',T,MSO_SHAPE.DIAMOND),
            'fp8':('FP8','7B49A4',MSO_SHAPE.HEXAGON),'fp4':('FP4 / NVFP4 / MXFP4','C55300',MSO_SHAPE.RECTANGLE),
            'vq':('VQ (2-bit AQLM)','0074BE',MSO_SHAPE.ISOSCELES_TRIANGLE)}
    def marker(fmt,x,y):
        label,c,shape=legend[fmt]
        size={'16':.165,'int8':.22,'fp4':.16}.get(fmt,.195)
        m=s.shapes.add_shape(shape,I(x-size/2),I(y-size/2),I(size),I(size))
        m.shadow.inherit=False
        m.fill.solid()
        m.fill.fore_color.rgb=rgb(c)
        m.line.fill.background()
        m.name=label+' marker'
    for fmt,x in zip(legend,[.8,3.28,5.44,6.84,10.27]):
        marker(fmt,x,1.87)
        text(s,x+.18,1.68,3.36,.38,legend[fmt][0],16,N,True)
    X=lambda v:3.25+9.40*math.log(v/7.7,1000/7.7)
    for j in range(6):
        rect(s,3.25,3.03+.51*j,9.40,.012,'DDE5F0')
    for cap,device,offset in [(24,'TITAN RTX',-1.04),(32,'RTX 5090',.03),(48,'L40',.46),(80,'A100 / H100',1.0),(640,'8 × A100 / H100',-.18)]:
        x=X(cap)
        line=s.shapes.add_connector(MSO_CONNECTOR.STRAIGHT,I(x),I(2.76),I(x),I(5.92))
        line.line.color.rgb=rgb('7386A4')
        line.line.width=Pt(1.3)
        line.line.dash_style=MSO_LINE_DASH_STYLE.DASH
        middle(s,x+offset-1.32,2.08,2.64,.35,device,20,N,True)
        middle(s,x-.38,2.43,.76,.34,str(cap),14,N,True)
    for j,(name,points) in enumerate(sorted(rows.items(),key=lambda r:max(r[1].values()))):
        y=3.03+j*.51
        text(s,.25,y-.27,2.88,.54,name,20,N,True,PP_ALIGN.RIGHT)
        for fmt,gb in points.items():
            x=X(gb)
            marker(fmt,x,y)
            left=fmt in ('int8','fp4')
            label=f'{gb:.1f}'
            width=.151*len(label)
            x0=x-.13-width if left else x+.13
            rect(s,x0-.015,y-.14,width+.03,.28,W)
            text(s,x-.99 if left else x+.13,y-.19,.86,.38,label,14,legend[fmt][1],True,PP_ALIGN.RIGHT if left else PP_ALIGN.LEFT)
    rect(s,3.25,5.9,9.40,.022,N)
    for v in (8,16,32,64,128,256,512):
        x=X(v)
        rect(s,x-.008,5.91,.016,.08,N)
        middle(s,x-.36,5.99,.72,.29,str(v),13,G)
    middle(s,3.38,6.27,9.16,.37,'GPU memory (GB)',16,N,True)

def draw_quantization(s):
    s.notes_slide.notes_text_frame.text='Start with the two bars. Using eight bits instead of sixteen halves the weight payload. Now look at the two values below. Rounding to the nearest quarter maps both to one half. For an activation of six, both products are three. We can compute that product once. First, let us look at how much area the arithmetic itself requires. The area comparison uses the same synthesized cores as the next slide.'
    for j,(fmt,bits,c) in enumerate([('FP16',16,B),('INT8',8,T)]):
        y=2.02+.61*j
        text(s,.75,y,1.0,.43,fmt,20,N,True)
        for k in range(bits):rect(s,1.79+.143*k,y,.128,.43,c)
        text(s,1.90+.143*bits,y,1.11,.43,f'{bits} bits',20,c,True)
    rect(s,3.97,3.94,1.65,.024,B)
    rect(s,5.58,2.15,.024,2.23,B)
    for y in [2.15,4.36]:rect(s,5.58,y,.5,.024,B)
    box(s,1.07,3.53,3.14,.84,'Quantization','C65000',24,W,True)
    text(s,.76,4.89,4.41,.49,'Rounding to the nearest 0.25',20,N,True)
    for j,value in enumerate(['0.48','0.52']):
        y=5.54+j*.54
        box(s,.84,y,1.26,.47,value,'E7EFF9',20,N)
        box(s,2.17,y,.72,.47,'→',W,22,N,True)
        box(s,2.98,y,1.28,.47,'0.50','D5EFE8',20,T,True)
    for y,label in [(2.15,'Compressed'),(4.36,'Discrete')]:
        box(s,6.00,y-.34,2.57,.70,label,'005982',22,W,True)
    text(s,6.0,2.69,6.29,1.00,'Going from 16 to 8 bits halves the weight storage and the bytes read per weight.',21,N)
    text(s,6.0,4.91,6.6,.43,'Simpler Computation',21,N,True)
    text(s,6.0,5.35,6.66,.48,'Our INT8 multiplier uses 64% less area than FP16.*',20,D)
    text(s,6.0,5.92,6.7,.44,'Repeated intermediate results',21,N,True)
    text(s,6.0,6.35,6.65,.43,'For x = 6, both weights give 6 × 0.50 = 3.',20,D)
    text(s,.74,6.77,5.18,.34,'* 28 nm synthesis at 500 MHz',20,G)


def quantization_benefits():
    s=page('What quantization brings?', '', '')
    draw_quantization(s)
    multiplier_areas()
    s=page('Which model weights fit in GPU memory?', '01   /   Introduction     •     Weight storage',
           'The dashed lines mark GPU memory capacity. Llama 2 13B crosses the 24 GB line when we go from FP16 to INT8. Two-bit vector quantization puts Mixtral and Llama 2 70B below that line too. On the last row, the original DeepSeek-R1-0528 checkpoint uses mostly FP8 and takes 688.6 GB. Eight 80 GB GPUs provide 640 GB in total. NVIDIA’s NVFP4 checkpoint takes 423.6 GB, so the sharded weights fit that budget. Actual inference also needs cache and workspace. The comparison is about capacity and does not assume native NVFP4 compute on these GPUs.')
    memory_plot(s)

def multiplier_areas():
    import csv
    with (ROOT/'agents/reports/figures/defense_mul.csv').open() as f:
        rows=list(csv.DictReader(f))
    assert all(r['rtl_test']=='PASS' and not r['syn_flags'] and float(r['slack_ps'])>=0
               and r['variant']=='Periodclk2_ct0.1' for r in rows)
    a={r['design'].split('_')[1].split('x')[0]:float(r['core_area_um2']) for r in rows}
    # A 16-lane dot product shares scale combination and block rescaling.
    nv=a['fp4']+(a['fp8']+a['fp16'])/16
    s=page('Number formats and multiplier area','',
        f'Each bar measures the multiplier core in a 28 nm library at a 2 ns target. Integer products retain their full width. Floating-point products round to the input format. The FP8 core follows the survey’s E4M3 convention. For NVFP4 we estimate the average cost per lane as the measured E2M1 product core ({a["fp4"]:.3f} square micrometers) plus one sixteenth of an FP8 multiplier for combining block scales and an FP16 multiplier for applying their product. This is an area proxy. It excludes accumulation and tensor-wide scaling. VQ uses FP16 codebook values here. The area excludes lookup and codebook storage.')
    data=[('BF16','1 sign · 8 exponent · 7 fraction',a['bf16']),
          ('FP16','1 sign · 5 exponent · 10 fraction',a['fp16']),
          ('INT8','8-bit signed integer',a['int8']),
          ('FP8','1 sign · 4 exponent · 3 fraction',a['fp8']),
          ('INT4','4-bit signed integer',a['int4']),
          ('NVFP4','E2M1 · FP8 scale per 16 values',nv),
          ('VQ','2 bits/weight · FP16 codebook',a['fp16'])]
    for x,w,lab in [(.68,1.58,'Type'),(2.30,5.03,'Representation'),(7.37,5.27,'Multiplier area (µm²)')]:
        box(s,x,1.71,w,.54,lab,N,20,W,True)
    for j,(name,desc,area) in enumerate(data):
        y=2.30+.49*j
        if j%2==0:rect(s,.68,y,11.96,.48,'EDF3FA')
        text(s,.82,y,1.45,.48,name,20,N,True)
        text(s,2.44,y,4.9,.48,desc,20,D)
        color=T if name in ('NVFP4','VQ') else B
        rect(s,7.54,y+.105,3.73*area/max(v for _,_,v in data),.27,color)
        text(s,11.32,y,1.18,.48,f'{area:.1f}',20,color,True,PP_ALIGN.RIGHT)
    text(s,.75,5.87,11.93,.46,'28 nm HPC+  ·  500 MHz target  ·  Multiplier cores only',20,N,True)
    text(s,.75,6.34,11.25,.54,'NVFP4 estimate per lane with shared scales. VQ uses an FP16 multiplier.',20,T,True)


def platinum():
    chapter('Platinum: Path-Adaptable LUT-Based\nAccelerator Tailored for Low-Bit\nWeight Matrix Multiplication', 'Two costs motivate Platinum. First, how do we avoid an extra lookup for ternary weights? Second, how do we build the larger table cheaply?')
    s=page('Why bit-serial execution wastes work on ternary weights',tags['P'],
        'The weights take just three values. A two-bit signed encoding still allocates four codes. In the bit-serial T-MAC and adapted Prosperity baselines we need two plane lookups and a merge. A direct ternary table answers with one lookup. The trade-off is a larger table.')
    text(s,.76,1.66,12,.56,'Five weights from {−1, 0, +1} give 243 possible patterns.',22,N)
    for j,(head,sub,labels,foot) in enumerate([
        ('Bit-serial encoding','2 bits per weight  ×  5  =  10 bits',['01','00','11','01','00'],'Two table reads, then combine the planes'),
        ('Packed ternary encoding','3⁵ = 243 patterns fit in one byte',['+1','0','−1','+1','0'],'One signed lookup for the entire group')]):
        x=.77+6.12*j
        text(s,x,2.52,5.77,.55,head,21,N,True)
        text(s,x,3.19,5.77,.54,sub,18,G)
        for k,v in enumerate(labels): box(s,x+k*1.09,3.99,1.02,.81,v,'FFE7C6' if not j else 'CFECE4',21,N,True)
        text(s,x,5.06,5.57,.81,foot,17,N,True)
    footer(s,'Platinum’s bit-serial baselines are T-MAC and adapted Prosperity.')
    s=page('The cost of building the table grows exponentially',tags['P'],
        'Let v be the number of weights in one group. Direct construction visits v positions for each of three to the v entries. A path changes one position per step, reducing the work per entry by about v. Prosperity discovers shortcuts online for sparse demand. On BitNet b1.58, only 1.16 percent of entries went unused at a tile size of 1,080. We can plan the full path offline.')
    text(s,.74,1.67,12,.55,'A group of v ternary weights has 3ᵛ patterns. Each additional weight triples the table.',19,N)
    for k,(a,b) in enumerate([('v = 3',27),('v = 4',81),('v = 5',243),('v = 6',729)]):
        y=2.61+k*.76
        text(s,.77,y,.9,.48,a,17,N)
        w=4.22*b/729
        rect(s,1.72,y,w,.48,B)
        text(s,1.86+w,y,.8,.48,str(b),16,N,True)
    text(s,6.82,2.46,5.6,.48,'Prosperity finds shortcuts online',18,N,True)
    text(s,6.82,3.01,5.64,.84,'When few patterns occur, build only the entries that the input needs.',17,G)
    text(s,6.82,4.10,5.6,.48,'Platinum plans the path offline',18,N,True)
    text(s,6.82,4.69,5.64,1.01,'BitNet b1.58 uses 98.84% of entries at tile size 1,080. Reuse one path across inputs.',17,G)
    footer(s,'Direct build ≈ v × 3ᵛ operations. One update per entry cuts this by about v× before symmetry.')
    s=take('P',11,'Five ternary weights fit in one byte',note=
        'Start at the center of the diagram. Five two-bit codes require ten bits. Packing the group takes eight bits. Split the code into a sign and a table address. Reordering the addresses lets us schedule dependent updates apart. The pair at left shares address 32 and differs only in sign. The chart shows the storage cost at different group sizes.')
    for item in list(s.shapes)[2:]:
        item.left=I(.59)+int(item.left*.91)
        item.top=I(.36)+int(item.top*.91)
        item.width=int(item.width*.91)
        item.height=int(item.height*.91)
    # Use the cached C7 series to keep the packing chart editable offline.
    import xlsxwriter
    from pptx.parts.embeddedpackage import EmbeddedXlsxPart
    part=s.shapes[2].chart.part
    for rel in list(part.rels.values()):
        if rel.is_external:
            buf=BytesIO()
            with xlsxwriter.Workbook(buf,{'in_memory':True}) as book:
                sheet=book.add_worksheet('bits_per_parameter')
                sheet.write_row(0,1,list(range(2,9)))
                sheet.write_row(1,1,list(s.shapes[2].chart.series[0].values))
            workbook=EmbeddedXlsxPart.new(buf.getvalue(),part.package)
            workbook.partname=PackURI('/ppt/embeddings/PlatinumPacking.xlsx')
            part.drop_rel(rel.rId)
            part.chart_workbook.xlsx_part=workbook
    for item in [s.shapes[3],s.shapes[4],*s.shapes[5].shapes]:
        if item.has_text_frame and item.text in ('Bits Per Parameter','Selected','LUT[32]','-LUT[32]','Ours'):
            item.text_frame.word_wrap=False
            for para in item.text_frame.paragraphs:
                for run in para.runs:run.font.size=Pt(12)
    s.shapes[4].left-=I(.06)
    text(s,.78,1.66,11.95,.5,'Five ternary weights have 243 possible patterns. One byte can encode all of them.',19,N)
    text(s,.82,4.94,11.69,.81,'Pack the weights offline, split the sign from the index, then reorder the entries to avoid read-after-write hazards.',18,D)
    footer(s,'8 bits ÷ 5 weights = 1.6 bits per weight, a 20% storage reduction from two bits per weight.')
    s=page('One table entry serves a vector and its negative',tags['P'],
        'The dot product is linear in the weights. Negating every weight negates the result, so we store the positive-leading member of each pair. Zero is its own mirror. This leaves 122 logical entries in a physical table with 128 addresses.')
    text(s,.78,1.67,12,.54,'For input x = [2, 3, 5, 7, 1], the two weight groups below share one address.',19,N)
    for k,(a,b,c) in enumerate([('[+1, 0, −1, +1, 0]','2 − 5 + 7 = 4','Store 4'),('[−1, 0, +1, −1, 0]','−2 + 5 − 7 = −4','Read 4 and negate')]):
        y=2.49+k*1.1
        box(s,.78,y,3.67,.8,a,'E5EFFA',19)
        arrow(s,4.51,y,.6,.8)
        box(s,5.17,y,3.25,.8,b,'F0F4F8',18)
        arrow(s,8.49,y,.6,.8)
        box(s,9.15,y,3.34,.8,c,'CFECE4' if not k else 'FFE4BB',18,N,True)
    middle(s,.76,4.95,11.82,.83,'(243 − 1) ÷ 2  +  1 zero vector  =  122 stored sums',25,N,True)
    footer(s,'Seven bits address 128 slots. Symmetry and path reuse cut build work by about 10× at v = 5.')
    s=take('P',8,'Offline paths for binary and ternary tables',
        (6.08,'The same hardware follows either path. Each update reads an earlier sum and adds or subtracts one input.'),
        'Read from left to right. The offline path links groups that differ in one position. At runtime, the activation values fill in those links. The top row builds sums for binary weight planes. The bottom row uses signed updates to produce ternary sums directly. The accelerator switches paths by loading a different schedule.')
    s.shapes[-2].top=I(1.71)
    # In C7 some equation fallbacks reuse IDs of unrelated groups. Match each
    # fallback to its own native equation so both readers resolve connectors.
    for alt in s._element.xpath('.//*[local-name()="AlternateContent"]'):
        choice,fallback=alt
        native,=choice.iter(qn('p:cNvPr'))
        image,=fallback.iter(qn('p:cNvPr'))
        image.set('id',native.get('id'))
    s=page('Two build paths share one four-stage pipeline',tags['P'],
        'Each instruction lists the destination, source, zero-based input index and sign. The addresses follow the illustrative tables on the previous slide. In binary mode, load entry 1 and add input 2 to produce entry 5. In ternary mode, load entry 8 and subtract input 1 to produce entry 5. These are different tables. The same four stages execute both instructions.')
    middle(s,.7,1.65,11.95,.56,'Path entry = (destination, source, input index, sign)',22,N,True)
    for j,(label,pattern,entry,update) in enumerate([
        ('Binary bit plane','100  →  101','(5, 1, 2, +)','T[5] = T[1] + x₂'),
        ('Ternary vector','[1, 0, 0]  →  [1, −1, 0]','(5, 8, 1, −)','T[5] = T[8] − x₁')]):
        x=.73+6.06*j
        fill='DEEBF9' if not j else 'D7F2EA'
        middle(s,x,2.27,5.78,.48,label,21,N,True)
        middle(s,x,2.79,5.78,.47,pattern,20,N)
        box(s,x,3.37,5.78,.64,entry,fill,24,N,True)
        middle(s,x,4.05,5.78,.53,update,22,N)
    steps(s,[('Decode','Read the entry'),('Read','T[src] and xⱼ'),('Compute','T[src] ± xⱼ'),('Write','Store T[dst]')],4.88,1.16)
    middle(s,.69,6.17,11.6,.58,'Addresses refer to the two example tables. Input indices start at zero.',20,B)
    s=take('P',9,'Platinum accelerator architecture',
        (6.01,'Local tables serve two reads per cycle. The reduction tree reuses construction adders and adds capacity for the second read.'),
        'The path buffer supplies a common schedule to the processing elements. Encoded weights select entries and the aggregator combines the partial sums. During lookup both table ports can read.')
    arch=s.shapes[-2]
    arch.height=int(arch.height*1.28)
    arch.width=int(arch.width*1.28)
    arch.left=(p.slide_width-arch.width)//2
    arch.top=I(1.72)
    s=page('Platinum specifications and cost breakdown',tags['P'],
        'The design processes eight columns together. Two table reads yield two groups of eight reduction outputs. The pie charts show that on-chip storage dominates area. During BitNet b1.58-3B prefill, DRAM and the weight buffer dominate power. The original chart rounds the area differently from the configuration table.')
    for j,(a,b) in enumerate([('Process','28 nm, 500 MHz'),('PEs','416  (52 × 8)'),('Accumulation','2 × 8 output lanes'),('On-chip buffers','272 KB'),('Lookup tables','52 KB, dual port'),('DRAM','64 GB DDR4-2133R'),('Bandwidth','64 GB/s')]):
        y=1.83+.552*j
        if not j%2:rect(s,.64,y,5.27,.55,'E8EFF9')
        text(s,.73,y,2.65,.55,a,15,N,True)
        text(s,3.41,y,2.55,.55,b,15,D)
    picture(s,'previous-writings/*Platinum*/figures/platinum_area_power.pdf',6.07,1.9,6.67,3.3)
    middle(s,6.04,5.18,6.6,.55,'Power for BitNet b1.58-3B prefill',15,G)
    footer(s,'Buffers and lookup tables occupy 83.3% of the area. DRAM and the weight buffer dominate power.')

def vortex():
    chapter('Vortex: Bridging Extreme Compression and Efficient LLM Inference', 'Platinum enumerates all possible ternary patterns. For more general weights we can learn a smaller set of representative vectors and store their indices.')
    take('V',2)
    s=page('Why vector quantization compresses weights',tags['V'],
        'Take eight floating-point weights. The first index selects a coarse approximation. The second selects a correction from a residual codebook. Each codebook has 256 entries, so two bytes encode the group. The codebooks are shared across many groups. This is an index storage ratio, excluding codebooks and scales.')
    text(s,.72,1.68,12,.55,'Eight FP16 weights occupy 128 bits. Two shared codebooks each contain 256 vectors.',19,N)
    for k in range(8):
        box(s,.78+k*1.16,2.57,1.08,.72,'w'+str(k),'E2ECF8',18,N,True)
    text(s,10.22,2.57,2.4,.72,'128 bits',21,N,True)
    box(s,.78,3.88,1.08,.68,'i₀','CEDFFA',19,N,True)
    box(s,1.94,3.88,1.08,.68,'i₁','CDEEE6',19,N,True)
    text(s,3.38,3.84,6.73,.76,'Reconstruct the group as C₀[i₀] + C₁[i₁]',18,G)
    text(s,10.22,3.88,2.4,.68,'16 bits',21,N,True)
    middle(s,.8,5.1,11.7,.66,'2 × 8 bits ÷ 8 weights = 2 bits per weight',24,N,True)
    footer(s,'The indices take one eighth of the FP16 space. Codebooks and scales add storage overhead.')
    if full: take('V',3,'Why joint quantization can reduce error')
    s=page('Platinum uses a fixed vector codebook',tags['V'],
        'Platinum’s packed ternary group is a special case of an indexed vector representation. Its finite alphabet is exact for ternary weights, while learned vector quantization generally approximates the original group. The sign is folded into the lookup in Platinum. Both designs can precompute the input dot product with each candidate vector.')
    for j,(h,items) in enumerate([('Platinum',['All 243 length-five ternary vectors','One sign bit and a 7-bit address','Exact for a ternary group']),('Vortex',['Learned length-eight vectors','One 8-bit index per codebook','Add coarse and residual products'])]):
        x=.76+6.03*j
        box(s,x,1.83,5.74,.61,h,N,18,W,True)
        for k,t in enumerate(items):
            box(s,x,2.49+k*.61,5.74,.57,t,'E7F0FB' if j==0 else 'E1F4F0',16,N)
    middle(s,.74,4.66,11.8,.63,'T[i] = x · C[i]       →       read T[weight index]       →       accumulate',21,B,True)
    footer(s,'The codebook changes. The same input–codebook products can serve many output columns.')
    take('V',4,'Lookup first (LUF) reconstructs the weight operand')
    take('V',5,'Multiply first (MUF) builds a table of products')
    take('V',6,'Why MUF helps at small batch sizes')
    if full: take('V',8)
    s=page('One architecture supports both execution orders',tags['V'],
        'This view isolates the dense projection datapath. In lookup first, the lookup unit feeds reconstructed weights to the matrix array. In multiply first, the array builds the product table, and the vector unit adds the selected partial sums. EVA uses a related matrix and lookup organization. The next slides add cache quantization and sparsity.')
    # Native shapes retain the original block order and colors without the two later extensions.
    box(s,.65,1.98,.83,2.81,'D\nR\nA\nM','D6D9DF',14,D,True)
    rect(s,1.64,1.81,5.59,3.12,'FBF8F2')
    box(s,3.01,1.97,2.91,.53,'Lookup unit (LUU)','297EDA',15,W,True)
    box(s,1.86,2.73,1.14,.55,'W','FFE4AF',14,D)
    box(s,1.86,3.69,1.14,.55,'Input','FFE4AF',14,D)
    box(s,3.55,3.05,1.38,1.32,'MXU','FFE4AF',20,D,True)
    box(s,5.35,3.05,.79,1.32,'VPU','6BA943',15,W,True)
    box(s,6.28,1.97,.79,.53,'C','BDDFFF',16,N,True)
    box(s,6.43,3.46,.68,.48,'Out','FFE4AF',12,D)
    for x,y,t in [(1.33,2.68,'↔'),(2.99,3.62,'→'),(4.91,3.42,'→'),(6.02,3.39,'→'),(5.89,1.89,'↔'),(4,2.44,'↕'),(5.48,2.44,'↕'),(2.75,2.35,'↗')]:
        middle(s,x,y,.53,.62,t,18,N,True)
    for i,row in enumerate([['Unit','LUF','MUF'],['MXU','X W','Build T'],['LUU','Read C','Read T'],['VPU','Sum vectors','Sum terms']]):
        for k,(v,x,w) in enumerate(zip(row,[7.46,8.57,10.58],[1.08,1.98,2.13])):
            box(s,x,1.84+i*.77,w,.74,v,N if not i else ['E8EFF8','F6F8FB'][i%2],14,W if not i else N,k==0 or i==0)
    text(s,.74,5.12,11.95,.5,'The matrix unit (MXU) and vector unit (VPU) share a banked lookup unit.',17,N)
    text(s,.74,5.74,11.7,.45,'Use MUF for eligible projections with fewer than 16 rows. Otherwise use LUF.',16,N,True)
    text(s,.74,6.4,11.1,.43,'Related architecture: B. Duan et al., EVA, arXiv:2605.24144 (2026).',11,G)
    take('V',10,'Attention: VQ on the KV cache')
    s=page('How the quantization unit encodes a cache vector',tags['V'],
        'The quantization unit, or QAU, holds a four-element key or value vector in each matcher. A stream of 256 centroids passes the matchers. Each matcher keeps the nearest centroid and its index. Sixteen matchers therefore produce sixteen codes per 256 cycles in steady state.')
    picture(s,'dissertation/Dis*/Vortex/paper/figures/quant_array_bowen.pdf',.64,1.87,7.55,3.99)
    for j,(a,b) in enumerate([('1   Split','Hold one four-element vector in each of 16 matchers.'),('2   Match','Stream 256 centroids. Keep the smallest Euclidean distance.'),('3   Select','Write the winning 8-bit index to the key/value cache.')]):
        y=1.75+j*1.46
        text(s,8.51,y,4.03,.44,a,18,B,True)
        text(s,8.51,y+.48,4.06,.9,b,16,N)
    footer(s,'The QAU shares each centroid across all matchers and emits 16 indices every 256 cycles.')
    s=page('Contextual sparsity depends on the current token',tags['V'],
        'For one scalar activation, deleting its weight row changes the linear output by that activation times the row. The squared error depends on both factors. For a fixed row, small inputs therefore make good candidates. For vector-quantized weights we score an entire block of eight activations, so skipping a block can eliminate a complete weight-index access.')
    text(s,.78,1.68,12,.61,'In a linear layer y = xW, skipping input xⱼ removes the contribution xⱼ Wⱼ from y.',19,N)
    box(s,.77,2.54,11.78,.89,'Single-row reconstruction loss     ‖y − ŷ‖² = |xⱼ|² ‖Wⱼ‖²','EAF1FB',23,N,True)
    for i,(tok,values) in enumerate([('Token A',[.03,.76,.08,.54]),('Token B',[.63,.04,.38,.07])]):
        y=3.96+.89*i
        text(s,.82,y,1.55,.64,tok,18,N,True)
        for k,v in enumerate(values):
            box(s,2.37+k*1.24,y,1.15,.64,f'{v:.2f}','FFE6C4' if v<.1 else 'D1E8FB',17,N)
    text(s,7.66,3.83,4.73,1.74,'For similar row norms, skip the small orange values. Each token selects different rows.',17,N)
    footer(s,'Vortex scores eight activations together so a skipped block removes an entire vector lookup.')
    take('V',11,'Residual codebooks have different magnitudes')
    s=page('More sparsity at a fixed reconstruction loss',tags['V'],
        'In this example a single output receives six positive contributions. Uniform pruning removes one term from each codebook. The alternative drops three small residuals instead. Either removes 0.30 from the same output, so the squared error is 0.09. Real contributions can cancel. Vortex therefore measures reconstruction error on calibration data.')
    text(s,.74,1.65,12,.57,'Illustrative contributions to one output. Orange entries are skipped.',19,N)
    for j,(a,mask,z) in enumerate([('Uniform threshold',{(0,0),(1,0)},'2 of 6 skipped'),('Separate thresholds',{(1,0),(1,1),(1,2)},'3 of 6 skipped')]):
        x=.72+6.08*j
        middle(s,x,2.48,5.65,.48,a,19,N,True)
        for k,vals in enumerate([[.25,1.8,3.2],[.05,.1,.15]]):
            y=3.17+k*.73
            text(s,x,y,1.62,.65,['Coarse','Residual'][k],16,N)
            for l,val in enumerate(vals):
                box(s,x+1.58+1.35*l,y,1.28,.65,f'{val:.2f}','FFD8A0' if (k,l) in mask else 'DFEDF9',17,D,True)
        middle(s,x,4.85,5.65,.55,z+'    •    loss = 0.30²',17,T,True)
    footer(s,'Vortex calibrates thresholds on 64 WikiText samples, increasing sparsity where mean squared error rises least.')
    s=page('Sparsity unit (SPU) dataflow',tags['V'],
        'Read the four block scores from left to right. The coarse codebook retains blocks zero, two and three. A higher threshold for the residual keeps only zero and three. The SPU converts both masks to indices and gathers the selected input blocks with the matching weight codes. MUF executes these compact streams for each token.')
    text(s,.75,1.62,12,.55,'For each token, score every eight-element block by the sum of its absolute values.',18,N)
    for j,(x,w,h) in enumerate([(.72,2.56,'Block scores'),(3.65,2.23,'Apply masks'),(6.29,2.43,'Gather IDs'),(9.13,3.37,'Multiply first')]):
        box(s,x,2.49,w,.57,f'{j+1}   {h}',N,15,W,True)
    for j,(label,threshold,mask,ids) in enumerate([('Coarse','0.3','1  0  1  1','0, 2, 3'),('Residual','0.7','1  0  0  1','0, 3')]):
        y=3.38+j*1.31
        col=['DCECFB','D6EEE7'][j]
        for x,w,t in [(.72,2.56,'0.9  0.1  0.4  0.8'),(3.65,2.23,'score ≥ '+threshold+'\n'+mask),(6.29,2.43,'Blocks '+ids),(9.13,3.37,label+' products\n+ selected codes')]:
            box(s,x,y,w,.95,t,col,15,N,True)
            if x>.8: arrow(s,x-.41,y,.41,.95)
    footer(s,'Each stream carries aligned activations and weight indices. A skipped block triggers no lookup in that codebook.')
    take('V',13,'Vortex specifications and evaluation setup')
    take('V',15,'Accuracy at different sparsity levels')
    take('V',17,'Vortex end-to-end speedup and energy')
    if full:
        take('V',20)
        take('V',21)

def merge_example():
    s=page('Sharing two multipliers across FP16 and dual INT8',tags['R'],
        'For normal FP16 numbers, split each eleven-bit significand into its low eight bits and high three bits. The two physical multipliers either serve independent integer lanes or form two partial products. The remaining terms use smaller hardware. This illustrative unsigned example omits exponent arithmetic, rounding and exceptional cases. Signed integers require sign handling. No area claim is attached to this example.')
    text(s,.74,1.65,12,.59,'Normal FP16 significands split into low and high parts:  A = a + 256h,   B = b + 256k.',18,N)
    for j,(label,in1,in2) in enumerate([('Dual INT8','u₀ × v₀','u₁ × v₁'),('FP16 product','a × b','h × b')]):
        y=2.66+j*.86
        text(s,.8,y,1.96,.7,label,17,N,True)
        box(s,2.86,y,2.18,.7,in1,'DBEAFB',20,N,True)
        box(s,5.32,y,2.18,.7,in2,'D1EEE4',20,N,True)
        arrow(s,7.67,y,.63,.7)
        box(s,8.38,y,4.1,.7,['Two independent products','Shift and add partial products'][j],'F0F3F7',16,N)
    middle(s,2.76,2.18,2.4,.44,'8 × 8 unit 0',15,B,True)
    middle(s,5.2,2.18,2.4,.44,'8 × 8 unit 1',15,T,True)
    middle(s,.78,4.68,11.8,.68,'AB = ab + 256(hb + ak) + 65,536hk',24,N,True)
    middle(s,.75,5.43,11.83,.48,'The remaining terms ak and hk use an 8 × 3 and a 3 × 3 multiplier.',17,D)
    footer(s,'Unsigned example. A signed design must also account for sign handling and mux delay.')

def other_work():
    s=page('FrameSkip: which frames answer the question?', 'Other doctoral research',
        'This project extends the discussion to video-language inference. Imagine asking which ingredient entered the pan first. A sparse sample may miss the event, while a dense sample can send nearly identical images to the model. Query relevance varies dramatically across clips.')
    picture(s,'previous-writings/*FrameSkip*/figures/example_selects.pdf',.7,2.0,6.94,3.96)
    text(s,7.97,1.95,4.47,.54,'Brief events can be missed',18,N,True)
    text(s,7.97,2.57,4.55,1.07,'Uniform sampling may skip the moment that answers the query.',17,D)
    text(s,7.97,3.96,4.53,.58,'Dense samples repeat work',18,N,True)
    text(s,7.97,4.67,4.54,1.18,'Similar frames add visual tokens without adding new evidence.',17,D)
    footer(s,'Sample broadly, then select frames before the video-language model runs.')
    paperfig('method_overview','FrameSkip: relevance selection and deduplication','Other doctoral research',
        '128 frames → up to 16 candidates → 13.5 frames on average. The selection unit reuses the accelerator’s systolic array.',
        'We rank frames against the question, group similar candidates and retain a representative in temporal order. With thresholds tuned by dataset, simulated speedups over 64 uniform frames are 2.42 times on LongVideoBench and 2.39 times on VideoMME, including scoring.')


def presentation_overview():
    s=page('Presentation overview','',
        'I will start at the architecture level. Platinum and Vortex use lookup tables to reuse computation in quantized models. Then I will move inside the datapath and show how ROG lets multiple precisions share arithmetic hardware. I will close with other work on reducing data movement and multimodal inference. To introduce lookup tables, let us look at a repeated sum in bit-serial GEMM.')
    items=[
        ('Platinum','LUT-based accelerator for\ninteger weights',1.26),
        ('Vortex','LUT-based accelerator for\nvector-quantized weights',1.26),
        ('ROG','Reconfigurable operators for\nmixed-precision inference',.95),
        ('xxx','Data movement reduction',.74),
        ('FrameSkip','Multimodality',.74)]
    y=1.79
    for j,(work,brief,h) in enumerate(items):
        if j in (0,2,3):
            level,end={0:('Architecture-level\ndesign',2),2:('Operator design',3),3:('Others',5)}[j]
            span=sum(row[2] for row in items[j:end])
            text(s,.72,y,2.69,span,level,21,N,True)
        if j:
            start=.72 if j in (2,3) else 3.51
            rect(s,start,y-.009,12.59-start,.018,'ABC4DE' if j in (2,3) else 'D6E2EF')
        text(s,3.62,y,2.83,h,work,24 if j<2 else 21,T if j<2 else N,True)
        text(s,6.67,y,5.94,h,brief,22 if j<2 else 20,D)
        y+=h

def delta_formula(s,label):
    """Typeset the survey's equation verbatim at presentation size."""
    import subprocess, tempfile
    src=Path.home()/'moe_ws/quantization_survey/latex-draft/sections/stage3/s3-1-into-the-table.tex'
    eq=src.read_text().split(r'\label{eq:g3:lut-'+label+'}')[0].rsplit(r'\begin{equation}',1)[1].strip()
    tex=r"""\documentclass[border=2pt]{standalone}
\usepackage{amsmath,xcolor,lmodern}
\begin{document}
\fontsize{23}{27}\selectfont\color[HTML]{001A57}
$\displaystyle """+eq+r"""$
\end{document}"""
    with tempfile.TemporaryDirectory() as tmp:
        Path(tmp,'delta.tex').write_text(tex)
        subprocess.run(['pdflatex','-halt-on-error','-interaction=batchmode','delta.tex'],cwd=tmp,check=True)
        with pymupdf.open(Path(tmp,'delta.pdf')) as doc:
            pg=doc[0]
            w,h=pg.rect.width/72,pg.rect.height/72
            assert w<12
            data=pg.get_pixmap(matrix=pymupdf.Matrix(5,5),alpha=True).tobytes('png')
    pic=s.shapes.add_picture(BytesIO(data),I((13.333-w)/2),I(2.19-h/2),I(w),I(h))
    pic.name='eq:g3:lut-'+label
    pic._element.nvPicPr.cNvPr.set('descr',eq)

def build(out,complete):
    global p,full
    full=complete
    p=Presentation(str(ROOT/'uploads/v2-vq.pptx'))
    # Same master artwork from the author's PDF, avoiding the 144 megapixel background in PowerPoint.
    with pymupdf.open(ROOT/'uploads/v2-vq.pdf') as ref:
        bg=next(i for i in ref[1].get_images() if i[2:4]==(2666,1499))
        img=pymupdf.Pixmap(ref,bg[0]).tobytes('png')
    for rel in p.slide_master.part.rels.values():
        if rel.target_ref.endswith('/image1.png'): rel.target_part._blob=img
    ids=p.slides._sldIdLst
    for child in list(ids):
        p.part.drop_rel(child.rId)
        ids.remove(child)
    for ext in p._element.xpath('./p:extLst'): p._element.remove(ext)
    p.core_properties.title=TITLE
    p.core_properties.author='Haoxuan Shan'
    p.core_properties.subject='Dissertation defense' if full else 'Dissertation outline'
    cover(TITLE,'Haoxuan Shan   /   '+('Dissertation defense' if full else 'Dissertation outline'), 'I will start with the memory and arithmetic benefits of quantization and then ask which computations we can avoid altogether.')
    quantization_benefits()
    presentation_overview()
    s=page('Bit-serial GEMM with integer weights','',
           'Delta Y is the contribution of activation group g to the output row. Each group of columns below is one output column n. Read the input vector down the left. The w column gives the signed weight before its four bits. For example, minus two is 1110 in four-bit two’s complement. Each of the four bits of a signed INT4 weight selects a subset of those inputs. For output zero, bit zero selects 2, 5 and 7. Bit one of output one and bit two of output two select the same three inputs. The sum is always 14. The green columns repeat a second sum. The sign bit contributes with a factor of negative eight.')
    delta_formula(s,'delta')
    weights=[[5,-2,3,5],[2,1,-5,2],[-3,1,4,6]]
    inputs=[2,3,5,7]
    middle(s,1.38,3.34,.43,.4,'x',21,N,True)
    for r,v in enumerate(inputs):
        box(s,1.38,3.78+.365*r,.43,.34,str(v),'DCEAF9',20,N,True)
    for n,group in enumerate(weights):
        x=2.06+n*2.26
        middle(s,x,2.86,1.98,.43,f'n = {n}',20,N,True)
        middle(s,x,3.34,.44,.4,'w',20,N,True)
        for r,v in enumerate(group):
            box(s,x,3.78+.365*r,.44,.34,str(v).replace('-','−'),'DCEAF9',20,N,True)
        for k,bit in enumerate((3,2,1,0)):
            col=''.join(str((w >> bit) & 1) for w in group)
            left=x+.52+.37*k
            middle(s,left-.03,3.34,.4,.4,f'b{bit}',20,G)
            fill,ink={'1011':('FFE6C5','934000'),'0110':('D5F1E3','00684D')}.get(col,('EFF4F9',N))
            for r,v in enumerate(col):
                box(s,left,3.78+.365*r,.34,.34,v,fill,20,ink,True)
            middle(s,left-.04,5.33,.42,.36,['−8','×4','×2','×1'][k],20,G)
    rect(s,8.94,2.98,.02,2.68,L)
    middle(s,9.3,2.86,2.68,.43,'Repeated sums',19,N,True)
    for y,pattern,expr,fill,ink in [(3.45,'1011   × 3','2 + 5 + 7 = 14','FFE6C5','934000'),(4.60,'0110   × 2','3 + 5 = 8','D5F1E3','00684D')]:
        box(s,9.49,y,2.30,.4,pattern,fill,18,ink,True)
        middle(s,9.3,y+.42,2.68,.46,expr,19,N,True)
    middle(s,.76,5.98,11.8,.55,'For signed INT4, the four bit positions contribute with factors −8, 4, 2 and 1.',18,N,True)
    s=page('LUT-GEMM reuses the repeated partial sums','',
        'Each table entry replaces one dot product in the expression for delta Y. For four inputs, the lookup table has sixteen possible sums. Build each once. In the middle, read down each output column. The three orange lookups return 14 and the two green lookups return 8. For column zero, the sign bit selects 3. Combining the four results gives −8 × 3 + 4 × 12 + 2 × 8 + 14 = 54. Rebuild the table when the input changes.')
    delta_formula(s,'lookup')
    platinum()
    if full:
        rows('Evaluating ternary inference','03   /   Platinum',[('Workloads','BitNet b1.58 kernels from 700M, 1.3B and 3B parameter models, during prefill and decoding.'),('Hardware model','Cycle-level simulation with a 28 nm, 500 MHz synthesis target and modeled memory traffic.'),('Comparisons','Compare with the T-MAC processor kernels and two adapted sparse accelerators. Use Platinum’s bit-serial mode to isolate ternary support.')],'T-MAC runs with 16 threads. The accelerator comparisons use adapted SpikingEyeriss and Prosperity models. The next plots report kernel results.')
    take('O',13,'Platinum reduces kernel latency',(4.7,'On BitNet b1.58-3B kernels, Platinum averages 2.15× speedup in prefill and 1.75× in decoding over 16-thread T-MAC. Against its own bit-serial mode, the speedups are 1.4× and 1.3×, respectively.'))
    if full: take('O',14,'Energy cost of ternary and bit-serial execution',(4.7,'Platinum’s bit-serial mode uses 1.31× the energy of its ternary mode during decoding and 1.34× during prefill. The ternary path avoids processing separate bit planes.'))
    vortex()
    chapter('ROG: Reconfigurable Operator\nAuto-Generation', 'The previous designs specialize computation for quantized models. Supporting several formats raises another question. How do we avoid paying the full area of a separate datapath for every format?')
    take('O',6,'Mutually exclusive modes can share arithmetic')
    merge_example()
    if full:
        take('R',3,'Cedar rewrites each new design with an agent')
    take('O',7,'ROG derives reusable rules from sample designs')
    if full:
        take('R',5,'A butterfly operator illustrates the merge')
        rows('Comparing designs at a common timing target','05   /   ROG',[('Reference','Separate implements one datapath per mode and selects the output with a multiplexer.'),('Checks','Simulate legal inputs, check equivalence where feasible and enforce the reference delay rounded up to a 100 ps boundary.'),('Metric','Compute the geometric mean of area ratios across ROBench-21. Six of the 21 tasks were used during development.')],'Map to the ASAP7 library and use static timing analysis. The comparison reports synthesized area. Model cost is per new design, after the one-time effort of extracting rules.')
    take('O',8,'ROG reduces synthesized area by 21.4% on ROBench-21')
    if full:
        table('Rewriting before merging exposes more sharing','05   /   ROG',['Design stage','Area reduction vs. Separate'],[['Direct merge of original modes','5.6%'],['Rewrite modes independently','6.7%'],['Rewrite, then merge','13.9%'],['Add implementation policies','19.9%'],['Full ROG flow','21.4%']],'Every row uses the same baseline. The first row is an alternative to the staged flow.','A narrower operator can leave time for an extra multiplexer. Compare the direct merge with the result after rewriting. Percentages are cumulative reductions on ROBench-21.',[7.1,4.7])
    chapter('Other doctoral research:\nFrameSkip and Focus', 'I will close with two related projects on visual redundancy.')
    other_work()
    s=page('Focus reuses results for similar feature vectors','Other doctoral research   /   Vision-language models',
        'I also worked with Chiyue Wei and colleagues on Focus. It reuses computation when feature vectors are similar. FrameSkip makes its decision earlier, at the level of whole frames. We extended the Focus simulator to evaluate FrameSkip.')
    text(s,.72,1.75,11.8,.68,'Focus: A Streaming Concentration Architecture for Efficient Vision-Language Models',22,N,True)
    text(s,.72,2.52,11.8,.43,'Chiyue Wei and colleagues, including Haoxuan Shan   /   HPCA 2026',16,G)
    for j,(name,unit,action) in enumerate([('Focus','Feature vectors','Reuse a computed result when another feature vector is similar.'),('FrameSkip','Video frames','Select relevant frames and remove near-duplicates before inference.')]):
        x=.74+j*6.14
        rect(s,x,3.4,5.54,.044,T)
        text(s,x,3.63,5.45,.43,name,17,T,True)
        text(s,x,4.19,5.45,.63,unit,26,N,True)
        text(s,x,4.93,5.38,1.08,action,19,D)
    text(s,.74,6.25,11.8,.53,'We extended the Focus simulator to evaluate FrameSkip.',18,B,True)
    page('Future work','','')
    from defense_figures import fit_figures
    fit_figures(p, text, rect, box, middle, footer, steps)
    dest=out/('Haoxuan_261215-Dissertation_'+('Complete' if full else 'Outline')+'.pptx')
    p.save(dest)
    print(dest,len(p.slides),flush=True)

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--out',required=True,type=Path)
    args=parser.parse_args()
    args.out.mkdir(parents=True,exist_ok=True)
    build(args.out,False)
    build(args.out,True)
