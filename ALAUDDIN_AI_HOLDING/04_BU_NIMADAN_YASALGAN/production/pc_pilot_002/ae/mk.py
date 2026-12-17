from PIL import Image, ImageDraw, ImageFont, ImageFilter
F="/tmp/claude-0/-home-user/24207cf6-dd07-56a4-9c10-5211ab392856/scratchpad/fonts/"
B=lambda s:ImageFont.truetype(F+"Montserrat-Black.ttf",s); Bd=lambda s:ImageFont.truetype(F+"Montserrat-Bold.ttf",s)
W,H=3840,2160; Y=(255,210,63,255); Wh=(255,255,255,255)
def base(): return Image.new("RGBA",(W,H),(0,0,0,0))
def shadow(im):
    a=im.split()[3].filter(ImageFilter.GaussianBlur(18)).point(lambda v:int(v*0.75))
    sh=Image.new("RGBA",im.size,(0,0,0,0)); sh.putalpha(a); return Image.alpha_composite(sh,im)
def cap(n,name,fact,fn):
    im=base(); d=ImageDraw.Draw(im); x,y=200,1720
    d.text((x,y),f"{n:02d}",font=B(150),fill=Y)
    w=d.textlength(f"{n:02d}",font=B(150))
    d.rectangle((x+w+40,y+30,x+w+48,y+160),fill=Wh)
    d.text((x+w+90,y+10),name,font=B(110),fill=Wh)
    if fact:
        xx=x+w+90
        for txt,col in fact:
            d.text((xx,y+150),txt,font=Bd(64),fill=col); xx+=d.textlength(txt,font=Bd(64))
    shadow(im).save(fn)
G=(215,220,228,255)
caps=[(1,"ONA PLATA",[("ATX · ",G),("30,5 × 24,4 sm",Y)]),(2,"PROTSESSOR",[("soketda ",G),("1851 ta kontakt",Y)]),(3,"OPERATIV XOTIRA",[("DDR5",Y),(" modul",G)]),(4,"M.2 SSD",[("22 × 80 mm",Y)]),(5,"SOVUTGICH",[("mis quvurlar",Y),(" + alyuminiy plastinalar",G)]),(6,"PLATA KORPUSGA",[("vintlar bilan mahkamlanadi",G)]),(7,"BLOK PITANIYA",[("ATX · ",G),("150 × 86 × 140 mm",Y)]),(8,"VIDEOKARTA",[("PCIe",Y),(" slot",G)]),(9,"KABELLAR",[("24-pin",Y),(" · ATX 3.1 · ",G),("12V-2x6",Y)])]
for n,name,fact in caps: cap(n,name,fact,f"cap_{n:02d}.png")
def center(lines,fn):
    im=base(); d=ImageDraw.Draw(im); tot=sum(s for _,s,_,_ in lines)+ (len(lines)-1)*40; y=(H-tot)//2
    for parts,s,f,_ in lines:
        w=sum(d.textlength(t,font=f(s)) for t,c in parts); x=(W-w)//2
        for t,c in parts: d.text((x,y),t,font=f(s),fill=c); x+=d.textlength(t,font=f(s))
        y+=s+40
    shadow(im).save(fn)
center([([("BU ",Wh),("NIMADAN",Y),(" YASALGAN?",Wh)],230,B,0),([("KOMPYUTER YIG'ILISHI",G)],90,Bd,0)],"title.png")
center([([("BU NIMADAN YASALGAN?",Wh)],200,B,0),([("Endi ",G),("bilasiz.",Y)],120,Bd,0)],"end.png")
