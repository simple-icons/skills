"""Collect changed Simple Icons SVGs and metadata without checking out PR code."""

import argparse
import json
import re
import subprocess
import tempfile
from html import unescape
from pathlib import Path

REPO = "simple-icons/simple-icons"


def gh(*args):
    return subprocess.check_output(["gh", *args], timeout=60)


def raw(sha, path):
    return gh(
        "api",
        f"repos/{REPO}/contents/{path}?ref={sha}",
        "-H",
        "Accept: application/vnd.github.raw+json",
    )


def github_svg(url):
    # Only fetch public, commit-pinned SVGs from GitHub. Other sources need inspection.
    match = re.fullmatch(
        r"https://github\.com/([\w.-]+/[\w.-]+)/blob/([0-9a-f]{40})/([\w./%-]+\.svg)",
        url,
    )
    if match:
        return "https://raw.githubusercontent.com/" + "/".join(match.groups())


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pr", help="PR number or URL")
    args = parser.parse_args()
    match = re.fullmatch(rf"(?:https://github.com/{REPO}/pull/|#)?(\d+)(?:/files)?/?", args.pr)
    if not match:
        parser.error("Expected a simple-icons/simple-icons PR number or URL")
    number = match[1]
    pr = json.loads(gh("pr", "view", number, "--repo", REPO, "--json", "headRefOid,files"))
    sha = pr["headRefOid"]
    print(f"{REPO}#{number} @ {sha}")
    paths = [
        file["path"]
        for file in pr["files"]
        if file["changeType"] != "DELETED" and re.fullmatch(r"icons/[a-z0-9]+\.svg", file["path"])
    ]
    if not paths:
        raise SystemExit("No added or updated icon SVG found. Inspect the PR diff.")

    data = json.loads(raw(sha, "data/simple-icons.json"))
    folder = Path(tempfile.mkdtemp(prefix=f"simple-icons-{number}-"))
    for path in paths:
        candidate = folder / Path(path).name
        candidate.write_bytes(raw(sha, path))
        print(f"Candidate: {candidate}")
        title = re.search(r"<title>([^<]+)</title>", candidate.read_text())
        entry = next(
            (
                item
                for item in data
                if item.get("slug") == candidate.stem
                or (title and item["title"] == unescape(title[1]))
            ),
            None,
        )
        if not entry:
            print("No matching metadata. Inspect the PR diff for the source.")
            continue
        print(json.dumps(entry, ensure_ascii=False))
        url = github_svg(entry.get("source", ""))
        if url:
            result = subprocess.run(
                ["curl", "-qfsS", "--max-time", "30", "--max-filesize", "5242880", url],
                check=False,
                stdout=subprocess.PIPE,
            )
            if result.returncode == 0:
                source = candidate.with_suffix(".source.svg")
                source.write_bytes(result.stdout)
                print(f"Source: {source}")


if __name__ == "__main__":
    try:
        main()
    except (OSError, subprocess.SubprocessError, ValueError) as error:
        raise SystemExit(f"Cannot fetch PR: {error}") from error
