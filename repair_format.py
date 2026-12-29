"""Non-destructive technical format repair; preserves the picture via padding, never guesses at visual mistakes."""
import argparse,subprocess
from pathlib import Path
def repair(source,destination):
    source,destination=Path(source),Path(destination)
    if source.resolve()==destination.resolve() or destination.exists():
        raise ValueError('Choose a new destination; never overwrite original files')
    destination.parent.mkdir(parents=True,exist_ok=True)
    subprocess.run(['ffmpeg','-n','-v','error','-i',str(source),'-map','0:v:0','-map','0:a:0?','-vf','scale=720:1280:force_original_aspect_ratio=decrease:force_divisible_by=2,pad=720:1280:(ow-iw)/2:(oh-ih)/2:color=0x20242b,setsar=1,fps=24','-c:v','libx264','-preset','fast','-crf','19','-pix_fmt','yuv420p','-c:a','aac','-movflags','+faststart',str(destination)],check=True)
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('source');p.add_argument('destination');a=p.parse_args()
    repair(a.source,a.destination)
    print('Created a new 9:16 H.264 copy. Re-run QA and review the padding/crop visually before use.')
if __name__=='__main__':main()
