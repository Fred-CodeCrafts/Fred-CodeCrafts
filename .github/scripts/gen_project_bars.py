import os
from html import escape

import requests

API_ROOT = "https://api.github.com"
USER = "Fred-CodeCrafts"
PROFILE_REPOSITORY = f"{USER}/{USER}".lower()
HEADERS = {
    "Authorization": f"Bearer {os.environ.get('METRICS_TOKEN', '')}",
    "Accept": "application/vnd.github+json",
}
COLORS = ["#58a6ff", "#3fb950", "#d2a8ff", "#ffa657"]


def get_json(url, params=None):
    response = requests.get(url, headers=HEADERS, params=params, timeout=30)
    response.raise_for_status()
    return response.json()


def fetch_repositories():
    if not os.environ.get("METRICS_TOKEN"):
        raise RuntimeError("METRICS_TOKEN is required to fetch profile repository data.")

    repos = []
    url = f"{API_ROOT}/user/repos"
    params = {
        "per_page": 100,
        "affiliation": "owner,collaborator,organization_member",
        "visibility": "public",
        "sort": "updated",
    }
    while url:
        response = requests.get(url, headers=HEADERS, params=params, timeout=30)
        response.raise_for_status()
        page = response.json()
        if not isinstance(page, list):
            raise RuntimeError("GitHub repository API returned an unexpected response.")
        repos.extend(page)
        url = response.links.get("next", {}).get("url")
        params = None

    return [
        repo
        for repo in repos
        if not repo.get("private")
        and not repo.get("fork")
        and (repo.get("full_name") or "").lower() != PROFILE_REPOSITORY
    ]


def fetch_language_totals(repos):
    totals = {}
    for repo in repos:
        language_url = repo.get("languages_url")
        if not language_url:
            raise RuntimeError(f"Repository {repo.get('full_name', '(unknown)')} has no languages URL.")
        languages = get_json(language_url)
        if not isinstance(languages, dict):
            raise RuntimeError(f"GitHub returned invalid language data for {repo.get('full_name')}.")
        for language, byte_count in languages.items():
            if not isinstance(byte_count, int) or byte_count < 0:
                raise RuntimeError(f"GitHub returned an invalid size for language {language}.")
            totals[language] = totals.get(language, 0) + byte_count
    return totals


def make_chart(title, entries, empty_message):
    entries = [entry for entry in entries if entry[1] > 0]
    width = 500
    height = 46 + max(1, len(entries)) * 32
    rows = []
    total = sum(entry[1] for entry in entries)

    if not entries:
        rows.append(
            f'<text x="16" y="62" fill="#8b949e" font-family="sans-serif" font-size="11">'
            f"{escape(empty_message)}</text>"
        )
    else:
        for index, (name, value, detail) in enumerate(entries):
            percentage = value / total * 100
            bar_width = max(8, int(percentage / 100 * 468))
            y = 42 + index * 32
            color = COLORS[index % len(COLORS)]
            rows.append(
                f'<text x="16" y="{y}" fill="#c9d1d9" font-family="sans-serif" '
                f'font-size="11.5" font-weight="600">{escape(name)}</text>'
                f'<text x="484" y="{y}" fill="#8b949e" font-family="monospace" '
                f'font-size="10.5" text-anchor="end">{escape(detail)} · {percentage:.1f}%</text>'
                f'<rect x="16" y="{y + 5}" width="468" height="7" rx="3.5" fill="#21262d"/>'
                f'<rect x="16" y="{y + 5}" width="{bar_width}" height="7" rx="3.5" fill="{color}"/>'
            )

    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
        f'viewBox="0 0 {width} {height}">'
        f'<rect x="0.5" y="0.5" width="499" height="{height - 1}" rx="8" '
        f'fill="#0d1117" stroke="#30363d"/>'
        f'<text x="16" y="24" fill="#58a6ff" font-family="sans-serif" '
        f'font-size="12.5" font-weight="bold">{escape(title)}</text>'
        f'{"".join(rows)}</svg>\n'
    )


def main():
    repos = fetch_repositories()
    projects = sorted(
        (
            (repo["name"], int(repo.get("size") or 0), repo.get("language") or "Code")
            for repo in repos
            if int(repo.get("size") or 0) > 0
        ),
        key=lambda project: project[1],
        reverse=True,
    )[:4]
    languages = sorted(
        (
            (language, byte_count, language)
            for language, byte_count in fetch_language_totals(repos).items()
        ),
        key=lambda language: language[1],
        reverse=True,
    )[:8]

    os.makedirs("assets", exist_ok=True)
    with open("assets/projects-chart.svg", "w", encoding="utf-8") as file:
        file.write(make_chart("Most Active Projects", projects, "No public projects found"))
    with open("assets/languages.svg", "w", encoding="utf-8") as file:
        file.write(make_chart("Most Used Languages", languages, "No public language data found"))


if __name__ == "__main__":
    main()