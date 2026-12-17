"""Native JLCEDA Pro folder project. Dimensions in mm, document in mil."""
from pathlib import Path
import json, math, secrets, time

def mil(x):
    return round(x / 0.0254, 4)

def uid():
    return secrets.token_hex(8)

def project(out, kind, w, h, portrait=None):
    folder = out / "Groove"
    (folder / "pcb").mkdir(parents=True)
    profile = {k:{} for k in "boards schematics sheets pcbs panels blockSymbols simSchematics simulations".split()}
    now = time.strftime("%Y-%m-%d %H:%M:%S")
    info = dict(name=folder.name, format="folder", created_at=now, updated_at=now,
                content="Passive artwork and PI badge", archive=False, cbb_project=0, thumb="",
                ticket=1, g_ticket=1, boards=[], block_symbol_attrs_groups={}, default_sheet="",
                pcb_count=2, profile=profile, config={"defaultSheet":"","settings":{}})
    for i, name in enumerate([kind, "Badge"]):
        b, u, tm = uid(), uid(), int(time.time()*1000)
        profile["boards"][b] = dict(uuid=b, title=name, zIndex=i+1)
        profile["pcbs"][u] = dict(uuid=u,title=name,board=b,parent_uuid="",source="",version=str(tm),updateTime=tm)
        rows = []
        def row(typ, data, key=None):
            head = dict(type=typ, ticket=4 if len(rows)<2 else 5)
            if key:
                head["id"] = key
            rows.append(json.dumps(head)+"||"+json.dumps(data,separators=(",",":")))
        row("DOCHEAD",dict(docType="PCB",client=uid(),uuid=u,updateTime=tm,version=str(tm),editVersion="4.1.128",user={}))
        row("META",dict(title=name,parent="",source="",board=b,zIndex=None),"META")
        row("CANVAS",dict(originX=0,originY=0,unit="mm",gridXSize=mil(1),gridYSize=mil(1),
            snapXSize=mil(.1),snapYSize=mil(.1),gridType="NONE",multiGridType="NONE",highlightValue=.5,layerBrightness="NORMAL"),"CANVAS")
        def rect(x,y,r):
            return ["R",mil(-x/2),mil(y/2),mil(x),mil(y),0,mil(r)]
        def circle(r):
            return ["CIRCLE",0,0,mil(r)]
        def shape(layer,path,width=.2,fill=False):
            data = dict(groupId="",layerId=layer,locked=False,zIndex=len(rows),netName="",width=mil(width))
            if fill:
                data.update(fillStyle="SOLID", path=[path])
            else:
                data.update(polyType="BOARD_OUTLINE" if layer==11 else "NORMAL",path=path)
            row("FILL" if fill else "POLY",data,uid())
        outer = rect(38,11,1.55) if i else rect(w,h,2) if kind=="Box" else circle(w/2)
        row("BOARD",{"path":[outer]},"BOARD")
        shape(11,outer,.1)
        if i:
            for line in (Path(__file__).parents[1]/"assets"/"badge.jsonl").read_text("utf8").splitlines():
                data=json.loads(line)
                data["zIndex"]=len(rows)
                row("FILL",data,uid())
        elif kind=="Record":
            shape(12,circle(2.15),.15,True)
            for layer in [1,2,3]:
                for j in range(11):
                    r=16.78+j*.535
                    for k in range(4):
                        a=math.radians(k*90+3+j%3*2)
                        end=a+math.radians(81)
                        shape(layer,[mil(r*math.cos(a)),mil(r*math.sin(a)),"ARC",81,
                            mil(r*math.cos(end)),mil(r*math.sin(end))],.225 if layer!=3 else .15)
            for radius in [2.8,15.5,22.35]:
                shape(4,circle(radius))
            # Portrait silkscreen from a local image (not stored in repo).
            # Falls back to wave motif when no image is supplied.
            if portrait:
                from PIL import Image
                im=Image.open(portrait).convert("L").resize((92,92))
                px=im.load()
                for gy in range(92):
                    run=None
                    for gx in range(93):
                        x=(gx-46)*.5; y=(46-gy)*.5
                        on=gx<92 and px[gx,gy]<128 and 3.2<math.hypot(x,y)<22.6
                        if on and run is None: run=gx
                        if not on and run is not None:
                            shape(3,[mil((run-46)*.5),mil(y),"L",mil(x),mil(y)],.5); run=None
            else:
                for j in range(-10,11):
                    v=1.2+6*math.cos(j*.47)**2
                    shape(3,[mil(j*1.18),mil(4),"L",mil(j*1.18),mil(4+v)],.56)
            shape(3,circle(14.9),.32)
            shape(3,circle(2.8))
        elif kind=="NFC":
            # Nonconductive graphics only near the separate adhesive tag.
            for r in (w/2-1,w/2-2):
                shape(3,circle(r))
            for j in range(3):
                r=3+j*2
                shape(3,[mil(r*.7071),mil(-r*.7071),"ARC",90,mil(r*.7071),mil(r*.7071)],.65)
        else:
            for layer in [1,2,3]:
                shape(layer,rect(w-2,h-2,1),.28)
            for j in range(6):
                shape(3,[mil(-8+j*2),mil(-3),"L",mil(-5+j*2),mil(3)],.7)
        (folder/"pcb"/(name+".epcb2")).write_text("|\n".join(rows),encoding="utf8",newline="\n")
    (folder/"Groove.eprj3").write_text(json.dumps(info,indent=2),encoding="utf8")
