"""Read public comments from one TikTok video without CAPTCHA bypassing."""
import asyncio
import json
import os
import re
import sys

import httpx

SHORT_URL = os.environ.get("TIKTOK_URL", "https://www.tiktok.com/t/ZPNQA8v7C/")


async def resolve_video_id(url: str) -> tuple[str, str]:
    async with httpx.AsyncClient(follow_redirects=True, timeout=20) as client:
        response = await client.get(url, headers={"User-Agent": "Mozilla/5.0"})
        response.raise_for_status()
        final_url = str(response.url)
    match = re.search(r"/video/(\d+)", final_url)
    if not match:
        raise RuntimeError(f"Could not find numeric video id in final URL: {final_url}")
    return final_url, match.group(1)


async def main() -> None:
    final_url, video_id = await resolve_video_id(SHORT_URL)
    print(json.dumps({"short_url": SHORT_URL, "final_url": final_url, "video_id": video_id}))
    from TikTokApi import TikTokApi

    async with TikTokApi() as api:
        # No proxy, CAPTCHA solver, stealth patch, or authenticated token is used.
        await api.create_sessions(num_sessions=1, sleep_after=1, browser="chromium")
        video = api.video(id=video_id)
        found = 0
        async for comment in video.comments(count=20):
            print(json.dumps({
                "comment_id": comment.id,
                "text": comment.text,
                "author": getattr(comment.author, "username", None),
            }, ensure_ascii=False))
            found += 1
        print(json.dumps({"comments_returned": found}))


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except Exception as exc:
        print(f"{type(exc).__name__}: {exc}", file=sys.stderr)
        raise
