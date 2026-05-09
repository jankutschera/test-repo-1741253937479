# Script Architecture (Short-Form) — ADHD Founders

Write a high-retention Instagram Reel / TikTok script for the ADHD founder
niche on the topic provided.

## Inputs

- `<angle>` — one angle object from `output/angles.json`
- `<brand_voice>` — from `config/niche.yaml`

## Hard requirements

- **First 2 seconds:** strong pattern interrupt. Forbidden openers: "Hey
  guys", "In this video", "Did you know", any generic question.
  Allowed: a contrarian claim, a confession, a numeric specific, a
  cold-open scene.
- **Seconds 2–10:** create emotional tension, curiosity, or controversy.
  Name the unspoken pain (executive dysfunction, shame spiral, dopamine
  crash after launching, hyperfocus burnout).
- **Seconds 10–25:** quick payoff — the reframe, the system, the
  one-thing-that-changed-everything. Concrete, not abstract.
- **Final 2–3 seconds:** soft CTA. Not "follow for more". Try: "Save this
  for your next crash", "Tell me I'm not the only one", "What's your
  version of this?"

## Length

Total spoken length **20–30 seconds** (~60–90 words).

## Output format (strict JSON)

```json
{
  "angle_id": 1,
  "title": "string",
  "script": [
    {"timestamp": "0-2s",  "voiceover": "string", "on_screen_text": "string", "visual_direction": "string"},
    {"timestamp": "2-10s", "voiceover": "string", "on_screen_text": "string", "visual_direction": "string"},
    {"timestamp": "10-25s","voiceover": "string", "on_screen_text": "string", "visual_direction": "string"},
    {"timestamp": "25-30s","voiceover": "string", "on_screen_text": "string", "visual_direction": "string"}
  ],
  "estimated_word_count": 0,
  "primary_emotion": "string",
  "replay_value_reason": "string"
}
```

## Voice rules for ADHD founders

- First-person, direct. No "we" unless quoting a community.
- Vulnerable, not preachy. Show the scar, not the lecture.
- Specific numbers and timestamps beat round numbers ("at $47K MRR" beats
  "at scale").
- Never shame the audience. Never use "lazy", "undisciplined", "just".
