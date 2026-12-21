"""Redraws assets/hero-light.svg and hero-dark.svg from the manga panel.
Needs potrace, and Archivo.ttf + ComicNeue-Bold.ttf from Google Fonts in ./f
Run from the repo root: uv run --with numpy,pillow,scipy,fonttools python assets/hero.py
"""
import numpy as np, subprocess, re, sys, os
from PIL import Image
from scipy import ndimage as nd
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
K=4; H=243
im=Image.open('trafalgar law header.jpg').convert('L').crop((0,0,736,H)); im=im.resize((736*K,H*K),Image.LANCZOS)
a=nd.gaussian_filter(np.asarray(im).astype(float),1.0)
lab,n=nd.label(a>205)
at=lambda x,y: lab==lab[int(y*K),int(x*K)]
paper=at(50,100)|at(728,8)|at(722,100); left=at(400,80); right=at(675,60)
ink=a<100
near=nd.binary_dilation(left,iterations=11)
hand=np.zeros_like(ink); hand[int(213.5*K):, :]=True
outline=near&~left&~paper&~hand
fig=~paper&~left&~outline&~right
fig=nd.binary_opening(fig,iterations=1); l2,m=nd.label(fig); s=nd.sum(fig,l2,range(1,m+1)); fig=np.isin(l2,[i+1 for i in range(m) if s[i]>900])
edge=nd.binary_dilation(paper|right|left,iterations=7)&nd.binary_dilation(ink,iterations=5)
white=fig&(a>205)&~edge; black=fig&(ink|(edge&~hand&(a<=205)))
# the eye is tiny: use a lighter ink threshold and an earlier white there, so the pupil survives
ey=np.zeros_like(ink); ey[int(70*K):int(86*K),int(540.5*K):int(568*K)]=True
raw=np.asarray(im).astype(float); raw=nd.gaussian_filter(raw,.6)
black=np.where(ey,fig&(raw<118),black); white=np.where(ey,fig&(raw>178),white)
def trace(mask,t=12):
    Image.fromarray(np.where(mask,0,255).astype('uint8')).convert('1').save('m.pbm')
    s=subprocess.run(['potrace','m.pbm','-s','-o','-','-t',str(t),'-O','0.6','-a','1.1','-u','10'],capture_output=True,text=True).stdout
    d=' '.join(re.findall(r'\bd="([^"]+)"',s)).replace('\n',' '); return d
# potrace: y up, 1 unit = 0.1 px of the 4x image
T=f'translate(0,{H}) scale({0.1/K},{-0.1/K})'
P={k:trace(v,t) for k,v,t in (('fig',fig,20),('black',black,8),('white',white,3),('outline',outline,10),('right',right,40),('left',left,40))}
print({k:len(v) for k,v in P.items()})
def font(path,**ax):
    f=TTFont(path); 
    return instantiateVariableFont(f,ax) if ax else f
comic=font('f/ComicNeue-Bold.ttf'); name=font('f/Archivo.ttf',wght=800,wdth=100); sub=font('f/Archivo.ttf',wght=500,wdth=100)
def text(f,s,x,y,size,anchor='start',track=0):
    gs=f.getGlyphSet(); cm=f.getBestCmap(); u=f['head'].unitsPerEm; k=size/u; w=sum(gs[cm[ord(c)]].width*k+track for c in s)-track
    x0=x-(w/2 if anchor=='middle' else 0); out=[]
    for c in s:
        g=gs[cm[ord(c)]]; p=SVGPathPen(gs,ntos=lambda v:f'{v:.1f}'.rstrip('0').rstrip('.')); g.draw(TransformPen(p,(k,0,0,-k,x0,y))); out.append(p.getCommands()); x0+=g.width*k+track
    return ''.join(out)
def bub(lines,x,y,size,lh): 
    y0=y-(len(lines)-1)*lh/2+size*.35; return ''.join(text(comic,l,x,y0+i*lh,size,'middle') for i,l in enumerate(lines))
TH={'light':dict(ink='#0b0b0d',grey='#b4b4b6',white='#fff',bub='#fff',btxt='#0b0b0d',line='#0b0b0d',name='#1f2328',sub='#59636e',rim='none',acc='#d7263d'),
    'dark': dict(ink='#010204',grey='#a3a8ae',white='#f0f3f6',bub='#0d1117',btxt='#e6edf3',line='#8b949e',name='#f0f6fc',sub='#9198a1',rim='#3d444d',acc='#f0485e')}
SPIDER=os.environ.get('SPIDER','1')=='1'
for t,c in TH.items():
    o=[f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 736 {H}" role="img" aria-label="Asser Saadaoui. Tech aficionado, CS engineer to be, cuz why not?">']
    o.append(f'<path fill="{c["name"]}" d="{text(name,"Asser",2,112,54,track=-1.2)}{text(name,"Saadaoui",2,163,54,track=-1.2)}"/>')
    o.append(f'<path fill="{c["sub"]}" d="{text(sub,"AI  ·  security  ·  open source",4,192,16)}"/>')
    if SPIDER:
        o.append(f'<g transform="translate(62,-6) scale(.78)"><g stroke="{c["acc"]}" fill="none" stroke-width="1.1" stroke-linecap="round"><path d="M282,8V46" stroke="{c["sub"]}" stroke-width=".8" opacity=".7"/>'
          '<path d="M279,51l-7,-5l-3,-8M279,53l-9,-2l-5,-6M279,56l-9,3l-3,8M280,58l-6,6l0,8M285,51l7,-5l3,-8M285,53l9,-2l5,-6M285,56l9,3l3,8M284,58l6,6l0,8"/></g>'
          f'<g fill="{c["acc"]}"><circle cx="282" cy="49" r="3.4"/><ellipse cx="282" cy="58" rx="4.4" ry="6.6"/></g></g>')
    o.append(f'<g transform="{T}">')
    if c['rim']!='none': o.append(f'<path d="{P["fig"]}" fill="none" stroke="{c["rim"]}" stroke-width="70" stroke-linejoin="round"/>')
    o.append(f'<path fill="{c["grey"]}" d="{P["fig"]}"/><path fill="{c["ink"]}" d="{P["black"]}"/><path fill="{c["white"]}" d="{P["white"]}"/>')
    o.append(f'<path fill="{c["bub"]}" d="{P["right"]}"'+(f' stroke="{c["line"]}" stroke-width="45"' if t=='dark' else '')+'/>')
    o.append(f'<path fill="{c["line"]}" d="{P["outline"]}"/></g>')
    o.append(f'<path fill="{c["btxt"]}" d="{bub(["TECH","AFICIONADO,"],401,76,13.4,16.5)}{bub(["CS ENGINEER","TO BE..."],373,162,13.4,16.5)}{bub(["CUZ"],679,58,17,19)}{bub(["WHY","NOT?"],674,144,20,22)}"/>')
    o.append('</svg>'); open(f'assets/hero-{t}.svg','w').write('\n'.join(o))
    print(t,os.path.getsize(f'assets/hero-{t}.svg'))
