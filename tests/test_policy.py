import copy,unittest,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from policy_review import verify_policy,REVIEW_FLAGS
class PolicyTests(unittest.TestCase):
    def setUp(self):
        self.sha='0'*64
        self.plan={'youtube_policy_review':dict.fromkeys(REVIEW_FLAGS,True)}
        self.review=self.plan['youtube_policy_review']
        self.review.update(original_creative_value='Original tutorial',meaningful_difference_from_recent_uploads='New topic and distinct explanation',ai_disclosure_reason='Clearly nonrealistic animation',assets=[{'kind':'script','rights':'original','source_or_license':'creator wrote it'}],youtube_ai_use='no',made_for_kids=False,recent_video_hashes=[])
    def test_valid_review_is_not_youtube_approval(self):
        self.assertFalse(verify_policy(self.plan,self.sha)['youtube_approval'])
    def test_duplicate_rejected(self):
        self.review['recent_video_hashes']=[self.sha]
        with self.assertRaises(ValueError):verify_policy(self.plan,self.sha)
    def test_missing_rights_rejected(self):
        self.review['assets'][0]['rights']='unknown'
        with self.assertRaises(ValueError):verify_policy(self.plan,self.sha)
    def test_disclosure_unresolved_rejected(self):
        self.review['youtube_ai_use']=None
        with self.assertRaises(ValueError):verify_policy(self.plan,self.sha)
    def test_blank_creative_value_rejected(self):
        self.review['meaningful_difference_from_recent_uploads']=' '
        with self.assertRaises(ValueError):verify_policy(self.plan,self.sha)
    def test_unreviewed_spam_or_metadata_rejected(self):
        self.review['no_fake_engagement_or_detection_evasion']=False
        with self.assertRaises(ValueError):verify_policy(self.plan,self.sha)
if __name__=='__main__':unittest.main()
