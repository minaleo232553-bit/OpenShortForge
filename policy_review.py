"""Conservative creator attestation gate. Not a YouTube approval or automated policy certification."""
REVIEW_FLAGS=(
    'original_content_reviewed',
    'channel_repetition_reviewed',
    'metadata_matches_content',
    'community_rules_reviewed',
    'advertiser_suitability_reviewed',
    'no_fake_engagement_or_detection_evasion',
)
VALID_RIGHTS={'original','licensed','public_domain','creator_provided_with_permission'}
def verify_policy(plan,sha):
    policy=plan.get('youtube_policy_review')
    if not isinstance(policy,dict):raise ValueError('Complete the YouTube policy review before creating the export')
    for k in REVIEW_FLAGS:
        if policy.get(k) is not True:raise ValueError(f'Creator must review {k}')
    for k in ('original_creative_value','meaningful_difference_from_recent_uploads','ai_disclosure_reason'):
        if not isinstance(policy.get(k),str) or not policy[k].strip():raise ValueError(f'Provide an actual explanation for {k}')
    assets=policy.get('assets')
    if not isinstance(assets,list) or not assets:raise ValueError('Record source/rights for all visual, audio and script assets')
    for i,asset in enumerate(assets):
        if not isinstance(asset,dict) or asset.get('rights') not in VALID_RIGHTS or not str(asset.get('kind','')).strip() or not str(asset.get('source_or_license','')).strip():raise ValueError(f'Asset {i+1} has missing or unclear rights')
    if policy.get('youtube_ai_use') not in ('yes','no'):raise ValueError('Creator must determine AI-use disclosure; see official YouTube rules')
    if type(policy.get('made_for_kids')) is not bool:raise ValueError('Creator must decide audience classification, no default')
    hashes=policy.get('recent_video_hashes')
    if not isinstance(hashes,list) or any(not isinstance(h,str) or len(h)!=64 or any(c not in '0123456789abcdef' for c in h) for h in hashes):
        raise ValueError('Provide the available SHA-256 hashes of recent videos (empty only if no comparison hashes are available)')
    if sha in hashes:raise ValueError('Exact video duplicate detected; review rather than reupload')
    return {'status':'creator_attested_policy_review','youtube_approval':False,'youtube_ai_use':policy['youtube_ai_use'],'made_for_kids':policy['made_for_kids']}
