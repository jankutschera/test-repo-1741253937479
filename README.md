# ADHD Founder Content Engine

Hybrid content automation pipeline for the **ADHD founder / neurodivergent entrepreneur** niche.
Daily trend research → script generation → caption + hashtag pack, ready for hand-off to a no-code
posting tool (Make.com / Buffer / Later).

## Why this niche

ADHD founders are a high-intent, high-engagement audience. Recurring viral patterns:

- **Burnout / dopamine** stories ("Why ADHD founders crash at $1M ARR")
- **Productivity stacks** ("The ADHD operating system nobody talks about")
- **Identity content** ("I built a 7-figure business with undiagnosed ADHD")
- **Anti-advice** ("Stop trying to be a neurotypical founder")
- **Systems > willpower** ("5 systems every ADHD founder needs")

## Architecture

```
                         ┌──────────────────────────────┐
                         │  config/niche.yaml           │
                         │  (subreddits, keywords)      │
                         └──────────────┬───────────────┘
                                        │
        ┌───────────────────┬───────────┴───────────┬─────────────────┐
        ▼                   ▼                       ▼                 ▼
  scrapers/reddit.py   scrapers/tiktok.py     scrapers/ig.py    (extend)
  (free, public JSON)  (Apify, paid)          (Apify, paid)
        └───────────────────┴───────────┬───────────┴─────────────────┘
                                        ▼
                        pipeline/validate_niche.py
                        ├─ aggregates raw posts
                        ├─ calls Claude (Sonnet 4.6) with prompt 01
                        └─ outputs top-5 content angles → output/angles.json
                                        │
                                        ▼
                        pipeline/generate_scripts.py
                        ├─ for each angle, calls Claude with prompts 02 + 03
                        └─ outputs scripts + hooks → output/scripts.json
                                        │
                                        ▼
                        pipeline/captions.py
                        ├─ calls Claude with caption prompt
                        └─ outputs captions + hashtags → output/posts.json
                                        │
                                        ▼
                        webhook → Make.com / n8n / Buffer
                        (visual generation + video assembly + posting)
```

Code owns the **research and writing**. No-code owns the **media and scheduling** — the parts that
need many third-party integrations and benefit from a visual editor.

## Quickstart

```bash
cp .env.example .env
# Fill in ANTHROPIC_API_KEY (required) and APIFY_TOKEN (optional, for IG/TikTok)

pip install -r requirements.txt

# 1. Pull trending posts and identify the 5 highest-demand angles
python -m pipeline.validate_niche

# 2. Generate scripts for those angles
python -m pipeline.generate_scripts

# 3. Generate captions + hashtags
python -m pipeline.captions

# 4. Push the queue to Make.com (set MAKE_WEBHOOK_URL in .env)
python -m pipeline.dispatch
```

Run as a daily cron (or GitHub Actions schedule) to keep the queue full.

## Project layout

| Path | Purpose |
|---|---|
| `prompts/` | The four core prompts, adapted for ADHD founders |
| `config/niche.yaml` | Subreddits, keywords, post counts, brand voice |
| `scrapers/` | One module per platform, each returns a normalized list of `Post` dicts |
| `pipeline/` | Claude calls + orchestration |
| `output/` | Generated artifacts (gitignored) |
| `make/` | Sample Make.com blueprint for the no-code half |

## Cost notes

- **Claude API** (Sonnet 4.6): ~$0.05–0.15 per full daily run with prompt caching enabled.
- **Reddit**: free, public JSON endpoints with a polite User-Agent.
- **TikTok / IG**: Apify actors, ~$0.30–1.00 per run depending on volume. Optional.
- **Image / video gen**: handled on the Make.com side (Flux, ElevenLabs, HeyGen, Submagic).

## Status

This branch sets up the **research + writing** half end-to-end against Reddit. TikTok and Instagram
scrapers are stubbed (Apify), and the visual generation + posting live in the Make.com blueprint
(`make/blueprint.json`, sample for now).
