import unittest,sys,tempfile,json
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"groove46"/"scripts"))
from rules import parse,quotation,coupons
from groove import assembly,build
from audit46 import check

class TestSkill(unittest.TestCase):
    def test_resin(self):
        p=parse("PCB盒 40×30 壁厚0.81")
        for changes,n,holes,want in [
            ({},2,[1.51],True),({},2,[],True),({"wall":.8},2,[],False),
            ({"wall":.79},2,[],False),({},2,[1.5],False),({},2,[2,1.49],False),
            ({},3,[],False),({"polish":True},2,[],False),
            ({"resin":False},2,[],False),({"mechanical":False},2,[],False)]:
            status=coupons(p|changes,n,holes)["3D"]["status"]
            self.assertEqual(status=="PRECHECK",want)
    def test_pcb(self):
        for request,want in [("100x100 单片不拼 已用1次","PRECHECK"),("100.1x50 已用0次","FAIL"),
            ("50×101 已用0次","FAIL"),("4片 已用0次","FAIL"),("5片 已用2次","FAIL"),
            ("5片不要拼板 已用0次","PRECHECK"),("四拼 已用0次","FAIL"),("拼板 已用1次","FAIL"),
            ("单片不拼","UNKNOWN")]:
            self.assertEqual(coupons(parse("PCB盒 "+request),2,[])["PCB"]["status"],want)
    def test_quotes(self):
        def q(*args):
            return quotation(dict(zip(["pcb","fpc","print","shipping","tax"],args)))
        self.assertEqual(q(.1,.2,.3,.4,.05)["total"],"1.05")
        self.assertEqual(q(100,20,5,None,7.5)["missing"],["shipping"])
        self.assertIsNone(q(100,20,5,None,7.5)["total"])
        self.assertEqual(q(0,0,0,0,0)["total"],"0.00")
        for bad in (-1,False,float("nan")):
            with self.assertRaises(ValueError):
                q(bad,2,0,0,0)
    def test_text(self):
        self.assertEqual(parse("转盘直径为46毫米")["kind"],"Record")
        self.assertEqual(parse("NFC 外壳 直径为38毫米")["width"],38)
        for text in ["PCB盒 5cm","唱片 直径42","NFC 直径20","蓝牙功放"]:
            with self.assertRaises(ValueError):
                parse(text)
    def test_collision(self):
        for text in ["NFC外壳","PCB盒 60×40"]:
            self.assertTrue(assembly(parse(text),.30)[2]["passed"])
            self.assertFalse(assembly(parse(text),.7)[2]["passed"])
    def test_project(self):
        with tempfile.TemporaryDirectory() as d:
            out=Path(d)/"result"
            build("PCB盒 52x33",out)
            profile=json.loads((out/"Groove/Groove.eprj3").read_text())["profile"]
            self.assertEqual(len(profile["pcbs"]),2)
            for uid,p in profile["pcbs"].items():
                f=out/"Groove/pcb"/(p["title"]+".epcb2")
                self.assertEqual(json.loads(f.read_text().splitlines()[0].split("||")[1][:-1])["uuid"],uid)
                self.assertIn(p["board"],profile["boards"])
            with self.assertRaises(FileExistsError):
                build("PCB盒",out)
    def test_cam_negative(self):
        g=b"%FSLAX45Y45*%\n%MOMM*%\nG75*\nG01X-2300000Y0D02*\nG03X2300000Y0I2300000J0D01*\nG03X-2300000Y0I-2300000J0D01*\nM02*"
        d=b";TYPE=NON_PLATED\nMETRIC,LZ,0000.00000\nT01C4.30000\nT01\nX0.0Y0.0"
        check(g,d)
        for a,b in [(g.replace(b"2300",b"2200"),d),(g,d.replace(b"4.3",b"4.1")),(g,d+b"\nX1Y1")]:
            with self.assertRaises(ValueError):
                check(a,b)
