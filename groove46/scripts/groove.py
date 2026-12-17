"""Build passive JLCEDA boards and fit-checked resin parts."""
import argparse, json, itertools, hashlib
from pathlib import Path
import trimesh
import turntable as t
from rules import parse, coupons, quotation
from board import project

def assembly(p, offset):
    kind,w,h,wall=(p[k] for k in ("kind","width","height","wall"))
    if kind=="Record":
        models={"Base":t.base,"Arm":t.arm}
        parts={"Base":t.base,"PCB":t.record.translate([offset,0,0]),
               "Tag":t.tag.translate([offset,0,0]),"Badge":t.badge}
        holes=[3.76]
    else:
        gap=.35
        tag=kind=="NFC"
        def contour(extra,z,height):
            if tag:
                return t.cyl(0,0,z,height,w/2+extra,192)
            return t.rr(0,0,w+2*extra,h+2*extra,2+extra,z,height)
        inner=3.2 if tag else 12
        outer=gap+wall
        base=contour(outer,0,wall+inner)-contour(gap,wall,inner+1)
        # A loose lid with a shallow locating rim; no latch.
        lid=contour(outer,1,wall)+(contour(.08,0,1)-contour(.08-wall,-1,3))
        models={"Base":base,"Lid":lid}
        parts={"PCB":contour(0,wall,1.6).translate([offset,0,0]),
               "Base":base,"Lid":lid.translate([0,0,wall+inner-1])}
        if tag:
            parts["Tag"]=t.cyl(offset,0,wall+1.6,.4,12.5)
        holes=[]
    overlap={a+"-"+b:t.check(parts[a]^parts[b]) for a,b in itertools.combinations(parts,2)}
    sweep={}
    if kind=="Record":
        for deg in range(-35,6):
            sweep[str(deg)]=sum(t.check(t.install(deg)^x) for x in parts.values())
    peak=max(list(overlap.values())+list(sweep.values()))
    return models,holes,dict(overlap_mm3=overlap,sweep_mm3=sweep,max_mm3=peak,
                             shift_x_mm=offset,passed=peak<=.00001)

def export_model(obj,path):
    if obj.status()!=t.m.Error.NoError or len(obj.decompose())!=1:
        raise ValueError("Invalid model "+path.name)
    mesh=obj.to_mesh()
    t.trimesh.Trimesh(mesh.vert_properties[:,:3],mesh.tri_verts).export(path)
    back=trimesh.load(path)
    if not back.is_volume or not back.is_watertight or abs(back.volume-obj.volume())>.05:
        raise ValueError("STL readback failed "+path.name)
    return dict(size_mm=back.extents.round(4).tolist(),volume_mm3=round(float(back.volume),3),
                water_tight=True,sha256=hashlib.sha256(path.read_bytes()).hexdigest())

def build(request,out,prices=None,offset=0,portrait=None):
    p=parse(request)
    if p["qty"]<1 or not -10<=offset<=10:
        raise ValueError("Invalid quantity or offset")
    q=quotation(prices or {})
    models,holes,fit=assembly(p,offset)
    out.mkdir(parents=True,exist_ok=False)
    project(out,p["kind"],p["width"],p["height"],portrait)
    stls={name:export_model(obj,out/(name+".stl")) for name,obj in models.items()}
    report=dict(request=request,spec=p,models=stls,fit=fit,
        coupon=coupons(p,len(models),holes),quote=q,
        fpc=dict(size_mm=[38,11],copper_layers=1,PI="yellow",finish="black legend",
                 thickness_mm=[.10,.15],use="inset" if p["kind"]=="Record" else "separate sample"),
        limits=["nominal geometry only","mechanical classification unverified",
                "passive artwork; external NFC tag","EDA DRC separate","no order"])
    (out/"report.json").write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding="utf8")
    return report

if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("request")
    parser.add_argument("--out",required=True,type=Path)
    parser.add_argument("--prices",type=Path)
    parser.add_argument("--portrait",type=Path,help="local portrait image for record silkscreen")
    parser.add_argument("--offset",type=float,default=0,help="shift insert X for fit test, mm")
    args=parser.parse_args()
    report=build(args.request,args.out,json.loads(args.prices.read_text("utf-8-sig")) if args.prices else {},args.offset,args.portrait)
    print(args.out,"fit",report["fit"]["passed"],"max mm3",report["fit"]["max_mm3"],
          {k:v["status"] for k,v in report["coupon"].items()},"CNY",report["quote"]["total"])
    if not report["fit"]["passed"]:
        raise SystemExit(2)
