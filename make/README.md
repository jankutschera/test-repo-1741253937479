# Make.com / n8n half of the pipeline

The Python side ends with `pipeline/dispatch.py` POSTing a JSON payload to a
webhook. From there, the no-code side handles everything visual and scheduled.

## Recommended scenario (Make.com)

```
[Webhook: Custom webhook]
  └─ payload: { niche, items: [ { angle, script, hook_pack, post } ] }

[Iterator] over items[]

  ├─ [Replicate / Flux Pro]  generate 3–4 vertical 1080×1920 images
  │    prompt = item.script.script[*].visual_direction + brand style ref
  │    seed = hash(item.angle.id) for character consistency
  │
  ├─ [ElevenLabs] TTS for item.script.script[*].voiceover
  │    voice = same voice ID always (consistent narrator)
  │
  ├─ [Submagic / Captions.ai / Creatomate]
  │    assemble images + voiceover + captions → mp4
  │
  ├─ [Google Drive] upload the mp4 (archive)
  │
  └─ [Buffer / Later / Meta Graph API]
       schedule for item.post.scheduled_slot
       caption = item.post.caption + "\n\n" + join(hashtags)
       alt_text = item.post.alt_text
```

## Notes on visual consistency

- Lock the LLM-generated art to one style with a reference image + always
  pass the same negative prompt and seed range.
- Or: generate one character LoRA on Replicate / Civitai once, reuse forever.
- Keep on-screen text styling identical (same font, same color, same
  vertical position) — this becomes your visual signature.

## blueprint.json

A real Make.com blueprint export will go here once the visual pipeline
is finalised. For now this folder is intentionally a placeholder so the
contract between code and no-code is documented.
