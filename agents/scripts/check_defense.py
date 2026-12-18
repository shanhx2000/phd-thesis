"""Check PowerPoint package links, slide order, notes and matching LibreOffice previews."""
from pathlib import Path
from zipfile import ZipFile
from xml.etree import ElementTree as ET
from posixpath import normpath,dirname,join
from pptx import Presentation
import pymupdf
import csv
import sys
import re

def check(f):
    with ZipFile(f) as z:
        assert z.testzip() is None
        parts=set(z.namelist())
        assert len(parts)==len(z.namelist())
        for name in parts:
            if not name.endswith('.rels'):
                continue
            for link in ET.fromstring(z.read(name)):
                if link.get('TargetMode')=='External':
                    continue
                target=normpath(join(dirname(dirname(name)),link.get('Target'))).lstrip('/')
                assert target in parts,(name,target)
    slides=Presentation(str(f)).slides
    guide=f.parent.parent/'slides-outline'/(f.stem+'.md')
    if guide.parent.is_dir():
        sections=guide.read_text().split('\n## Slide ')[1:]
        assert len(sections)==len(slides),guide
        for n,(s,section) in enumerate(zip(slides,sections),1):
            title=s.shapes.title.text
            assert section.splitlines()[0]==f"{n:02d} — {' '.join(title.split())}",(guide,n)
            for field in ('Figure or layout','Argument','Author instructions','Presentation caption'):
                assert section.count('**'+field+'**')==1,(guide,n,field)
            assert re.search(r'^> .+',section,re.M),(guide,n)
        print(guide.name,len(sections),'page entries checked.')
    if '261119' in f.name:
        return
    full='Complete' in f.name
    assert len(slides)==(54 if full else 44)
    for n,s in enumerate(slides,1):
        assert bool(s.notes_slide.notes_text_frame.text.strip()) == (n < len(slides)),n
        # A reader uses one representation of each equation at a time.
        for omitted in ('Fallback','Choice'):
            ids=[x.get('id') for x in s._element.xpath(
                f'.//p:cNvPr[not(ancestor::*[local-name()="{omitted}"])]')]
            assert len(ids)==len(set(ids)),(n,omitted,'duplicate shape IDs')
            for end in s._element.xpath('.//a:stCxn|.//a:endCxn'):
                if n==13: assert end.get('id') in ids,(n,end.get('id'))
        for el in s._element.iter():
            for key,value in el.attrib.items():
                if key.startswith('{http://schemas.openxmlformats.org/officeDocument/2006/relationships}'):
                    assert value in s.part.rels,(n,key,value)
    print(f.name,len(slides),'slides including reserved final page. Package checks passed.')
    with pymupdf.open(f.with_suffix('.pdf')) as doc:
        assert len(doc)==len(slides)
        texts=[' '.join(page.get_text().split()) for page in doc]
        assert 'Hardware Accelerator Design for Efficient Inference of Quantized Deep Neural Networks' in texts[0]
        assert not any(x in ' '.join(texts) for x in ['DyP-MoE','may not fit','Candidate works'])
        assert all(x in texts[1] for x in ('What quantization brings?', '16 bits','8 bits','Quantization','Compressed','Discrete','Simpler Computation','Repeated intermediate results'))
        assert all(x in texts[1] for x in ('0.48','0.52','nearest 0.25','64% less area','6 × 0.50 = 3'))
        assert texts[1].count('0.50')==3
        assert 'GB' not in texts[1] and 'Diverse' not in texts[1]
        assert all(x in texts[2] for x in ('BF16','FP16','INT8','FP8','INT4','NVFP4','VQ','Multiplier area'))
        assert 'multiply–accumulate unit need' not in ' '.join(texts)
        with (Path(__file__).resolve().parents[1]/'reports/figures/defense_mul.csv').open() as data:
            mul={r['design'].split('_')[1].split('x')[0]:float(r['core_area_um2']) for r in csv.DictReader(data)}
        areas=[mul[key] for key in ('bf16','fp16','int8','fp8','int4')]
        areas.extend([mul['fp4']+(mul['fp8']+mul['fp16'])/16,mul['fp16']])
        assert [sh.text for sh in slides[2].shapes if sh.has_text_frame and re.fullmatch(r'\d+\.\d',sh.text)]==[f'{v:.1f}' for v in areas]
        with (Path(__file__).resolve().parents[1]/'reports/figures/defense_weights.csv').open() as data:
            points=list(csv.DictReader(data))
        labels=[sh.text.replace('\n','') for sh in slides[3].shapes if sh.has_text_frame]
        assert all(str(v) in labels for v in (24,32,48,80,640))
        assert sum(sh.name.endswith(' marker') for sh in slides[3].shapes)==len(points)+5
        assert len(slides[3]._element.xpath('.//p:cxnSp/p:spPr/a:ln/a:prstDash'))==5
        ordered=['Llama 2 13B','Mixtral 8×7B','Qwen4-35B-A3B','Llama 2 70B','gpt-oss-120b','DeepSeek-R1-0528']
        assert {r['format'] for r in points if r['model']==ordered[-1]}=={'fp8','fp4'}
        assert {r['format'] for r in points if r['model']==ordered[0]}=={'16','int8'}
        assert 'DeepSeek-V4' not in texts[3]
        assert [x for x in labels if x in ordered]==ordered
        assert all(f"{int(r['bytes'])/1e9:.1f}" in texts[3] for r in points)
        assert 'GPU memory (GB)' in texts[3] and 'VQ (2-bit AQLM)' in texts[3]
        assert 'Checkpoint sizes only' not in texts[3] and 'logarithmic scale' not in texts[3]
        assert sum('Focus reuses results' in t for t in texts)==1
        titles=[s.shapes.title.text for s in slides]
        assert titles[4]=='Presentation overview'
        assert all(label in texts[4] for label in ('Architecture-level design','LUT-based accelerator for integer weights','LUT-based accelerator for vector-quantized weights','Operator design','mixed-precision inference','Others','Data movement reduction','Multimodality'))
        works=[sh for sh in slides[4].shapes if sh.has_text_frame and 3.33<sh.left/914400<6.66 and sh.top/914400>1.6 and sh.text]
        assert [sh.text for sh in works]==['Platinum','Vortex','ROG','xxx','FrameSkip']
        assert min(sh.height for sh in works[:2])>max(sh.height for sh in works[2:])
        assert not any(sh.text in ('01','02','03') for sh in slides[4].shapes if sh.has_text_frame)
        for index,label in [(5,"delta"),(6,"lookup")]:
            assert sum(sh.name=="eq:g3:lut-"+label for sh in slides[index].shapes)==1
        assert all(texts[5].count(f'n = {j}')==1 for j in range(3))
        assert all(term in texts[6] for term in ('Precompute','Table lookup','Post-process','54'))
        assert all(term in texts[13] for term in ('(5, 1, 2, +)','(5, 8, 1, −)','T[5] = T[1] + x₂','T[5] = T[8] − x₁'))
        assert all(abs(pg.rect.width-960)<.1 and abs(pg.rect.height-540)<.1 for pg in doc)
        # PDF points at native export size. Exclude the title band and the master footer.
        for n,(pg,slide) in enumerate(zip(doc,slides),1):
            if slide.slide_layout.name!='Title and Content':continue
            evaluation=slide.shapes.title.text.startswith(('Five ternary weights','Platinum reduces kernel','Energy cost of ternary','Vortex end-to-end','Ablation:','ROG reduces synthesized'))
            for block in pg.get_text('dict',flags=0)['blocks']:
                for line in block['lines']:
                    for span in line['spans']:
                        if 111<span['origin'][1]<490 and span['text'].strip():
                            assert span['size']<=24.05,(n,span['size'],span['text'])
                            assert evaluation or span['size']>=19.95,(n,span['size'],span['text'])
        order=[next(i for i,t in enumerate(titles) if t.startswith(x)) for x in ('Platinum:', 'Vortex:', 'ROG:', 'Other doctoral research:', 'Future work')]
        assert all(slides[i].slide_layout.name=='Section Header' for i in order[:-1])
        assert order==sorted(order) and order[-1]==len(slides)-1
        assert len(slides[-1].shapes)==2
        for i,t in enumerate(texts,1):
            assert len(t)>30 or i==len(texts),(i,t)
        print('Preview checks passed.')
if __name__=='__main__':
    for f in sys.argv[1:]:
        check(Path(f))
