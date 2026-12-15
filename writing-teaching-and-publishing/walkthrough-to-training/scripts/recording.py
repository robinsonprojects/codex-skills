#!/usr/bin/env python3
"""Local walkthrough review utilities. All generated files are private working material."""
import argparse
import io
import json
import math
import os
import re
import subprocess
from pathlib import Path
from urllib.parse import quote

def require(test, message):
    if not test:
        raise ValueError(message)

def timecode(seconds):
    tenths = round(seconds * 10)
    minutes, rest = divmod(tenths, 600)
    return f"{minutes}:{rest//10:02}.{rest%10}"

def seconds(value):
    parts = value.split(":")
    require(len(parts) <= 3 and all(re.fullmatch(r"\d+(\.\d+)?", v) for v in parts), "Use seconds or MM:SS.s")
    require(all(float(v) < 60 for v in parts[1:]), "Invalid time")
    return sum(float(v)*60**i for i,v in enumerate(reversed(parts)))

def probe(source):
    path = Path(source).expanduser().resolve()
    if path.is_dir() and path.suffix.lower() == ".cleanshotvideo":
        path = path / "files" / "video.mov"
    require(path.is_file(), f"Missing local movie: {path}")
    meta = json.loads(subprocess.check_output([
        "ffprobe","-v","error","-protocol_whitelist","file","-show_streams",
        "-show_format","-of","json",str(path)]))
    video = next((s for s in meta["streams"] if s["codec_type"]=="video" and
                  not s.get("disposition",{}).get("attached_pic")),None)
    require(video, "No video stream")
    duration = float(video.get("duration") or meta["format"]["duration"])
    require(math.isfinite(duration) and duration>0, "Missing video duration")
    return dict(movie=str(path), duration=duration, video=video["index"],
                width=video["width"], height=video["height"],
                audio=[s["index"] for s in meta["streams"] if s["codec_type"]=="audio"])

def read_media(m, start, *args):
    return subprocess.check_output(["ffmpeg","-nostdin","-v","error","-ss",str(start),
        "-protocol_whitelist","file","-i",m["movie"],*args,"pipe:1"])

def frame(m,t,small=False):
    from PIL import Image
    require(0<=t<m["duration"], "Frame outside video duration")
    opts=["-vf","scale=384:216:force_original_aspect_ratio=decrease"] if small else []
    raw=read_media(m,t,"-map",f"0:{m['video']}","-frames:v","1",*opts,"-f","image2pipe","-c:v","png")
    require(raw,f"No frame at {timecode(t)}. Try a slightly earlier time.")
    return Image.open(io.BytesIO(raw)).convert("RGB")

def sheets(m,folder,step):
    from PIL import Image,ImageDraw
    require(step>0 and math.isfinite(step),"Interval must be positive")
    for n in range(math.ceil(m["duration"]/step)):
        k=n%12
        if not k:
            sheet=Image.new("RGB",(1200,1000),"#172137")
            draw=ImageDraw.Draw(sheet)
        t=n*step
        x,y=400*(k%3),250*(k//3)
        img=frame(m,t,True)
        sheet.paste(img,(x+(400-img.width)//2,y+4))
        draw.text((x+10,y+224),timecode(t),fill="white")
        if k==11 or (n+1)*step>=m["duration"]:
            sheet.save(folder/f"sheet-{n//12+1:03}.jpg",quality=86)

def transcript(m,folder,model_path,stream,language):
    require(m["audio"],"No embedded audio. Review visually or supply separate narration.")
    if stream is None:
        require(len(m["audio"])==1,f"Select a narration stream with --stream from {m['audio']}")
        stream=m["audio"][0]
    require(stream in m["audio"],"Invalid audio stream")
    model_path=Path(model_path).expanduser().resolve()
    require(model_path.is_file(),"Supply an existing local whisper.cpp model")
    from pywhispercpp.model import Model
    import numpy as np
    model=Model(str(model_path),context_params={"use_gpu":False},print_progress=False,
                print_realtime=False,print_timestamps=False)
    lines=["# Automatic transcript · private · verify against recording",""]
    for start in range(0,math.ceil(m["duration"]),600):
        data=read_media(m,start,"-map",f"0:{stream}","-t","600","-ar","16000","-ac","1","-f","s16le")
        if not data:
            lines.append(f"[{timecode(start)}] No audio decoded for this interval.\n")
            continue
        samples=np.frombuffer(data,dtype="<i2").astype(np.float32)/32768
        for seg in model.transcribe(samples,language=language):
            lines.append(f"[{timecode(start+seg.t0/100)}–{timecode(start+seg.t1/100)}] {seg.text.strip()}\n")
    write_new(folder/"transcript.md","\n".join(lines))

def write_new(path,content):
    with path.open("x",encoding="utf8") as out:
        out.write(content)

def prepare(a):
    m=probe(a.source)
    folder=a.folder.resolve()
    require(folder not in Path(m["movie"]).parents and not any(
        p.suffix.lower()==".cleanshotvideo" for p in [folder,*folder.parents]),"Use a separate review folder")
    folder.mkdir(parents=True,exist_ok=False)
    write_new(folder/"source.json",json.dumps(m,indent=2))
    print(timecode(m["duration"]),m["width"],m["height"],"audio streams",m["audio"])
    if a.every is not None:
        sheets(m,folder,a.every)
    if a.model:
        transcript(m,folder,a.model,a.stream,a.language)

def metadata(folder):
    old=json.loads((folder/"source.json").read_text())
    require(probe(old["movie"])==old,"Source properties changed. Prepare a fresh review.")
    return old

def capture(a):
    m=metadata(a.folder)
    require(re.fullmatch("[a-z0-9][a-z0-9-]*",a.key),"Use a short lowercase hyphenated key")
    t=seconds(a.time)
    img=frame(m,t)
    if a.crop:
        x,y,w,h=a.crop
        require(min(x,y)>=0 and min(w,h)>0 and x+w<=img.width and y+h<=img.height,"Crop outside frame")
        img=img.crop((x,y,x+w,y+h))
    image=a.folder/(a.key+".png")
    record=a.folder/(a.key+".json")
    require(not record.exists() and not image.exists(),"Key already exists. Choose a new key.")
    with image.open("xb") as f:
        img.save(f,format="PNG")
    write_new(record,json.dumps(dict(image=image.name,seconds=t,crop=a.crop,
        app=a.app,stage=a.stage,shows=a.shows,topic=a.topic,privacy="unreviewed"),indent=2))

def index(a):
    def cell(value):
        return " ".join(str(value).split()).replace("|",r"\|")
    rows=["# Frame index · private working notes","",
          "Selected frames only. Times are approximate. Check each crop before reuse.",""]
    for folder in a.folders:
        folder=folder.resolve()
        m=metadata(folder)
        movie=Path(m["movie"]).as_uri()
        rows.extend([f"## {cell(folder.name)} · {timecode(m['duration'])}","",
                     "| Time | App | Stage | What is visible | Topic | Review | Frame |",
                     "|---|---|---|---|---|---|---|"])
        records=[json.loads(f.read_text()) for f in folder.glob("*.json") if f.name!="source.json"]
        for r in sorted(records,key=lambda x:x["seconds"]):
            file=(folder/r["image"]).resolve()
            require(file.parent==folder and file.is_file(),"Missing or invalid local frame")
            t=r["seconds"]
            require(0<=t<m["duration"],"Invalid record time")
            row=[f"[{timecode(t)}]({movie}#t={t})",r["app"],r["stage"],r["shows"],r["topic"],
                 r["privacy"],f"[{file.stem}]({quote(os.path.relpath(file,a.out.resolve().parent))})"]
            rows.append("| "+" | ".join(map(cell,row))+" |")
        rows.append("")
    write_new(a.out,"\n".join(rows))

def main():
    os.umask(0o077)
    p=argparse.ArgumentParser(description=__doc__)
    commands=p.add_subparsers(required=True)
    q=commands.add_parser("prepare",help="Inspect a local video and optionally sample frames or transcribe")
    q.add_argument("source")
    q.add_argument("folder",type=Path)
    q.add_argument("--every",type=float,help="Seconds between contact sheet images")
    q.add_argument("--model",help="Existing local whisper.cpp model file")
    q.add_argument("--language",default="en")
    q.add_argument("--stream",type=int,help="Absolute ffprobe audio stream index")
    q.set_defaults(run=prepare)
    q=commands.add_parser("capture",help="Extract a private candidate with its evidence record")
    q.add_argument("folder",type=Path)
    q.add_argument("key")
    q.add_argument("time")
    q.add_argument("--crop",nargs=4,type=int,metavar=("X","Y","WIDTH","HEIGHT"))
    for key in ["app","shows","topic"]:
        q.add_argument("--"+key,required=True)
    q.add_argument("--stage",required=True,choices=["entry","request","progress","result","revision","check","limit"])
    q.set_defaults(run=capture)
    q=commands.add_parser("index",help="Write a new Markdown index across review folders")
    q.add_argument("folders",nargs="+",type=Path)
    q.add_argument("--out",type=Path,required=True)
    q.set_defaults(run=index)
    a=p.parse_args()
    try:
        a.run(a)
    except (OSError,ValueError,KeyError,subprocess.CalledProcessError) as exc:
        p.error(str(exc))

if __name__=="__main__":
    main()
