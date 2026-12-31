"""Original procedural illustration with optional 4-second silent loop."""
import argparse, math, random, subprocess, tempfile
from pathlib import Path
import cairocffi as c

W,H=960,540

def render(path,phase=0):
    s=c.ImageSurface(c.FORMAT_ARGB32,W,H); ctx=c.Context(s)
    g=c.LinearGradient(0,0,0,H)
    for t,col in [(0,(.10,.19,.27)),(.55,(.66,.51,.43)),(1,(.19,.34,.36))]: g.add_color_stop_rgb(t,*col)
    ctx.set_source(g);ctx.paint()
    ctx.set_source_rgb(.98,.76,.46);ctx.arc(675,151,54,0,math.tau);ctx.fill()
    for k,(base,amp,col) in enumerate([(272,47,(.42,.43,.46)),(310,55,(.30,.37,.41)),(358,54,(.22,.33,.35)),(412,36,(.13,.25,.27))]):
        ctx.move_to(0,H)
        for x in range(0,W+2,3):
            y=base+amp*(.65*math.sin(x/(110+15*k)+k*1.7)+.28*math.sin(x/37+k)+.1*math.sin(x/12+k))
            ctx.line_to(x,y)
        ctx.line_to(W,H);ctx.close_path();ctx.set_source_rgb(*col);ctx.fill()
    ctx.set_source_rgb(.13,.24,.26);ctx.rectangle(0,420,W,120);ctx.fill()
    rng=random.Random(57)
    for i in range(100):
        y=rng.uniform(422,536);x=rng.uniform(0,W);a=rng.uniform(4,28)*(y-410)/120
        drift=math.sin(phase+x*.02)*4
        ctx.set_source_rgba(.78,.68,.48,rng.uniform(.04,.27));ctx.set_line_width(.8)
        ctx.move_to(x+drift,y);ctx.line_to(x+drift+a,y);ctx.stroke()
    for i in range(35):
        x=rng.uniform(-30,230) if i<20 else rng.uniform(795,1000)
        y=rng.uniform(470,560);h=rng.uniform(70,170)
        ctx.set_source_rgb(.065,.14,.16);ctx.set_line_width(max(2,h/38));ctx.move_to(x,y);ctx.line_to(x,y-h);ctx.stroke()
        for j in range(5):
            z=y-h+j*h*.14; width=h*(.08+j*.035)
            ctx.move_to(x,z-h*.12);ctx.line_to(x-width,z+h*.16);ctx.line_to(x+width,z+h*.16);ctx.close_path();ctx.fill()
    s.write_to_png(str(path))

def main():
    p=argparse.ArgumentParser();p.add_argument('--output',type=Path,default=Path('out'));p.add_argument('--video',action='store_true');p.add_argument('--no-video',dest='video',action='store_false');p.set_defaults(video=False);args=p.parse_args();args.output.mkdir(parents=True,exist_ok=True)
    render(args.output/'landscape.png')
    if args.video:
        with tempfile.TemporaryDirectory() as d:
            for i in range(96):render(Path(d)/f'{i:04d}.png',math.tau*i/96)
            subprocess.run(['ffmpeg','-hide_banner','-loglevel','error','-y','-framerate','24','-i',d+'/%04d.png','-c:v','libx264','-pix_fmt','yuv420p','-movflags','+faststart',str(args.output/'landscape.mp4')],check=True)
if __name__=='__main__': main()
