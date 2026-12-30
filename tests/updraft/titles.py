"""The end title is a custom set of slanted block capitals."""
import os
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
import numpy as np
from motion import center_mark

# Each contour following the first one cuts a counter out of its letter.
letters=[
    [[(0,0),(21,0),(21,63),(29,71),(57,71),(65,63),(65,0),(86,0),(86,72),(68,90),(18,90),(0,72)]],
    [[(0,0),(69,0),(84,15),(84,47),(69,62),(21,62),(21,90),(0,90)],[(21,18),(58,18),(63,23),(63,39),(58,44),(21,44)]],
    [[(0,0),(63,0),(86,23),(86,67),(63,90),(0,90)],[(21,19),(54,19),(65,30),(65,60),(54,71),(21,71)]],
    [[(0,0),(68,0),(83,15),(83,44),(69,58),(89,90),(64,90),(46,60),(21,60),(21,90),(0,90)],[(21,18),(57,18),(62,23),(62,37),(57,42),(21,42)]],
    [[(-6,90),(34,0),(60,0),(98,90),(74,90),(46,23),(29,64),(54,64),(61,81),(22,81),(18,90)]],
    [[(0,0),(79,0),(79,19),(21,19),(21,39),(65,39),(65,57),(21,57),(21,90),(0,90)]],
    [[(0,0),(88,0),(88,19),(55,19),(55,90),(33,90),(33,19),(0,19)]]]

def card():
    k=3
    img=Image.new('L',(1120*k,320*k))
    d=ImageDraw.Draw(img)
    x=0
    for letter in letters:
        for j,poly in enumerate(letter):
            points=[(round((x+a+.24*(90-b))*k*1.28),round((b+9)*k*1.28)) for a,b in poly]
            d.polygon(points,fill=255 if j==0 else 0)
        x+=max(a for a,b in letter[0])+14
    fontpath=Path(os.environ.get('WINDIR','C:/Windows'))/'Fonts'
    local=os.environ.get('UPDRAFT_FONT',str(fontpath/'msyhbd.ttc'))
    font=ImageFont.truetype(local,k*29)
    sub=Image.new('L',img.size)
    line=ImageDraw.Draw(sub)
    for i,ch in enumerate('上海  SHANGHAI'):
        line.text((k*(i*39+31),k*46),ch,font=font,fill=255,anchor='mm')
    # Position both lines by the ink, with sky to spare under the location.
    target=Image.new('L',(1120*k,320*k))
    for src,dy in [(img,-42),(sub,73)]:
        shift=center_mark([src.getbbox()],target.size,optical=(0,dy*k),margin=.02)
        target.paste(src,tuple(round(a) for a in shift),src)
    return np.array(target.resize((1680,480),Image.Resampling.LANCZOS),dtype='u1')
