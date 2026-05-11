# Postiz hand-off

The Python pipeline ends with `pipeline/dispatch.py` calling your **self-hosted
Postiz** instance's public API:

1. uploads the rendered MP4 (from `pipeline/render.py`) via `POST /public/v1/upload`
2. creates a scheduled post via `POST /public/v1/posts`, one per slot, with the
   integration ID of the target channel and a slot-mapped datetime

## What needs to exist in Postiz first

- A Postiz instance reachable from where you run the pipeline (`POSTIZ_API_URL`).
- A Postiz **API key** (Settings → Public API). Set as `POSTIZ_API_KEY` in `.env`.
- Each social channel already connected as an **integration** in Postiz
  (Instagram, TikTok, X, LinkedIn, …). Note the integration IDs and paste them
  into `config/niche.yaml → postiz.integrations`.

You can list them via:

```bash
curl -H "Authorization: $POSTIZ_API_KEY" $POSTIZ_API_URL/public/v1/integrations
```

## Schedule contract

`config/niche.yaml → schedule` defines:

- `timezone` — IANA name (e.g. `Europe/Berlin`)
- `slots.morning|midday|evening` — `HH:MM` local time

`pipeline/dispatch.py` maps each post's `scheduled_slot` to **tomorrow** at the
configured local time (so a daily cron run fills tomorrow's queue).

## Safety

`dispatch.py` is **dry-run by default** — it prints what it would post.
Pass `--live` to actually create scheduled posts in Postiz.

## Why not Make.com

We own the pipeline end-to-end: rendering happens in Python, scheduling in
Postiz (self-hosted, no vendor lock-in, no per-operation pricing).
