# OpenShortForge

Python-powered open-source-ready starter for original vertical AI-assisted animation, editing, video QA and approved export (preview release).

An original, silent, 16-second **animated 3D concept**: an abandoned flooded lot becomes a community park.
The scene is authored in Blender's Python API, captions are rendered with Pillow and video is encoded and validated with FFmpeg. No hosted text-to-video model, music, external assets, API key or video-generator credits are required for this stylized example. Python does not magically create photorealistic Veo footage; it is a reusable animation and editing system.

## Local rendering
Dependencies: Python 3.12 (Pillow), Blender 4.3.2, FFmpeg/ffprobe, DejaVu Sans.
Run `bash render.sh` from the repository. Outputs go in ignored `out/`: PNG frames and MP4.
`python3 validate.py` verifies dimensions, frame rate, runtime, encoding and full decode. The renderer uses a fixed camera, 192 native animated frames at 12 fps and encoding to 24 fps vertical 720 × 1280. Render and inspect all major stages before publishing.

## Catch common video problems
Run:
```bash
python3 quality_check.py out/park-transformation.mp4 --duration 16
python3 -m unittest discover -s tests -v
```
The checker validates the aspect ratio, resolution, frame rate, expected duration, full decode, sampled near-black sections, likely freezes, and expected audio. It outputs JSON with a file hash and a six-frame contact sheet. Add `--require-audio` when narration is expected. An intentional still hold may need a different threshold; configure `--allowed-hold` based on the actual brief. It does not detect every visual mistake, factual or story problem; review the actual frames and audio.

To prepare platform metadata, copy `examples/publication-plan.json` to a private local file. After the creator personally approves the exact render and confirms rights/disclosure, set the three review fields accurately and run:
```bash
python3 export_kit.py out/park-transformation.mp4 out/qa-report/report.json local/publication-plan.json
```
The export gate binds results to the video hash; a changed or failed video is rejected. No network action occurs. See [CONNECTIONS.md](CONNECTIONS.md) for the planned authorized YouTube/TikTok connections and manual posting route.

## Use with ChatGPT / Codex
Clone or download the repository into an available Python/Blender-capable coding workspace. Ask your coding assistant to follow [AGENTS.md](AGENTS.md), create a new scene rather than repeat the demo, run quality checks, and deliver a private preview. No separate Python account is needed. The code is not a hosted service, and model/compute charges from a user's chosen coding agent or video model may apply.

## GitHub workflow
A manual-dispatch preview workflow is included. It is not triggered automatically and does not publish anything. Run only once after testing runner dependencies and checking the repository owner's included Actions compute/storage and budget. A private repository may incur compute/storage charges after included usage. The local render is the default. No new account, paid service, public upload or credential required. The hosted workflow has not been tested yet.
Never add credentials to source. Keep this separate from unrelated production code. Inspect the MP4 and publish only after approval and relevant platform disclosures.

## Start with a reference video link

Open [reference.html](reference.html) locally in a browser (download the file first; the GitHub source view is not the interactive page). Paste an individual YouTube, TikTok, or Instagram Reel link, optionally add your original idea and observations, choose duration, and copy the generated prompt into your coding assistant. No video is downloaded or analyzed by this page itself. Review the reference using authorized viewing or an available analysis tool and adapt high-level creative techniques into original work, not a copy.

Python users can create the same private reference brief:
```bash
python3 reference.py --url "https://www.youtube.com/shorts/abcdefghijk" --idea "An original comedy story" --seconds 20 --output out/reference-brief.json
```
(The example URL is illustrative.) The brief starts as awaiting reference review. If playback is unavailable, use creator observations or authorized supplied footage; do not infer the visuals from the title. Do not commit private briefs or original media.

## Engagement planning: hooks, retention, storytelling, comments

Use the optional creator-authored engagement plan before rendering. The planner validates the timing of the hook, curiosity loops and their delivered-payoff plan, purposeful pacing beats, stakes, turning points, emotional arc and a genuine post-payoff comment prompt with bias/fairness checks. It does not predict virality or measure dopamine. See [ENGAGEMENT.md](ENGAGEMENT.md) for an editable example and mandatory human review.

```bash
python3 engagement.py examples/park-story.json examples/park-engagement.json --output out/engagement-report.json
```

## Hooks, pacing, narration and captions
Edit the original timed script in `examples/park-story.json`, or ask your coding assistant to create a new script. Give each scene a purpose: a clear spoken/visual hook within the initial seconds, action that develops the idea, and a real payoff. The script checker rejects overlapping or invalid timestamps and hooks beginning late; it cannot guarantee audience retention.
```bash
python3 narration.py examples/park-story.json --video out/park-transformation.mp4
python3 quality_check.py out/narration/narrated.mp4 --duration 16 --require-audio --output out/narrated-qa
```
This creates a local synthesized test voice if your FFmpeg build includes Flite, WAV audio, an SRT sidecar, and a narrated MP4 with a selectable subtitle track. Flite is a **basic synthetic preview voice**, not a studio-quality natural voice. Use `--recording /path/to/your-approved-timed-voice.wav` to attach your own licensed voice recording of the script instead. Timing checks reject long paragraphs rather than cutting off speech. Use only audio/voices you have permission to use. No paid voice service is required for the local test.

Safe format repair (a new, padded 9:16 copy, not a crop that destroys the original):
```bash
python3 repair_format.py original.mp4 out/repaired.mp4
python3 quality_check.py out/repaired.mp4
```
It fixes framing/codec/frame-rate formats non-destructively but does not invent missing speech, remove content errors or guarantee engagement. Human/coding-agent visual review is still mandatory.

## Local test results (preview v0.4)
- 35 automated Python tests passed, including six reference-link and brief-generation tests. The original 29 automated tests passed (including twelve engagement-planning and six policy-review cases). The new planning cases cover a valid example and reject timing mismatch, late/mismatched hooks, unresolved loops, missing interruption, invalid turning points, early CTA, duplicate viewpoints, and missing tradeoffs. Existing tests cover: valid render, incorrect duration, landscape, corrupt video, missing required sound, sampled black/frozen footage, review/export gate and hash mismatch, non-destructive format repair, narration timing/captions, and offline voice generation.
- The reference form JavaScript passed URL and prompt-generation checks in Node.js; full browser playback and device interaction still require verification.
- Construction demo: 16.000 seconds, 720 × 1280, H.264, 24 fps, 384 frames, complete decode.
- Narrated variant: same video, 16.000 seconds of AAC audio, selectable English subtitle stream and separately exported SRT. QA passed. Peak -1.2 dBFS; mean -18.1 dBFS. Visual sample frames and timed script reviewed; naturalness/pronunciation require listening and approval.
- No paid API, no platform credentials, no remote workflow run, no account connection and no public upload. This is a local working prototype (not a hosted website or a complete video-generation service).

## Monetization safeguards
Read [MONETIZATION.md](MONETIZATION.md). Before an export kit can be created, the creator must complete the YouTube-policy review in the plan, provide rights provenance, explain original viewer value and meaningful differences from recent videos, decide AI disclosure and audience classification, and confirm an honest hook/metadata and no fake engagement. Every video still needs human review. The local gate cannot certify YouTube monetization or detect all repetitive content; the same code engine should be used to create distinct original videos, not copies.
