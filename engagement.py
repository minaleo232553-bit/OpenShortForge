"""Validate a creator-authored engagement/storyboard plan against a timed Short script.

Only checks the structure and timing of the plan. It does not predict views,
infer brain activity, verify visual truth, or certify platform compliance.
"""
from pathlib import Path
import argparse
import json
import math
import sys

from narration import load_script


class PlanError(ValueError):
    pass


def require(condition, message):
    if not condition:
        raise PlanError(message)


def item(obj, key, kind, label):
    require(isinstance(obj, dict) and isinstance(obj.get(key), kind), f"{label}.{key} must be {kind.__name__}")
    return obj[key]


def note(obj, key, label):
    value = item(obj, key, str, label)
    require(bool(value.strip()), f"{label}.{key} must not be blank")
    return value.strip()


def number(obj, key, label):
    value = obj.get(key) if isinstance(obj, dict) else None
    require(type(value) in (int, float) and math.isfinite(value), f"{label}.{key} must be a finite number")
    return float(value)


def span(obj, duration, label):
    start = number(obj, "start", label)
    end = number(obj, "end", label)
    require(0 <= start < end <= duration, f"{label} must be inside the video with start < end")
    return start, end


def text_list(obj, key, label, minimum=1):
    values = item(obj, key, list, label)
    require(len(values) >= minimum and all(isinstance(x, str) and x.strip() for x in values), f"{label}.{key} needs at least {minimum} nonblank entries")
    require(len({x.strip().casefold() for x in values}) == len(values), f"{label}.{key} needs distinct entries")
    return values


def anchor(obj, duration, label, script):
    start, end = span(obj, duration, label)
    medium = note(obj, "medium", label)
    require(medium in {"spoken", "visual"}, f"{label}.medium must be spoken or visual")
    evidence = note(obj, "evidence", label)
    if medium == "spoken":
        require(any(
            s["text"].rstrip().casefold() == evidence.casefold()
            and float(s["start"]) >= start - 0.001
            and float(s["end"]) <= end + 0.001
            for s in script["segments"]
        ), f"{label}.evidence must quote an actual whole script segment inside that span")
    return start, end


def check_plan(script, plan):
    """Return an honest planning-only report or raise PlanError."""
    require(isinstance(plan, dict), "Plan must be a JSON object")
    require(isinstance(script, dict), "Script must be a JSON object")
    duration = number(plan, "duration", "plan")
    script_duration = script.get("duration")
    require(type(script_duration) in (int, float) and 0 < script_duration <= 180, "Invalid script duration")
    require(abs(duration - script_duration) < 0.001, "Plan and script durations must match")
    segments = item(script, "segments", list, "script")
    require(bool(segments), "Script requires timed segments")
    prior_end = 0
    for i, segment in enumerate(segments, 1):
        start, end = span(segment, duration, f"script.segment[{i}]")
        require(start >= prior_end, "Script segments overlap")
        note(segment, "text", f"script.segment[{i}]")
        prior_end = end
    require(float(segments[0]["start"]) <= 1, "First script segment must start within the first second")

    hook = item(plan, "hook", dict, "plan")
    hook_start, hook_end = anchor(hook, duration, "hook", script)
    require(hook_start <= 1, "Hook must start within the first second")
    for field in ("curiosity_question", "promise", "emotion", "viewer_reward"):
        note(hook, field, "hook")
    require(hook["curiosity_question"].endswith("?"), "Hook curiosity_question must be phrased as a question")

    payoff = item(plan, "payoff", dict, "plan")
    payoff_start, payoff_end = anchor(payoff, duration, "payoff", script)
    require(payoff_start >= hook_end, "Payoff must occur after the initial hook")
    answer = note(payoff, "answer", "payoff")
    require(answer != hook["curiosity_question"], "Payoff must answer, not merely repeat the question")

    retention = item(plan, "retention", dict, "plan")
    note(retention, "rhythm", "retention")
    note(retention, "payoff_timing_reason", "retention")
    beats = item(retention, "beats", list, "retention")
    require(len(beats) >= 3, "Plan at least three purposeful pacing beats")
    previous = -1
    interruption = False
    beat_types = {"hook", "progress", "interruption", "turning_point", "payoff", "cta"}
    for i, beat in enumerate(beats, 1):
        label = f"retention.beats[{i}]"
        t = number(beat, "time", label)
        require(previous < t < duration, f"{label}.time must increase and remain inside the video")
        previous = t
        kind = note(beat, "kind", label)
        require(kind in beat_types, f"{label}.kind is not a supported beat")
        note(beat, "action", label)
        note(beat, "viewer_value", label)
        interruption |= kind == "interruption"
    require(beats[0]["kind"] == "hook" and abs(beats[0]["time"] - hook_start) <= .001, "First pacing beat must match hook timing")
    require(interruption, "Include a purposeful pattern interruption")
    require(any(b["kind"] == "payoff" and payoff_start <= b["time"] <= payoff_end for b in beats), "Include a beat during the actual payoff")

    loops = item(retention, "open_loops", list, "retention")
    require(bool(loops), "Include at least one curiosity loop")
    seen = set()
    closes_hook = False
    for i, loop in enumerate(loops, 1):
        label = f"retention.open_loops[{i}]"
        question = note(loop, "question", label)
        require(question.endswith("?") and question.casefold() not in seen, f"{label}: each loop needs a distinct question")
        seen.add(question.casefold())
        opened = number(loop, "opens_at", label)
        closed = number(loop, "closes_at", label)
        require(0 <= opened < closed <= duration, f"{label}: close every promised loop within the video")
        note(loop, "resolution", label)
        require(loop["resolution"].casefold() != question.casefold(), f"{label}: resolution cannot just repeat the question")
        if question.casefold() == hook["curiosity_question"].casefold():
            require(hook_start <= opened <= hook_end and payoff_start <= closed <= payoff_end,
                    "Main hook loop must open during hook and close during payoff")
            closes_hook = True
    require(closes_hook, "Explicitly close the main curiosity hook")

    story = item(plan, "story", dict, "plan")
    note(story, "stakes", "story")
    text_list(story, "details", "story", 2)
    points = item(story, "turning_points", list, "story")
    require(bool(points), "Story needs at least one turning point")
    previous = hook_end - .001
    for i, point in enumerate(points, 1):
        label = f"story.turning_points[{i}]"
        time = number(point, "time", label)
        require(hook_end <= time < payoff_start and time > previous, f"{label} must occur after the hook, before payoff, in order")
        note(point, "change", label)
        note(point, "consequence", label)
        previous = time
    arc = text_list(story, "emotional_arc", "story", 2)
    require(len(arc) >= 2, "Describe how the emotion develops, not just its label")

    comments = item(plan, "comments", dict, "plan")
    prompt_start, prompt_end = anchor(comments, duration, "comments", script)
    require(payoff_end <= prompt_start, "Comment prompt must follow the delivered payoff")
    require(any(b["kind"] == "cta" and prompt_start <= b["time"] < prompt_end for b in beats), "Include a pacing beat during the comment CTA")
    question = note(comments, "question", "comments")
    require(question.endswith("?"), "Comment prompt must be a real question")
    require(question.casefold() in comments["evidence"].casefold(), "CTA evidence must contain the comment question")
    mode = note(comments, "mode", "comments")
    require(mode in {"open_question", "constructive_debate"}, "Use an open question or constructive debate")
    note(comments, "inclusive_identity", "comments")
    note(comments, "viewer_value", "comments")
    text_list(comments, "perspectives", "comments", 2)
    note(comments, "bias_check", "comments")
    note(comments, "fairness_review", "comments")
    if mode == "constructive_debate":
        note(comments, "tradeoff", "comments")

    # These are review prompts, never silently attested or converted into approval.
    return {
        "status": "planning_checks_passed",
        "duration_seconds": duration,
        "hook_start": hook_start,
        "payoff_start": payoff_start,
        "payoff_end": payoff_end,
        "comment_prompt_start": prompt_start,
        "planned_beats": len(beats),
        "closed_curiosity_loops": len(loops),
        "turning_points": len(points),
        "hook_answer": answer,
        "comment_question": question,
        "manual_review_required": [
            "Inspect the render: is the hook visibly understandable and the promised payoff actually delivered?",
            "Listen to the voiceover, verify timing, and inspect each pattern change for clarity rather than needless cuts.",
            "Review emotional cues and stakes: no fabricated consequences, fear, manipulation or targeted identity pressure.",
            "Ensure comment perspectives represent honest alternatives without manufactured outrage, bait or biased framing.",
            "Verify original content, truthful metadata and rights under the separate publication-review gate.",
        ],
        "limitation": "A structurally sound plan is not evidence of actual audience retention, dopamine activity, comments, reach or monetization.",
    }


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("script", help="Timed narration JSON")
    p.add_argument("plan", help="Creator-authored engagement plan JSON")
    p.add_argument("--output", help="Optional path to JSON planning-check report")
    args = p.parse_args(argv)
    try:
        script = load_script(args.script)
        plan = json.loads(Path(args.plan).read_text(encoding="utf-8"))
        report = check_plan(script, plan)
        if args.output:
            target = Path(args.output)
            require(target.resolve() not in {Path(args.script).resolve(), Path(args.plan).resolve()}, "Do not overwrite the input")
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    except (ValueError, TypeError, KeyError, OSError, AttributeError) as exc:
        print(f"Engagement plan rejected: {exc}", file=sys.stderr)
        return 1
    result = json.dumps(report, indent=2, ensure_ascii=False) + "\n"
    print(result, end="")
    return 0


if __name__ == "__main__":
    sys.exit(main())
