"""Create a timed test voiceover and SRT with FFmpeg's offline Flite voice, or attach your own reviewed voice recording."""
from pathlib import Path
import argparse,json,subprocess,tempfile,wave,sys
RATE=48000
def load_script(path):
    data=json.loads(Path(path).read_text());segments=data['segments'];duration=float(data['duration'])
    if not 0<duration<=180 or not segments:raise ValueError('Expected a positive Short duration and segments')
    previous=0
    for i,s in enumerate(segments):
        start,end=float(s['start']),float(s['end'])
        if not 0<=start<end<=duration or start<previous or not str(s['text']).strip():raise ValueError(f'Invalid timing/text at segment {i}')
        previous=end
    if float(segments[0]['start'])>1:raise ValueError('Hook must start within the first second')
    return data
def timestamp(time):
    ms=round(float(time)*1000)
    return f'{ms//3600000:02}:{ms//60000%60:02}:{ms//1000%60:02},{ms%1000:03}'
def write_srt(data,path):
    lines=[]
    for i,s in enumerate(data['segments'],1):
        lines.extend([str(i),f"{timestamp(s['start'])} --> {timestamp(s['end'])}",str(s['text']),''])
    Path(path).write_text('\n'.join(lines)+'\n')
def generate(data,wav_path,voice='rms'):
    if voice not in {'kal','kal16','awb','rms','slt'}:raise ValueError('Choose one built-in Flite voice')
    total=round(float(data['duration'])*RATE)
    samples=bytearray(total*2)
    with tempfile.TemporaryDirectory(prefix='voice-',dir='/tmp') as tmp:
        for idx,s in enumerate(data['segments']):
            path=Path(tmp)/f'text{idx}.txt';path.write_text(s['text'])
            raw=Path(tmp)/f'{idx}.wav'
            # Generated safe temp filename; submitted text is read as plain text, not a filter expression.
            subprocess.run(['ffmpeg','-y','-v','error','-f','lavfi','-i',f'flite=textfile={path}:voice={voice}','-ar',str(RATE),'-ac','1','-c:a','pcm_s16le',str(raw)],check=True)
            with wave.open(str(raw),'rb') as w:frames=w.readframes(w.getnframes());n=w.getnframes()
            slot=round((float(s['end'])-float(s['start']))*RATE)
            if n>slot:
                ratio=n/slot*1.03
                if ratio>1.20:raise ValueError(f'Segment {idx+1} is too long for its slot. Rewrite it or change timing; never cut speech.')
                fast=Path(tmp)/f'fast{idx}.wav'
                subprocess.run(['ffmpeg','-y','-v','error','-i',str(raw),'-af',f'atempo={ratio:.4f}','-ar',str(RATE),'-ac','1',str(fast)],check=True)
                with wave.open(str(fast),'rb') as w:frames=w.readframes(w.getnframes());n=w.getnframes()
                if n>slot:raise ValueError('Voiceover still too long after modest tempo adjustment')
            start=round(float(s['start'])*RATE)
            samples[start*2:start*2+len(frames)]=frames
    with wave.open(str(wav_path),'wb') as w:
        w.setnchannels(1);w.setsampwidth(2);w.setframerate(RATE);w.writeframes(samples)
def mux(video,wav,srt,output,duration):
    if Path(video).resolve()==Path(output).resolve():raise ValueError('Do not overwrite the master')
    audio_duration=float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','default=nk=1:nw=1',str(wav)]))
    if abs(audio_duration-duration)>.2:raise ValueError('Supplied recording must be timed to the full script duration; do not truncate it')
    subprocess.run(['ffmpeg','-n','-v','error','-i',str(video),'-i',str(wav),'-i',str(srt),'-map','0:v:0','-map','1:a:0','-map','2:0','-c:v','copy','-c:a','aac','-b:a','128k','-af','loudnorm=I=-17:TP=-1.5:LRA=9','-c:s','mov_text','-metadata:s:s:0','language=eng','-movflags','+faststart','-t',str(duration),str(output)],check=True)
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('script');p.add_argument('--output',default='out/narration');p.add_argument('--voice',default='rms');p.add_argument('--video');p.add_argument('--recording',help='Creator-approved, already-timed voice audio; bypasses robotic preview TTS.')
    a=p.parse_args();out=Path(a.output);out.mkdir(parents=True,exist_ok=True)
    data=load_script(a.script);srt=out/'captions.srt';write_srt(data,srt)
    wav=Path(a.recording) if a.recording else out/'voice.wav'
    if not a.recording:generate(data,wav,a.voice)
    if a.video:mux(a.video,wav,srt,out/'narrated.mp4',float(data['duration']))
    print('Created timed captions and voiceover. Review pronunciation, timing and voice before publication.')
if __name__=='__main__':main()
