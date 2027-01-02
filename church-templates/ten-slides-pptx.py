"""One PowerPoint file per night from the rendered slides. Each slide is a full picture, so it looks the same on any computer; the words are in the notes.
Usage: python3 ten-slides-pptx.py <rendered folder> <output folder>      Setup once: pip install python-pptx"""
import json, sys
from pathlib import Path
from lxml import etree
from pptx import Presentation
from pptx.util import Emu
src, out = Path(sys.argv[1]), Path(sys.argv[2]); out.mkdir(parents=True, exist_ok=True)
for d in sorted(p for p in src.iterdir() if p.is_dir()):
    n = int(d.name); P = Presentation(); P.slide_width, P.slide_height = Emu(12192000), Emu(6858000); notes = json.loads((d / 'notes.json').read_text())
    for f, t in zip(sorted(d.glob('*.jpg')), notes, strict=True):
        s = P.slides.add_slide(P.slide_layouts[6]); pic = s.shapes.add_picture(str(f), 0, 0, P.slide_width, P.slide_height); pic._element.nvPicPr.cNvPr.set('descr', t); s.notes_slide.notes_text_frame.text = t
        s.background.fill.solid(); s.background.fill.fore_color.rgb = __import__('pptx.dml.color', fromlist=['RGBColor']).RGBColor(0x28, 0x16, 0x58)
        s._element.append(etree.fromstring('<p:transition xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main" spd="med"><p:fade/></p:transition>'))
    name = '0-Announcement-slide.pptx' if n == 0 else f'{5 + n:02d}-Jan-Day-{n}-slides.pptx' if n < 11 else '16-Jan-Sabbath-Celebration-slides.pptx'; P.core_properties.title = name[:-5].replace('-', ' '); P.core_properties.author = 'Legon SDA Church'; P.save(out / name); print(name, len(P.slides), round((out / name).stat().st_size / 1e6, 1), 'MB')
