import json
import os
from datetime import date
from pathlib import Path
from urllib.request import Request, urlopen


RELEASES_URL = "https://api.github.com/repos/echoquestio/releases/releases"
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


def read_release_data(url):
    request = Request(url, headers={"Accept": "application/vnd.github+json"})
    with urlopen(request, timeout=20) as response:
        return json.load(response)


def update_profile():
    releases = read_release_data(f"{RELEASES_URL}?per_page=100")
    published_identifier = os.environ.get("ECHOQUEST_PUBLISHED_RELEASE_IDENTIFIER")
    if published_identifier:
        release_identifier = int(published_identifier)
        if all(release["id"] != release_identifier for release in releases):
            releases.append(read_release_data(f"{RELEASES_URL}/{release_identifier}"))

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
