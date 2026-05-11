# ADHD Founder Content Engine

Fully Python-owned content automation pipeline for the **ADHD founder /
neurodivergent entrepreneur** niche. Daily trend research → script generation →
voiceover + visuals → MP4 → scheduled into our self-hosted **Postiz** instance.

## Why this niche

ADHD founders are a high-intent, high-engagement audience. Recurring viral patterns:

- **Burnout / dopamine** stories ("Why ADHD founders crash at $1M ARR")
- **Productivity stacks** ("The ADHD operating system nobody talks about")
- **Identity content** ("I built a 7-figure business with undiagnosed ADHD")
- **Anti-advice** ("Stop trying to be a neurotypical founder")
- **Systems > willpower** ("5 systems every ADHD founder needs")

## Architecture

```
            ┌───────────────────────┐
            │ config/niche.yaml     │
            └───────────┬───────────┘
                        │
   scrapers/reddit.py   │   scrapers/tiktok.py     scrapers/instagram.py
   (public JSON)        │   (Apify, optional)      (Apify, optional)
                        ▼
            pipeline/validate_niche.py    →  output/angles.json
                        ▼
            pipeline/generate_scripts.py  →  output/scripts.json + hooks.json
                        ▼
            pipeline/captions.py          →  output/posts.json
                        ▼
            pipeline/render.py            →  output/media/post_<id>.mp4
            ├─ Replicate (Flux) per script segment, seeded for consistency
            ├─ ElevenLabs TTS (one fixed narrator voice)
            └─ ffmpeg assemble (images + on-screen text + audio)
                        ▼
            pipeline/dispatch.py          →  Postiz scheduled posts
            ├─ POST /public/v1/upload
            ├─ slot (morning/midday/evening) → tomorrow @ HH:MM local
            └─ POST /public/v1/posts per integration
```

Everything is owned in code. Postiz is just the scheduling target.

## Quickstart

```bash
cp .env.example .env
# Fill: ANTHROPIC_API_KEY, REPLICATE_API_TOKEN, ELEVENLABS_API_KEY,
#       POSTIZ_API_URL, POSTIZ_API_KEY  (APIFY_TOKEN optional)

pip install -r requirements.txt
# Also requires ffmpeg on PATH: `apt install ffmpeg` or `brew install ffmpeg`

# 0. Once: paste your Postiz integration IDs into config/niche.yaml → postiz.integrations
python -m pipeline.postiz_client   # lists your connected integrations

# 1. Trend research → top 5 angles
python -m pipeline.validate_niche

# 2. Scripts + 5 hook variants per angle
python -m pipeline.generate_scripts

# 3. Captions + hashtags + slot assignment
python -m pipeline.captions

# 4. Visuals: Flux images per segment + ElevenLabs voiceover + ffmpeg MP4
python -m pipeline.render

# 5. Dispatch — DRY RUN by default, prints the plan
python -m pipeline.dispatch
python -m pipeline.dispatch --live    # actually schedule into Postiz
```

Wire as a daily cron to keep tomorrow's queue full.

## Project layout

| Path | Purpose |
|---|---|
| `prompts/` | Four core prompts, voiced for ADHD founders |
| `config/niche.yaml` | Subreddits, brand voice, visuals, schedule, Postiz integration IDs |
| `scrapers/` | Reddit (free) + TikTok/Instagram (Apify, optional) |
| `pipeline/validate_niche, generate_scripts, captions` | Claude-driven writing |
| `pipeline/render` | Flux + ElevenLabs + ffmpeg → MP4 |
| `pipeline/dispatch` | Upload to Postiz + schedule |
| `pipeline/postiz_client, replicate_client, elevenlabs_client, video_assemble, scheduling` | Service wrappers |
| `postiz/` | Notes on the Postiz hand-off and required setup |
| `output/` | Generated artifacts (gitignored) |

## Cost notes (per full daily run, 5 posts)

- **Claude** (Sonnet 4.6, with prompt caching): ~$0.05–0.15
- **Replicate** (Flux 1.1 Pro): ~$0.04 per image × 4 segments × 5 posts ≈ $0.80
  (swap to `flux-schnell` for ~$0.02 total during testing)
- **ElevenLabs** (Turbo v2.5): ~$0.001 per 1k chars × ~500 chars × 5 ≈ $0.003
- **Apify** (optional, TikTok+IG): ~$0.20
- **Postiz**: self-hosted, free

~$1 / day, ~$30 / month at 5 posts/day.

## Status

Pipeline is end-to-end. Things still to do before going live:
- Paste Postiz integration IDs into `config/niche.yaml`
- Pick + test a single ElevenLabs voice ID
- One full DRY RUN to inspect the rendered MP4 and the schedule plan
- First `--live` run during a window you can monitor
