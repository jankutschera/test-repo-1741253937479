"""Step 2: for each angle, generate a script (prompt 02) and 5 hook variants (prompt 03)."""

from __future__ import annotations

import json

from pipeline.claude_client import call_json, load_prompt
from pipeline.config import OUTPUT_DIR, load_config


def main() -> None:
    cfg = load_config()
    angles = json.loads((OUTPUT_DIR / "angles.json").read_text())["angles"]

    script_system = load_prompt("02_script_architecture.md")
    hook_system = load_prompt("03_hook_retention.md")

    scripts: list[dict] = []
    hooks: list[dict] = []

    for angle in angles:
        print(f"[script] angle {angle['id']}: {angle['title']}")
        script_user = (
            f"<brand_voice>\n{json.dumps(cfg['brand_voice'], indent=2)}\n</brand_voice>\n\n"
            f"<angle>\n{json.dumps(angle, indent=2)}\n</angle>"
        )
        script = call_json(script_system, script_user, max_tokens=2000)
        scripts.append(script)

        hook_user = (
            f"<angle>\n{json.dumps(angle, indent=2)}\n</angle>\n\n"
            f"<script>\n{json.dumps(script, indent=2)}\n</script>"
        )
        hook_pack = call_json(hook_system, hook_user, max_tokens=1500)
        hooks.append(hook_pack)

    (OUTPUT_DIR / "scripts.json").write_text(json.dumps(scripts, indent=2, ensure_ascii=False))
    (OUTPUT_DIR / "hooks.json").write_text(json.dumps(hooks, indent=2, ensure_ascii=False))
    print(f"[script] wrote {len(scripts)} scripts and {len(hooks)} hook packs → output/")


if __name__ == "__main__":
    main()
