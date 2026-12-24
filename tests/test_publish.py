import csv
import json
import shutil
import sys
from datetime import date
from pathlib import Path

HERE = Path(__file__).parent.parent
sys.path.insert(0, str(HERE))

import publish  # noqa: E402
from measure import AGAIN, ALONE, FIXES, VIDEOS  # noqa: E402

TV = "--extractor-args youtube:player_client=tv"


def machine(system, **arrived):
    named = {"alone": ALONE, "again": AGAIN, "tv": TV, "tokens": "bgutil-ytdlp-pot-provider"}
    return {"system": system, "cloud": "Some Cloud", "yt_dlp": "2026.12.12", "results": {
        named[name]: {video: "arrived" if place < count else "not a bot" for place, video in enumerate(VIDEOS)}
        for name, count in arrived.items()}}


def test_a_table_and_what_it_says():
    text = publish.section(date(2026, 12, 4), [machine("Linux", alone=1, again=1, tv=1, tokens=1), machine("Linux", alone=1, again=1, tv=1, tokens=2),
                                               machine("macOS", alone=2, again=2, tv=2)])
    assert "**4 December 2026, yt-dlp 2026.12.12.**" in text and "none of the fixes got clearly more" in text
    assert "| What was tried | Linux, 2 machines | macOS, 1 machine |" in text
    assert "| yt-dlp by itself | 4 of 32 | 4 of 16 |" in text
    assert "| `bgutil-ytdlp-pot-provider` | 3 of 16 | not tried |" in text and 'times "not a bot"' in text
    assert "addresses of Some Cloud (3)." in text


def test_a_fix_that_helps_is_named():
    assert f"What helped most was `{TV}`, with 88%" in publish.section(date(2026, 12, 4), [machine("Linux", alone=1, again=1, tv=7)])
    assert "no fix is needed" in publish.section(date(2026, 12, 4), [machine("Linux", alone=8, again=8, tv=8)])


def test_one_video_that_always_arrives_is_named():
    text = publish.section(date(2026, 12, 4), [machine("Linux", alone=1, again=1, tv=1)])
    assert f"All 3 downloads that worked were of one video, https://www.youtube.com/watch?v={VIDEOS[0]}," in text
    assert "seems to work when it does not" not in publish.section(date(2026, 12, 4), [machine("Linux", alone=1, again=1, tv=2)])


def test_the_readme_and_the_history_are_brought_up_to_date(tmp_path, monkeypatch):
    shutil.copy(HERE / "README.md", tmp_path)
    monkeypatch.setattr(publish, "HERE", tmp_path)
    (tmp_path / "a.json").write_text(json.dumps(machine("Linux", alone=1, again=1, tv=2)))
    before = (tmp_path / "README.md").read_text()
    for day in ("2026-12-04", "2026-12-04", "2026-12-11"):
        publish.main(day, [str(tmp_path / "a.json")])
    after = (tmp_path / "README.md").read_text()
    assert "11 December 2026" in after and after.count(publish.START) == after.count(publish.END) == 1
    assert after.split(publish.START)[0] == before.split(publish.START)[0] and after.split(publish.END)[1] == before.split(publish.END)[1]
    with open(tmp_path / "history.csv", newline="") as file:
        rows = list(csv.DictReader(file))
    assert [(row["date"], row["tried"], row["arrived"], row["asked"]) for row in rows][:2] == [("2026-12-04", ALONE, "2", "16"), ("2026-12-04", TV, "2", "8")]
    assert len(rows) == 4


def test_every_fix_can_be_typed():
    assert all(name.split()[0].startswith("--") or provider for name, (_, provider) in FIXES.items())
