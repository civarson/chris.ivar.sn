import numpy as np, json
from PIL import Image, ImageDraw
N=24
def blank(): return np.zeros((N,N),bool)
def mask_poly(pts, outline=False, ellipse=None):
    im=Image.new('1',(N,N),0); d=ImageDraw.Draw(im)
    if ellipse: 
        (d.ellipse(ellipse, outline=1) if outline else d.ellipse(ellipse, fill=1))
    else:
        (d.polygon(pts, outline=1) if outline else d.polygon(pts, fill=1))
    return np.array(im,bool)
def line(g,a,b):
    im=Image.new('1',(N,N),0); ImageDraw.Draw(im).line([a,b],fill=1); g|=np.array(im,bool)
yy,xx=np.mgrid[0:N,0:N]
P50=(xx+yy)%2==0
P25=(xx%2==0)&(yy%2==0)
P12=(xx%4==0)&(yy%2==0)|((xx%4==2)&(yy%2==1))&False
P12=((xx+2*(yy%4//2))%4==0)&(yy%2==0)
P75=~((xx%2==1)&(yy%2==1))
def fill(g, region, pat): g|= region & pat
def rect(g,x0,y0,x1,y1,pat=None,outline=True):
    r=(xx>=x0)&(xx<=x1)&(yy>=y0)&(yy<=y1)
    if pat is not None: fill(g, r & ~((xx==x0)|(xx==x1)|(yy==y0)|(yy==y1)), pat)
    if outline: g|= r & ((xx==x0)|(xx==x1)|(yy==y0)|(yy==y1))
    return r
def clear(g, region): g&=~region

icons={}
# ---- HOME ----
g=blank()
roof=[(1,11),(11,1),(12,1),(22,11)]
fill(g, mask_poly(roof), P50)
rect(g,16,2,18,7,pat=P75)            # chimney
clear(g, mask_poly([(3,11),(20,11),(20,22),(3,22)]))
g|=mask_poly(roof,outline=True); g[11,1:23]=True
rect(g,3,11,20,22)                    # walls
rect(g,6,15,10,22,pat=P25)            # door
g[18,9]=True                          # knob
rect(g,13,14,18,19,pat=P12); g[14:20,15]=False; g[14:20,16]=True; g[16,13:19]=True  # window w/ cross
g[14,13:19]=True; g[19,13:19]=True; g[14:20,13]=True; g[14:20,18]=True
g[23,0:24]=P50[23,0:24]               # dithered ground
icons['home']=g
# ---- PROJECTS (chip) ----
g=blank()
rect(g,5,5,18,18,pat=P75)                        # dark body
clear(g,(xx>=8)&(xx<=15)&(yy>=8)&(yy<=15))       # white die window
rect(g,8,8,15,15); rect(g,10,10,13,13,pat=P50)    # die + core
g[6,6]=False; g[6,7]=False; g[7,6]=False          # pin-1 notch
for p in (7,10,13,16):
    for t in (2,3,4):
        g[t,p]=True; g[23-t,p]=True; g[p,t]=True; g[p,23-t]=True
icons['projects']=g
# ---- BLOG (document with folded corner) ----
g=blank()
doc=[(4,1),(14,1),(19,6),(19,21),(4,21)]
g|=mask_poly(doc,outline=True)
fold=[(14,1),(14,6),(19,6)]
fill(g, mask_poly(fold), P50); g|=mask_poly(fold,outline=True)
for y,(a,b) in zip(range(9,20,2),[(7,16),(7,16),(7,13),(7,16),(7,15),(7,11)]): g[y,a:b+1]=True
# dithered drop shadow
for y in range(3,23): g[y,20]=P50[y,20] or g[y,20]
for x in range(6,21): g[22,x]=P50[22,x] or g[22,x]
icons['blog']=g
# ---- TAGS ----
g=blank()
tag=[(4,4),(12,4),(21,13),(13,21),(4,12)]
body=mask_poly(tag)
fill(g, body, P50)
g|=mask_poly(tag,outline=True)
ring=mask_poly(None,ellipse=(5,5,11,11)); clear(g, ring)           # clear area around the hole
g|=mask_poly(None,outline=True,ellipse=(6,6,10,10))                 # eyelet
for (x,y) in [(7,6),(6,5),(5,4),(4,3),(3,2),(2,1),(1,1),(0,2)]: g[y,x]=True  # string
# dithered shadow along the lower-right edges
sh=mask_poly([(13,4),(22,13),(14,22),(13,21),(21,13),(12,4)]) & ~body
g|= sh & P50
icons['tags']=g
# ---- SUN ----
g=blank()
disc=(7,7,16,16)
fill(g, mask_poly(None,ellipse=disc), P50); g|=mask_poly(None,outline=True,ellipse=disc)
c=11.5
for k in range(8):
    a=np.pi/4*k; ca,sa=np.cos(a),np.sin(a)
    line(g,(round(c+7.2*ca),round(c+7.2*sa)),(round(c+10.6*ca),round(c+10.6*sa)))
icons['sun']=g
# ---- MOON ----
g=blank()
outer=mask_poly(None,ellipse=(2,2,21,21)); inner=mask_poly(None,ellipse=(8,-1,25,16))
cres=outer & ~inner
fill(g, cres, P50)
edge=cres & ~(np.roll(cres,1,0)&np.roll(cres,-1,0)&np.roll(cres,1,1)&np.roll(cres,-1,1))
g|=edge
for (cx,cy) in [(6,13),(10,18)]:
    cr=mask_poly(None,ellipse=(cx-1,cy-1,cx+1,cy+1)); clear(g,cr); g|=mask_poly(None,outline=True,ellipse=(cx-1,cy-1,cx+1,cy+1))
icons['moon']=g

# ---- PALETTE ----
g=blank()
pal=mask_poly(None,ellipse=(0,3,23,21))
notch=mask_poly([(24,10),(17,13),(17,17),(24,20)])
body=pal & ~notch
hole=mask_poly(None,ellipse=(13,13,17,17))
body&=~hole
# (no body fill: cleaner)
def edge(m): return m & ~(np.roll(m,1,0)&np.roll(m,-1,0)&np.roll(m,1,1)&np.roll(m,-1,1))
g|=edge(body)
g|=mask_poly(None,outline=True,ellipse=(13,13,17,17))
for (x0,y0),pat in zip([(3,8),(7,4),(13,5),(4,14)],[True,P50,P25,False]):
    w=mask_poly(None,ellipse=(x0,y0,x0+4,y0+4)); clear(g,w)
    g|=mask_poly(None,outline=True,ellipse=(x0,y0,x0+4,y0+4))
    if pat is True: g|=w
    elif pat is not False: fill(g,w,pat)
icons['palette']=g
def svg(g, cls='size-6'):
    rects=[]
    for y in range(N):
        x=0
        while x<N:
            if g[y,x]:
                s=x
                while x<N and g[y,x]: x+=1
                rects.append(f'<rect x="{s}" y="{y}" width="{x-s}" height="1"/>')
            else: x+=1
    return f'<svg viewBox="0 0 24 24" class="{cls}" fill="currentColor" shape-rendering="crispEdges" aria-hidden="true">{"".join(rects)}</svg>'
def inner(g):
    out=[]
    for y in range(N):
        x=0
        while x<N:
            if g[y,x]:
                s0=x
                while x<N and g[y,x]: x+=1
                out.append(f'<rect x="{s0}" y="{y}" width="{x-s0}" height="1"/>')
            else: x+=1
    return ''.join(out)
json.dump({k:svg(v) for k,v in icons.items()}, open('/home/claude/macicons/icons.json','w'))
json.dump({k:inner(v) for k,v in icons.items()}, open('/home/claude/chris.ivar.sn/src/components/pixel-icons.json','w'), indent=1)
# big preview png for quick look
big=Image.new('L',(len(icons)*(N*8+16),N*8+16),255)
for i,(k,v) in enumerate(icons.items()):
    im=Image.fromarray((~v*255).astype('uint8')).resize((N*8,N*8),Image.NEAREST); big.paste(im,(8+i*(N*8+16),8))
big.save('/home/claude/macicons/sheet.png'); print('ok')
