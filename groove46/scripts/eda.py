"""Validate on disk, then check a real board in the visible Pro editor."""
import argparse, json, shutil, subprocess, time, zipfile, hashlib
from pathlib import Path

def call(*args):
    exe=shutil.which("lceda-pro") or shutil.which("easyeda-pro")
    if not exe:
        raise SystemExit("Install JLCEDA Pro and add its directory to PATH")
    r=subprocess.run([exe,*map(str,args)],capture_output=True,timeout=150)
    data=json.loads(r.stdout.decode("utf8"))
    if not data.get("ok"):
        raise RuntimeError(data.get("error"))
    return data["value"]

def dump(file, obj):
    file.write_text(json.dumps(obj,ensure_ascii=False,indent=2),encoding="utf8")

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("project",type=Path)
    ap.add_argument("board")
    ap.add_argument("--out",type=Path,required=True)
    ap.add_argument("--session")
    ap.add_argument("--format-only",action="store_true")
    ap.add_argument("--headless",action="store_true",help="Use a hidden renderer for a new session")
    ap.add_argument("--launch",action="store_true",help="Start desktop client if disconnected")
    opt=ap.parse_args()
    root=opt.out.resolve()
    root.mkdir(parents=True,exist_ok=False)
    project=opt.project.resolve()
    profile=json.loads(project.read_text("utf-8-sig"))["profile"]
    uid,=[u for u,p in profile["pcbs"].items() if p["title"]==opt.board]
    file=project.parent/"pcb"/(opt.board+".epcb2")
    header=json.loads(file.read_text("utf8").splitlines()[0].split("||")[1].rstrip("|"))
    if header["uuid"]!=uid or profile["pcbs"][uid]["board"] not in profile["boards"]:
        raise ValueError("Document or parent mismatch")
    fmt=call("format","validate","--file",file)
    dump(root/"format.json",fmt)
    if not fmt["ok"] or fmt["summary"]["error"]:
        raise SystemExit("Format errors")
    if opt.format_only:
        print(opt.board,fmt["summary"])
        return
    doctor=call("doctor")
    if not doctor["connected"] and opt.launch:
        subprocess.Popen([shutil.which("lceda-pro") or shutil.which("easyeda-pro")],
                         stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
        time.sleep(7)
        doctor=call("doctor")
    dump(root/"doctor.json",doctor)
    if not doctor["connected"] or not doctor["versionMatch"]:
        raise SystemExit("Start Pro at the same privilege level; check doctor")
    mode=call("mode","query")
    if mode["mode"]!="HALF_OFFLINE":
        raise SystemExit("Select half-offline mode in the client")
    if opt.session:
        opened=next(x for x in call("session","list") if x["sessionId"]==opt.session)
        if not opened.get("path") or Path(opened["path"]).resolve()!=project:
            raise ValueError("Session project mismatch")
    else:
        opened=call("open","--path",project,*(["--headless"] if opt.headless else []))
    dump(root/"open.json",dict(opened=opened,mode=mode))
    code = "const uuid="+json.dumps(uid)+", dir="+json.dumps(root.as_posix()+"/")+";\n"+"""
await eda.dmt_Project.waitForReady();
let info;
for(let i=0;i<30;i++){
    info=await eda.dmt_Project.getCurrentProjectInfo();
    if(info?.data?.some(b=>b.pcb?.uuid===uuid)) break;
    await new Promise((resolve,reject)=>{
        if(!eda.sys_Timer.setTimeoutTimer("groove-ready-"+i,500,resolve)) reject(Error("timer"));
    });
}
if(!info?.data?.some(b=>b.pcb?.uuid===uuid)) throw Error("board missing or project load timeout");
const tab = await eda.dmt_EditorControl.openDocument(uuid);
if (!tab || !await eda.dmt_EditorControl.waitForDocumentReady(tab,30000))
    throw Error(JSON.stringify({tab,uuid,boards:info?.data?.map(b=>b.pcb?.uuid)}));
await eda.pcb_Document.zoomToBoardOutline();
const passed = await eda.pcb_Drc.check(true,true,false);
const details = passed === true ? [] : await eda.pcb_Drc.check(true,false,true);
const shot=await eda.dmt_EditorControl.getCurrentRenderedAreaImage(tab);
const captured=await eda.sys_FileSystem.saveFileToFileSystem(dir+"canvas.png",shot);
const zip=await eda.pcb_ManufactureData.getGerberFile("Review",false,"mm");
const saved=zip && await eda.sys_FileSystem.saveFileToFileSystem(dir+"Review.zip",zip);
return {uuid,tab,passed,details,captured,saved,bytes:zip && zip.size};
"""
    js=root/"run.js"
    js.write_text(code,encoding="utf8")
    try:
        if not opt.session:
            time.sleep(5)  # CLI open can precede project tree hydration
        result=call("invoke","--session",opened["sessionId"],"--timeout","120000","--code-file",js)
    finally:
        if opt.headless and not opt.session and opened.get("headless"):
            call("session","close","--session",opened["sessionId"],"--destroy")
    dump(root/"result.json",result)
    print(str(result)[:720])
    z=root/"Review.zip"
    if not result.get("saved") or z.stat().st_size!=result["bytes"]:
        raise SystemExit("Export failed")
    with zipfile.ZipFile(z) as archive:
        if archive.testzip() or not archive.namelist():
            raise SystemExit("Bad archive")
        dump(root/"archive.json",dict(sha256=hashlib.sha256(z.read_bytes()).hexdigest(),
            files={i.filename:i.file_size for i in archive.infolist()}))
    if not result.get("captured") or not (root/"canvas.png").stat().st_size or result["passed"] is not True:
        raise SystemExit("Review only: screenshot missing or DRC did not pass")

if __name__=="__main__":
    main()
