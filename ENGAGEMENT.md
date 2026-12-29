# Creator engagement planning

Use these as creative hypotheses, not claimed brain science or a guarantee of virality. Every video needs an original story, understandable payoff and human review. The terms sometimes used by creators (including “dopamine center,” identity triggers, and the Zeigarnik effect) are not measurements available to this tool.

| Goal | Creative technique | What to plan and review |
| --- | --- | --- |
| Hooks | Curiosity gap, open loop, emotional cue, anticipation/reward | Begin with the problem or surprise in the first second; state what the audience will learn or see; make the emotion relevant. The payoff should answer that question. |
| Retention | Pattern interruption, rhythm, open-task/Zeigarnik-inspired tension, payoff timing | Mark changes in action, framing, sound or pace that convey new information. Give viewers sufficient time to understand. Close the central question inside the clip rather than holding the answer hostage for another view. |
| Storytelling | Stakes, turning points, concrete details, emotional arc | Explain what matters, how the situation changes, why those changes have consequences, and the emotion the ending earns. Vary original stories rather than swapping superficial details. |
| Comments | Constructive differing opinions, inclusive identity cues, content-bias review, authentic viewer reward | Ask a question directly related to the actual video after the payoff. Offer at least two genuinely distinct perspectives rather than fabricated polarizing claims or identity attacks. Invite discussion, not spam, fake engagement or giveaways conditioned on interactions. |

## Run the planning checks

Copy `examples/park-engagement.json` and adjust the timing and content to your own original timed narration/story. The supplied plan is a **preproduction example**: it proposes a short on-screen comment question after the reveal, which must actually be rendered, tested for legibility and reviewed before publication. It does not claim the existing video demo contains that CTA.

```bash
python3 engagement.py examples/park-story.json examples/park-engagement.json --output out/engagement-report.json
```

A plan requires:

- Hook and payoff windows, each with spoken (exact matching timed script line) or proposed visual evidence.
- Purposeful chronological pacing beats and at least one meaningful interruption. Explain the rhythm and payoff timing.
- Explicit questions opened and closed inside the clip, anchored to the main hook and payoff.
- Stakes, at least one timed turning point, distinct concrete details and an emotional arc.
- A post-payoff comment question with spoken or visual evidence, inclusive identity and viewer value, two genuinely different viewpoints, and an explicit bias/fairness note. For constructive debate, describe the real tradeoff.

The CLI rejects malformed/timing-inconsistent plans and produces a JSON planning report with a manual review checklist. It **does not** verify unrendered visuals, judge the actual quality of the story, identify all bias or deceptive language, measure brain activity, or approve monetization. A "planning_checks_passed" report is not public-post permission. Review final playback, identity/continuity, captions, actual speech and the genuine payoff, then run the separate publication review. Do not fabricate hook claims or suggest people can trick the algorithm or psychologically compel viewers.

For the next upload compare its actual retention and comments to similar videos at comparable ages. Use observed performance, not a guessed numerical viral score. If viewers leave before the reveal, try a clearer opening or move the earned payoff earlier; if the comments are superficial, ask a more meaningful question.
