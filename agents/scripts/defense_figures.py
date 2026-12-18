"""Defense display sizing. Positions are in inches, type in physical points."""
from pptx.util import Inches as I, Pt
from pptx.enum.text import MSO_AUTO_SIZE
from pptx.oxml.ns import qn

N='001A57'
B='00539B'
T='007C83'
W='FFFFFF'
BLUE='E5EFFB'
MINT='D9F2E9'
ORANGE='FFE6C5'

def body(s):
    return list(s.shapes)[2:]

def remove(shapes):
    for shape in shapes:
        shape._element.getparent().remove(shape._element)

def resize_text(shapes,low=20,high=24):
    for sh in shapes:
        if hasattr(sh,'shapes'):
            resize_text(sh.shapes,low,high)
        if not sh.has_text_frame or not sh.text.strip():continue
        for para in sh.text_frame.paragraphs:
            for run in para.runs:
                size=run.font.size
                if size or low>=20:
                    run.font.size=Pt(min(high,max(low,size.pt if size else low)))

def fit_figures(p,text,rect,box,middle,footer,steps):
    for s in p.slides:
        if s.slide_layout.name!='Title and Content':continue
        t=s.shapes.title.text
        def lead(msg):
            text(s,.73,1.67,11.98,.66,msg,21,N)
        def line(y,items,colors=None):
            n=len(items)
            gap=.49
            w=(11.88-gap*(n-1))/n
            for j,item in enumerate(items):
                x=.72+j*(w+gap)
                box(s,x,y,w,1.04,item,(colors or [BLUE,MINT,BLUE,MINT])[j],20,N,True)
                if j: middle(s,x-gap,y,gap,1.04,'→',23,N,True)
        def lanes(msg,first,second,caption):
            remove(body(s))
            lead(msg)
            for i,row in enumerate((first,second)):
                y=2.57+1.75*i
                text(s,.74,y,11.9,.42,row[0],21,B,True)
                line(y+.48,row[1:])
            footer(s,caption)
        if t.startswith('LUT-GEMM reuses'):
            for x,w,title in [(1.53,2.66,'1   Precompute'),(4.85,3.63,'2   Table lookup'),(9.14,2.66,'3   Post-process')]:
                box(s,x,2.95,w,.46,title,N,20,W,True)
            middle(s,1.53,3.49,2.66,.42,'x = [2, 3, 5, 7]',20,N,True)
            colors={'0110':MINT,'1011':ORANGE}
            for i,code in enumerate(['0000','0100','0110','1011','1101','1111']):
                value=sum(v for c,v in zip(code,[2,3,5,7]) if c=='1')
                box(s,1.71,3.99+i*.365,2.30,.34,f'{code}   →   {value}',colors.get(code,BLUE),20,N,True)
            for j in range(3):
                middle(s,5.36+1.04*j,3.49,1.0,.42,f'n = {j}',20,N,True)
            for i,row in enumerate([('0100','0010','1000'),('1101','0000','1011'),('0110','1011','0001'),('1011','0110','1100')]):
                middle(s,4.85,3.99+i*.45,.46,.41,f'b{3-i}',20,N)
                for j,code in enumerate(row):
                    box(s,5.36+1.04*j,3.99+i*.45,1.0,.41,code,colors.get(code,BLUE),20,N,True)
            middle(s,9.14,3.49,2.66,.42,'Output n = 0',20,N,True)
            for i,m in enumerate(['−8 × 3 = −24','4 × 12 = 48','2 × 8 = 16','1 × 14 = 14']):
                box(s,9.27,3.99+i*.45,2.4,.41,m,[BLUE,BLUE,MINT,ORANGE][i],20,N,True)
            for x,w,msg in [(1.36,3,'6 of 16 sums shown'),(4.85,3.63,'Reuse 14 three times'),(9.14,2.66,'y₀ = 54')]:
                middle(s,x,6.22,w,.42,msg,20,B,True)
        elif t=='Five ternary weights fit in one byte':
            chart,selected,axis,g,*rest=body(s)
            remove(rest)
            g.left,g.top,g.width,g.height=I(.75),I(1.77),I(11.82),I(2.76)
            resize_text([g])
            for sh in g.shapes:
                if sh.has_text_frame:
                    sh.text_frame.word_wrap=False
                    if 'index' in sh.text:
                        sh.text_frame.paragraphs[0].runs[0].font.size=Pt(20)
            chart.left,chart.top,chart.width,chart.height=I(7.63),I(4.66),I(4.59),I(2.02)
            selected.left,selected.top=I(9.62),I(5.64)
            axis.left,axis.top=I(7.20),I(4.62)
            text(s,.76,4.75,6.19,.84,'Five ternary weights give 243 patterns. Each group fits in one byte.',20,N)
            text(s,.76,5.75,6.37,.92,'8 bits ÷ 5 = 1.6 bits per weight\n20% less storage than two-bit codes',21,B,True)
        elif t.startswith('Offline paths for'):
            g,cap=body(s)
            g.left,g.top,g.width,g.height=I(1.06),I(1.68),I(11.22),I(5.03)
            remove([cap])
            resize_text([g])
            # C7 OfficeMath uses nested transforms that can render 16 pt indices at 34 pt.
            # Keep the tree and connector endpoints. Typeset the same expressions in Unicode.
            from pptx.shapes.autoshape import Shape
            from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
            from pptx.dml.color import RGBColor
            labels={6:'LUT',16:'0 + x₀',17:'T[1] + x₁',18:'T[1] + x₂',19:'T[3] + x₂',
                    12:'1',13:'3',14:'5',15:'7',33:'x₀',34:'x₀ + x₁',35:'x₀ + x₂',36:'x₀+x₁+x₂',
                    45:'w¹',46:'w',47:'w⁰',48:'y = T[w⁰] − 2T[w¹]',52:'LUT',62:'0 + x₀',
                    63:'T[8] + x₁',64:'T[8] − x₁',65:'T[3] + x₂',58:'8',59:'3',60:'5',61:'7',
                    66:'y = T[w]',67:'One lookup',68:'Code',88:'x₀',89:'x₀ + x₁',90:'x₀+x₁+x₂',91:'x₀ − x₁'}
            for alt in s._element.xpath('.//*[local-name()="AlternateContent"]'):
                el=alt[0][0]
                alt.getparent().replace(alt,el)
                sh=Shape(el,s.shapes)
                frame=sh.text_frame
                frame.clear()
                frame.word_wrap=False
                frame.auto_size=MSO_AUTO_SIZE.NONE
                frame.vertical_anchor=MSO_ANCHOR.MIDDLE
                frame.margin_left=frame.margin_right=frame.margin_top=frame.margin_bottom=0
                para=frame.paragraphs[0]
                para.alignment=PP_ALIGN.CENTER
                para.space_before=para.space_after=Pt(0)
                run=para.add_run()
                run.text=labels[sh.shape_id]
                run.font.name='Arial'
                run.font.size=Pt(20)
                run.font.color.rgb=RGBColor.from_string(N)
        elif t=='Platinum accelerator architecture':
            g,cap=body(s)
            remove([cap])
            g.left,g.top,g.width,g.height=I(.93),I(1.71),I(11.47),I(5.02)
            def arch(group):
                for sh in group.shapes:
                    if hasattr(sh,'shapes'):arch(sh)
                    elif sh.has_text_frame and sh.text:
                        sh.text_frame.word_wrap=False
                        if sh.text in ('PLATinuM-PE','Area Waived','Weights Encoding','Aggregator\n(share +)'):
                            sh.text={'PLATinuM-PE':'PE','Area Waived':'Shared','Weights Encoding':'Encode','Aggregator\n(share +)':'Adder tree'}[sh.text]
                            from pptx.enum.text import PP_ALIGN
                            sh.text_frame.paragraphs[0].alignment=PP_ALIGN.CENTER
            arch(g)
            resize_text([g])
        elif t.startswith('Mutually exclusive'):
            lanes('A mode signal m selects which function processes x.',
                  ['Separate datapaths','Input x','Compute f₁ and f₂','Select output y'],
                  ['Reconfigurable datapath','Input x and mode m','Select operands','Shared units → y'],
                  'Sharing saves area when the added multiplexers still meet the clock target.')
        elif t.startswith('Cedar rewrites'):
            remove(body(s))
            lead('Cedar uses an agent to optimize each new operator.')
            line(2.65,['Separate RTL','Agent rewrites\nthe RTL','Agent proposes\nrewrite rules','E-graph selects\nthe design'])
            for i,(a,b) in enumerate([('40.6%','Area reduction from the agent rewrite alone'),('3.7%','Area reduction from the e-graph stage alone'),('$31.5','Average model cost per design')]):
                x=.76+i*4.04
                middle(s,x,4.13,3.69,.62,a,24,B,True)
                middle(s,x,4.86,3.69,1.05,b,20,N)
            footer(s,'ROBench-21 measures each stage against separate datapaths. The gains do not add.')
        elif t.startswith('ROG derives'):
            lanes('ROG turns edits from sample designs into reusable rules.',
                  ['Once during development  •  $152 in model calls','Optimize sample\noperators','Extract candidate\nrewrites','Check on six\ndevelopment tasks','Freeze the\nselected rules'],
                  ['For each new operator','Read the modes','Rewrite each mode','Merge shared logic','Synthesize and test'],
                  'New operators use the same rule set without another model call.')
        elif t.startswith('A butterfly operator'):
            remove(body(s))
            lead('ROBench task 16 combines forward and inverse butterfly modes at a 2,400 ps target.')
            for j,(a,b,c) in enumerate([('Separate','Each mode has a multiplier and reducer.','423.4'),('Rewrite','Simplify each modular reduction.','265.2'),('Merge','Share one multiplier and reducer.','154.8'),('Implement','Use radix-4 and optimize the mode selector.','129.3')]):
                y=2.65+.77*j
                for x,w,label in [(.74,2.25,a),(3.07,7.22,b),(10.37,2.25,c+' µm²')]:
                    box(s,x,y,w,.71,label,MINT if j==3 else BLUE,20,N,x!=3.07)
            footer(s,'The merged design uses 69% less area and meets the timing target at 2,356 ps.')
        elif t.startswith('Vortex end-to-end') or t.startswith('ROG reduces synthesized'):
            resize_text(body(s),1,24)
        elif t=='Introduction':
            resize_text(body(s),20,24)
            for sh in body(s):
                if sh.has_text_frame and sh.text.startswith('Data can be'):
                    sh.text_frame.auto_size=MSO_AUTO_SIZE.NONE
                    sh.top-=I(.08)
                    sh.height+=I(.12)
        elif t.startswith('Residual codebooks'):
            resize_text(body(s))
        elif t.startswith('Vortex specifications'):
            for sh in body(s):
                if sh.has_table:
                    for cell in sh.table.iter_cells():
                        cell.margin_left=cell.margin_right=I(.035)
                        for para in cell.text_frame.paragraphs:
                            for run in para.runs:
                                run.font.size=Pt(20)
        elif t=='Vector quantization (VQ)':
            remove(body(s))
            lead('Represent a weight vector by the indices of two shared codebook entries.')
            for k,(name,values,fill,code) in enumerate([
                    ('Weight vector',[.9,-.4,.3,1.2],BLUE,'Four values'),
                    ('Coarse vector',[1,-.5,.5,1],MINT,'C₀[10]'),
                    ('Residual',[-.1,.1,-.2,.2],ORANGE,'C₁[01]')]):
                y=2.66+k*.90
                text(s,.85,y,2.65,.72,name,21,N,True)
                for j,v in enumerate(values):
                    box(s,3.55+j*1.42,y,1.36,.72,f'{v:.1f}',fill,22,N,True)
                middle(s,9.37,y,3.05,.72,code,22,N,True)
            middle(s,.8,5.36,11.75,.53,'Illustrative two-bit indices     10  |  01     →     C₀[10] + C₁[01]',21,B,True)
            footer(s,'Vortex uses two 8-bit indices for eight weights, giving 2 bits per weight.')
        elif t.startswith('Lookup first (LUF)'):
            remove(body(s))
            lead('Decode the indices into a weight vector before multiplying by the input.')
            line(2.59,['Weight code\n10 | 01','Read C₀[10]\nand C₁[01]','Add the two\nvectors','Multiply X W'])
            for j,(label,val) in enumerate([('C₀[10]','[1, −0.5, 0.5, 1]'),('C₁[01]','[−0.1, 0.1, −0.2, 0.2]'),('Reconstructed weights','[0.9, −0.4, 0.3, 1.2]')]):
                x=.73+4.06*j
                middle(s,x,4.04,3.75,.48,label,20,B,True)
                box(s,x,4.66,3.75,.83,val,[MINT,ORANGE,BLUE][j],20,N)
            footer(s,'Every group needs decoding. Irregular codebook reads can cause memory conflicts.')
        elif t.startswith('Multiply first (MUF)'):
            remove(body(s))
            lead('Multiply each input block by the codebook once. Weight indices select the products.')
            line(2.57,['Input blocks\nand codebook','MXU builds\nP = X Cᵀ','LUU reads\nP[row, code]','VPU sums\nthe products'])
            for j,(label,val) in enumerate([('Block 0, code 01','P[0, 01] = 0.5'),('Block 1, code 10','P[1, 10] = 1.0'),('Column output','0.5 + 1.0 = 1.5')]):
                x=.73+4.06*j
                middle(s,x,4.06,3.75,.51,label,20,B,True)
                box(s,x,4.69,3.75,.79,val,[BLUE,BLUE,MINT][j],21,N)
            footer(s,'Repeat for each codebook and add its contribution. Columns can reuse the same product.')
        elif t.startswith('Why MUF helps'):
            remove(body(s))
            lead('During decoding, a single token supplies just one input row to a conventional GEMM.')
            for j,(name,n,caption) in enumerate([('Lookup first',1,'1 of 32 rows active  ≈  3%'),('Multiply first',8,'8 of 32 rows active  =  25%')]):
                x=1.07+j*6.05
                middle(s,x,2.43,5.09,.49,name,22,N,True)
                # 32 contiguous bands represent the systolic rows.
                for k in range(32):
                    rect(s,x,3.08+k*.067,5.09,.06,(T if j==0 else B) if k<n else 'DCE5EF')
                middle(s,x,5.28,5.09,.59,caption,21,N,True)
            footer(s,'With eight-element vectors, MUF activates eight times as many rows on a 32 × 32 array.')
        elif t.startswith('Two execution flows'):
            lanes('The same hardware switches dataflow between prefill and decoding.',
                  ['Lookup first  •  prefill','Replicate the\ncodebooks','LUU reads\nvectors','VPU adds\nvectors','MXU holds\noutput sums'],
                  ['Multiply first  •  decoding','Hold input tiles\non the MXU','Build product\ntables','LUU reads\nproducts','VPU adds\npartial sums'],
                  'LUF combines codebooks before GEMM. MUF processes one codebook at a time.')
        elif t.startswith('Attention: VQ'):
            lanes('Encode every four key or value elements as one 8-bit index in the KV cache.',
                  ['Key path  •  multiply first','Query q','Multiply q by\nkey centroids','Read products\nwith key codes','Accumulate\nattention scores'],
                  ['Value path  •  lookup first','Value codes','Look up value\nvectors','Weight by\nsoftmax scores','Sum the\noutput vectors'],
                  'The quantization unit encodes new keys and values as each token arrives.')
        elif t.startswith('How the quantization'):
            remove(body(s))
            lead('Each of 16 matchers holds one four-element key or value vector.')
            box(s,.82,2.56,11.67,.59,'Codebook buffer    •    broadcast one of 256 centroids per cycle',N,21,W,True)
            for j,label in enumerate(['Matcher 0','Matcher 1','…','Matcher 15']):
                x=.8+3.01*j
                middle(s,x,3.19,2.65,.45,'↓',22,B)
                box(s,x,3.69,2.65,.62,label,BLUE,21,N,True)
                box(s,x,4.37,2.65,.94,'Keep nearest\ncentroid ID' if j!=2 else '…',MINT,20,N)
                middle(s,x,5.33,2.65,.61,'8-bit index' if j!=2 else '…',20,B,True)
            footer(s,'Each matcher minimizes Euclidean distance. Together they emit 16 indices every 256 cycles.')
        elif t.startswith('FrameSkip: relevance'):
            lanes('Use the question to choose a shorter sequence before running the video-language model.',
                  ['1   Rank by relevance','128 sampled\nframes','Compare frames\nwith the query','Rank by score','Keep up to\n16 candidates'],
                  ['2   Remove duplicates','Compare selected\nframes','Group similar\nframes','Keep one per\ngroup','Restore time\norder'],
                  'The selection unit reuses the systolic array. The model sees 13.5 frames on average.')
