"""Encode the renderer's PNG frames with original captions and a lightweight progress bar."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
import subprocess, sys, os
W,H=720,1280
frames=sorted(Path('out/frames').glob('frame*.png'))
assert len(frames)==192, f'Expected 192 frames, got {len(frames)}'
font_path='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
font=lambda n:ImageFont.truetype(font_path,n)
big=font(47); sm=font(21); mid=font(27); tag=font(18)
subprocess.run(['ffmpeg','-version'],check=True,stdout=subprocess.DEVNULL)
proc=subprocess.Popen(['ffmpeg','-y','-hide_banner','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','12','-i','-','-vf','fps=24','-c:v','libx264','-preset','fast','-crf','19','-pix_fmt','yuv420p','-movflags','+faststart','out/park-transformation.mp4'],stdin=subprocess.PIPE)
for n,p in enumerate(frames):
    t=n/12
    im=Image.open(p).convert('RGB').resize((W,H),Image.Resampling.LANCZOS)
    d=ImageDraw.Draw(im)
    def center(text,y,f,color):
        box=d.textbbox((0,0),text,font=f);d.text(((W-(box[2]-box[0]))/2,y),text,font=f,fill=color)
    center('AI 3D CONCEPT',90,tag,'#BBDDCD')
    center('FROM FLOODED LOT',145,big,'#F5F2E8')
    center('TO COMMUNITY PARK',205,big,'#F5F2E8')
    if t<1:phase='THE BEFORE'
    elif t<6:phase='01  •  CLEAR & DRAIN'
    elif t<10:phase='02  •  PATHS & GREENERY'
    elif t<13.8:phase='03  •  BUILD THE PLAYGROUND'
    else:phase='THE AFTER'
    center(phase,1028,mid,'#F5F2E8')
    d.rounded_rectangle((130,1090,590,1102),radius=6,fill='#344855')
    d.rounded_rectangle((130,1090,130+460*(n+1)/len(frames),1102),radius=6,fill='#A9D9A8')
    proc.stdin.write(im.tobytes())
proc.stdin.close()
if proc.wait()!=0:sys.exit('FFmpeg failed')
