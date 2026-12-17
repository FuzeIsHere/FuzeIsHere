import json
import os
import re
import urllib.request

USERNAME = os.environ["USERNAME"]
TOKEN = os.environ["GITHUB_TOKEN"]

HEADERS = {
    "Authorization": f"Bearer {TOKEN}",
    "Accept": "application/vnd.github+json",
    "User-Agent": "readme-stats-action",
}


def fetch_json(url: str):
    req = urllib.request.Request(url, headers=HEADERS)
    with urllib.request.urlopen(req) as resp:
        return json.loads(resp.read().decode("utf-8"))


def get_repos():
    repos = []
    page = 1
    while True:
        batch = fetch_json(
            f"https://api.github.com/users/{USERNAME}/repos?type=owner&per_page=100&page={page}"
        )
        if not batch:
            break
        repos.extend(r for r in batch if not r.get("fork"))
        page += 1
    return repos


def build_stats_md():
    repos = get_repos()
    total_stars = sum(r.get("stargazers_count", 0) for r in repos)
    lang_bytes = {}

    for r in repos:
        if r.get("languages_url"):
            langs = fetch_json(r["languages_url"])
            for lang, count in langs.items():
                lang_bytes[lang] = lang_bytes.get(lang, 0) + count

    total_bytes = sum(lang_bytes.values()) or 1
    top_langs = sorted(lang_bytes.items(), key=lambda x: x[1], reverse=True)[:5]
    lang_str = " · ".join(
        f"{lang} ({count / total_bytes * 100:.1f}%)" for lang, count in top_langs
    )

    return (
        "<!-- STATS:START -->\n"
        f"**GitHub Snapshot:** {len(repos)} public repos · {total_stars} stars  \n"
        f"**Top Languages:** {lang_str}\n"
        "<!-- STATS:END -->"
    )


def main():
    with open("README.md", "r", encoding="utf-8") as f:
        content = f.read()

    new_block = build_stats_md()
    updated = re.sub(
        r"<!-- STATS:START -->.*?<!-- STATS:END -->",
        new_block,
        content,
        flags=re.DOTALL,
    )

    if updated != content:
        with open("README.md", "w", encoding="utf-8") as f:
            f.write(updated)


if __name__ == "__main__":
    main()