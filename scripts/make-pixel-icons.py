import numpy as np, json
from PIL import Image, ImageDraw
N=16
yy,xx=np.mgrid[0:N,0:N]
P50=(xx+yy)%2==0
P25=(xx%2==0)&(yy%2==0)
def blank(): return np.zeros((N,N),bool)
def poly(pts,outline=False):
    im=Image.new('1',(N,N),0); d=ImageDraw.Draw(im); (d.polygon(pts,outline=1) if outline else d.polygon(pts,fill=1)); return np.array(im,bool)
def ell(box,outline=False):
    im=Image.new('1',(N,N),0); d=ImageDraw.Draw(im); (d.ellipse(box,outline=1) if outline else d.ellipse(box,fill=1)); return np.array(im,bool)
def box(x0,y0,x1,y1): return (xx>=x0)&(xx<=x1)&(yy>=y0)&(yy<=y1)
def border(x0,y0,x1,y1): b=box(x0,y0,x1,y1); return b & ((xx==x0)|(xx==x1)|(yy==y0)|(yy==y1))
def edge(m): return m & ~(np.roll(m,1,0)&np.roll(m,-1,0)&np.roll(m,1,1)&np.roll(m,-1,1))
I={}
# HOME
g=blank(); roof=[(0,7),(7,0),(8,0),(15,7)]
g|=poly(roof)&P50; g|=poly(roof,True); g[7,0:16]=True
g&=~box(2,8,13,15); g|=border(2,7,13,15)
g|=box(11,1,12,4)                         # chimney
g|=border(4,10,7,15)&~box(4,15,7,15); g[10:16,4]=True; g[10:16,7]=True; g|=box(5,11,6,15)&P50  # door
g|=border(9,10,11,12)                      # window
I['home']=g
# PROJECTS (chip)
g=blank(); g|=border(3,3,12,12)
g|=border(6,6,9,9); g|=box(7,7,8,8)&P50|box(7,7,8,8)&~P50&False
g[4,4]=True                                # pin-1 dot
for p in (5,7,8,10):
    pass
for p in (4,6,9,11):
    for t in (1,2): g[t,p]=g[15-t,p]=g[p,t]=g[p,15-t]=True
g|=box(4,4,11,11)&P25&~box(5,5,10,10)      # light dither ring inside the body
I['projects']=g
# BLOG (document, folded corner)
g=blank(); doc=[(2,0),(10,0),(13,3),(13,15),(2,15)]
g|=poly(doc,True); fold=[(10,0),(10,3),(13,3)]; g|=poly(fold)&P50; g|=poly(fold,True)
for y,b in zip((6,8,10,12),(10,10,8,10)): g[y,4:b+1]=True
I['blog']=g
# TAGS
g=blank(); tag=[(2,2),(8,2),(15,9),(9,15),(2,8)]
g|=poly(tag)&P50; g|=poly(tag,True)
g&=~box(3,3,7,7); g|=border(4,4,6,6); g[3,2]=g[2,2]=True
for x,y in [(3,3),(2,2),(1,1),(0,1)]: g[y,x]=True
g[3,3]=False; g[2,2]=True; g[1,1]=True
I['tags']=g
# SUN
g=blank(); d=ell((4,4,11,11)); g|=d&P50; g|=edge(d)
g|=box(7,1,8,2)|box(7,13,8,14)|box(1,7,2,8)|box(13,7,14,8)
for a,b in [(2,2),(3,3)]: g[a,b]=g[a,15-b]=g[15-a,b]=g[15-a,15-b]=True
I['sun']=g
# MOON
g=blank(); c=ell((1,1,14,14))&~ell((6,-2,18,10)); g|=c&P50; g|=edge(c)
I['moon']=g
# PALETTE
g=blank(); body=ell((0,2,15,14))&~poly([(16,7),(11,9),(11,11),(16,12)])
g|=edge(body)
for (x,y) in [(3,6),(6,4),(10,5),(4,10)]: g|=box(x,y,x+1,y+1)
I['palette']=g

def inner(g):
    out=[]
    for y in range(N):
        x=0
        while x<N:
            if g[y,x]:
                s=x
                while x<N and g[y,x]: x+=1
                out.append(f'<rect x="{s}" y="{y}" width="{x-s}" height="1"/>')
            else: x+=1
    return ''.join(out)
json.dump({k:inner(v) for k,v in I.items()}, open('/home/claude/chris.ivar.sn/src/components/pixel-icons.json','w'), indent=1)
big=Image.new('L',(len(I)*(N*10+20),N*10+20),255)
for i,(k,v) in enumerate(I.items()):
    big.paste(Image.fromarray((~v*255).astype('uint8')).resize((N*10,N*10),Image.NEAREST),(10+i*(N*10+20),10))
big.save('/home/claude/mac16/sheet.png'); print('ok')
