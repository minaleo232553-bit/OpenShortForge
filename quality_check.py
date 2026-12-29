"""Inspect a local video; no network, credentials, uploads, or AI APIs."""
import argparse, hashlib, json, math, subprocess, sys
from pathlib import Path
from PIL import Image,ImageDraw,ImageStat,ImageChops

def command(args):
    return subprocess.run(args,capture_output=True,check=True)

def audit(path, expect_seconds=None, require_audio=False, allowed_hold=3.0, report_dir=None):
    path=Path(path); errors=[]; warnings=[]
    result={"file":path.name,"errors":errors,"warnings":warnings,"visual_review_required":True}
    if not path.is_file():
        errors.append('File does not exist');return result
    with path.open("rb") as h:result['sha256']=hashlib.file_digest(h,'sha256').hexdigest()
    try:
        meta=json.loads(command(['ffprobe','-v','error','-show_streams','-show_format','-of','json',str(path)]).stdout)
        video=next(s for s in meta['streams'] if s['codec_type']=='video')
        audio=next((s for s in meta['streams'] if s['codec_type']=='audio'),None)
        duration=float(meta['format']['duration'])
        width,height=video['width'],video['height']
        n,d=map(int,video['avg_frame_rate'].split('/'));fps=n/d
    except (ValueError,KeyError,ZeroDivisionError,StopIteration,subprocess.CalledProcessError):
        errors.append('Invalid video or unreadable stream metadata');return result
    result.update(duration_seconds=round(duration,3),width=width,height=height,fps=round(fps,3),codec=video['codec_name'],has_audio=bool(audio))
    if abs(width/height-9/16)>.015:errors.append('Expected 9:16 vertical framing')
    if min(width,height)<540:errors.append('Resolution below 540-pixel short side')
    if fps<23.9:errors.append('Frame rate below 24fps')
    if duration<=0 or duration>180:errors.append('Short duration outside 0–180 seconds')
    if expect_seconds is not None and abs(duration-expect_seconds)>.2:errors.append('Duration differs from the expected script')
    if video['codec_name']!='h264':warnings.append('H.264 is recommended for upload compatibility')
    if require_audio and not audio:errors.append('Narration/audio required but no audio stream')
    try:command(['ffmpeg','-v','error','-xerror','-i',str(path),'-f','null','-'])
    except subprocess.CalledProcessError:errors.append('Full video/audio decode failed')
    if require_audio and audio:
        vol=command(['ffmpeg','-hide_banner','-i',str(path),'-vn','-af','volumedetect','-f','null','-']).stderr.decode(errors='replace')
        import re
        peak=re.search(r'max_volume:\s*(-?[\d.]+) dB',vol)
        if peak and float(peak.group(1))<-45:errors.append('Required audio is effectively silent')
        if not peak:warnings.append('Required audio peak could not be measured')
    # Four samples/sec: fast and useful, not a substitute for full visual review.
    try:
        pix=command(['ffmpeg','-v','error','-i',str(path),'-vf','fps=4,scale=90:160:flags=area','-an','-pix_fmt','rgb24','-f','rawvideo','-']).stdout
        size=90*160*3
        ims=[Image.frombytes('RGB',(90,160),pix[i:i+size]) for i in range(0,len(pix)-size+1,size)]
    except subprocess.CalledProcessError:
        ims=[];errors.append('Frame sampling failed')
    if not ims:errors.append('No sampled video frames')
    else:
        dark=[]
        gray=[im.convert('L') for im in ims]
        for i,g in enumerate(gray):
            h=g.histogram();dark.append(sum(h[:12])/sum(h)>.98)
        if any(dark):errors.append('Near-black sampled frames; inspect unintended black cuts')
        span=0;longest=0
        for a,b in zip(gray,gray[1:]):
            if ImageStat.Stat(ImageChops.difference(a,b)).mean[0]<.35:span+=1;longest=max(longest,span)
            else:span=0
        hold=longest/4
        result['longest_near_static_seconds']=round(hold,2)
        if hold>allowed_hold:errors.append(f'Possible freeze/static hold ({hold:.2f}s); allowed {allowed_hold:.2f}s')
        if report_dir:
            report_dir=Path(report_dir);report_dir.mkdir(parents=True,exist_ok=True)
            chosen=[round(k*(len(ims)-1)/5) for k in range(6)]
            sheet=Image.new('RGB',(6*180,358),'#18212b');draw=ImageDraw.Draw(sheet)
            for j,i in enumerate(chosen):
                sheet.paste(ims[i].resize((180,320)),(j*180,0))
                draw.text((j*180+9,327),f'{i/4:.2f}s',fill='white')
            sheet.save(report_dir/'contact-sheet.jpg',quality=95)
    result['technical_pass']=not errors
    return result

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('video');p.add_argument('--duration',type=float);p.add_argument('--require-audio',action='store_true');p.add_argument('--allowed-hold',type=float,default=3.0);p.add_argument('--output',default='out/qa-report')
    a=p.parse_args()
    report=audit(a.video,a.duration,a.require_audio,a.allowed_hold,a.output)
    out=Path(a.output);out.mkdir(parents=True,exist_ok=True)
    (out/'report.json').write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps(report,indent=2));return 0 if report.get('technical_pass') else 1
if __name__=='__main__':sys.exit(main())
