import json
from datetime import date
from pathlib import Path
from urllib.request import Request, urlopen


RELEASES_URL = "https://api.github.com/repos/echoquestio/releases/releases?per_page=100"
PROFILE = Path(__file__).resolve().parents[1] / "profile" / "README.md"
START = "<!-- release-notes:start -->"
END = "<!-- release-notes:end -->"


def render_release(release):
    raw_title = release["name"] or release["tag_name"]
    title = raw_title.replace("\\", "\\\\").replace("[", "\\[").replace("]", "\\]")
    published = date.fromisoformat(release["published_at"][:10]).strftime("%d.%m.%Y")
    description = (release.get("body") or "").replace("\r\n", "\n").strip()
    heading = f"### [{title}]({release['html_url']})\n\n{published}"
    return f"{heading}\n\n{description}" if description else heading


def update_profile():
    request = Request(RELEASES_URL, headers={"Accept": "application/vnd.github+json"})
    with urlopen(request, timeout=20) as response:
        releases = json.load(response)

    published_releases = (
        release
        for release in releases
        if release["published_at"] and not release["draft"] and not release["prerelease"]
    )
    latest = sorted(published_releases, key=lambda release: release["published_at"], reverse=True)[:3]
    notes = "\n\n".join(map(render_release, latest)) or "Стабильных релизов пока нет."

    profile = PROFILE.read_text(encoding="utf-8")
    before, start, remainder = profile.partition(START)
    _, end, after = remainder.partition(END)
    if not start or not end or profile.count(START) != 1 or profile.count(END) != 1:
        raise ValueError(f"Expected a single release section in {PROFILE}")

    updated = f"{before}{START}\n\n{notes}\n\n{END}{after}"
    if updated != profile:
        PROFILE.write_text(updated, encoding="utf-8")


if __name__ == "__main__":
    update_profile()
