"""Check the specific record geometry exported by Pro 4.1.128, not generic CAM."""
import re, zipfile, sys, hashlib
from pathlib import Path

def check(outline, drill):
    g=outline.decode("ascii").splitlines()
    d=drill.decode("ascii").splitlines()
    moves=[s for s in g if re.search(r"D0[123]\*$",s)]
    if not {"%FSLAX45Y45*%","%MOMM*%","G75*","M02*"}.issubset(g):
        raise ValueError("Unexpected units or Gerber format")
    if not any(moves==[f"G01X{a}Y0D02*",f"G03X{-a}Y0I{-a}J0D01*",f"G03X{a}Y0I{a}J0D01*"]
               for a in (2300000,-2300000)):
        raise ValueError("Expected a centered diameter 46 mm outline")
    tools=[l for l in d if re.match(r"T\d+C",l)]
    hits=[l for l in d if l.startswith(("X","Y"))]
    if (";TYPE=NON_PLATED" not in d or not any(s.startswith("METRIC") for s in d)
        or len(tools)!=1 or not re.fullmatch(r"T\d+C4\.30*",tools[0])
        or len(hits)!=1 or not re.fullmatch(r"X0(?:\.0+)?Y0(?:\.0+)?",hits[0])
        or d[d.index(hits[0])-1]!=tools[0].split("C")[0]):
        raise ValueError("Expected one centered 4.30 mm NPTH")

def audit(path):
    with zipfile.ZipFile(path) as z:
        if z.testzip():
            raise ValueError("CRC error")
        def layer(ext):
            name,=[n for n in z.namelist() if n.upper().endswith("."+ext)]
            return z.read(name)
        check(layer("GKO"),layer("DRL"))
        for ext in ("GTL","GBL","GTO","GBO"):
            if b"D01*" not in layer(ext):
                raise ValueError("Missing drawing: "+ext)
        print("46 mm / NPTH 4.30 mm / GTL GBL GTO GBO / SHA256",hashlib.sha256(path.read_bytes()).hexdigest())

if __name__=="__main__":
    audit(Path(sys.argv[1]))
