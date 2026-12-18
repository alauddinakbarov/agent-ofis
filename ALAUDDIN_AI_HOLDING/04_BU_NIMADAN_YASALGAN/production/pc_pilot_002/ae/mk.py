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
caps=[(1,"ASOSIY TAXTA",[("hamma qism ",G),("shunga ulanadi",Y)]),(2,"PROTSESSOR",[("kompyuterning ",G),("miyasi",Y)]),(3,"TEZKOR XOTIRA",[("ochiq dasturlar",Y),(" shu yerda ishlaydi",G)]),(4,"XOTIRA DISKI",[("rasm, video, o'yinlar",Y),(" shu yerda saqlanadi",G)]),(5,"SOVUTGICH",[("issiqni",Y),(" olib ketadi",G)]),(6,"KORPUSGA JOYLASH",[("vintlar bilan mahkamlanadi",G)]),(7,"QUVVAT BLOKI",[("hamma qismga ",G),("tok beradi",Y)]),(8,"VIDEOKARTA",[("ekrandagi rasmni",Y),(" chizadi",G)]),(9,"SIMLAR",[("tokni",Y),(" har bir qismga olib boradi",G)])]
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
