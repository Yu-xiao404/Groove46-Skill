import math, re
from decimal import Decimal

def parse(text):
    s=text.lower().replace("毫米","mm").replace(" ","")
    if re.search("唱片|唱机|转盘|groove46|record",s):
        kind="Record"
    elif "nfc" in s:
        kind="NFC"
    elif re.search("盒|box",s):
        kind="Box"
    else:
        raise ValueError("Specify Groove46 唱片, NFC 外壳 or PCB 盒")
    def number(pattern, fallback, cast=float):
        hit=re.search(pattern,s)
        return cast(hit[1]) if hit else fallback
    pair=re.search(r"(-?\d+(?:\.\d+)?)(?:mm)?[x×*](-?\d+(?:\.\d+)?)",s)
    if re.search(r"厘米|公分|cm|英寸|inch",s):
        raise ValueError("Use millimetres")
    if kind=="Box":
        w,h=map(float,pair.groups()) if pair else (60.,40.)
        if not (22<=w<=250 and 20<=h<=250):
            raise ValueError("Box PCB range 22..250 by 20..250 mm")
    else:
        if pair:
            raise ValueError("Specify diameter for a round board")
        w=h=number(r"(?:直径|ø|φ|d=)(?:为)?(-?\d+(?:\.\d+)?)",46. if kind=="Record" else 32.)
        if kind=="Record" and w!=46 or kind=="NFC" and not 26<=w<=120:
            raise ValueError("Record fixed at 46 mm, NFC 26..120 mm")
    wall=number(r"(?:壁厚|wall=)(-?\d+(?:\.\d+)?)",1.2 if kind=="Record" else 1.6)
    if kind=="Record" and ("壁厚" in s or "wall=" in s):
        raise ValueError("Record uses fixed STL geometry")
    if not .4<=wall<=8:
        raise ValueError("Wall outside generator range")
    return dict(kind=kind,width=w,height=h,wall=wall,
        qty=number(r"(-?\d+)(?:片|块)",5,int),
        used=number(r"(?:已用|已领|已使用|used=)(-?\d+)",None,int),
        panel=bool(re.search("拼板|连片|多拼|[二三四五六七八九十0-9]拼",re.sub("不要拼板|不拼板|非拼板|不拼|无拼板","",s))),
        mechanical=not bool(re.search("非机电|纯装饰|非机械|摆件",s)),
        resin=not bool(re.search("尼龙|金属打印|pla|非x树脂|普通树脂|白树脂",s)),
        polish="打磨" in s.replace("不打磨","").replace("无需打磨",""))

def coupons(p, models, holes):
    checks={
        "PCB":dict(size=max(p["width"],p["height"])<=100, five=p["qty"]==5,
            single=not p["panel"], monthly=None if p["used"] is None else 0<=p["used"]<2),
        "3D":dict(mechanical=p["mechanical"],wall=p["wall"]>.8,
            holes=all(d>1.5 for d in holes),models=1<=models<=2,
            X_resin=p["resin"],unpolished=not p["polish"])}
    return {k:dict(checks=v,status="FAIL" if False in v.values() else
            "UNKNOWN" if None in v.values() else "PRECHECK") for k,v in checks.items()}

def quotation(prices):
    if prices.keys()-{"pcb","fpc","print","shipping","tax"}:
        raise ValueError("Unknown price key")
    values={}
    for key in ["pcb","fpc","print","shipping","tax"]:
        x=prices.get(key)
        if x is not None and (type(x) not in (int,float) or not math.isfinite(x) or x<0):
            raise ValueError("Expected nonnegative CNY total for "+key)
        values[key]=None if x is None else str(Decimal(str(x)).quantize(Decimal(".01")))
    missing=[k for k,x in values.items() if x is None]
    subtotal=sum((Decimal(x) for x in values.values() if x is not None),Decimal("0.00"))
    return dict(source="user input, CNY per lot before coupons",amounts=values,missing=missing,
        subtotal=str(subtotal) if prices and len(missing)<5 else None,total=None if missing else str(subtotal))
