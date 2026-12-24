"""Puts what the machines found into the README and history.csv:

    python publish.py 2026-12-24 found/*.json"""

from __future__ import annotations

import csv
import json
import sys
from collections import Counter
from datetime import date
from pathlib import Path

from measure import AGAIN, ALONE, FIXES

HERE = Path(__file__).parent
START, END = "<!-- results -->", "<!-- /results -->"
SYSTEMS = ("Linux", "Windows", "macOS")


def tally(found: list[dict]) -> dict[str, dict[str, Counter]]:
    """name -> system -> what YouTube answered, counted. The two rounds without a fix are one row."""
    rows: dict[str, dict[str, Counter]] = {}
    for machine in found:
        for name, answers in machine["results"].items():
            rows.setdefault(ALONE if name == AGAIN else name, {}).setdefault(machine["system"], Counter()).update(answers.values())
    return rows


def share(counted: Counter | None) -> str:
    return f"{counted['arrived']} of {counted.total()}" if counted else "not tried"


def rate(counts: dict[str, Counter]) -> float:
    asked = sum(counted.total() for counted in counts.values())
    return sum(counted["arrived"] for counted in counts.values()) / asked if asked else 0.0


def only_one(found: list[dict]) -> str:
    """A sentence when every video that arrived was the same one: a fix tried on that video alone seems to work."""
    arrived = Counter(video for machine in found for answers in machine["results"].values() for video, answer in answers.items() if answer == "arrived")
    if len(arrived) != 1:
        return ""
    video, times = arrived.most_common(1)[0]
    return (f" All {times} downloads that worked were of one video, https://www.youtube.com/watch?v={video}, and the other videos were refused every time: "
            "a fix tried on that video alone seems to work when it does not.")


def said(day: date) -> str:
    return f"{day.day} {day:%B %Y}"


def section(day: date, found: list[dict]) -> str:
    rows = tally(found)
    systems = [system for system in SYSTEMS if any(system in counts for counts in rows.values())]
    machines = Counter(machine["system"] for machine in found)
    alone = rate(rows[ALONE])
    better = [name for name in FIXES if name in rows and rate(rows[name]) >= alone + 0.15]
    if alone >= 0.9:
        verdict = "yt-dlp got nearly every video by itself, so on these machines no fix is needed."
    elif better:
        best = max(better, key=lambda name: rate(rows[name]))
        verdict = (f"yt-dlp by itself got {alone:.0%} of the videos. What helped most was `{best}`, with {rate(rows[best]):.0%}.")
    else:
        verdict = f"yt-dlp by itself got {alone:.0%} of the videos, and none of the fixes got clearly more."
    table = ["| What was tried | " + " | ".join(f"{system}, {machines[system]} machine{'s' * (machines[system] > 1)}" for system in systems) + " |",
             "|---|" + "---|" * len(systems)]
    for name in (ALONE, *FIXES):
        if name in rows:
            shown = name if name == ALONE else f"`{name}`"
            table.append(f"| {shown} | " + " | ".join(share(rows[name].get(system)) for system in systems) + " |")
    refusals = Counter()
    for counts in rows.values():
        for counted in counts.values():
            refusals.update({what: times for what, times in counted.items() if what != "arrived"})
    words = ", ".join(f"{times} times \"{what}\"" for what, times in refusals.most_common(4))
    clouds = Counter(machine.get("cloud") or "an owner that could not be read" for machine in found)
    versions = ", ".join(sorted({machine["yt_dlp"] for machine in found}))
    return "\n".join([START, "", f"**{said(day)}, yt-dlp {versions}.** {verdict}{only_one(found)}", "", *table, "",
                      f"What YouTube said instead of a video: {words or 'nothing, every video arrived'}.", "",
                      "The machines asked from addresses of " + ", ".join(f"{cloud} ({count})" for cloud, count in clouds.most_common()) + ".",
                      "", END])


def history(day: date, found: list[dict], path: Path) -> list[dict]:
    rows = tally(found)
    old = list(csv.DictReader(path.open(encoding="utf-8", newline=""))) if path.exists() else []
    kept = [row for row in old if row["date"] != day.isoformat()]
    for name, counts in rows.items():
        for system, counted in counts.items():
            kept.append({"date": day.isoformat(), "yt_dlp": found[0]["yt_dlp"], "system": system, "tried": name,
                         "arrived": counted["arrived"], "asked": counted.total()})
    with path.open("w", encoding="utf-8", newline="") as file:
        writer = csv.DictWriter(file, ["date", "yt_dlp", "system", "tried", "arrived", "asked"], lineterminator="\n")
        writer.writeheader()
        writer.writerows(kept)
    return kept


def main(day: str, files: list[str]) -> None:
    found = [json.loads(Path(file).read_text(encoding="utf-8")) for file in files]
    if not found:
        raise SystemExit("no machine answered, so nothing is changed")
    readme = HERE / "README.md"
    text = readme.read_text(encoding="utf-8")
    before, rest = text.split(START, 1)
    after = rest.split(END, 1)[1]
    readme.write_text(before + section(date.fromisoformat(day), found) + after, encoding="utf-8")
    history(date.fromisoformat(day), found, HERE / "history.csv")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2:])
