"""Step 3: generate caption + hashtags for each angle/script using prompt 04."""

from __future__ import annotations

import json

from pipeline.claude_client import call_json, load_prompt
from pipeline.config import OUTPUT_DIR


SLOTS = ["morning", "midday", "evening"]


def main() -> None:
    angles = json.loads((OUTPUT_DIR / "angles.json").read_text())["angles"]
    scripts = json.loads((OUTPUT_DIR / "scripts.json").read_text())
    hooks = json.loads((OUTPUT_DIR / "hooks.json").read_text())

    system = load_prompt("04_caption_hashtags.md")

    posts: list[dict] = []
    for i, angle in enumerate(angles):
        script = scripts[i] if i < len(scripts) else {}
        hook_pack = hooks[i] if i < len(hooks) else {}
        variants = hook_pack.get("variants", [])
        best = next(
            (v for v in variants if v.get("predicted_3s_retention") == "high"),
            variants[0] if variants else {"hook": hook_pack.get("original_hook", "")},
        )

        user = (
            f"<angle>\n{json.dumps(angle, indent=2)}\n</angle>\n\n"
            f"<script>\n{json.dumps(script, indent=2)}\n</script>\n\n"
            f"<best_hook>\n{json.dumps(best, indent=2)}\n</best_hook>"
        )
        post = call_json(system, user, max_tokens=1500)
        post["scheduled_slot"] = post.get("scheduled_slot") or SLOTS[i % len(SLOTS)]
        post["best_hook"] = best.get("hook", "")
        posts.append(post)
        print(f"[caption] angle {angle['id']}: {post.get('scheduled_slot')}")

    (OUTPUT_DIR / "posts.json").write_text(json.dumps(posts, indent=2, ensure_ascii=False))
    print(f"[caption] wrote {len(posts)} posts → output/posts.json")


if __name__ == "__main__":
    main()
