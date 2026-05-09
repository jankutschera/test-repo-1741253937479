"""Step 1: scrape trending posts and ask Claude for the top-5 content angles."""

from __future__ import annotations

import json

from pipeline.claude_client import call_json, load_prompt
from pipeline.config import OUTPUT_DIR, load_config
from scrapers import instagram, reddit, tiktok


def gather_posts(cfg: dict) -> list[dict]:
    posts: list[dict] = []

    rcfg = cfg["reddit"]
    print(f"[reddit] fetching {len(rcfg['subreddits'])} subreddits...")
    reddit_posts = reddit.fetch_many(
        subreddits=rcfg["subreddits"],
        sort=rcfg["sort"],
        timeframe=rcfg["timeframe"],
        posts_per_sub=rcfg["posts_per_sub"],
        min_score=rcfg["min_score"],
        keywords_must_match_any=rcfg.get("keywords_must_match_any") or [],
    )
    posts.extend(reddit.to_dicts(reddit_posts))
    print(f"[reddit] kept {len(reddit_posts)} posts after filtering")

    if cfg.get("tiktok", {}).get("enabled"):
        tk = cfg["tiktok"]
        posts.extend(
            tiktok.fetch_hashtags(
                tk["hashtags"],
                max_posts=tk.get("max_posts", 30),
                min_plays=tk.get("min_plays", 0),
            )
        )

    if cfg.get("instagram", {}).get("enabled"):
        ig = cfg["instagram"]
        posts.extend(
            instagram.fetch_hashtags(
                ig["hashtags"],
                max_posts=ig.get("max_posts", 30),
                min_likes=ig.get("min_likes", 0),
            )
        )

    return posts


def main() -> None:
    cfg = load_config()
    posts = gather_posts(cfg)

    raw_path = OUTPUT_DIR / "raw_posts.json"
    raw_path.write_text(json.dumps(posts, indent=2, ensure_ascii=False))
    print(f"[scrape] wrote {len(posts)} posts → {raw_path}")

    if not posts:
        print("[validate] no posts gathered; aborting")
        return

    system = load_prompt("01_niche_validation.md")
    user = (
        f"<niche>\n{json.dumps({'niche': cfg['niche'], 'brand_voice': cfg['brand_voice']}, indent=2)}\n</niche>\n\n"
        f"<posts>\n{json.dumps(posts[:120], indent=2, ensure_ascii=False)}\n</posts>\n\n"
        f"Return exactly {cfg['output']['top_n_angles']} angles."
    )

    result = call_json(system, user, max_tokens=4000)

    angles_path = OUTPUT_DIR / "angles.json"
    angles_path.write_text(json.dumps(result, indent=2, ensure_ascii=False))
    print(f"[validate] wrote {len(result.get('angles', []))} angles → {angles_path}")


if __name__ == "__main__":
    main()
