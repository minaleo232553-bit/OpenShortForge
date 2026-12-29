import json,tempfile,unittest,sys,subprocess,wave
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from narration import generate,load_script,write_srt
class NarrationTests(unittest.TestCase):
    def test_timing_and_captions(self):
        with tempfile.TemporaryDirectory() as tmp:
            d=Path(tmp);p=d/'script.json';p.write_text(json.dumps({'duration':3,'segments':[{'start':0,'end':2.5,'text':'A fresh start.'}]}))
            data=load_script(p);write_srt(data,d/'captions.srt')
            self.assertIn('00:00:00,000 --> 00:00:02,500',(d/'captions.srt').read_text())
            data['segments'].append({'start':2.0,'end':3,'text':'Overlap'})
            p.write_text(json.dumps(data))
            with self.assertRaises(ValueError):load_script(p)
    def test_local_voiceover(self):
        if 'flite' not in subprocess.check_output(['ffmpeg','-hide_banner','-filters'],stderr=subprocess.STDOUT,text=True):self.skipTest('This FFmpeg build lacks optional Flite')
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)/'voice.wav';generate({'duration':3,'segments':[{'start':0,'end':2.5,'text':'A fresh start.'}]},p)
            with wave.open(str(p),'rb') as w:self.assertEqual(w.getnframes(),3*48000);self.assertTrue(any(w.readframes(w.getnframes())))
if __name__=='__main__':unittest.main()
