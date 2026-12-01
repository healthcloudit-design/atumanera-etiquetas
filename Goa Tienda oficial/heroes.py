# Portadas 2 y 3 (1600x700) con las fotos estampadas, recortadas sobre fondo oscuro.
import sys, subprocess, numpy as np
from PIL import Image, ImageFilter
sys.argv=['x','.','/mnt/user-data/outputs/goa/public/assets/goa/logo-goa-black.svg','out']
import importlib.util
spec=importlib.util.spec_from_file_location('e','estampar.py'); e=importlib.util.module_from_spec(spec); spec.loader.exec_module(e)
sys.path.insert(0,'/home/claude/mockups')
spec2=importlib.util.spec_from_file_location('g','/home/claude/mockups/gen.py')
sys.argv=['x','/mnt/user-data/outputs/goa/public/assets/goa/logo-goa-black.svg','/tmp/gtmp']
g=importlib.util.module_from_spec(spec2); spec2.loader.exec_module(g)
def bg(kind):
    open('/tmp/hb.svg','w').write(g.hero(kind))
    subprocess.run(['rsvg-convert','-w','1600','/tmp/hb.svg','-o','/tmp/hb.png'],check=True)
    return Image.open('/tmp/hb.png').convert('RGB')
def cut(stamped, photo, h):
    im=Image.open('out/'+stamped).convert('RGB'); _,gm=e.load(photo)
    a=Image.fromarray((np.clip(gm,0,1)*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(.8))
    bb=a.getbbox(); im=im.crop(bb); a=a.crop(bb)
    s=h/im.height; im=im.resize((int(im.width*s),h),Image.LANCZOS); a=a.resize(im.size,Image.LANCZOS)
    return im,a
def paste(base, item, x, y):
    im,a=item
    sh=Image.new('L',base.size,0); sh.paste(a,(x+14,y+18)); sh=sh.filter(ImageFilter.GaussianBlur(18))
    base.paste(Image.new('RGB',base.size,(0,0,0)),(0,0),sh.point(lambda v:int(v*.55)))
    base.paste(im,(x,y),a)
h2=bg(2); paste(h2,cut('buzo-negra.jpg','buzo-frente.jpg',560),860,80); paste(h2,cut('remera-roja.jpg','remera-frente.jpg',470),1120,150); paste(h2,cut('bermuda-blanca.jpg','bermuda-frente.jpg',330),1300,350)
h2.save('out/hero2.jpg',quality=88)
h3=bg(3); paste(h3,cut('tibiales.jpg','tibiales.jpg',560),1180,90); paste(h3,cut('guantes-box.jpg','guantes-box.jpg',440),880,200)
h3.save('out/hero3.jpg',quality=88)
print('ok')
