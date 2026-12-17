"""Run all three prompts from any working directory."""
import sys,json
from pathlib import Path
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here.parent/"groove46"/"scripts"))
from groove import build

cases=[
    ("record","做一台 Groove46 手拨唱片，直径46毫米，单片不拼，5片，本月已用0次","history-3d.json","PRECHECK",None),
    ("nfc","圆形 NFC 外壳，直径32mm，壁厚1.6mm，5片不要拼板，本月已用1次","demo-prices.json","PRECHECK","1.05"),
    ("box","给60×40毫米的PCB做盒子，壁厚1.6毫米，5片，本月已用2次",None,"FAIL",None),
]
if __name__=="__main__":
    base=Path(sys.argv[1] if len(sys.argv)>1 else "build")
    for name,prompt,price,status,total in cases:
        report=build(prompt,base/name,json.loads((here/price).read_text("utf8")) if price else {})
        report["quote"]["fixture"]=price
        (base/name/"report.json").write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding="utf8")
        print(name,report["fit"]["max_mm3"],report["coupon"]["PCB"]["status"],report["quote"])
        if (not report["fit"]["passed"] or report["coupon"]["PCB"]["status"]!=status
            or report["quote"]["total"]!=total or report["coupon"]["3D"]["status"]!="PRECHECK"):
            raise SystemExit(name+" unexpected result")
