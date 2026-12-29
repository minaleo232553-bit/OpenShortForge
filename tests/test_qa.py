import unittest,tempfile,subprocess,json,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from quality_check import audit
from export_kit import prepare
from repair_format import repair
from policy_review import REVIEW_FLAGS
class Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp=tempfile.TemporaryDirectory();cls.d=Path(cls.tmp.name)
        def clip(name,src,seconds=2,dims='540x960'):
            p=cls.d/name
            subprocess.run(['ffmpeg','-y','-v','error','-f','lavfi','-i',src.format(dims=dims),'-t',str(seconds),'-c:v','libx264','-pix_fmt','yuv420p',str(p)],check=True)
            return p
        cls.good=clip('good.mp4','testsrc2=size={dims}:rate=24')
        cls.land=clip('land.mp4','testsrc2=size={dims}:rate=24',dims='960x540')
        cls.black=clip('black.mp4','color=black:size={dims}:rate=24')
        cls.frozen=clip('freeze.mp4','color=blue:size={dims}:rate=24',seconds=5)
    @classmethod
    def tearDownClass(cls):cls.tmp.cleanup()
    def test_valid(self):
        r=audit(self.good,2);self.assertTrue(r['technical_pass'],r)
    def test_wrong_duration(self):self.assertFalse(audit(self.good,5)['technical_pass'])
    def test_landscape(self):self.assertFalse(audit(self.land)['technical_pass'])
    def test_black(self):self.assertTrue(any('black' in e.lower() for e in audit(self.black)['errors']))
    def test_freeze(self):self.assertTrue(any('freeze' in e.lower() for e in audit(self.frozen)['errors']))
    def test_missing_audio(self):self.assertFalse(audit(self.good,require_audio=True)['technical_pass'])
    def test_repair_format(self):
        dst=self.d/'fixed.mp4';repair(self.land,dst)
        self.assertTrue(audit(dst,2)['technical_pass'])
        with self.assertRaises(ValueError):repair(self.land,self.land)
    def test_corrupt(self):
        p=self.d/'broken.mp4';p.write_bytes(b'not a video')
        self.assertFalse(audit(p).get('technical_pass',False))
    def test_publication_gate(self):
        q=self.d/'qa.json';q.write_text(json.dumps(audit(self.good,2)))
        plan=self.d/'plan.json';plan.write_text(json.dumps({'title':'Original','description':'','tiktok_caption':'','rights_confirmed':False,'visual_reviewed':True,'ai_label_reviewed':True}))
        with self.assertRaises(ValueError):prepare(self.good,q,plan,self.d/'exports')
        p=json.loads(plan.read_text());p['rights_confirmed']=True
        with self.assertRaises(ValueError):
            plan.write_text(json.dumps(p));prepare(self.good,q,plan,self.d/'exports')
        p['youtube_policy_review']={k:True for k in REVIEW_FLAGS}
        p['youtube_policy_review'].update(original_creative_value='Original educational test',meaningful_difference_from_recent_uploads='First test',ai_disclosure_reason='Nonrealistic synthetic test',assets=[{'kind':'video','rights':'original','source_or_license':'locally generated fixture'}],youtube_ai_use='no',made_for_kids=False,recent_video_hashes=[])
        plan.write_text(json.dumps(p))
        out=prepare(self.good,q,plan,self.d/'exports')
        manifest=json.loads((out/'review-manifest.json').read_text());self.assertTrue(manifest['not_uploaded']);self.assertFalse(manifest['policy_review']['youtube_approval'])
        p['youtube_policy_review']['recent_video_hashes']=[json.loads(q.read_text())['sha256']];plan.write_text(json.dumps(p))
        with self.assertRaises(ValueError):prepare(self.good,q,plan,self.d/'exports')
        with self.assertRaises(ValueError):prepare(self.black,q,plan,self.d/'exports')
if __name__=='__main__':unittest.main()
