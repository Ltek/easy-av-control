"""Rebuild the README gallery from the curated list below.

    python3 scripts/update-screenshots.py            # rewrite the gallery between the SCREENSHOTS markers
    python3 scripts/update-screenshots.py --prune    # also delete the images in screenshots/ that are not listed

The screenshot harness (tests/screenshots) writes every page it can reach; only the pictures listed here belong
in the repository. A missing file stops the script.
"""
from pathlib import Path
import re
import sys

README = Path("README.md")
SCREENSHOTS = Path("screenshots")

START = "<!-- SCREENSHOTS:START -->"
END = "<!-- SCREENSHOTS:END -->"

# (heading, [(file, caption)]), two pictures per row
GALLERY = [
    (
        "See what a start does",
        [
            ("panel-activity-running.png", "The Flow of an activity: every step, in order, and where the start is right now."),
            ("panel-card-flow-live.png", "The same Flow on the dashboard card while the room starts: what is done, what runs, what is next."),
        ],
    ),
    (
        "Finds your devices",
        [
            ("panel-quick-start.png", "Quick Start checks the system and applies the automatic steps: devices found, status readable, nothing else switching them."),
            ("panel-profiles.png", "Profiles tell Easy AV Control what an integration's entities say: JVC, Lumagen, StormAudio, Harmony, Android TV and more."),
        ],
    ),
    (
        "Measure and watch",
        [
            ("panel-reports-startup.png", "Reports: each start as a time line per device, with the moments the video and audio locked."),
            ("panel-reports-devices.png", "How long each device takes to come on, to show a picture and to lock its signal, run after run."),
            ("panel-watchdog.png", "Watchdog: a device left on, lost or in error turns on a sensor, and a notification can follow."),
        ],
    ),
    (
        "The remote",
        [
            ("card-dark.gif", "The dashboard card starting an activity."),
            ("card-dpad-dark.png", "Arrow keys, volume and playback go to the device the running activity uses for them."),
        ],
    ),
]


def listed() -> set[str]:
    return {name for _, items in GALLERY for name, _ in items}


def gallery() -> str:
    missing = sorted(name for name in listed() if not (SCREENSHOTS / name).is_file())
    if missing:
        raise SystemExit(f"not in screenshots/: {', '.join(missing)}")
    parts = [START, "", "The pictures show made-up devices, so names and values on yours will differ.", ""]
    for heading, items in GALLERY:
        parts += [f"**{heading}**", "", "<table>"]
        for i in range(0, len(items), 2):
            row = items[i : i + 2]
            parts.append("  <tr>")
            for name, caption in row:
                parts.append(
                    f'    <td align="center" valign="top" width="50%">\n'
                    f'      <img src="screenshots/{name}" width="100%" alt="{caption}"><br>\n'
                    f"      <sub>{caption}</sub>\n"
                    f"    </td>"
                )
            if len(row) == 1:
                parts.append("    <td></td>")
            parts.append("  </tr>")
        parts += ["</table>", ""]
    parts.append(END)
    return "\n".join(parts)


def main() -> None:
    if not README.exists() or not SCREENSHOTS.exists():
        raise SystemExit("run it from the repository root")
    content = README.read_text(encoding="utf-8")
    section = gallery()
    pattern = re.compile(re.escape(START) + r".*?" + re.escape(END), re.DOTALL)
    if not pattern.search(content):
        raise SystemExit("the SCREENSHOTS markers are missing from README.md")
    README.write_text(pattern.sub(lambda _: section, content), encoding="utf-8")
    if "--prune" in sys.argv:
        keep = listed()
        for path in sorted(SCREENSHOTS.iterdir()):
            if path.is_file() and path.name not in keep:
                path.unlink()


if __name__ == "__main__":
    main()
