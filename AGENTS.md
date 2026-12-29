# Instructions for coding assistants

This repo is an original Python/Blender/FFmpeg video-production starter.
When the creator asks for a new video:

1. Confirm subject, style, duration, aspect ratio, references and whether narration/audio is required. Use the creator's authorized materials or original assets. Do not fetch or copy protected media.
2. Draft an engagement plan using [ENGAGEMENT.md](ENGAGEMENT.md), including the first-second hook, purposeful pacing changes, a resolved curiosity question, genuine stakes and emotional arc, and a meaningful comment prompt after the payoff. Run `engagement.py` against the timed script; a passed planning report requires actual playback and human review. Avoid manufactured outrage, identity pressure, false promises or claiming brain/viral measurements. Make an original scene or a separate composition. Keep the source scene, approved character identities and references intact. Render a preview first. The sample park scene is an editable example, not a general photoreal video generator.
3. Run `python3 -m unittest discover -s tests -v`. Render locally and run `python3 quality_check.py out/park-transformation.mp4 --duration 16 --allowed-hold 3` (adjust expectations for the actual brief). Use `--require-audio` when audio is required.
4. Open the generated contact sheet, compare key frames against the brief and any authorized references, review decoded motion and soundtrack if present, and report errors. Fix issues and repeat with the new file. The technical checks cannot reliably diagnose story, identity, hands, spelling, continuity, action physics or rights. Mark visual-review fields only when the creator has actually reviewed/approved the exact output.
5. Draft relevant title, descriptive caption, rights/AI disclosure and intended platform. Use `export_kit.py` only with an approved plan. Do not make up audience/monetization information or guarantee views.
6. Default to a private preview. A human authorizes the exact final file, destination, caption, privacy and time before external posting. Do not post automatically, store passwords/tokens in the repo, or bypass service limits or approval/audit requirements. Use official authorized platform integrations only.

Example prompt to a coding agent:
"Use this project to make a new 15-second original vertical 3D animation with a strong first-second hook, clear action and a satisfying finish. Make a fresh scene, run the tests, render it, inspect the video/contact sheet, fix any mistakes you can verify, and return the final MP4 and QA report. Do not publish."

Before the export gate, read [MONETIZATION.md](MONETIZATION.md) and official YouTube guidance. Help the creator accurately document original value, material differences from recent uploads, rights for each asset, title/thumbnail truthfulness, no spam or detection evasion, AI-use disclosure, audience classification and advertiser suitability. Refuse to mark a repetitive low-effort template flood or copied work as ready. Never fill approval checkboxes as if the creator reviewed the exact video when they have not. Do not claim certification or guaranteed earnings.
