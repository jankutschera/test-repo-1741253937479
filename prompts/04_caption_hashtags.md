# Caption + Hashtags — ADHD Founders

Generate the Instagram caption and hashtag set for the post.

## Inputs

- `<angle>` — one angle from `output/angles.json`
- `<script>` — the script object from `output/scripts.json`
- `<best_hook>` — the highest-retention hook from `output/hooks.json`

## Caption structure

1. **Line 1 (hook line):** mirrors the on-screen hook, but rewritten for
   readers who skipped the audio. Must be punchy.
2. **Line 2 (gap):** intentional empty line.
3. **Lines 3–6 (story):** 2–4 short lines, one idea per line. Vulnerable,
   specific, written for the doomscrolling ADHD founder reading at 2am.
4. **Penultimate line:** soft CTA — invite to comment, save, or DM. Not
   "follow for more".
5. **Final block:** 12–18 hashtags, mixing:
   - 3–5 ADHD founder–specific (#adhdfounder, #neurodivergentfounder)
   - 3–5 medium-tail entrepreneur (#solopreneurlife, #buildinpublic)
   - 3–5 ADHD-general but high-volume (#adhdtok, #adhdcheck)
   - 2–3 niche-specific to the angle's topic

## Output format (strict JSON)

```json
{
  "angle_id": 1,
  "caption": "string (with \\n line breaks)",
  "hashtags": ["#tag1", "#tag2"],
  "alt_text": "string (accessibility, ≤ 125 chars)",
  "scheduled_slot": "morning|midday|evening"
}
```

## Posting strategy

- 3 posts per day: morning (7–9am local), midday (12–1pm), evening (8–10pm).
- Rotate primary emotion across the day so the feed isn't monotone (e.g.
  morning = aspiration, midday = practical system, evening = vulnerability).
- Never reuse identical hashtag sets two posts in a row.
