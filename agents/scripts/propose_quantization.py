"""Build the separate slide 2 proposal. Run from the thesis root after building the defense."""
from build_defense import Presentation, ROOT, draw_quantization

p=Presentation(next((ROOT/'defense/prep').glob('*261215*Complete.pptx')))
s=p.slides[1]
for child in list(p.slides._sldIdLst):
    if p.part.related_part(child.rId)!=s.part:
        p.part.drop_rel(child.rId)
        p.slides._sldIdLst.remove(child)
for sh in list(s.shapes)[1:]:
    sh._element.getparent().remove(sh._element)
draw_quantization(s)
p.save(ROOT/'agents/reports/figures/quantization_proposal.pptx')
