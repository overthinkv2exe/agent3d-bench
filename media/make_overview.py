"""Render a publication overview from the recorded CSV, without running models.
Usage: python media/make_overview.py [output.png]
Requires Pillow; Segoe UI on Windows or DejaVu Sans on Linux."""
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import csv,math,sys
root=Path(__file__).resolve().parents[1]
rows=list(csv.DictReader((root/'results/metrics.csv').open(encoding='utf-8')))
data={(r['task'],r['engine']):int(r['output_tokens']) for r in rows}
tasks=list(dict.fromkeys(r['task'] for r in rows)); engines=('blender','sculta','bob')
totals={e:sum(data[t,e] for t in tasks) for e in engines}
labels=['Flange plate','Clevis joint','Jug','Retro radio','Compact car','Stone arcade','Fox sculpture']
W,H=1080,1350
bg='#0C1521'; fg='#F4F7FB'; muted='#B2BECE'; lime='#E7FF64'; cyan='#49E3CF'; coral='#FF917D'; panel='#172638'; border='#304458'
fonts=[Path('C:/Windows/Fonts'),Path('/usr/share/fonts/truetype/dejavu')]
def font(size,bold=False,mono=False):
    candidates=(['consolab.ttf','DejaVuSansMono-Bold.ttf'] if mono else ['segoeuib.ttf','DejaVuSans-Bold.ttf'] if bold else ['segoeui.ttf','DejaVuSans.ttf'])
    for folder in fonts:
        for name in candidates:
            if (folder/name).is_file(): return ImageFont.truetype(str(folder/name),size)
    return ImageFont.load_default(size=size)
im=Image.new('RGB',(W,H),bg); d=ImageDraw.Draw(im)
def text(x,y,s,size=30,c=fg,b=False,a='lt',m=False):
    d.text((x,y),s,font=font(size,b,m),fill=c,anchor=a)
def rect(b,c=panel,r=16,outline=None,w=1):
    d.rounded_rectangle(b,r,fill=c,outline=outline,width=w)
d.rectangle((0,0,W,7),fill=lime)
rect((55,32,89,66),'#263842',8); text(72,38,'>',21,lime,True,'mt',True)
text(103,38,'@overthink.v2.exe',25,fg,True,m=True); text(1025,38,'FIELD NOTES / 001',23,muted,False,'rt',True)
text(55,102,'Do 3D tools save',78,fg,True)
text(55,198,'Claude tokens?',88,lime,True)
text(55,306,'Blender vs Sculta vs Bob  •  21 runs across 7 objects',31,muted)
# Summary
for i,e,c in [(0,'sculta',cyan),(1,'bob',lime)]:
    x=55+i*495
    rect((x,366,x+475,530),panel,20,border,2)
    text(x+24,385,e.upper(),26,c,True,m=True)
    pct=100*(totals[e]/totals['blender']-1)
    text(x+24,426,f'{pct:+.1f}%',63,c,True)
    text(x+451,454,f'{totals[e]:,} tokens',27,fg,True,'rt',True)
text(55,548,f'Blender reference: {totals["blender"]:,} output tokens',27,muted,True)
text(55,601,'EVERY OBJECT',28,fg,True,m=True)
text(1025,603,'− fewer  /  + more',24,muted,True,'rt',True)
# shared horizontal scale, 0 at x842, −70% at x422 and +21% at x968
zero=844; scale=5.8
for tick in (-70,-50,-25,0,20):
    x=round(zero+tick*scale)
    text(x,651,f'{tick:+d}%' if tick else '0%',19,muted,False,'mt',True)
    d.line((x,674,x,1219),fill='#263849' if tick else '#8392A6',width=2 if not tick else 1)
for i,(task,label) in enumerate(zip(tasks,labels)):
    y=686+i*74
    if i%2==0:
        rect((55,y-5,1025,y+65),'#122031',10)
    text(70,y+8,f'{i+1:02}',21,muted,True,m=True)
    text(115,y+13,label,29,fg,True)
    d.line((zero,y,zero,y+65),fill='#8392A6',width=2)
    for k,e,c in [(0,'sculta',cyan),(1,'bob',lime)]:
        val=100*(data[task,e]/data[task,'blender']-1)
        yy=y+9+k*31
        color=coral if val>.5 else c
        end=round(zero+val*scale)
        if abs(val)>=.5: rect((min(end,zero),yy,max(end,zero),yy+18),color,6)
        else: d.ellipse((zero-5,yy+4,zero+5,yy+14),fill=muted)
        labelv='0%' if abs(val)<.5 else f'{val:+.0f}%'
        if val<-.5:text(end-9,yy-3,labelv,21,color,True,'rt',True)
        else:text(max(zero,end)+9,yy-3,labelv,21,color,True,'lt',True)
# footer
d.line((55,1232,1025,1232),fill=border,width=2)
d.ellipse((55,1251,72,1268),fill=cyan); text(82,1248,'Sculta',23,fg,True)
d.ellipse((214,1251,231,1268),fill=lime); text(241,1248,'Bob',23,fg,True)
d.ellipse((352,1251,369,1268),fill=coral); text(379,1248,'More tokens than Blender',23,fg,True)
text(55,1285,'Claude Opus 5.6 High  •  1 run per cell  •  thinking included, not billed quota',20,muted)
text(55,1312,'Blender flange failed the locked test. See protocol and all run-level evidence.',19,muted)
target=Path(sys.argv[1]) if len(sys.argv)>1 else root/'media/benchmark-overview.png'
im.save(target,optimize=True)
print(target.name,totals)
