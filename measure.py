"""Eight public YouTube videos, asked for with each fix people pass around for "Sign in to confirm you're not a bot", on the
machine this runs on:

    python measure.py results.json

yt-dlp's --test stops every download after its first 10 KB, which is enough to see whether YouTube hands the video over."""

from __future__ import annotations

import json
import os
import platform
import random
import subprocess
import sys
import tempfile
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

VIDEOS = ["jNQXAC9IVRw", "aqz-KE-bpKQ", "dQw4w9WgXcQ", "k5Z7sFwFF7Q", "UF8uR6Z6KLc", "arj7oStGLkU", "YE7VzlLtp-4", "LXb3EKWsInQ"]


def client(name: str) -> list[str]:
    return ["--extractor-args", f"youtube:player_client={name}"]


ALONE = "yt-dlp by itself"
AGAIN = "yt-dlp by itself, asked again at the end"
NO_TOKENS = ["--extractor-args", "youtube:fetch_pot=never"]
# What is typed after `yt-dlp`, and whether it needs the token provider running beside it.
FIXES = {
    "--extractor-args youtube:player_client=tv": (client("tv"), False),
    "--extractor-args youtube:player_client=mweb": (client("mweb"), False),
    "--extractor-args youtube:player_client=web_embedded": (client("web_embedded"), False),
    "--extractor-args youtube:player_client=web_safari": (client("web_safari"), False),
    "--extractor-args youtube:player_client=android_vr": (client("android_vr"), False),
    "--extractor-args youtube:player_client=ios": (client("ios"), False),
    "--impersonate chrome": (["--impersonate", "chrome"], False),
    "bgutil-ytdlp-pot-provider": ([], True),
    "bgutil-ytdlp-pot-provider with player_client=mweb": (client("mweb"), True),
}
KNOWN = ("not a bot", "rate-limited by YouTube", "HTTP Error 403", "HTTP Error 429", "Requested format is not available")


def ask(video: str, extra: list[str]) -> str:
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as folder:
        try:
            done = subprocess.run(
                [sys.executable, "-m", "yt_dlp", "--test", "--no-progress", "--no-warnings", "-f", "bv*/b", "-S", "res:360",
                 "-o", f"{folder}/%(id)s.%(ext)s", *extra, "--", f"https://www.youtube.com/watch?v={video}"],
                capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=90)
        except subprocess.TimeoutExpired:
            return "no answer in 90 seconds"
        # A site can answer with a few bytes in the file's place, and yt-dlp calls that a finished download too.
        if not done.returncode and any(file.stat().st_size > 5000 for file in Path(folder).iterdir()):
            return "arrived"
    said = " ".join(line for line in done.stderr.splitlines() if line.startswith("ERROR"))
    return next((known for known in KNOWN if known in said), said[:120] or "no file")


def run(name: str, extra: list[str]) -> dict[str, str]:
    with ThreadPoolExecutor(4) as pool:
        answers = dict(zip(VIDEOS, pool.map(lambda video: ask(video, extra), VIDEOS)))
    print(f"{sum(answer == 'arrived' for answer in answers.values())} of {len(VIDEOS)}  {name}  {json.dumps(answers)}", flush=True)
    return answers


def cloud() -> str:
    """Whose address this machine asks from, such as "Microsoft Corporation". Only the owner is kept, never the address."""
    try:
        with urllib.request.urlopen("https://ipinfo.io/org", timeout=10) as answer:
            return answer.read().decode().strip().partition(" ")[2]
    except (OSError, ValueError):
        return ""


def main(out: str) -> None:
    import yt_dlp

    tokens = os.environ.get("TOKEN_PROVIDER") == "1"
    order = [name for name, (_, provider) in FIXES.items() if tokens or not provider]
    random.shuffle(order)  # so that no fix always comes first or last
    results = {ALONE: run(ALONE, NO_TOKENS)}
    for name in order:
        extra, provider = FIXES[name]
        results[name] = run(name, extra if provider else extra + NO_TOKENS)
    results[AGAIN] = run(AGAIN, NO_TOKENS)
    system = {"Darwin": "macOS"}.get(platform.system(), platform.system())
    Path(out).write_text(json.dumps({"system": system, "cloud": cloud(), "yt_dlp": yt_dlp.version.__version__, "results": results}), encoding="utf-8")


if __name__ == "__main__":
    main(sys.argv[1])
