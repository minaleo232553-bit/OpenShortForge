"""Create a private, original-video planning brief from a public reference link.

No network calls, media downloads, transcript scraping, or claimed analysis.
The coding assistant or creator must review the public reference lawfully.
"""
import argparse
import json
import re
from pathlib import Path
from urllib.parse import urlsplit, parse_qs

YT_ID = re.compile(r"[A-Za-z0-9_-]{11}\Z")
TT_ID = re.compile(r"[0-9]{8,24}\Z")
NAME = re.compile(r"[A-Za-z0-9._-]+\Z")
IG_ID = re.compile(r"[A-Za-z0-9_-]{5,64}\Z")


def normalize_reference(raw):
    """Accept individual public video URLs; remove tracking/query fragments."""
    if not isinstance(raw, str) or not raw.strip() or len(raw) > 2048:
        raise ValueError("Enter one valid public video link.")
    if any(ord(c) < 32 for c in raw) or "\\" in raw:
        raise ValueError("Invalid characters in URL.")
    try:
        u = urlsplit(raw.strip())
        if u.scheme != "https" or u.username is not None or u.password is not None or u.port is not None:
            raise ValueError("Use an HTTPS public video link without credentials or ports.")
    except ValueError as exc:
        raise ValueError("Invalid or unsupported video URL.") from exc
    host = (u.hostname or "").lower()
    parts = u.path.strip("/").split("/")
    if host in {"youtube.com", "www.youtube.com", "m.youtube.com", "youtu.be"}:
        video_id = ""
        if host == "youtu.be" and len(parts) == 1:
            video_id = parts[0]
        elif host != "youtu.be" and parts == ["watch"]:
            values = parse_qs(u.query).get("v", [])
            video_id = values[0] if len(values) == 1 else ""
        elif host != "youtu.be" and len(parts) == 2 and parts[0] in {"shorts", "live", "embed"}:
            video_id = parts[1]
        if YT_ID.fullmatch(video_id):
            return "YouTube", f"https://www.youtube.com/watch?v={video_id}"
    if host in {"tiktok.com", "www.tiktok.com", "m.tiktok.com"}:
        if len(parts) == 3 and parts[0].startswith("@") and NAME.fullmatch(parts[0][1:]) and parts[1] == "video" and TT_ID.fullmatch(parts[2]):
            return "TikTok", f"https://www.tiktok.com/{parts[0]}/video/{parts[2]}"
        if len(parts) == 2 and parts[0] == "t" and NAME.fullmatch(parts[1]):
            return "TikTok", f"https://www.tiktok.com/t/{parts[1]}/"
    if host in {"vm.tiktok.com", "vt.tiktok.com"} and len(parts) == 1 and NAME.fullmatch(parts[0]):
        return "TikTok", f"https://{host}/{parts[0]}/"
    if host in {"instagram.com", "www.instagram.com"} and len(parts) == 2 and parts[0] in {"reel", "reels"} and IG_ID.fullmatch(parts[1]):
        return "Instagram", f"https://www.instagram.com/reel/{parts[1]}/"
    raise ValueError("Provide an individual YouTube, TikTok, or Instagram Reel link, not a channel or arbitrary website.")


def make_brief(url, idea="", observations="", seconds=30):
    platform, link = normalize_reference(url)
    if isinstance(seconds, bool) or not isinstance(seconds, int) or not 5 <= seconds <= 180:
        raise ValueError("Duration must be an integer from 5 to 180 seconds.")
    if not all(isinstance(v, str) and len(v) <= 4000 for v in (idea, observations)):
        raise ValueError("Idea and observations must be text up to 4,000 characters each.")
    idea, observations = idea.strip(), observations.strip()
    prompt = f"""Use OpenShortForge to plan an original {seconds}-second 9:16 video.
Reference ({platform}): {link}
New subject or concept: {idea or 'Propose an original subject that suits the reference format.'}
Creator's observations: {observations or 'None supplied yet.'}

First establish what can actually be observed using authorized viewing or official analysis tools. If only metadata is available, label it as metadata; do not claim to have watched or heard the video. If access fails, ask for creator observations or authorized footage instead of scraping or downloading.

Break down high-level creative techniques: first-second hook, curiosity gap and eventual payoff, pacing and pattern changes, visual genre/framing/shot rhythm, voiceover delivery (not voice identity), stakes, turning point, ending and a meaningful comment question. Separate observations from inferences. Then propose a materially different original subject, scenes, script, characters, visuals, editing and ending. No copying distinctive scenes, dialogue, music, clips, branding or identities; use original or rights-cleared assets. Do not reproduce protected music or fetch it from the link. Use the engagement planner and monetization review; render a private preview, inspect actual playback and QA, and wait for approval before posting. Do not promise views or monetization."""
    return {
        "status": "awaiting_reference_review",
        "platform": platform,
        "reference_url": link,
        "target_duration_seconds": seconds,
        "original_subject": idea,
        "creator_observations": observations,
        "reference_reviewed": False,
        "prompt": prompt,
        "privacy": "Keep this brief private; it may contain unpublished ideas.",
    }


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--url", required=True, help="Public video reference URL")
    parser.add_argument("--idea", default="", help="Original subject or concept")
    parser.add_argument("--observations", default="", help="High-level creative observations, not a transcript")
    parser.add_argument("--seconds", type=int, default=30)
    parser.add_argument("--output", type=Path, help="Private output JSON path, e.g. out/reference-brief.json")
    args = parser.parse_args(argv)
    try:
        brief = make_brief(args.url, args.idea, args.observations, args.seconds)
    except ValueError as exc:
        parser.error(str(exc))
    result = json.dumps(brief, ensure_ascii=False, indent=2)
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(result+"\n", encoding="utf-8")
    print(result)


if __name__ == "__main__":
    main()
