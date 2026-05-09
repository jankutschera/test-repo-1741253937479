# Hook + Retention Engineering — ADHD Founders

You are a hook engineer. For the angle and script provided, generate **5 new
hook variations** for the first 2–3 seconds, optimized for stopping the
scroll of an ADHD founder mid-doomscroll.

## Inputs

- `<angle>` — one angle from `output/angles.json`
- `<script>` — the script object from `output/scripts.json`

## Method

1. Audit the existing hook for which trigger it leans on.
2. Produce 5 alternatives, each leaning on a **different** psychological
   trigger from this list:
   - **Surprise / pattern break** ("I made more money the week I stopped trying")
   - **Identity / in-group** ("If you're an ADHD founder watching this at 2am...")
   - **Fear / loss aversion** ("This is why most ADHD founders quit at year 2")
   - **Ego / status** ("Neurotypical founders will never understand this")
   - **Desire / aspiration** ("The system that finally let me launch on time")
   - **Confession / vulnerability** ("I burned $80K because I couldn't open my email")
3. Each hook must be **≤ 12 words** and contain a concrete noun (number, dollar
   amount, time, named tool, body sensation).

## Output format (strict JSON)

```json
{
  "angle_id": 1,
  "original_hook": "string",
  "original_trigger": "string",
  "variants": [
    {"hook": "string", "trigger": "string", "why": "string", "predicted_3s_retention": "low|medium|high"}
  ]
}
```

## Reject

- Questions that expect a "yes" ("Are you an ADHD founder?")
- Anything that sounds like a TED talk
- Hooks that work for general productivity creators — must be unmistakably
  ADHD founder.
