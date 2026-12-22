# 牌の絵(tiles.png)を描く。使い方: python3 draw_tiles.py → そのあと python3 build.py
# 漢字は tile-src/ の FluffyStuff/riichi-mahjong-tiles (CC0 1.0) を落ち着いた色に塗り替えたもの。丸・竹・一索はここで描いている
import io,base64,math,os,sys
import numpy as np
from playwright.sync_api import sync_playwright
from PIL import Image,ImageDraw
os.chdir(os.path.dirname(os.path.abspath(__file__)))
N,G,R,K='#1c2850','#14523a','#8c2c33','#15110e'
S={};n2=lambda v:f'{v:.2f}'
# 筒子: 輪の中に六弁の花
def pin(x,y,r,c):
    o=f'<circle cx="{x}" cy="{y}" r="{n2(r*.9)}" fill="#fff" stroke="{c}" stroke-width="{n2(r*.2)}"/><circle cx="{x}" cy="{y}" r="{n2(r*.63)}" fill="{c}"/>'
    for k in range(6): o+=f'<ellipse cx="{x}" cy="{n2(y-r*.37)}" rx="{n2(r*.125)}" ry="{n2(r*.19)}" fill="#fff" transform="rotate({k*60} {x} {y})"/>'
    return o+f'<circle cx="{x}" cy="{y}" r="{n2(r*.1)}" fill="#fff"/>'
P=[None,[(30,21.5,13.5,N),(30,60.1,13.5,N)],[(14.5,16.5,10.5,N),(30,40.8,10.5,R),(45.5,65.1,10.5,N)],[(x,y,11.5,N) for y in(20.5,61.1) for x in(17,43)],
[(15.5,17,10.3,N),(44.5,17,10.3,N),(30,40.8,10.3,R),(15.5,64.6,10.3,N),(44.5,64.6,10.3,N)],[(x,16,10.5,N) for x in(18,42)]+[(x,y,10.5,R) for y in(42.6,65.8) for x in(18,42)],
[(12.5,12.5,8.3,N),(30,19.5,8.3,N),(47.5,26.5,8.3,N)]+[(x,y,9.3,R) for y in(47.3,68) for x in(19,41)],[(x,y,8.6,N) for y in(11.6,31.1,50.5,70) for x in(19.5,40.5)],
[(x,y,8.4,c) for y,c in((14.5,N),(40.8,R),(67.1,N)) for x in(11.2,30,48.8)]]
for i in range(1,9): S[9+i]=''.join(pin(*q) for q in P[i])
S['r1']=''.join(pin(x,y,r,R) for x,y,r,_ in P[4])
o=f'<circle cx="30" cy="40.8" r="24" fill="#fff" stroke="{N}" stroke-width="3.2"/><circle cx="30" cy="40.8" r="20.300" fill="none" stroke="{N}" stroke-width=".9"/>'
for k in range(24): o+=f'<circle cx="30" cy="23.300" r="1.250" fill="{N}" transform="rotate({k*15} 30 40.8)"/>'
o+=f'<circle cx="30" cy="40.8" r="14.300" fill="{N}"/>'
for k in range(12): o+=f'<ellipse cx="30" cy="30.700" rx="1.750" ry="3" fill="#fff" transform="rotate({k*30} 30 40.8)"/>'
o+=f'<circle cx="30" cy="40.8" r="6.700" fill="#fff"/>'
for k in range(8): o+=f'<ellipse cx="30" cy="37.400" rx="1.350" ry="2.700" fill="{R}" transform="rotate({k*45} 30 40.8)"/>'
S[9]=o+f'<circle cx="30" cy="40.8" r="1.300" fill="{R}"/>'
# 索子: 節のある竹。二つの節間に細い光
def bam(x,y,h,c,w=13,rot=0,halo=0):
    # 太い竹: 張り出した両端、丸い節、節間に白い窓
    a,b,k=w/2,w*.335,w*.44;t,e=y-h/2,y+h/2;f=w*.27;j=n2
    d=f'M{j(x-a)} {j(t+f*.62)} Q{j(x-a)} {j(t)} {j(x-a*.55)} {j(t)} H{j(x+a*.55)} Q{j(x+a)} {j(t)} {j(x+a)} {j(t+f*.62)} Q{j(x+a)} {j(t+f)} {j(x+b)} {j(t+f*1.15)} V{j(y-k*.8)} C{j(x+k*1.02)} {j(y-k*.5)} {j(x+k*1.02)} {j(y+k*.5)} {j(x+b)} {j(y+k*.8)} V{j(e-f*1.15)} Q{j(x+a)} {j(e-f)} {j(x+a)} {j(e-f*.62)} Q{j(x+a)} {j(e)} {j(x+a*.55)} {j(e)} H{j(x-a*.55)} Q{j(x-a)} {j(e)} {j(x-a)} {j(e-f*.62)} Q{j(x-a)} {j(e-f)} {j(x-b)} {j(e-f*1.15)} V{j(y+k*.8)} C{j(x-k*1.02)} {j(y+k*.5)} {j(x-k*1.02)} {j(y-k*.5)} {j(x-b)} {j(y-k*.8)} V{j(t+f*1.15)} Q{j(x-a)} {j(t+f)} {j(x-a)} {j(t+f*.62)}Z'
    q=w*.125;l=''.join(f'<rect x="{j(x-q)}" y="{j(p)}" width="{j(q*2)}" height="{j(r-p)}" rx="{j(q*.8)}" fill="#fff"/>' for p,r in((t+f*.95,y-k*.72),(y+k*.72,e-f*.95)))+f'<circle cx="{x}" cy="{y}" r="{j(w*.105)}" fill="#fff"/>'
    z=f'<path d="{d}" fill="none" stroke="#fff" stroke-width="{halo}"/>' if halo else ''
    return f'<g transform="rotate({rot} {x} {y})">{z}<path d="{d}" fill="{c}"/>{l}</g>'
L=36;U,D=20.6,61
Q={19:[(30,U,L,G),(30,D,L,G)],20:[(30,U,L,G),(17,D,L,G),(43,D,L,G)],21:[(x,y,L,G) for y in(U,D) for x in(18,42)],
22:[(13,U,L,G),(47,U,L,G),(30,40.8,L,R),(13,D,L,G),(47,D,L,G)],23:[(x,y,L,G) for y in(U,D) for x in(13,30,47)],
24:[(30,13.2,24.5,R)]+[(x,y,24.5,G) for y in(40.8,68.4) for x in(13,30,47)],26:[(x,y,24.5,c) for y in(13.2,40.8,68.4) for x,c in((13,G),(30,R),(47,G))]}
for k,v in Q.items(): S[k]=''.join(bam(*q) for q in v)
S['r2']=''.join(bam(x,y,h,R) for x,y,h,_ in Q[22])
up=bam(22.4,21.4,24.5,G,9.4,31)+bam(37.6,21.4,24.5,G,9.4,-31)+bam(8.6,U,L,G,11.6)+bam(51.4,U,L,G,11.6)
S[25]=up+f'<g transform="translate(0,81.6) scale(1,-1)">{up}</g>'
# 一索: 尾羽を広げた孔雀
cx,cy=30,25.500;o=''
# 放射状の飾り羽(長短を交互に)
for k in range(33):
    t=-128+256*k/32;a=math.radians(t);r0=13;r1=(25 if k%2==0 else 21.500)*(1-.13*abs(t)/128)
    o+=f'<path d="M{n2(cx+r0*1.02*math.sin(a))} {n2(cy-r0*.95*math.cos(a))} L{n2(cx+r1*1.02*math.sin(a))} {n2(cy-r1*math.cos(a))}" stroke="{R}" stroke-width="1.500" stroke-linecap="round"/>'
# 目玉模様の尾羽
o+=f'<path d="M30 8.500 C40.500 8.500 47.500 16 47 26 C46.500 36 39.500 42.500 30 42.500 C20.500 42.500 13.500 36 13 26 C12.500 16 19.500 8.500 30 8.500Z" fill="{R}"/>'
for y,xs in((14.300,(25.700,34.300)),(21.800,(20.200,30,39.800)),(29.600,(17.600,25.900,34.100,42.400)),(37.200,(24.800,35.200))):
    for x in xs: o+=f'<circle cx="{x}" cy="{y}" r="3.350" fill="#fff"/><circle cx="{x}" cy="{y}" r="1.350" fill="{R}"/>'
# 広げた翼
for m in(1,-1):
    o+=f'<g transform="translate(30 0) scale({m} 1)"><path d="M5 52 C10 46.500 19 46.500 24.500 54.500 C27 58.300 28 63 28 67 C22 64.800 14 65.300 5 66.500Z" fill="{G}"/><path d="M8 62.500 L17 61.800 M8.500 58.300 L20.500 58.600 M10 54.200 L18 54.600 M20.500 62.300 L24.800 63.200" stroke="#fff" stroke-width="1.350" stroke-linecap="round"/><path d="M12.500 45.500 Q17 41.500 22.500 40.800 M17 47 Q20.500 44.500 25 44.300" fill="none" stroke="{G}" stroke-width="1.300" stroke-linecap="round"/></g>'
# 足・胴・首
o+=f'<path d="M26.500 68 V74.500 M21.800 77 L26.500 74.500 L29 77.500 M34 68 V74.500 M31.200 77.500 L34 74.500 L38.600 77" fill="none" stroke="{R}" stroke-width="1.700" stroke-linecap="round" stroke-linejoin="round"/>'
o+=f'<path d="M22.600 49.800 C22.300 45.800 26 43.600 28.900 45.300 C32.200 47.300 30.200 51.300 31.800 54 C33.600 57 40 57.200 39.300 63 C38.700 67.600 34.500 70 29.800 70 C24.500 70 21 66.500 21.400 61.500 C21.800 57 23.300 54.500 22.600 49.800Z" fill="#fff" stroke="{G}" stroke-width="1.900" stroke-linejoin="round"/>'
o+=f'<path d="M22.800 47.600 L17.300 49.900 L23 51.300Z" fill="{R}"/><circle cx="26" cy="48.400" r="1.150" fill="{G}"/><path d="M30.500 59.200 C32 62.800 29.800 65.800 25.600 65.400" fill="none" stroke="{G}" stroke-width="1.400" stroke-linecap="round"/>'
S[18]=o
S[31]='' # 白
for k in S:
    if k=='r1' or k=='r2' or (k!='r0' and 9<=k<27): S[k]=f'<g transform="translate(30 40.8) scale(.92) translate(-30 -40.8)">{S[k]}</g>'
SRC='tile-src/';MAN=['Man%d'%i for i in range(1,10)];HON=[('Ton',27),('Nan',28),('Shaa',29),('Pei',30),('Hatsu',32),('Chun',33)]
rgb=lambda h:np.array([int(h[i:i+2],16) for i in(1,3,5)]);gl={};out=sys.argv[1] if len(sys.argv)>1 else 'tiles.png'
with sync_playwright() as p:
    b=p.chromium.launch();pg=b.new_context(viewport={'width':900,'height':1200},java_script_enabled=False).new_page()
    for n in MAN+[h for h,_ in HON]:
        pg.set_content('<body style="margin:0;background:transparent"><img style="display:block;width:900px;height:1200px" src="data:image/svg+xml;base64,%s">'%base64.b64encode(open(SRC+n+'.svg','rb').read()).decode())
        a=np.array(Image.open(io.BytesIO(pg.screenshot(omit_background=True))).convert('RGBA'));red=a[...,0].astype(int)-a[...,1]>60
        base=R if n in('Chun','Man5-Dora') else G if n=='Hatsu' else K
        a[...,:3]=np.where(red[...,None],rgb(R),rgb(base));gl[n]=Image.fromarray(a.astype('uint8'))
    bb=[gl[n].getbbox() for n in MAN];box=(min(x[0] for x in bb),min(x[1] for x in bb),max(x[2] for x in bb),max(x[3] for x in bb))
    def put(im,w,h):
        k=min(w/im.width,h/im.height);W_,H_=im.width*k,im.height*k;f=io.BytesIO();im.save(f,'PNG')
        return f'<image x="{30-W_/2:.2f}" y="{40.8-H_/2:.2f}" width="{W_:.2f}" height="{H_:.2f}" href="data:image/png;base64,{base64.b64encode(f.getvalue()).decode()}"/>'
    for n in MAN: S['r0' if 'Dora' in n else int(n[3:])-1]=put(gl[n].crop(box),48,71)   # 萬の位置と大きさを全部そろえる
    im=np.array(gl['Man5']);im[...,:3]=rgb(R);S['r0']=put(Image.fromarray(im).crop(box),48,71)
    for n,i in HON: S[i]=put(gl[n].crop(gl[n].getbbox()),49 if n!='Chun' else 42,64 if n in('Ton','Chun') else 58)
    cells=''.join(f'<svg viewBox="0 0 60 81.6">{S[i if i<34 else "r%d"%(i-34)]}</svg>' for i in range(37))
    pg=b.new_page(viewport={'width':800,'height':436},device_scale_factor=2);pg.set_content(f'<style>body{{margin:0}}#g{{display:grid;grid-template-columns:repeat(10,80px);width:800px}}svg{{display:block;width:80px;height:108.8px}}</style><div id="g">{cells}</div>');pg.wait_for_timeout(500);d=pg.screenshot(omit_background=True,clip=dict(x=0,y=0,width=800,height=435.2));b.close()
im=Image.open(io.BytesIO(d)).convert('RGBA').resize((1600,870));im.quantize(128,method=Image.Quantize.FASTOCTREE).save(out)
im=Image.open(out).convert('RGBA');bg=Image.new('RGB',(1600,870),(102,101,47));dr=ImageDraw.Draw(bg)
for i in range(37):
    x,y=(i%10)*160,(i//10)*217.5;dr.rounded_rectangle((x+3,y+3,x+157,y+214),14,fill=(233,233,228))
bg.paste(im,(0,0),im);bg.save('tiles_view.png') # 目で確かめるための一覧
