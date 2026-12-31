"""Extract ordered PNG samples from a local clip. Source frame timestamps are in frames.log."""
import argparse, json, math, subprocess
from pathlib import Path

p=argparse.ArgumentParser(description=__doc__)
p.add_argument("clip",type=Path)
p.add_argument("output",type=Path,help="fresh output directory")
p.add_argument("--start",type=float,default=0)
p.add_argument("--seconds",type=float,default=1)
p.add_argument("--step",type=int,default=1,help="sample every N decoded frames")
a=p.parse_args()
if not a.clip.is_file() or not math.isfinite(a.start+a.seconds) or a.start<0 or a.seconds<=0 or a.step<1:
    p.error("Check file, start, seconds and step")
src=str(a.clip.resolve())
data=json.loads(subprocess.check_output(["ffprobe","-v","error","-show_streams","-show_format","-of","json",src]))
if not any(s.get("codec_type")=="video" for s in data["streams"]):
    p.error("Video stream required")
a.output.mkdir(parents=True,exist_ok=False)
(a.output/"metadata.json").write_text(json.dumps(data,indent=2))
vf=f"trim=start={a.start}:duration={a.seconds},select='not(mod(n,{a.step}))',showinfo"
with (a.output/"frames.log").open("w") as log:
    subprocess.run(["ffmpeg","-nostdin","-hide_banner","-i",src,"-map","0:v:0","-vf",vf,"-fps_mode","passthrough","-frames:v","120",str(a.output/"%04d.png")],stderr=log,check=True)
count=len(list(a.output.glob("*.png")))
if not count:
    p.error("No frames in requested window")
print(f"{count} frames, max 120 per run. Read pts_time in frames.log for presentation times.")
