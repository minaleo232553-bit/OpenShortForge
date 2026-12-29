"""Build a local review bundle. No platform account access or uploads."""
import hashlib,json,argparse
from pathlib import Path
from policy_review import verify_policy
def prepare(video, report, plan, output):
    video,report,plan,output=map(Path,(video,report,plan,output))
    q=json.loads(report.read_text());p=json.loads(plan.read_text())
    with video.open('rb') as f:sha=hashlib.file_digest(f,'sha256').hexdigest()
    if not q.get('technical_pass') or q.get('sha256')!=sha:raise ValueError('Video changed or QA failed; inspect and re-run QA')
    title=p.get('title','');description=p.get('description','');caption=p.get('tiktok_caption','')
    if not title or len(title)>100:raise ValueError('Title must contain 1–100 characters')
    for k in ('rights_confirmed','visual_reviewed','ai_label_reviewed'):
        if p.get(k) is not True:raise ValueError(f'Creator must personally confirm {k}')
    policy=verify_policy(p,sha)
    output.mkdir(parents=True,exist_ok=True)
    (output/'youtube-description.txt').write_text(title+'\n\n'+description+'\n')
    (output/'tiktok-caption.txt').write_text(caption+'\n')
    (output/'review-manifest.json').write_text(json.dumps({'file':video.name,'sha256':sha,'status':'ready_for_creator_review_and_manual_upload','targets':['YouTube','TikTok'],'not_uploaded':True,'policy_review':policy},indent=2)+'\n')
    return output
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('video');p.add_argument('report');p.add_argument('plan');p.add_argument('--output',default='out/export')
    a=p.parse_args();print(prepare(a.video,a.report,a.plan,a.output))
if __name__=='__main__':main()
