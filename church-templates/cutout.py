"""Remove the background from a speaker photo.
Setup once:  pip install "rembg[cpu]"
Usage:       python cutout.py speaker.jpg        -> photos/speaker.png
"""
import sys
from pathlib import Path
from PIL import Image, ImageOps
from rembg import new_session, remove

src = Path(sys.argv[1])
photo = ImageOps.exif_transpose(Image.open(src)).convert("RGB")
photo.thumbnail((3000, 3000))
cut = remove(photo, session=new_session("birefnet-portrait"))
box = cut.getchannel("A").point(lambda a: 255 if a > 20 else 0).getbbox()
if not box:
    sys.exit("No person found in this photo.")
out = Path(__file__).parent / "photos" / f"{src.stem}.png"
cut.crop(box).save(out)
print("Saved", out)
