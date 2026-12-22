import sys, json
from PIL import Image, ImageDraw, ImageFont
src, out = sys.argv[1], sys.argv[2]
M = json.load(open(src+"/m.json")); PX = 1200/25.4
F = lambda s,b=True: ImageFont.truetype("C:/Windows/Fonts/"+("segoeuib.ttf" if b else "segoeui.ttf"), s)
INK=(20,16,24); LR=(255,214,0); TB=(0,200,255); K=0.5
def ctext(d,xy,t,f,fill=INK,anchor="mm"): d.multiline_text(xy,t,font=f,fill=fill,anchor=anchor,align="center",spacing=6)
def build(n, key, title, notes):
    r = Image.open(f"{src}/{n}_rect.png").convert("RGB"); m = M[n]; P = m["pad"]
    card = r.crop((P-40,P-40,P+m["cw"]+40,P+m["ch"]+40)); card = card.resize((round(card.width*K),round(card.height*K)),Image.LANCZOS)
    mx,top = 330,330; W = card.width+2*mx; H = card.height+top+250+58*len(notes)+30
    im = Image.new("RGB",(W,H),"white"); im.paste(card,(mx,top)); plain = card.copy()
    x0,y0 = mx+20,top+20; x1,y1 = x0+m["cw"]*K,y0+m["ch"]*K
    b = {s:m[f"{key}_{s}"] for s in "LRTB"}; l,t,rr,bb = x0+b["L"]*K,y0+b["T"]*K,x1-b["R"]*K,y1-b["B"]*K
    ov = Image.new("RGBA",im.size,(0,0,0,0)); o = ImageDraw.Draw(ov)
    o.rectangle((x0,t,l,bb),fill=LR+(120,)); o.rectangle((rr,t,x1,bb),fill=LR+(120,))
    o.rectangle((l,y0,rr,t),fill=TB+(120,)); o.rectangle((l,bb,rr,y1),fill=TB+(120,))
    im = Image.alpha_composite(im.convert("RGBA"),ov).convert("RGB"); d = ImageDraw.Draw(im)
    def line(p,c,w=4): d.line(p,fill=INK,width=w+4); d.line(p,fill=c,width=w)
    e = 95
    for x in (x0,l,rr,x1): line((x,y0-e,x,y1+e),LR)
    for y in (y0,t,bb,y1): line((x0-e,y,x1+e,y),TB)
    # centre of the card against centre of the frame
    cx,cy = (x0+x1)/2,(y0+y1)/2; fx,fy = (l+rr)/2,(t+bb)/2
    for q in range(int(y0),int(y1),44): d.line((cx,q,cx,q+22),fill="white",width=4)
    for q in range(int(x0),int(x1),44): d.line((q,cy,q+22,cy),fill="white",width=4)
    d.ellipse((fx-15,fy-15,fx+15,fy+15),fill=LR,outline=INK,width=5)
    h,v = b["L"]+b["R"],b["T"]+b["B"]; big,sm = F(76),F(40,False)
    for s,x,y in (("L",mx/2-22,cy),("R",W-mx/2+22,cy)):
        ctext(d,(x,y-30),f"{100*b[s]/h:.0f}%",big); ctext(d,(x,y+40),f"{b[s]/PX:.2f} mm",sm)
    for s,y in (("T",top-112),("B",y1+130)):
        ctext(d,(cx,y),f"{100*b[s]/v:.0f}%   {b[s]/PX:.2f} mm",F(62))
    d.text((60,42),title,font=F(66),fill=INK); d.text((60,124),"Yellow: left/right border.  Blue: top/bottom border.  Dot: middle of the printed frame.",font=F(34,False),fill=INK)
    for i,z in enumerate(notes): d.text((60,y1+215+58*i),z,font=F(36,False),fill=INK)
    im.save(f"{out}/{n}_alignment.jpg",quality=92); plain.save(f"{out}/{n}_plain.jpg",quality=90)
    # zoom: the line on the real edge, middle of each side
    z = []; R = 130
    for s in "LRTB":
        c = {"L":(P+b["L"]/2,P+m["ch"]*.68),"R":(P+m["cw"]-b["R"]/2,P+m["ch"]*.72),"T":(P+m["cw"]*.62,P+b["T"]/2),"B":(P+m["cw"]*.35,P+m["ch"]-b["B"]/2)}[s]
        a = r.crop((int(c[0]-R),int(c[1]-R),int(c[0]+R),int(c[1]+R))).resize((620,620),Image.BICUBIC); q = ImageDraw.Draw(a); g = 620/(2*R)
        for off in (-b[s]/2,b[s]/2):
            p = 310+off*g; col = LR if s in "LR" else TB
            q.line((p,0,p,620) if s in "LR" else (0,p,620,p),fill=INK,width=7); q.line((p,0,p,620) if s in "LR" else (0,p,620,p),fill=col,width=3)
        c2 = Image.new("RGB",(640,700),"white"); c2.paste(a,(10,70)); ImageDraw.Draw(c2).text((14,10),{"L":"Left","R":"Right","T":"Top","B":"Bottom"}[s]+f"  {b[s]/PX:.2f} mm",font=F(40),fill=INK); z.append(c2)
    sh = Image.new("RGB",(1280,1400),"white"); [sh.paste(c2,(640*(i%2),700*(i//2))) for i,c2 in enumerate(z)]; sh.save(f"{out}/{n}_zoom.jpg",quality=90)
    # corners
    q = 330; cs = Image.new("RGB",(1280,1280),"white")
    for i,(X,Y) in enumerate(((P-40,P-40),(P+m["cw"]+40-q,P-40),(P-40,P+m["ch"]+40-q),(P+m["cw"]+40-q,P+m["ch"]+40-q))):
        cs.paste(r.crop((X,Y,X+q,Y+q)).resize((630,630),Image.BICUBIC),(5+640*(i%2),5+640*(i//2)))
    cs.save(f"{out}/{n}_corners.jpg",quality=90)
foot = "Measured by the seller from a 1200 dpi scan. Not a PSA grade."
build("front","white","Front: 48/52 left-right, 44/56 top-bottom",
  ["Measured to the white frame. The green frame is printed offset from it:","it reads about 63/37 left-right and 48/52 top-bottom.","The pale dot at lower left is dirt on the scanner glass, not on the card.",foot])
build("back","frame","Back: 50/50 left-right, 50/50 top-bottom",["Measured to the edge of the picture.","Small hairs and specks look like dust. The blur on the M is on the scanner glass.",foot])
# dirt proof: same corner, earlier scan / this scan / back scan at the same glass position
a = Image.open("scans/red_mew_front.png").convert("RGB"); f = Image.open("scans/red_mew_front_hq.png").convert("RGB"); b = Image.open("scans/red_mew_back_hq.png").convert("RGB")
pr = Image.new("RGB",(1920,640),"white")
for i,(im,c,R) in enumerate(((a,(206,2126),75),(f,(270,4150),150),(b,(150,4300),150))):
    pr.paste(im.crop((c[0]-R,c[1]-R,c[0]+R,c[1]+R)).resize((630,630),Image.BICUBIC),(5+640*i,5))
pr.save(out+"/dirt_proof.jpg",quality=90)
